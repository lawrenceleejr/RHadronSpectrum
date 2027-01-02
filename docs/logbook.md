# Logbook

Dated decisions, job IDs, anomalies.  Times are UTC dates.

## 2026-11-20 — M0 start (ap23.uc.osg-htc.org)

- Repo cloned to `~/RHadronSpectrum`, branch `claude/osg-execution`; push via SSH remote works.
- Merged plan addendum (§1.5 ATLAS benchmark ATL-PHYS-PUB-2019-019) from `claude/pensive-cannon-mlgwym`.
- User decisions (PLAN §8): no ILDG/JLDG registration -> Stage B by self-generation fallback
  (PACS-CS parameters, 24³×48, two heaviest pion masses) unless configs are freely downloadable;
  budget gate delegated with a ceiling of ~20,000 GPU-h; scope Stages A+B; M4 review is
  report-and-continue.
- Cluster facts (configs/cluster.yaml): OSPool, no shared FS on execute nodes, OSDF project area
  `/ospool/uc-shared/project/futurecolliders/llee/rhadron`; MAX_TRANSFER_INPUT_MB = 5000;
  ~185 GPU slots of 13 models, driver CUDA >= 12.4 everywhere; ~100 slots with >= 15 GB and cc >= 7.0.
- Decision: the gluelump sector and quenched gauge generation need no Dirac solves; they run as
  **CPU jobs** with the vectorised NumPy code (same code runs on CuPy). GPUs are used for light-quark
  solves only. This makes Stage A cheap in GPU-hours.
- Decision: container from `nvidia/cuda:12.4.1-devel-ubuntu22.04`; QUDA develop @ af7e150 built as a
  fat binary (sm_70, 75, 80, 86, 89, 90 + compute_90 PTX); CMake target patched to accept the list
  (feature level stays sm_70).  lsqfit dropped (its `vegas` dependency fails to build); fits use
  scipy + gvar.
- Only local quark operators at the static site are used initially; for these O_h^D irreps are
  fixed by continuum spin (j=1/2 -> G1, j=3/2 -> H), so the double-cover projectors reduce to
  spin projectors. Extended quark operators (and the full O_h^D machinery) only if bases must grow.

## 2026-11-20 — M0 literature verification (docs/references.md)

Full tables with source pointers in `docs/references.md` (19 corrections to PLAN.md listed there).
Decisions taken from it:
- **Stage B data access:** PACS-CS/JLDG downloads require a grid certificate registered with the
  ILDG/JLDG VO (no anonymous route) -> self-generation fallback confirmed: Iwasaki + NP clover,
  β = 1.90, c_SW = 1.715, (κ_ud, κ_s) = (0.13700, 0.13640) [m_π ≈ 702 MeV] and (0.13727, 0.13640)
  [m_π ≈ 570 MeV], 24³×48 (m_π L ≈ 7.7, 6.3), a ≈ 0.0907 fm.
- **Second static action:** HYP1 (α = 0.75, 0.6, 0.3), not ALPHA "APE"/"s" (non-unitary links break
  the SO(8) property). Primary HYP2 (1.0, 1.0, 0.5).
- **M2 gate reference:** Herr–Schlosser–Wagner 2306.09902 Tab. 4 (continuum quenched gluelumps),
  compared in r0 units: 1⁻⁻ − 1⁺⁻ = 0.342(36) GeV at r0 = 0.5 fm (≈ 0.87/r0); Foster–Michael
  0.933(18)/r0 as second reference; ordering 1⁺⁻ < 1⁻⁻ < 2⁻⁻ < 2⁺⁻ < 0⁺⁺. Marsh–Lewis is N_f=2+1
  (not a quenched reference); 2501.15670 gives figures only (not a gate).
- **Quenched scales:** plaquette 0.593738(17) (β=6.0), 0.613647(8) (β=6.2), 0.54900(80) (β=5.7);
  r0/a = 2.922(9), 5.369(9), 7.380(26). NP c_SW (ALPHA) valid β ≥ 6.0: 1.769 (6.0), 1.614 (6.2).
- **M3 gate references:** UKQCD hep-lat/9910022 β=6.0 NP clover κ = 0.13344, 0.13417, 0.13455
  (a m_π = 0.3952, 0.3048, 0.2457); static-light: quenched BGR 0809.1103 (P₋, P₊ − S ≈ 435(15),
  423(13) MeV, degenerate), ETMC continuum 1004.4235 as dynamical comparison.
- **Unquenched R-hadrons:** one preliminary R-meson study (2603.29581, N_f=3+1, effective masses only);
  no R-baryon lattice computation found. Foster–Michael: M(vector) − G(1⁺⁻) = 47(90) MeV.
- **ATLAS benchmark:** PLAN §1.5 quotes the Pythia6 column; ATLAS defaults are R-ρ 0.717, R-K* 0.886,
  R-φ 1.054, R-Λ⁰ 0.715, gluinoball 0.700 GeV. The model does include colour-magnetic splittings but
  only J=1 R-mesons. Both columns will be carried in the comparison table.

## 2026-11-21 — M0/M1 progress, Stage A production started

- Gen image `rhadron-gen-v2.sif` (CuPy + CUDA headers, no QUDA) on OSDF; v1 lacked headers for CuPy
  JIT (bench cluster 43198961 failed, fixed). Benchmarks: cluster 43199466 (see docs/budget.md).
- Toy end-to-end DAG (8³×16, 2 streams × 3 segments, gluelumps fused): DAGMan 43199618, ~6 min,
  all segments resumed from checkpoints; one transient OSDF TLS hold at CHTC-Spark auto-released.
  Plaquette (β=5.7, toy) → 0.550–0.553 (literature 0.54900(80) large volume).
- Unit tests: 50+ CPU tests green except baryon NR tests still running at time of writing.
  Fixed during M1: clover term Hermiticity (σ_μν = iγ_μγ_ν), two einsum index drops in R-baryon
  tensors, SU(6) Pauli test now uses NR (upper-component) operators where the classification is exact.
- Stage A production DAGs submitted (code a21ada7):
  qA57 DAGMan 43200189 (10 streams, MAXJOBS 4), qA60 43200191 (10 streams, MAXJOBS 8),
  qA62 43200192 (16 streams, MAXJOBS 8, cc >= 7.0 and >= 15 GB).
- Eviction-resume test postponed to a production qA60 job (toy segments too short to vacate mid-run).

## 2026-11-21 — M1 gate passed

- `pytest tests/unit` on code c9f2969: **58 passed** (CPU, 4³×8; 60 min on the
  contended AP). Covers: SU(3)/projection, gauge covariance of APE/stout/HYP, U_adj ∈ SO(8) with
  Tr U_adj = |Tr U|² − 1, O_h irreps (homomorphism, character orthonormality), row projectors
  idempotent/orthogonal/complete on every shape orbit, gluelump production == reference (1e-10) and
  gauge invariant (1e-12 unsmeared), streamed measure == full, R-meson / R-baryon production ==
  explicit Wick reference (1e-10), fast flavour-decomposed R-baryon == general tensor, gauge
  invariance of R-meson / R-baryon / static-light, colour-octet property of K^a, SU(6) Pauli pattern
  for NR operators ((10,3/2), (1,3/2) vanish; (8,½), (10,½), (1,½), (8,3/2) nonzero; colour-singlet
  56 check), exact diquark Pauli zero, production R-baryon list nonvanishing, fast nucleon == general,
  pion positivity.
- Eviction test (qA60 stream 8, job 43202007, vacated 05:03 UTC at sweep 410): spooled checkpoint
  at sweep 400 found in the job spool; resume confirmation pending job completion.
  Plaquette β=6.0, 24³×48: 0.5933–0.5938 (literature 0.593738(17)).

## 2026-11-21 — M0 GPU smoke passed; FP64 GPU restriction for generation

- M0 smoke (job 43204512.0, H100): QUDA clover propagator == CPU reference to 9.9e-14 with our
  clover sign (−κ c_SW σ_μν F_μν); QUDA solution = 2κ × ours (asymmetric mass normalisation);
  QUDA plaquette == ours. 5.2 GB image via OSDF container_image works.
- Remaining M0 items (pion correlator, MG solve timing for the budget): measq benchmark 43206157.
- Stage A first segments much slower than benchmarked on many nodes (qA57 3.9 h vs ~0.75 h; qA62
  > 4.7 h vs ~1.1 h). Cause: complex128 CuPy kernels on low-FP64 GPUs (A40/3090/A5000/L40, 1/32-1/64
  rate). Future generation nodes restricted to cc 7.0/8.0/9.0 (V100/A100/H100) by editing the
  dag gen.sub files (applies at next submission); manifest default changed. Running jobs left to finish.
- qA57: first segments complete, 344 configurations measured; qA60: 56.

## 2026-11-21 — New deliverable: lattice "picture" of the lightest state (docs/visualization.md)

- User request: final Blender animation of the lightest R-hadron's spatial structure ("soupy QCD").
- Decision: paired point sources (same spatial site, t0 and t0 + pair_sep) for all quark solves
  (`pair_sep: 12` at β = 6.0), so light-quark charge/matter densities around the gluino come from
  the same solves as the spectrum.  Density contraction to be implemented in the solve job before
  M4 production; gluonic energy density and flowed-vacuum foam from stored configurations.
- Visuals made so far: TikZ sector schematic + pipeline, Blender stills, Tufte data plots
  (results/visuals, paper/figures).
- measq single-job design abandoned (benchmark jobs ran > 3 h with no output, no eviction spool);
  replaced by resumable per-role solve jobs + per-config contraction job (timing test 43207076).

## 2026-11-21 — M0 gate passed

- GPU stack: QUDA == CPU reference propagator (9.9e-14), plaquette identical (job 43204512.0, H100).
- Pion correlator smoke test (qA60_s0_c0003, one source, cluster 43207478): positive; a·m_eff at
  t = 8-10: 0.42 (κ = 0.13344) and 0.24-0.29 (κ = 0.13455) vs UKQCD 0.395 / 0.246 — consistent at
  one-configuration noise.  MG and BiCGStab propagators give identical correlators.
- Wuppertal smearing rewritten (timeslice-restricted, batched): one smeared source 380-850 s → 5-26 s.
- Solver choice β = 6.0: mixed BiCGStab (no MG); budget docs/budget.md: total A+B ≈ 3.5-4.5k GPU-h
  ≪ 20k ceiling → delegated budget gate passed.
- Eviction-resume test **passed**: qA60 stream 8 (job 43202007) vacated at sweep 410, restarted on a
  new node and logged "resume from out/qA60_s8_ckpt.h5 at sweep 400".

## 2026-11-21 — ANOMALY found and fixed: non-deterministic gluelump operator basis

- Symptom: binning study at β=5.7 showed jackknife errors of the GEVP-projected T1g⁻ correlator
  growing like √(bin size) with no plateau, while the raw plaquette-operator correlator had
  negligible autocorrelation (lag-1 ≤ 0.15) and consistent stream means.
- Diagnosis: operators with multiplicity > 1 in an irrep (chair: 2, L-loop: 3) had their basis
  inside the degenerate subspace taken from `numpy.linalg.eigh`, which is arbitrary and differed
  between execution environments: first-segment files have the two chair T1g⁻ operators swapped
  relative to later segments (C(0) = 0.14 ↔ 4.2; subspace trace preserved 4.38 vs 4.27).
  Re-measuring a first-segment configuration on the AP with the same code reproduced the
  later-segment basis.  Averaging matrices in different bases over configurations is invalid.
- Fix (c7187ab): `canonical_basis` (Gram–Schmidt on projected unit vectors in fixed order, sign
  fixed) — platform independent; tests added.  Generation DAG code refreshed.
- Data repair: all gluelump files produced before c7187ab are re-measured from the stored
  configurations (`rhadron glue`, `manifest.py glue --good-since c7187ab`): qA57 DAGMan 43207588
  (902 cfgs), qA60 43207589 (184), qA62 43207590 (3).  Files from segments still running old code
  will be caught by a second re-measurement pass.  No physics result had been derived from the
  affected data (the earlier effective-mass overlay is superseded).

## 2026-11-21 — First gluelump spectrum, β = 5.7 (corrected data)

- Re-measurement pass 1 complete (DAGMans 43207588/89/90); pass 2 for stragglers / old-code
  segments: 43214632 (qA57, 14), 43214633 (qA60, 44), 43214634 (qA62, 6).
- Binning study on the 986 fixed-basis qA57 files: jackknife error ratio vs bin size 1/2/4/8/16 =
  1.00/0.99/0.98/0.97/1.13 (T1g⁻), 1.00/1.03/1.05/1.11/1.05 (T1u⁻) → plateau; bin size 4 fixed a priori.
- Analysis (HYP2, GEVP t0 = 1, td = 2, pruned basis, correlated single-exp AIC average over windows,
  results/qA57_gluelump_HYP2.json): ordering 1⁺⁻ < 1⁻⁻ < 2⁻⁻ < (3⁺⁻ ≈ 2⁺⁻) < 0⁺⁺ < 2⁺⁺ < 2⁻⁺;
  cubic-symmetry check: T2u⁻/Eu⁻ (2⁻⁻) and T2g⁻/Eg⁻ (2⁺⁻) degenerate within errors.
  r0 (Λ̄(1⁻⁻) − Λ̄(1⁺⁻)) = 1.13(10) at β = 5.7 (r0/a = 2.922), stable vs t_min = 2, 3
  (1.133, 1.135; t_min = 4: 0.92(36)).  Continuum literature 0.87(9) (HSW), 0.933(18) (FM).
  Not a gate comparison: M2 gate is defined on the continuum limit (β = 6.0, 6.2 pending).
  Fit policy unchanged (no tuning toward literature).
- Quark test DAG: solve jobs OK (~4 min per κ on A100 after fp32 smearing); contraction failed on
  HDF5 group iteration (fixed, rescue DAG 43214627).  Resource request lowered (8 GB, 1 CPU,
  GPU ≥ 20 GB) after better-analyze showed a single matching slot.

## 2026-11-21 — Quark chain validated; M3 production started (β = 6.0)

- Test DAG (4 cfgs × 4 κ): solve ~4 min per κ (A100), contraction 3 min per config (GPU).
  4-config pion l1: a·m_eff = 0.39-0.40 at t = 7-13 (UKQCD 0.3952 / 0.3977); static-light positive.
  R-hadron channels not inspected (blinded).
- M3 production: every 4th qA60 configuration (DAGMan below), same solves feed M4.
- Density (three-point) contraction for the final visualisation will be added before Stage B
  production (where the final physics and the "lightest state" picture come from); quenched solves
  are not repeated for it.

## 2026-11-22 — β = 6.0 gluelump spectrum (interim, 454 cfgs)

- Re-measure pass 2 nearly done (qA57 1000/1000 fixed; qA60 454/480; qA62 12/18).
- qA60 binning flat (ratios 1.00-1.06 up to bin 8); bin 4.  results/qA60_gluelump_HYP2.json.
- r0 (Λ̄(1⁻⁻) − Λ̄(1⁺⁻)) = 1.06(30) at β = 6.0 (r0/a = 5.369) vs 1.13(10) at β = 5.7.  The β = 6.0
  error is dominated by the AIC window spread (adjoint-line noise grows at finer a).  Ordering of the
  low-lying levels matches the literature.  T2g⁻ and A2u⁻ fits latch onto late noisy windows
  (errors ≈ 2/r0) — flagged unreliable; more statistics (target 600) and β = 6.2 needed before the
  M2 continuum gate.  Fit policy unchanged.
- M3 DAG 43215648: 29 nodes done in 2 h, 45 evictions (GPU slot preemption); resumable solve jobs
  absorb this; projected ~1.5 days for 101 cfgs.

## 2026-11-22 — Stage B HMC benchmark

- 43216906: QUDA abort "max_element(0) appears unset" (half-precision clover in the RHMC multishift
  force) → fermion monomials forced to double/single precision.
- 43217035: forced acceptance during warm-up (n_warm_noreject = 20) accepted dH = 22, 3, 12 →
  "Clover trlog has returned nan, clover matrix non HPD" → normal Metropolis from trajectory 1,
  τ = 0.5, finer integrator.
- 43217157: 12 trajectories, 38-72 s each on V100, acceptance 67%, plaquette 0.69 → 0.58.
  Stage B HMC ≈ 250 V100-h total (docs/budget.md).  n_outer raised to 12.
- Stage B production (M5) is NOT started: gates M2-M4 still open.  Two gen segments held at the
  20 h OSPool limit (slow GPUs before the FP64 restriction) were retargeted and released.

## 2026-11-22 — Density three-point function implemented and validated

- `rhadron/contract/density.py`: I=1 R-meson, local bilinear inserted at τ = t0 + pair_sep/2 on the
  quark and antiquark lines; CPU test: fast == explicit reference (1e-10), gauge invariant (1e-7).
- Wired into `solve_role` behind `densities: true` (off for running Stage A production).  GPU test
  (43217277, H100, qA60_s0_c0003, one pair): densities 0.4 s per pair; Re Σ_y C3 for the charge
  density (J = γ4) exactly opposite on quark vs antiquark line (γ5-hermiticity, degenerate u/d);
  matter density (J = 1) same sign on both lines, as expected.  Profiles need ensemble statistics.
- Plan: enable `densities: true` for Stage B quark production (final visualisation).

## 2026-11-22 — M3 gate, attempt 1: FAILED (nucleon); attempt-2 method pre-registered

- 49 qA60 configs (every 4th), results/qA60_M3.json.  π, ρ at all three κ agree with UKQCD 32³×64
  (pulls −0.6 … +1.0).  Static-light P₋ − S: 418(84), 443(88), 438(74) MeV; chiral (linear in
  (a m_π)²) 455(127) MeV vs BGR 435(17): pull +0.16.  Heavy-spin partners (Γ = 1 vs γ5γ_x) give
  identical energies (exact for a static quark).
- Nucleon: a m_N = 0.897(20), 0.791(20), 0.722(20) vs UKQCD 0.799, 0.700, 0.641: pulls +4.4, +3.7,
  +2.9 → gate fails.  Diagnosis: effective mass drifts down 0.90–0.96 (t = 4–8) → 0.84–0.88
  (t = 9–13), i.e. excited-state contamination (smeared source, point sink); the AIC average was
  dominated by early, precise windows (χ²/dof ≈ 0.8 cannot detect the drift).  No sign of a
  contraction error (π, ρ agree; nucleon contraction unit-tested against the general Wick tensor).
- Attempt 2, fixed now, before evaluation, and applied to every channel (incl. the blinded
  R-hadrons): (i) plateau-onset rule — t_min per channel is the first t such that
  |m_eff(t) − m_eff(t+2)| < σ for two consecutive t, from the jackknife effective mass; windows
  start at or after it; (ii) full 101-config M3 set.  Static-light P₊ (j = 3/2) needs a
  covariant-derivative operator: not tested by this gate, to be added before M4 conclusions.
- If attempt 2 fails, this is reported to the originating session (two honest attempts).
  (iii) maximal fit time t_max: nucleon 12 → 16, ρ 14 → 16 (π 18, static-light 10 unchanged);
  windows are additionally cut where the correlator is consistent with zero at 2σ.
- Static-light P₊ (pre-registered before any P₊ data): derivative operators (P₋: Σ γ_i D_i;
  P₊: E irrep γ_x D_x − γ_y D_y + cyclic), derivative sources for the strange-like κ_s = 0.13400 only;
  gate comparison P₊ − S (and P₋ − S) at κ_s vs BGR 0809.1103 continuum quenched static-strange
  400(8)(8) MeV (P₊) and 412(10)(8) MeV (P₋), within 2σ, same plateau-onset fit rule, r0 = 0.5 fm.

## 2026-11-22 — M3 gate, attempt 2: FAILED (nucleon only) — reported to the originating session

Full M3 set: 105 qA60 configs (quark), 141 (static-light P-wave at κ_s).  Pre-registered method
(plateau-onset rule, t_max N 16 / ρ 16).  Fixes made during evaluation (bugs, not physics choices):
(a) fitter: positive amplitudes (ln A) and 5 % covariance shrinkage — a fit had diverged to A = −114,
aE = 1.51 on a covariance with condition number 3e11; (b) sign convention of the derivative
static-light correlators (overall minus from the anti-Hermitian symmetric derivative).
Data-quality finding: configuration (stream 8, cfg 0) is **exceptional** at κ = 0.13455 (pion
C(10) = 1.0e4 × median) — the known quenched-clover near-zero-mode artefact; it removes the lightest
pion and static-light fits.  Proposed objective rule (not yet adopted, decision requested):
exclude a configuration from the quenched valence analysis if its pion C(10) exceeds 10× the median
at any κ (applied identically to all channels incl. R-hadrons).

Results (results/qA60_M3_attempt2.json; *_excl.json with the proposed rule):
- π, ρ: all κ within 1.2σ of UKQCD (with exclusion; κ=0.13455 π: 0.2462(25) vs 0.2457).
- Static-light: P₋ − S chiral 435(62) MeV (pull 0.00; 0.70 with exclusion) vs BGR 435(17);
  at κ_s: P₋(deriv) − S = 421(27) vs 412(13) (pull +0.32), P₊ − S = 441(19) vs 400(11) (pull +1.89).
  Heavy-spin partners exactly degenerate.
- Nucleon: a m_N = 0.886(14), 0.777(12), 0.710(20) vs UKQCD 0.799, 0.700, 0.641: pulls +5.2, +4.0,
  +2.45 (with exclusion) → **gate fails**.  The plateau-onset rule fires at t = 6 because the
  effective-mass drift (≈0.05 over t = 4–13) is below the per-step noise; m_eff(t = 9–13) ≈ 0.84–0.88
  for κ = 0.13344 is still above 0.799.  Most likely cause: excited-state contamination of the
  smeared-source / point-sink nucleon (no smeared sink, no GEVP for baryons).
Status: M4 not started.  Stage A generation continues.  Proposed next step (awaiting decision):
smeared-smeared nucleon 2×2 GEVP (sink smearing on all timeslices in the solve job), re-evaluate.

## 2026-11-22 — User decisions on the M3 failure (in this session)

- The report could not be delivered to the originating session (trusted-device refusal); it was
  given to the user directly, who approved both recommendations:
  1. **Exceptional-configuration rule adopted** for all quenched valence analyses (all channels,
     incl. R-hadrons): exclude a configuration if its pion C(10) exceeds 10× the median at any κ.
  2. **Nucleon re-measurement**: smeared-source × smeared-sink 2×2 nucleon matrix (2 Wuppertal levels
     at both ends) on the same 105 configs for κ = l1, l2, l3; M3 gate attempt 3 uses the GEVP
     principal correlator of that matrix with the same plateau-onset rule and t_max = 16 (fixed now).
- Gluelump analyses redone with the fixed fitter (ln A, 5 % shrinkage), bin 4, HYP2:
  r0 (Λ̄(1⁻⁻) − Λ̄(1⁺⁻)) = 1.130(81) at β = 5.7 (1000 cfgs), 0.972(138) at β = 6.0 (600 cfgs, generation
  complete).  Literature continuum 0.87(9) (HSW), 0.933(18) (FM).  M2 gate awaits β = 6.2.
- Nucleon-matrix DAG 43223267 running (315 jobs, ~7 min each).

## 2026-11-23 — M3 gate, attempt 3: FAILED (nucleon); excited-state hypothesis not supported

- Smeared×smeared 2×2 nucleon GEVP (104 cfgs after exceptional exclusion; DAG 43223267 + rescue).
  a m_N = 0.856(7), 0.753(6), 0.687(9) vs UKQCD 0.799, 0.700, 0.641 (QCDSF interpolates to ≈0.80,
  0.71): pulls +4.6, +3.3, +2.1.  Effective mass of the principal correlator is FLAT: 0.84–0.86 for
  t = 4–12 (κ = 0.13344), ≈0.69 for t = 4–10 (κ = 0.13455).  A persistent ~7 % excess, nucleon only;
  π, ρ (all κ), static-light S/P₋/P₊ agree.  The flat plateau does not look like excited-state
  contamination; a baryon-specific systematic or bug is not excluded (existing checks: fast nucleon ==
  general Wick tensor at a site; colour-singlet SU(6) 56 Pauli pattern; operator ε(uᵀCγ5d)P₊u, C = γ_yγ_t).
  Note a m_Δ at κ = 0.13344 is expected ≈ 0.87, uncomfortably close to our 0.856.
- Blackwell (cc 12.0) GPUs excluded everywhere: no sm_120 CuPy kernels in the CUDA 12.4 images.
- Reported to the user; M4 not started.

## 2026-11-23 — Nucleon investigation (user: "keep going until trustworthy")

- Free-field check: forward propagation ∝ (1+γ4)/2 in our convention (parity projector correct).
- New independent site-vectorised general baryon contraction (`light.baryon_corr`), == fast nucleon.
- Cross-check measurement on 40 qA60 configs, κ = 0.13344 (largest discrepancy): 2×2 smeared
  matrices for N1 (Cγ5, both code paths), N2 (Cγ4γ5) and Δ⁺⁺ (Cγ_k, spin-3/2 projected).
  Decision criteria (fixed now): N1 and N2 ground states must agree; m_Δ − m_N must be clearly
  positive (expected a(m_Δ − m_N) ≈ 0.07 at m_π ≈ 840 MeV).  If our "N" ≈ our Δ → operator/
  contraction problem; if N1 ≈ N2 < Δ with the 7 % excess intact → treat as a genuine
  method/systematic difference and investigate the comparison (volume, fit, smearing) instead.

## 2026-11-23 — ROOT CAUSE FOUND: antiperiodic-boundary sign of wrapped quark propagators

- UKQCD Table VI verified directly from the PDF text (hep-lat/9910022v3): a m_N = 0.799/0.700/0.641,
  a m_Δ = 0.899/0.818/0.781 (32³×64, β = 6.0 NP).
- Diagnosis: per-source nucleon correlators flip sign exactly at t = L_t − t0.  QUDA uses antiperiodic
  temporal BCs (t_boundary = −1), so a propagator wrapping past t = L_t carries (−1); contractions were
  written for unwrapped propagators.  Mesons (2 lines) are unaffected (why π, ρ agreed); baryons
  (3 lines) and static-light / R-baryons (odd number of light lines) were biased: wrapped sources
  subtract at late t → effective masses too high.  Gluelumps and R-mesons unaffected.
- Fix (`rhadron/apbc.py`): every extracted propagator multiplied by (−1)^(boundary crossings);
  new outputs carry `apbc_unwrapped = 1`; legacy per-source files corrected in the analysis /
  re-contraction.  Test: translation invariance (wrapped source vs time-shifted configuration) for
  site series, nucleon, static-light, pion.
- Check on the attempt-3 nucleon matrices with the correction: a m_N = 0.7886(33), 0.6814(38),
  0.6207(85) vs UKQCD 0.799, 0.700, 0.641 — clean plateaus, pulls −0.7, −1.2, −1.2.
- quark.h5 regenerated from the per-source propagator files (contract-only DAG 43233038; old files in
  quark/pre_apbc_fix/).  M3 to be re-evaluated with the unchanged pre-registered method.
- Lesson recorded: three gate failures were one bug; the excited-state diagnosis of attempts 1-2 was
  wrong.  Test added so this cannot recur.

## 2026-11-23 — M3 GATE PASSED (after the APBC fix)

results/qA60_M3_attempt4.json — 105 qA60 configs (1 exceptional excluded), unchanged pre-registered
method (plateau-onset rule; nucleon from the smeared×smeared GEVP), re-contracted with APBC signs:
- π: 0.3972(8), 0.3050(11), 0.2462(25) vs 0.3952, 0.3048, 0.2457 (pulls +1.1, +0.1, +0.2)
- ρ: 0.5370(23), 0.4815(39), 0.4620(70) vs 0.5400, 0.4887, 0.4636 (pulls −0.6, −1.0, −0.1)
- N: 0.7886(33), 0.6814(38), 0.6207(85) vs 0.799, 0.700, 0.641 (pulls −1.0, −1.2, −0.9)
- Static-light P₋ − S chiral 459(24) MeV vs BGR 435(17) (pull +0.8); at κ_s P₋(deriv) − S = 406(19)
  vs 412 (−0.3), P₊ − S = 438(21) vs 400 (+1.6); heavy-spin partners exactly degenerate.
Proceeding to M4 (quenched R-mesons and R-baryons; blinded).

## 2026-11-23 — M4 checks on production data; analysis choices frozen (blinded)

- GPU vs CPU-reference gate item (qA60_s0_c0004, real propagators): full GPU contraction == NumPy
  re-contraction, 226 datasets, max rel. diff 3.7e-16; R-meson (us, γ5) production == explicit-loop
  reference 4e-19; R-baryon (uds singlet, octet_A) production == reference 3.7e-15.  **Passed.**
- Blinded dry run (results/qA60_M4_blinded_dryrun.json, 104 cfgs, 188 channels): equivalent-operator
  pairs (γ5/γ4γ5, γ_i/γ4γ_i, 1/γ4, γ5γ_i/γ4γ5γ_i) agree within 2σ in 35/35 cases; Im C consistent
  with zero (median of per-channel max 2.0σ over 28 tests); Hermiticity of the 2×2 smearing matrices
  median of max 2.9σ (ensemble-average property, acceptable); HYP1 vs HYP2 splittings agree
  (10 well-measured channels: mean pull 0.26, max |pull| 0.42).
- Frozen before unblinding: (i) fit method as M3 (GEVP t0 = 1, td = 2, plateau-onset rule, AIC,
  bin 2, exceptional-config rule); (ii) per J^P and flavour, the operator of the equivalent pair with
  the smaller total error is used (decided on blinded data); (iii) headline splittings HYP2;
  HYP1 − HYP2 difference enters the systematic budget; (iv) unblinding once, when qA60 has 300 cfgs
  (every 2nd) and qA62 ≥ 80 cfgs of quark data.

## 2026-11-24 — Naming and new deliverable

- Naming convention (user): "R-glueball" for g̃g states in prose/figures/paper; "gluelump" only as the
  lattice term for the static-limit object (CLAUDE.md updated; figures relabelled).
- New deliverable docs/fragmentation.md: fraction of gluinos ending in R-glueballs — not a lattice
  observable (fragmentation); lattice supplies spectrum/thresholds, R-glueball–I=0 R-meson mixing (M5)
  and inputs for a Pythia 8 R-hadron study with the gluinoball probability as a model parameter.
- BESIII X(2370) (0⁻⁺ glueball-dominated claim, 2025-2026): ordinary glueballs; no direct effect on
  R-glueball/R-hadron spectroscopy here (different system, colour-octet static source).  Indirect
  relevance only (see summary to user).
- 2026-11-24: qA62 generation (critical path for M2 and M4) starved of ≥15 GB GPUs (2 running, 41 matching
  slots busy).  qA62 gen priority raised to 10; qA62 quark DAG halted (new submissions paused) until
  generation catches up.  qA60 quark (11 GB GPUs) continues.
- 2026-11-24: qA62 quark measurements switched from every 2nd to every configuration (n_sep = 40
  compound sweeps; binning studies flat at β = 5.7/6.0) so the pre-registered M4 unblinding condition
  (qA62 ≥ 80 quark cfgs) can be met from the 97 existing configs; gen keeps priority 10 > quark 5.
  qA62 gen disk request lowered 20 → 10 GB.

## 2026-11-25 — Baryon cross-check complete: baryon code validated

κ = 0.13344, 104 qA60 configs, smeared×smeared GEVP, APBC-corrected:
N1 (Cγ5, production) = N1 (independent general-Wick path) = 0.7886(33); N2 (Cγ4γ5) = 0.7899(32);
Δ⁺⁺ = 0.8825(43) vs UKQCD 0.899 (pull −1.1); a(M_Δ − M_N) = 0.0939(26) vs UKQCD 0.100.
Two interpolators agree, two code paths agree, N and Δ correctly separated, both match the literature:
the shared baryon machinery (used for the R-baryons) is validated.
- qA60 quark DAG ended with one failed node (299/300); rescue DAG resubmitted.
- 2026-11-26: qA62 quark DAG 43248796 stopped (106 failed solve nodes, 64 futile contracts; 250 done):
  CuPy OutOfMemory on 16–24 GB GPUs (32³×64 propagator = 4.8 GB complex128, pool caching).  Fix: free
  the CuPy pool after each source; qA62 solves require GPUs ≥ 40 GB.  Rescue DAG 43273517.
- 2026-11-26: qA62 rescue: no new OOMs with ≥ 40 GB GPUs but only 1 such slot at a time.  The memory
  hog was the zero-momentum light-hadron einsums on the full 32³×64 propagator (several 4.8 GB
  intermediates), needed only for M3 (passed at β = 6.0).  `light_hadrons: false` for qA62; solves
  now accept ≥ 20 GB GPUs (idle jobs edited; DAG code/ens refreshed).

## 2026-11-26 — M4 UNBLINDING (performed once)

- Conditions met: qA60 300 quark cfgs, qA62 89 quark cfgs (≥ 80).  All gluelump files fixed-basis
  (qA60 600, qA62 385).  Analysis choices as frozen on 2026-11-23 (logbook).  Code 27a02bc.
- Run: `python -m rhadron.analysis.m4 <tag> <quark/out> results/<tag>_M4_unblinded.json --UNBLIND`
  for qA60 and qA62, started 20:59Z.
- M4 unblinded results: results/qA60_M4_unblinded.json (293 cfgs), results/qA62_M4_unblinded.json
  (89 cfgs), summary results/M4_review.md.  β = 6.0: R-glueball (1⁺⁻) lightest at all κ; 1⁻/0⁻
  R-mesons +0.5 r0 (≈200 MeV) above at heavy κ, 1⁻ +0.19(13) r0 at the lightest κ; R-baryons ≥ +1.4 r0
  (S⁰ lightest R-baryon).  β = 6.2: R-meson fits on late noise windows (t = 12–18) → undetermined;
  FLAGGED.  Proposed: quark measurements on all ~380 qA62 configs; t_max signal-to-noise cut
  (post-unblinding change, documented).

## 2026-11-27 — User: proceed with both (β = 6.2 completion and Stage B)

- Post-unblinding analysis change (documented as such): the plateau-onset rule fires on noise when
  σ is large (|m(t) − m(t+2)| < σ trivially satisfied at late t), which pushed β = 6.2 fits to
  t = 12–18.  New rule for all channels and both spacings: t_max = last t with C/σ ≥ 4; the onset is
  searched below that and capped at t_max − 3.  The rule depends only on signal-to-noise, not on any
  reference value.  M3 and M4 results are re-evaluated with it (both reported).
- Stage B (M5) started (user approval 2026-11-27): HMC DAGs dB700 43306882 and dB570 43306883,
  4 streams × (500 thermalisation + 100 cfgs × 10 traj), τ = 0.5, Omelyan 12×5, V100/A100/H100.
  Fixes before launch: per-stream RNG seeds; per-segment HMC logs.  Quark settings added (unitary κ,
  paired sources, densities on); MG vs BiCGStab to be benchmarked on the first configurations.
- qA62 quark production on all remaining 299 configs: DAG 43306865.

## 2026-11-27 — Precision programme started (docs/precision_plan.md)

User asked for a solid physical prediction with reduced errors → Stage C approved.  Launched:
qA60 quark on remaining 300 cfgs (n_src 16, cross-correlators) DAG 43306995; qA60 re-contraction with
cross-correlators 43306996 (old quark.h5 in quark/pre_cross/); enlarged R-glueball basis
re-measurement qA57 43307026, qA60 43307027, qA62 43307028 (≥ 40 GB GPUs); qA62 gen now --no-measure;
Stage C HMC benchmarks dB410 / dB300 (43307054); literature lookup for the second dynamical spacing.
- Second dynamical spacing chosen (docs/stageC_parameters.md): CP-PACS/JLQCD β = 2.05, c_SW = 1.628,
  a ≈ 0.070 fm, 32³×64 (L ≈ 2.24 fm), same action as β = 1.90 (Iwasaki + unsmeared NP clover).
  Ensembles dC56 (κ_ud 0.13560, κ_s 0.13510; published point, r0/a = 7.06 from WHOT-QCD) and
  dC54 (κ_ud 0.13540, κ_s 0.13510).  Pion masses to be measured; combined fit in (m_π, a) does not
  need exact matching.  PACS10 (stout-smeared clover) excluded: different action.  Scale: one common
  quantity (r0 / w0 / t0 from our own measurements) at both β.

## 2026-11-27 — Effect of the S/N t_max cut at β = 6.0; Stage B HMC cost

- M3 re-run with the cut (results/qA60_M3_sncut.json): still passes; all π, ρ, N within 1.2σ of UKQCD.
- M4 qA60 re-run (results/qA60_M4_unblinded_sncut.json): R-glueball aE 0.7670(215) → 0.7686(43)
  (error 5× smaller: noise-only windows had entered the AIC spread); 94 HYP2 splittings: median
  error 0.163 → 0.099 r0, median shift −0.012 r0 (max |shift| 0.154 r0).  Central values stable; the
  cut adopted for all further analysis.
- Stage B HMC (V100): 340 s/trajectory after thermalisation onset (CG iterations grow away from the
  cold start; benchmark 38–72 s was from the cold start).  Acceptance 65 % (dB700), 57 % (dB570) with
  12 outer steps → raised to 14 / 16.  Revised Stage B estimate ≈ 1,500 GPU-h; Stage C (32³×64) to be
  re-estimated from benchmarks; budget to be re-checked against the 20k ceiling (report if exceeded).
- 2026-11-27: Big-GPU starvation: only ~35 FP64-class (V100/A100/H100) ≥15 GB GPUs in the pool, mostly
  claimed by others; our fair-share effective priority 42,600 after ~47k slot-h.  Stage B HMC and Stage C
  benchmarks opened to any cc 7.0–9.x ≥15 GB GPU (sloppy-precision CG dominates); HMC host memory 4 GB;
  holds for the 20 h execute limit (code 47) auto-released (checkpoint every trajectory).

## 2026-11-27 — Stage C budget check (before any Stage C production)
- dB300 cold benchmark (43307054.1) died: QUDA OOM on a 24 GB Quadro RTX 6000 (32³×64 RHMC, double/single).
  Resubmitted alone requiring ≥ 39 GB GPU memory (cluster 43322539).
- dB410 cold benchmark (43307054.0) is running on a V100.  Cold-start benchmarks underestimated Stage B
  ~4× (90 s predicted vs 340 s/traj measured), so a warm-start dB410 benchmark from dB570 s1 traj 40
  (cluster 43322754, 12 traj) was added to get a near-equilibrium s/traj.
- Stage B segments 0-40: dB700 332-349 s/traj on V100 (88 s on one fast card), acceptance 0.57-0.60
  (n_outer 12); dB570 309-342 s/traj, acceptance 0.43-0.50.  Segments from traj 40 (n_outer 14/16) are queued.
- Projection (scaling with CG cost ∝ 1/m_q (κ_c ≈ 0.13781), step count and volume; plan 4 streams ×
  (500 + 1000) traj each):  spent 2,464; Stage A remaining ≈ 1,100; Stage B ≈ 1,900 (HMC + meas.);
  dB410 ≈ 2,000; dB300 ≈ 9,100; β = 2.05 pair ≈ 6,300  →  ≈ 23,000 GPU-h > 20,000 ceiling.
  dB300 also needs ≈ 1500 traj × ~5000 s (A100) ≈ 3 months per stream: not feasible in wall-clock.
  Without dB300: ≈ 13,800.  Reported to the user with options; no Stage C production launched.

## 2026-11-27 — Stage C decision (user: "do what you recommend" → option A now, B if access)
- dB300 dropped from our own generation (benchmark 43322539 removed).  Chiral lever arm 700/570/410 MeV.
  Projection ≈ 13,800 GPU-h.  If dB410 measures far above ~1,000 s/traj (V100), dC54 is dropped too.
- dB410 production DAG submitted (cluster 43322772): 4 streams × (500 + 100×10) traj, segments of 40,
  cold start, n_outer 16 (to be retuned per segment from the warm benchmark 43322754, as in Stage B).
- dC56/dC54 cold benchmarks submitted (cluster 43322779, ≥ 30 GB GPUs, 12 traj).
- Option B: PACS-CS N_f=2+1 β=1.90 32³×64 ensembles (Iwasaki + NP clover, c_SW 1.715; κ_ud down to
  0.13781, m_π ≈ 156 MeV) are distributed through ILDG/JLDG.  Access needs an ILDG account (INDIGO IAM at
  iam-ildg.cloud.cnaf.infn.it; token-based gfal/curl downloads) — the user has to register; ~1.2 GB per
  config in double precision.  Same action/parameters as our dB* ensembles, so they would slot in as
  dB410/dB300 (and the physical point) at larger volume.

## 2026-11-27 (afternoon) — Stage C check-in
- dB410 cold benchmark (V100-PCIe-32GB): 12/12 accepted at n_outer 16, s/traj rising 266 → 418 (not yet
  saturated; dH rising to 0.1-0.25).  Stage B cold runs saturated near 340 s on V100; dB410 equilibrium
  expected ~600-900 s/traj (< 1000), so dC54 is kept for now.  Projection unchanged ≈ 13,800 GPU-h.
- Warm-start dB410 benchmark (43322754) and dC56/dC54 benchmarks (43322779) have not started yet.
- Stage B: segments from traj 40 still idle (~9 h); only 6 slots matched.  HMC peak device memory is
  8.7 GB (24³×48), so the GPU floor for dB700/dB570/dB410 was lowered from 15 GB to 10 GB (adds RTX 2080 Ti;
  same FP64 class as the already-allowed Quadro RTX 6000), via condor_qedit (expression, not string) and in
  each DAG's hmc.sub.  Real bottleneck is fair share (effective priority 39,300 after ~47.5k slot-h).

## 2026-11-27 (evening) — HMC GPU class matters 10×
- Stage B segments from traj 40 that ran on GeForce RTX 3060 (12 GB) took 3,690-4,020 s per trajectory
  (V100 ≈ 340 s, H100 ≈ 88 s): the RHMC force/outer solves are double precision and consumer cards
  have 1/64-rate FP64.  Each such job finished one trajectory before eviction.
- The 10 GB floor set this afternoon would have admitted exactly these cards.  Reverted: HMC now requires
  cc 7.0/8.0/9.0 (V100/A100/H100) with ≥ 15 GB — condor_qedit on the 12 queued jobs (expression),
  the three hmc.sub files (repaired with python after sed '&' mangling), and the manifest hmc default.
  dB700 s3 and dB410 s0 were vacated off RTX 3060s (resume from checkpoint).
- Acceptance at n_outer 14/16 not yet measurable (one trajectory per stream so far).
- Warm dB410 and dC56/dC54 benchmarks still idle; Stage C projection unchanged (≈ 13,800 GPU-h).

## 2026-11-28 00:40 — Stage C benchmarks, Stage B acceptance, HMC diagnostic
- Warm dB410 benchmark (V100-SXM2-16GB, from dB570 s1 traj 40, n_outer 16): 462-484 s/traj, acceptance
  5/12, <dH> ≈ 1.1.  n_outer → 20 for later dB410 segments (dH ∝ h⁴ → ×0.41; cost ×1.25 ≈ 590 s/traj).
  dB410 HMC ≈ 6000 × 590 s ≈ 1,000 V100-h (earlier estimate 1,700): dC54 is kept.
- dC56/dC54 benchmarks (32³×64): QUDA OOM on V100-32GB (24³×48 peaks at 8.7 GB; ×3.16 volume).
  Resubmitted requiring ≥ 39 GB (cluster 43383382).  β = 2.05 production will need A100/H100 only.
- All HMC segments now on V100/A100/H100 (RequireGPUs expression verified on the 12 queued jobs).
- Stage B from traj 40 (n_outer 14/16): acceptance did NOT improve (dB700 0.56 → 0.36, dB570 0.45 → 0.43;
  mean dH 0.8-2.1).  Plaquette still drifting down (0.5725 → 0.5710): still thermalising.
  dB570 s2 traj 73-77: five rejections in a row from one configuration, dH = 30, 10, 10266, 1, 5.
  Light pair is an exact 2-flavour pseudofermion (no rational approximation; the strange x^{1/4}
  approximation on [7e-4, 32] acts on the heavier strange operator), so suspicion falls on the light CG:
  Stage B had maxiter 5000 with QUDA output silenced, so an unconverged action solve would be invisible.
  maxiter → 20000 for later Stage B segments; added hmc.verbose (QUDA_SUMMARIZE) and submitted a
  diagnostic replay from dB570 s2 traj 80 with maxiter 5000 + verbose (cluster 43383484, 6 traj).
  No measured configurations affected: all streams are within n_therm = 500.
- HMC logged so far: 643 trajectories, 48.8 GPU-h.  Stage C projection ≈ 13,000 GPU-h total.

## 2026-11-28 06:00 — HMC diagnostic result; β = 2.05 launched
- Diagnostic replay (43383484, V100, dB570 s2 traj 80→86, maxiter 5000, QUDA SUMMARIZE): no solve near
  maxiter (light CG ≤ ~1,760 iterations; MultiShift ~500); no warnings.  Yet dH = 40, 56, 5.8, 5.5, 5.3,
  1.7 from the same configuration.  Unconverged solves are ruled out.
- QUDA κ-normalised even-even asymmetric MATPC: M†M spectrum well inside the strange rational range
  [7e-4, 32], so the approximation range is not the suspect either.
- Next test (cluster 43395412): dH split into dK/dSg/dSf (new log fields) and three replays with identical
  seeds — base (16×5), n_outer 32, n_inner 10.  Integration error should drop ~16× when the relevant step
  is halved; a dH that stays put points to an action/force inconsistency.
- Stage B/dB410 now (last 20 traj): dB700 acc 0.35-0.50 (mean dH 0.8-1.6); dB570 0.10-0.45 (mean dH 2.4-6.8,
  7 spikes dH > 10 on s2); dB410 0.40-0.70.  Thermalisation trajectories only (≤ traj 120 of 500).
- dC56 (H100) / dC54 (A100) cold benchmarks: 12 traj each, 285 → 298 s and 476 → 530 s per trajectory,
  acceptance 7/12 and 11/12; 27.6 GB device, 4.7 GB host memory.  Production DAGs submitted
  (43395415, 43395416): A100/H100 ≥ 39 GB, 8 GB memory, 15 GB disk, n_outer 20.
- Projection: β = 2.05 ≈ 2 × 6000 × ~700 s ≈ 2,300 GPU-h HMC (+ ~1,600 meas.) — below the 6,300 estimate.
  Total ≈ 11,000-12,000 GPU-h.

## 2026-11-28 08:45 — HMC dH diagnosis concluded: outer (fermion) step too large
Replays from dB570 s2 traj 80, identical seeds, 4 trajectories each (V100):
| variant        | dH (traj 81-84)              | accepted |
|----------------|------------------------------|----------|
| 16 × 5 (prod.) | 39.8, 55.5, 5.80, 5.51       | 0/4      |
| 32 × 5         | -0.41, -0.08, -0.10, 0.32    | 4/4      |
| 16 × 10        | identical to 16 × 5 (< 1e-3) | 0/4      |
- Halving the outer step reduces |dH| 15-100× (≥ the h⁴ factor 16): fermion-force integration error near
  its stability threshold at n_outer 16, not an action/force inconsistency.  The inner (gauge) integration
  is already converged (n_inner 5 vs 10 agree to < 1e-3); dSg ~ 10³ is the physical change along the
  trajectory, cancelled by dK and dSf.
- New n_outer for later segments (dH ∝ h⁴, target mean dH ≈ 0.3): dB700 14 → 20, dB570 16 → 28,
  dB410 20 → 28.  β = 2.05 stays at 20 until warm data.  Running segments finish with the old values;
  all affected trajectories are thermalisation (≤ traj ~130 of 500).
- Hasenbusch mass preconditioning would be cheaper but PyQUDA has no ratio monomial (new code +
  validation); deferred.
- Cost: Stage B HMC ≈ 1,800 V100-h (was 1,300), dB410 ≈ 1,400 (was 1,000).  Higher acceptance shortens
  autocorrelations, partly compensating.  Total projection ≈ 12,000-13,000 GPU-h.

## 2026-11-28 20:50 — Acceptance after the n_outer retune
- Segments resumed mid-way mix attempts that started before 08:44 (old n_outer) with restarts after it,
  and the Stage B DAG code did not log n_outer.  Distinguished by s/traj on the same GPU type, e.g.
  dB410 s3: traj 121-135 at ~800 s/traj (old n_outer 20) 0/15 accepted with dH 3.5-17; restart at 136 on
  V100 at ~1,140 s/traj (n_outer 28, 800/1140 ≈ 20/28) 7/8 accepted, dH ≈ 0.2.
  dB570 s0 from traj 160 (n_outer 28, H100 311 s/traj): acceptance 0.80.  dB410 s0 from 84 (28, V100
  1,165 s): 0.56.  dB700 at 20 (starts after 08:45): 0.50-0.68, median dH 0.5-1.0 — still low; will be
  judged on clean segments before changing again.
- β = 2.05 first segments (cold, n_outer 20): dC56 0.82/0.82 (H100 NVL 441 s, A100 723 s), dC54 1.00/0.95
  (H100 385-608 s), median dH ≈ 0.01.  Kept at 20 until warm (dB410 also looked perfect cold).
- HMC log now records n_outer/n_inner and dK/dSg/dSf per trajectory; code tarballs of the five HMC DAGs
  refreshed (364c74b; physics unchanged) so later segments carry these fields.
- HMC logged so far: 1,981 trajectories, 191 GPU-h.  Projection (new n_outer, observed GPU mix):
  HMC ≈ 4,800 (dB700 ≈ 700, dB570 ≈ 1,000, dB410 ≈ 1,300, dC56 ≈ 1,000, dC54 ≈ 800) + measurements
  ≈ 2,500 + Stage A remainder ≈ 1,100 + spent ≈ 2,700  →  ≈ 11,000 GPU-h.

## 2026-11-29 09:00 — Clean-segment acceptance; dB570 stream 2 recovered
- First segments logging n_outer: dB700 n_outer 20 (s1, traj 161-200, V100 671 s): acceptance 0.68,
  <min(1,e^-dH)> 0.58, median dH 0.68 → n_outer 24 for later segments (dH × 0.48).  dB410 n_outer 28:
  16 traj only (acc 0.44, median dH 0.51) — wait for more.  No β = 2.05 segment with the new code yet.
- dB570 DAG: node h_s2_2 (traj 81-120) failed 4×, 35 descendants futile.  Cause: the attempt that wrote
  checkpoint traj 87 blew up during traj 88 at n_outer 16 (integration instability → clover term
  non-HPD → QUDA "Clover trlog has returned nan" → MPI_ABORT).  The RNG seed is a deterministic function of
  (stream, traj), so every retry replayed the same blow-up (hosts rails05, mendel-g0001, gpu053).  The
  checkpoint itself is a valid SU(3) field (unitarity 1e-15).  Stream 2 resubmitted as its own DAG
  (data/dB570/dag_s2, cluster 43519915) resuming from traj 87 with n_outer 28.  The original dB570 DAG
  will finish streams 0, 1, 3; its eventual rescue DAG must NOT be resubmitted for stream 2.
- Follow-up: an unrecoverable integration blow-up is fatal (QUDA aborts), so it cannot be treated as a
  rejection.  With the larger n_outer values none has recurred.  If one does, the valid recovery is to
  record that trajectory as rejected (keep the configuration, advance the trajectory counter and hence
  the seed); simply re-drawing momenta for the same trajectory would bias the chain slightly.

## 2026-11-29 21:00 — Recurring clover non-HPD aborts; interrupted-trajectory recovery; HMC spikes
- dB410 s3 node h_s3_3 failed 3× with "Clover trlog has returned nan" (crash during traj 160 even at
  n_outer 28; deterministic seed → every retry replays it).  Implemented recovery (c9e7d3e, CPU-tested
  with stubbed QUDA): each trajectory is marked in flight in the checkpoint; a resume that finds the mark
  logs that trajectory as rejected ("lost": true), keeps the configuration and advances the counter/seed;
  abort after 5 consecutive.  Crash = proposal rejected with probability ≈ 1; eviction = proposal-
  independent rejection; both keep the target distribution invariant.  All five HMC DAGs' code refreshed.
  dB410 s3 (traj 159 → 160) and dB570 s2 (87 → 88) checkpoints marked in flight by hand (both idle).
- Exactness check <exp(-dH)> (must be 1): dB700 1.07 ± 0.19 (new code), dB570 0.80 ± 0.11, dB410 0.76 ± 0.12,
  dC56 1.6 ± 0.6 — no significant violation.
- Spikes persist at n_outer 28: dB570 s0 traj 215 dH 8.4e17 (dK 8.4e17 — momenta exploded), s3 traj 240
  dH 4.9e5; 18% of dB570 trajectories have dH > 5.  Classic Wilson-fermion MD instability from near-zero
  modes; rejected, so the chain stays exact, but acceptance is limited to ~0.55-0.65 (dB570 n_outer 28:
  0.57 over 107 traj; dB700 n_outer 20: 0.68 over 80; dB410: 16 traj).  β = 2.05: no spikes (dC56 warm
  acceptance 0.42, mean dH 0.83 → n_outer 24).
- Decision: continue (exact chain); measure integrated autocorrelation times (plaquette, topological charge,
  pion correlator) after thermalisation and implement Hasenbusch mass preconditioning (custom ratio
  monomial; PyQUDA lacks one) only if τ_int makes the 10-trajectory spacing inadequate.
- HMC throughput is fair-share limited (effective priority 45,600; 4 HMC jobs running).

## 2026-11-30 09:30 — Recovery working; first-trajectory gap fixed; spectrum diagnostic; calendar
- Interrupted-trajectory recovery fired correctly: dB410 s3 traj 160 and dB570 s2 traj 88 logged "lost";
  dB570 s2 then ran 89-94 and crashed in 95 (marked → next retry recovers).
- Gap found: DAG jobs receive the checkpoint as --start in the job directory, so out/<ckpt> did not exist
  and the first trajectory of each job was never marked.  dB410 s0 crashed in its first trajectory (112)
  four times → node h_s0_2 failed, 35 futile.  Fixed (65c155d: copy the start checkpoint to outdir on
  resume; tested with a DAG-like job layout), DAG code refreshed, dB410 s0 marked (112) and resubmitted
  as its own DAG (data/dB410/dag_s0, cluster 43583565).  All other streams scanned: none left unmarked.
- Acceptance (n_outer-logging segments): dB700 n_outer 24: 0.68 (120 traj; same as at 20), <exp(-dH)>
  0.89 ± 0.06; dB570 28: 0.56 (116), 0.80 ± 0.10, 3% dH > 5; dB410 28: 0.33 (57), 0.63 ± 0.13, 21% dH > 5;
  dC56 20: 0.42 (40).  Acceptance does not respond to step size and <exp(-dH)> is ~3σ low combined:
  suspect a step-size-independent inconsistency rather than integration error.
- Strange rational approximation (12/15 poles on [7e-4, 32]) is accurate inside the range (force 4.6e-8,
  heatbath/action 4e-10 relative) but degrades fast outside (x = 200: 1.7e-2; x = 1e-4: 2.2e-2).  Near-non-HPD
  clover terms (the abort we see) make A_ee^{-1} large and can push λ_max(M̂†M̂) beyond 32.  New diagnostic
  `rhadron hmcspec` (power / inverse iteration on the exact HMC operator): jobs 43583589 on dB410 s1/s3,
  dB570 s0, dB700 s0, dC56 s1.  If λ outside [7e-4, 32] → widen range + raise degree; replay-test.
- Plaquette still drifting (dB700 0.5715 → 0.5700 over traj 40-280, slowing): n_therm cannot be cut yet.
- Calendar: HMC is fair-share limited (~4-9 HMC jobs running).  Last 24 h: dB700 ≈ 160 traj, dB570 ≈ 120,
  dB410 ≈ 40, dC56 ≈ 40, dC54 0.  At these rates dB410 needs ~5 weeks to finish thermalisation and
  ~3 more months for 1000 production trajectories per stream; dB700 ~1 month in total.  Reported to user.

## 2026-11-30 14:00 — Root cause of the HMC inconsistency: strange spectrum below the rational range
`rhadron hmcspec` (power / inverse iteration on the exact HMC operator, even-even preconditioned M̂†M̂,
κ-normalised) on thermalised configurations:
| config        | strange λ_min | strange λ_max | light λ_min |
|---------------|---------------|---------------|-------------|
| dB410 s1 t160 | 2.01e-4       | 2.98          | 1.29e-5     |
| dB410 s3 t160 | 1.98e-4       | 2.83          | 1.49e-5     |
| dB570 s0 t240 | 2.20e-4       | 2.91          | 2.72e-5     |
| dB700 s0 t280 | 2.36e-4       | 2.80          | 7.40e-5     |
- The strange rational approximation used range [7e-4, 32] (copied from PyQUDA's β = 7.4, 4⁴×8 example):
  the lowest strange modes lie ~3× below its lower bound, where its relative error is ~1e-3-1e-2.  The
  HMC evaluates the strange action with the force rational (use_force_param=True), so the action is
  inconsistent with the pseudofermion heatbath in the low modes → step-size-independent dH, acceptance
  that does not respond to n_outer, <exp(-dH)> < 1, and a (small) bias in the sampled distribution.
  Consistent with am_s ≈ 0.037 → λ_min ~ 1-2e-4.  The light pair is exact (no rational), unaffected.
- New strange approximation: range [5e-5, 10], degrees 16 (force/action, rel. error 1.4e-9) and 18
  (heatbath, 7.2e-11), Remez precision 80; covers [2e-4, 3] with a factor 4 / 3 margin.  Pre-computed with
  tools/make_rational_cache.py (validated: reproduces the job-cached old coefficients bit for bit) and
  shipped as rhadron/data/hmc_rational_cache.json, merged into PyQUDA's cache at job start (927f6d5).
  +3 multishift vectors (~+1.2 GB at 32³×64).
- A/B replay from dB410 s1 traj 160, identical seeds (cluster 43595634): old rational n_outer 28 / new
  rational 28 / new rational 20, 6 trajectories each.  Production ens.yaml unchanged until it reports.
- Consequence for physics: all trajectories so far are thermalisation (≤ traj 280 of 500); the corrected
  action must be in place well before traj 500, and the thermalisation clock should restart from the
  switch (the old action's equilibrium differs slightly).
- dB410 s0 recovered: traj 112 logged lost, stream continues (dag_s0).

## 2026-11-30 21:30 — A/B replay: rational approximation is NOT the cause; production switched
Replay from dB410 s1 traj 167 (identical seeds; V100), 6 trajectories:
| traj | dH old rational (n_outer 28) | dH new [5e-5,10] 16/18 (28) |
|------|------------------------------|-----------------------------|
| 168  | 4.825                        | 4.829                       |
| 169  | -1.969                       | -1.970                      |
| 170  | 6.667                        | 6.658                       |
| 171  | 0.644                        | 0.643                       |
| 172  | 3403                         | 3368                        |
| 173  | 2.707                        | 2.691                       |
- The out-of-range strange modes change dH by ~0.004: the earlier hypothesis (step-independent action
  inconsistency) is disproved; the apparent step independence came from small samples.  dH and the
  spikes are light-quark force integration error; the new20 variant crashed in its first trajectory
  (clover non-HPD), i.e. the crashes are the same integration instability at larger step.
- 16/18 poles cost +23% per trajectory (1,580 vs 1,280 s on V100) for no measurable gain.  Production
  now uses the corrected range at the old degree: rational [12, 15, 5.0e-5, 10.0, 50] (force 2.8e-7,
  heatbath/action 3.8e-9 relative; shipped in rhadron/data/hmc_rational_cache.json), same cost as before.
- n_outer: dB700 24 → 28, dB570 28 → 36, dB410 28 → 40 (dH ∝ h⁴ toward acceptance ~0.6-0.7); β = 2.05
  unchanged (dC56 24, dC54 20) pending data.  Hasenbusch (or n-th-root splitting of the light pair into
  two rational 1-flavour monomials, available in PyQUDA) is the efficient cure if 40 steps are not enough.
- Switch trajectories (checkpoint traj when the new ens.yaml/code took effect; running segments finish
  with the old settings): dB700 {320, 280, 320, 280}, dB570 {271, 240, 120, 258}, dB410 {115, 175, 160, 181},
  dC56 {40, 80, 40, 40}, dC54 {40, 40, 40}.  All ≥ 180 trajectories before n_therm = 500; given the
  0.004 dH difference between the actions this is ample, so n_therm stays 500.
- Lesson: copying a checkpoint from a running stream carries its in-flight mark (the first A/B attempt
  logged traj 168 as lost and did nothing); copy only from idle streams or clear the attribute.

## 2026-12-01 15:20 — Acceptance with the new step sizes
- dB700 n_outer 28: 80 traj, acceptance 0.93, <exp(-dH)> 0.98 ± 0.02, median dH 0.01, no spikes, 442 s/traj
  (median over GPUs).  Kept at 28 (margin against blow-ups) although above the 75-85% target.
- dB570 n_outer 36: 40 traj, acceptance 0.75, <exp(-dH)> 1.08 ± 0.18, median dH 0.13, 3% dH > 5, 660 s/traj.
- dB410 (40), dC56 (24), dC54 (20): no segment with the new settings finished yet.
- dC56 s1 traj 80 spectrum: strange λ ∈ [2.5e-4, 2.65], light λ_min 1.1e-4 — inside the new strange range
  [5e-5, 10].
- No stuck streams: recent node failures (dB410 s0 h_s0_2 ×2, dB570 h_s2_4, dB410 h_s3_4) are retried and
  recovered via the lost-trajectory mechanism.

## 2026-12-02 15:30 — Stage B stalled ~2 days by an OSDF outage; jobs released
- All 12 Stage B HMC jobs (and 6 qA60 / 12 qA62 measurement jobs) were held with code 13: the OSDF director
  reported "no origins found" for the container image (ospool/uc-shared namespace).  The director serves the
  path again (HTTP 307).  ap23 wraps job PeriodicRelease as (NumHolds ≤ 4) && code ∉ {46, 47} &&
  ReqPeriodicRelease, so after five quick holds nothing auto-released (and our code-47 release never worked).
  Released by hand; persist.sh (every 6 h) now releases this project's jobs held for transfer errors
  (codes 12/13, NumHolds < 30, Iwd under /scratch/llee/rhadron only).
- Acceptance with current settings: dB700 n_outer 28: 0.93 (80 traj), dB570 36: 0.75 (40), dC54 20: 0.99
  (80 traj, <exp(-dH)> 1.00 ± 0.01, 901 s/traj); dB410 40 and dC56 24: no segment yet.
- Streams: dB700 {360, 280, 320, 320}, dB570 {271, 240, 160, 280}, dB410 {115, 175, 168, 181},
  dC56 {40, 80, 40, 40}, dC54 {40, 40, 80, 40}.  No stream has a node failed 4× in the current DAGs.

## 2026-12-03 15:30 — HMC running again after the OSDF release; acceptance with current settings
| ensemble | n_outer | traj | acceptance | <exp(-dH)>  | dH > 5 | lost | median s/traj |
|----------|---------|------|------------|-------------|--------|------|---------------|
| dB700    | 28      | 120  | 0.92       | 0.98 ± 0.02 | 0.00   | 0    | 452           |
| dB570    | 36      | 86   | 0.77       | 0.97 ± 0.10 | 0.01   | 1    | 1571          |
| dB410    | 40      | 40   | 0.62       | 0.93 ± 0.17 | 0.07   | 4    | 915           |
| dC56     | 24      | 120  | 0.88       | 0.99 ± 0.05 | 0.00   | 0    | 1045          |
| dC54     | 20      | 160  | 0.98       | 1.00 ± 0.01 | 0.00   | 0    | 913           |
- Exactness consistent with 1 everywhere; dB410 ≥ 0.5 at n_outer 40, so no n-th-root split for now.
  Lost-trajectory recovery fired 5 times (crash/eviction), no stuck streams; no held jobs.
- Streams: dB700 {360, 280, 360, 320}, dB570 {278, 280, 160, 280}, dB410 {120, 200, 174, 189},
  dC56 {80, 120, 40, 80}, dC54 {80, 80, 80, 40}.  Completion estimate given to the user (2026-12-03):
  quenched results ~1-2 weeks; dynamical (physical) prediction ~6-7 months at current fair-share rates
  (dB410 ~5 months, dC56 ~7 months), options: PACS-CS configs via ILDG, 50 cfgs/stream, dedicated GPUs.

## 2026-12-05 15:40 — dB410 DAG exhausted retries; in-job crash restart; quenched measurements done
- dB410 main DAG: nodes h_s1_5, h_s2_4, h_s3_4 (and earlier h_s0_2) failed 4×, 133 futile.  The lost-
  trajectory recovery worked on every retry, but dB410 aborts (clover non-HPD; "Solver appears to have
  diverged with residual nan") often enough that 4 consecutive attempts crash.  Each crash also cost a
  full requeue.  Fix (e68b051, tested end-to-end with stub QUDA packages): `rhadron hmc` runs the segment
  in a child process and restarts it after an abort (≤ 20 per job); the child records the interrupted
  trajectory as rejected.  All HMC DAG code refreshed.  dB410 streams 1-3 resubmitted as one DAG
  (data/dB410/dag_s123, cluster 44102470, RETRY 10) from checkpoints {238, 178, 199}.
- Acceptance: dB700 (28) 0.93 over 480 traj, <exp(-dH)> 1.01; dB570 (36) 0.67 (230), 0.92, 5 lost; dB410
  (40) 0.52 (97), 1.00, 9% dH > 5, 10 lost; dC56 (24) 0.80 (320), 1.06; dC54 (20) 0.94 (400), 1.00.
- Streams: dB700 {480, 400, 400, 400}, dB570 {306, 320, 200, 320}, dB410 {131, 238, 178, 199},
  dC56 {120, 160, 120, 120}, dC54 {160, 120, 120, 120}.
- Quenched: qA60 quark complete except 4 OOM nodes (rescue DAG 44102476, GPU floor raised to 20 GB);
  qA60 re-contraction (cross-correlators) and qA62 quark complete; qA62 enlarged R-glueball basis 18/136.
  M4 re-analysis of qA60 with all data started (results/qA60_M4_v2_unblinded.json).

## 2026-12-05 — qA60 (β = 6.0) M4 with full statistics, enlarged R-glueball basis and 4×4 cross-correlators
- results/qA60_M4_v2_unblinded.json: 583 configurations (was 293), S/N t_max cut, matched configurations.
  R-glueball (HYP2, T1g⁻) aE = 0.7615(93) (was 0.7686(43) on the 2-level basis; larger, more honest error from
  the enlarged modal basis).  Median R-hadron splitting error 0.099 → 0.086 r0 on the 96 common channels;
  cross-correlator GEVP channels (rmeson_x) reach ~0.06 r0.
- Lightest quark mass (m_π ≈ 520 MeV): 1⁻ ud R-meson +0.294(63) r0, 0⁻ +0.321(57) r0 above the R-glueball.
- Quenched chiral extrapolation, linear in (r0 m_π)² over m_π ≈ 520-840 MeV to r0 m_π = 0.350
  (results/qA60_M4_v2_chiral.json; figure results/visuals/qA60_chiral_rmeson.pdf):
  ud 1⁻ +0.10(10) r0 = +41(40) MeV; ud 0⁻ +0.13(10) r0 = +52(39) MeV; us 0⁻ +122(46), us 1⁻ +139(60) MeV;
  ss 0⁻/1⁻ +187(39)/+192(48) MeV; P-wave ud 0⁺/1⁺ +398(62)/+452(48) MeV; R-baryons: flavour singlet ½
  +408(66), octet ½ +508(52), octet 3/2 +628(56) MeV.  Errors treat the three κ as independent (they share
  configurations: correlated fit pending; χ² ≈ 0 suggests the errors are overestimated).
- Interpretation: at β = 6.0, quenched, the R-glueball is the lightest state; the S-wave R-mesons
  extrapolate to ~1σ above it.  The ordering at the physical point is not yet decisive at this spacing.
  Continuum: qA62 awaits the enlarged R-glueball basis (18/136); qA57 has gluelumps only.

## 2026-12-06 — Electric charges of the lightest states (user request)
Gluino Q = 0 (colour octet, Majorana), so Q = light-quark charge.  Lattice channels → physical states:
R-glueball g̃g: 0.  `ud` R-meson (connected, isovector): g̃ud̄ (+1), g̃(uū−dd̄)/√2 (0), g̃dū (−1); the
isoscalar g̃(uū+dd̄)/√2 (0) needs disconnected diagrams (not computed).  `us`: g̃us̄ (+1), g̃ds̄ (0) and
antiparticles g̃sū (−1), g̃sd̄ (0).  `ss` (connected): g̃ss̄ (0).  R-baryon flavour octet from uud: g̃uud (+1),
g̃udd (0); flavour singlet g̃uds (0); anti-R-baryons opposite charge.  The lattice is isospin symmetric
(m_u = m_d, no QED): members of a multiplet are degenerate here; real splittings are a few MeV (cf.
B⁰−B⁺ = 0.3 MeV, D⁺−D⁰ = 4.8 MeV) and are not computed.
Figures: results/visuals/qA60_levels_charge.pdf (level diagram coloured by charge content) and
qA60_chiral_rmeson.pdf (charges added to labels).

## 2026-12-07 — Correlated chiral fits (β = 6.0); dB410 instability; light_split option
- M4 now stores the jackknife samples of each splitting (common bins).  qA60 re-run with 586 cfgs
  (results/qA60_M4_v3_unblinded.json).  New rhadron/analysis/chiral.py: linear in (r0 m_π)², full
  jackknife covariance across the three κ (neighbouring κ correlated 0.8-0.99), stat error from jackknife
  refits, fit-window systematic propagated as fully correlated through the extrapolation weights.
  results/qA60_M4_v3_chiral_corr.json (physical point, quenched β = 6.0):
  g̃qq̄ 1⁻ +0.120(23)(65) r0 = +48 ± 27 MeV (uncorrelated fit: ±37); 0⁻ +52 ± 24; g̃qs̄ 0⁻ +121 ± 30,
  1⁻ +136 ± 42; g̃ss̄ 0⁻/1⁻ +188 ± 23 / +193 ± 30; g̃qq̄ 0⁺/1⁺ +390 ± 44 / +457 ± 26; R-baryons singlet ½
  +411 ± 56, octet ½ +508 ± 38, octet 3/2 +626 ± 44 MeV.  χ²/dof ≤ 1.6.  Statistical errors are now small
  (~9 MeV for g̃qq̄ 1⁻); the fit-window systematic dominates.  Light R-mesons 1.8-2.2σ above the R-glueball.
  Figures updated (correlated fits): results/visuals/qA60_chiral_rmeson.pdf, qA60_levels_charge.pdf.
- dB410 (n_outer 40): acceptance 0.41 over 327 traj, 18% dH > 5, 126 lost trajectories (63 clover non-HPD
  aborts, 21 solver divergences): integration instability at this pion mass.  Implemented light_split = 2
  (n-th root trick, two 1-flavour rational monomials at κ_ud, rational_light) — default unchanged;
  light-spectrum rational on [5e-7, 10] being computed; A/B replay before production.
  dB410 s0 held at the 20 h limit (code 47) → released; persist.sh now also releases HMC code-47 holds.
- HMC streams: dB700 {680, 600, 440, 560} (production), dB570 {440, 480, 280, 480}, dB410 {160, 360, 255, 320},
  dC56 {240 ×4}, dC54 {280, 280, 280, 240}.  qA62 enlarged R-glueball basis 31/136.

## 2026-12-08 06:10 — dB410 light-split A/B (from dB410 s2 traj 255, identical seeds)
| variant              | GPU           | result (traj 256-261)                                   |
|----------------------|---------------|---------------------------------------------------------|
| exact 2-flavour, n40 | V100-16GB     | 4 of 6 lost (QUDA aborts); dH 4.02 (rej), -1.22 (acc); 2,150-2,200 s |
| light_split 2, n24   | V100-16GB     | QUDA OOM at start every attempt (needs ~10.2 GB + margin) |
| light_split 2, n32   | A100-80GB     | 6/6 accepted, dH ≈ 2e-6 (dK −1658, dSg +1606, dSf +51 cancel), 4,000-5,000 s |
- Splitting the light pair into two 1-flavour rational pseudofermions removes the instability (the same
  configuration crashed 4/6 with the exact monomial).  With smooth forces the 4th-order Omelyan integrator
  is extremely accurate, so 32 steps is far more than needed; split at n_outer 12 / 16 on ≥ 20 GB GPUs
  submitted (cluster 44274677) to choose the production setting (cost ∝ n_outer).
- Note: the lost-trajectory recovery also counts OOM start-up failures as rejected trajectories
  (proposal-independent, so still exact, but wasteful): GPU floor for split runs must be ≥ 20 GB.
- qA62 enlarged R-glueball basis 52/136.

## 2026-12-08 16:15 — dB410 switched to the light split; stuck streams recovered
- Round 2 A/B (dB410 s2 traj 255, identical seeds, A100): light_split 2 with n_outer 12: 6/6 accepted,
  dH −6e-6 … 0.08, no crashes, 1,560-1,940 s/traj; n_outer 16: 6/6, dH ≤ 0.03, 2,170-2,690 s.  The exact
  monomial at n_outer 40 crashed 4/6 from the same configuration.  Per accepted trajectory the split at 12
  is ~2× cheaper (exact: ~1,100 s/traj on A100 but 41% acceptance and ~25% lost).
- dB410 production now: light_split 2, rational_light [20, 22, 5.0e-7, 10.0, 90], n_outer 12, GPU floor
  20 GB (hmc.sub + RequireGPUs).  Switch trajectories: s0 200, s1 428, s2 255, s3 358.  dB570 kept on the
  exact monomial (7 lost of 762, 1%).
- dB410 streams 1-3 DAG had exited: each node failed 11×.  Cause: five genuine consecutive crashes under the
  exact action left n_lost = 5 stored in the checkpoints, so every later attempt hit max_lost immediately
  (a self-wedging guard).  Reset n_lost to 0 (in-flight marks kept → the crashed trajectory still counts as
  rejected) and resubmitted the rescue DAG (cluster 44299540).  dB410 s0 job (held at the 20 h limit)
  pointed at ≥ 20 GB GPUs and released.
- Caveat: 40-trajectory segments at ~1,700 s/traj (A100; ~2× on V100) approach/exceed the 20 h execute
  limit; persist.sh releases code-47 holds every 6 h and the job resumes from its checkpoint.  Shorter dB410
  segments would remove the idle time (next time the DAG is rebuilt).
- qA62 enlarged R-glueball basis 76/136.

## 2026-12-09 16:10 — dB410 split running; guard relaxed; HMC status
- dB410 light_split 2, n_outer 12: 36 trajectories so far, acceptance 1.00, <exp(-dH)> 1.00, no spikes,
  1,464 s/traj (median); 8 lost (interruptions).  dB410 s0 wedged again by the max_lost guard
  (n_lost 5 stored at traj 236 after evictions / short slots: a V100 split trajectory takes ~50 min).
  max_lost default 5 → 50 (a61cc1e; crash loops stay bounded by max_crash_per_job and DAG retries),
  all HMC DAG code refreshed, s0 n_lost reset and its rescue DAG resubmitted (44358896).
- Current settings (production-era data): dB700 n28 0.94 (1,880 traj), dB570 n36 0.70 (1,357; 12 lost),
  dC56 n24 0.65 (1,200), dC54 n20 0.84 (1,640); <exp(-dH)> 1.00-1.09 everywhere.
- Streams: dB700 {960, 760, 680, 680} (100 cfgs saved), dB570 {520, 680, 400, 680} (34 cfgs),
  dB410 {236, 440, 280, 360}, dC56 {400, 360, 320, 320}, dC54 {400, 520, 440, 400} → β = 2.05 ensembles
  reach production (traj 500) within days.  qA62 enlarged R-glueball basis 78/136.

## 2026-12-10 16:20 — HMC status; dB410 kernel-launch failure on one node
- Current settings: dB700 n28 0.94 (2,200 traj), dB570 n36 0.71 (1,556; 13 lost), dB410 split n12 1.00
  (139 traj; 29 lost), dC56 n24 0.63 (1,360), dC54 n20 0.83 (1,880); <exp(-dH)> 0.99-1.10.
- dB410 s1 traj 461-480: 20 consecutive crashes on rails06 (H100 80GB HBM3, driver 595.112):
  "qudaLaunchKernel returned too many resources requested for launch".  The same stream then ran normally
  on an H100 NVL (c1041.oscer, ~1,000 s/traj, all accepted), and split runs worked on A100s/V100-32GB:
  node-specific.  dB410 hmc.sub now excludes Machine rails06 (H100s otherwise allowed).  The 20 lost
  trajectories are proposal-independent rejections (chain stays exact).
- Streams: dB700 {1040, 840, 720, 800} (136 cfgs), dB570 {560, 720, 480, 720} (50), dB410 {240, 480, 320, 400},
  dC56 {440, 360, 360, 400}, dC54 {440, 560, 520, 480} (6).  qA62 enlarged R-glueball basis 82/136.

## 2026-12-10 17:00 — Dynamical measurements launched (dB700, dB570)
- Saved dynamical configurations verified: plaquette recomputed in numpy from the 2-row file of dB700 s0 c0001
  (traj 510) = 0.569554, equal to the HMC/QUDA value (a leftover APBC sign would break the third-row
  reconstruction).  Note: no r0/a measurement exists in the code — scale setting for our own 24³ ensembles
  (static potential / Wilson loops on saved configs) still to be added.
- Configs: enlarged R-glueball basis for all dynamical ensembles (β = 1.90: APE [5, 10, 20, 35]; β = 2.05:
  [8, 16, 32, 56]; shapes plaq/rect/chair/lplaq, tmax 14); dB700/dB570 quark n_src 16, BiCGStab
  (no_multigrid; MG unbenchmarked; similar masses to the quenched heavy κ).  Unitary valence κ (l1 = κ_ud, s).
- DAGs: dB700 glue 140 cfgs (44400364), dB700 quark 140 × 2 roles (44400365), dB570 glue 50 (44400366),
  dB570 quark 50 × 2 (44400367).  Measurement jobs run at default priority below the HMC (priority 10).
  More configurations will be added by re-running the manifest as HMC proceeds.

## 2026-12-10 20:30 — Bug in the density path (x0 overwritten); dynamical measurements restarted
- First dynamical quark outputs: the unitary pion correlator repeated with period 12 (C(12)/C(0) = 1.007).
  Cause: in solve_role the density block for the second member of each pair did `x0 = sites[2*pair]`,
  overwriting the source-loop variable.  For odd sources the light hadrons then used the first member's
  time origin (shifted by pair_sep) and the second smearing level was solved and sink-smeared at the first
  member's site, so those R-hadron entries paired a light propagator with a Wilson line from another time
  (gauge-variant, mean zero).  Only ensembles with densities: true are affected — the dB700/dB570
  measurements of today; quenched qA60/qA62 have densities off (their R-hadron results stand; single-file
  qA60 pions are clean, the odd ensemble average was an exceptional configuration).
- Fixed (0c42535).  Affected outputs moved to data/dB{700,570}/quark_bug_x0_20261210/; quark DAGs rebuilt
  and resubmitted: dB700 148 cfgs (44405347), dB570 50 cfgs (44405348).  Glue DAGs (unaffected) continue.
- dB410: no "too many resources" errors since the rails06 exclusion.

## 2026-12-11 01:30 — Dynamical outputs verified after the x0 fix; glue jobs unblocked
- Unitary pion (median over configs): dB700 (59 cfgs) C(12)/C(0) = 0.012, a·m_eff 0.343 → 0.314 over t = 4-14
  (plateau ≈ 0.32, m_π ≈ 700 MeV at a ≈ 0.09 fm); dB570 (50 cfgs) a·m_eff ≈ 0.25-0.26.  Odd vs even sources
  agree (C(8)/C(0) = 0.0663 vs 0.0661, 160 sources each).  R-meson 2×2 smearing matrices Hermitian
  (C01/C10 = 0.99-1.01 for t ≤ 6).  Density maps present in the prop files (8 pairs × 24³, q and q̄).
  dB570 quark DAG complete (150 nodes, no failures); dB700 189 done.
- Glue DAGs (dB700 9 nodes, dB570 5) had not started in 9 h: FP64-only GPU requirement (≈ 3 free slots)
  and default priority below our own quark (34) and HMC (10) jobs.  Widened to cc 7.0-9.x ≥ 11 GB (as the
  quenched enlarged-basis runs) and job priority 40, via qedit (expression verified) and glue.sub.

## 2026-12-11 12:50 — HMC re-prioritised above measurements
- dB570 stuck at 64 cfgs and dC54 at 12 for ~18 h; all 8 β = 2.05 HMC jobs idle 7-23 h.  Our own measurement
  jobs (quark 34, glue 40) outranked HMC (10) for the large GPUs.  HMC is the sequential critical path:
  all 20 HMC jobs set to JobPrio 60 (condor_prio), the five hmc.sub files and the manifest default to 60.
  (The extra "running" jobs under dB570/s1, s3 were the dB570 glue jobs, which share the stream directories.)

## 2026-12-11 14:00 — First blinded dynamical M4 (dB700); scale setting implemented
- dB700/dB570 glue running (dB700 4/9 nodes, dB570 3/5); outputs verified: 4 APE levels × 4 shapes,
  T1g⁻ 28 operators, all 20 O_h^PC channels.  dB570 quark complete; dB700 quark 382 nodes done.
- dB700 M4, BLINDED (results/dB700_M4_blinded_first.json; R-glueball on ~40 cfgs only): R-glueball fit
  unstable (aE 0.81 ± 0.16, late window [8, 10]) — wait for full glue.  Blinding-independent R-hadron
  internal splittings (a·ΔE): ud 1⁻ − 0⁻ −0.016(51); ud 0⁺ − 0⁻ +0.203(43); us 0⁻ − ud 0⁻ +0.016(54);
  R-baryon octet ½ − ud 0⁻ +0.276(65).  Median R-meson channel error 0.038.
- Scale setting: rhadron/gauge/potential.py (on-axis Wilson loops, APE-smeared spatial lines α 0.5 × 20,
  HYP2 temporal lines; gauge invariance tested to 2e-13) + `rhadron wloop` + rhadron/analysis/r0.py
  (Cornell fit, r²F = 1.65, jackknife).  CPU too slow (> 10 min/config): GPU jobs (cluster 44439038, 25 jobs)
  on 20 qA60 configs (validation vs r0/a = 5.37) + all dB700 (160) and dB570 (64) configs.
- HMC: dB700 {1080, 920, 760, 840} acc 0.93; dB570 {600, 760, 520, 760} 0.71; dB410 {280, 520, 320, 400}
  1.00 (split); dC56 {480, 400, 360, 400} 0.62; dC54 {480, 600, 520, 480} 0.82; no held jobs.
  qA62 enlarged R-glueball basis 86/136.

## 2026-12-11 22:00 — r0 validation; dynamical r0 needs a variational basis; dB700 blinded M4 (full)
- r0 from single-level Wilson loops (APE 20, HYP2 temporal, t ≤ 8; results via rhadron.analysis.r0):
  qA60 (10 cfgs): r0/a 5.27-5.35 for t = 3-7, e.g. 5.303(38) at t = 4 vs literature 5.368 (−1.2%, 1.7σ;
  no tree-level-improved distances yet).  dB700 (160 cfgs): 4.52 (t=2) → 4.95(6) (t=6-7);
  dB570 (64): 4.71 → 5.44(13), no plateau.  Excited-state contamination larger with sea quarks.
  Expected trend (r0/a grows as the sea quarks get lighter) is seen.
- Added smearing-matrix loops (APE 10/25/50, all 3×3 combinations, complex64, t ≤ 12) + GEVP ground state
  in r0.py; tests: gauge invariant (2e-13), level-0 diagonal identical to the single-level code, W01 ≈ W10.
  Jobs: cluster 44445174 (out2_*), same configurations.  Single-level jobs took ~630 s/config on a
  Quadro RTX 6000 (complex128).
- dB700 quark (444 nodes) and glue (9 nodes) complete.  M4 BLINDED (results/dB700_M4_blinded.json,
  148 cfgs): R-glueball HYP2 aE 0.831(38), window [5, 10], 140 cfgs (quenched β = 6.0: ±0.009 with 586).
  ud 0⁻ − R-glueball (blinded) error: stat 0.019, fit-window syst 0.035 → ≈ ±37 / ±68 MeV with
  a⁻¹ ≈ 1.95 GeV.  Internal: ud 1⁻ − 0⁻ −0.003, 0⁺ − 0⁻ +0.180, us − ud +0.016, octet ½ − ud 0⁻ +0.278.
  dB570 glue 4/5 nodes.  qA62 enlarged R-glueball basis 86/136 (8 running).

## 2026-12-12 08:00 — r0/a from the variational static potential; dB570 blinded M4; measurements extended
- Smearing-matrix Wilson loops (APE 10/25/50, complex64, ~140 s/config) + GEVP ground state
  (results/r0.json):  qA60 (20 cfgs) r0/a = 5.377 ± 0.027 (stat) ± 0.032 (plateau, t = 3 vs 4)
  vs literature 5.368 — validated.  dB700 (160) 5.031 ± 0.060 ± 0.111 (t = 6-7; t = 8 gives 5.25(11));
  dB570 (64) 5.533 ± 0.136 ± 0.10 (t = 6-7).  With r0 = 0.5 fm: a = 0.0994 fm (dB700), 0.0904 fm (dB570):
  finer for lighter sea quarks, as expected (PACS-CS quote a ≈ 0.091 fm for this action at the physical point).
  Single-level loops underestimated r0/a on dynamical configs (no plateau); the 3-level GEVP fixes it.
- dB570 M4 BLINDED (results/dB570_M4_blinded.json, 50 cfgs): R-glueball HYP2 aE 0.8735(96), window [3, 8];
  ud 0⁻ − R-glueball errors: stat 0.020, syst 0.027.  Internal: ud 1⁻ − 0⁻ +0.001, 0⁺ − 0⁻ +0.186,
  us − ud +0.027, octet ½ − ud 0⁻ +0.269.  dB700's R-glueball (0.831(38), window [5, 10]) is limited by
  a late fit window rather than statistics — revisit with the added configurations.
- Measurements extended to new configurations: dB700 glue 32 cfgs (44451205) + quark 24 (44451206);
  dB570 glue 18 (44451207) + quark 18 (44451208).  qA62 enlarged R-glueball basis (86/136, slow on ≥ 40 GB
  GPUs, nodes 1-20 h, no failures): job priority 6 → 35.
- HMC: dB700 {1120, 960, 800, 840} 0.93; dB570 {600, 760, 520, 800} 0.71; dB410 {280, 520, 320, 400} 1.00;
  dC56 {480, 400, 400, 400} 0.62; dC54 {480, 640, 520, 480} 0.82.

## 2026-12-13 08:30 — Dynamical blinded M4 v2 (extended statistics); dB700 R-glueball window
- results/dB700_M4_blinded_v2.json (172 cfgs): R-glueball HYP2 aE 0.8412(338), window [5, 10];
  ud 0⁻ − R-glueball errors stat 0.017, syst 0.032 (1⁻: 0.017 / 0.032).
  results/dB570_M4_blinded_v2.json (68 cfgs): R-glueball 0.8738(116), window [3, 8]; ud 0⁻ stat 0.018 /
  syst 0.022; ud 1⁻ 0.016 / 0.014.
- dB700 R-glueball effective mass (GEVP-projected, 172 cfgs): 0.931, 0.896, 0.876(3), 0.875(6), 0.847(11),
  0.857(25), 0.817(48), 0.717(93) for t = 1-8; plateau onset t = 4, S/N ≥ 4 up to t = 10.  The AIC average
  includes long windows reaching t = 10 (C/σ ≈ 4), whose 1-2σ downward drift pulls the central value and
  inflates the window spread (0.034).  dB570: flat 0.86-0.88 at t = 3-5, then upward noise.  No physical
  lower state is expected in the 1⁺⁻ light channel (R-meson + π P-wave threshold ≈ +0.4 a⁻¹ above the
  R-meson; P-wave isoscalar R-mesons ≈ +0.18 above the S-wave ones), so the drift is treated as noise.
  PROPOSAL (to be frozen before unblinding, decided without looking at R-hadron − R-glueball):
  for the R-glueball channel require C/σ ≥ 10 at the window end (instead of ≥ 4); apply to all ensembles.
- Wilson loops for the new configurations: dB700 28, dB570 20 (cluster 44463729).
- HMC: 16/20 streams running after the priority change; dB700 {1160, 1000, 840, 880}, dB570 {640, 800, 560, 840},
  dB410 {320, 520, 320, 400}, dC56 {480, 440, 400, 440}, dC54 {520, 640, 520, 480}.  qA62 glue 92/136.

## 2026-12-14 08:30 — r0 update; measurements extended; β = 2.05 measurements started; dB410 GPU exclusion
- r0/a with the new Wilson loops (results/r0.json): dB700 (188 cfgs) 5.025 ± 0.057 ± 0.10 (t = 5-8: 4.93, 5.02,
  5.04, 5.19); dB570 (84) 5.475 ± 0.118 ± 0.10 (5.33, 5.46, 5.50, 5.37).  a = 0.0995 / 0.0913 fm.
- Measurement DAGs for new configurations: dB700 56 cfgs (glue 44490530, quark 44490531), dB570 40 (44490533/4).
  β = 2.05 measurements started on dC54 (44 cfgs; glue 44490535 on ≥ 40 GB GPUs, 16 GB host; quark 44490536 on
  ≥ 39 GB GPUs — QUDA peaks at 7.6 GB on 32³×64 (qA62), the CuPy light-hadron/density contractions need the
  rest); dC54/dC56: n_src 16, BiCGStab.
- qA62 enlarged R-glueball basis 122/136 after the priority increase (was 92).
- dB410 lost trajectories 29 → 70: stream 3 traj 421-440 crashed 19× on gpu058 (H100 80GB HBM3, driver 615) with
  the same "too many resources requested for launch" seen on rails06 (H100 80GB HBM3, driver 595).  The H100 NVL
  runs the split fine.  dB410 now excludes DeviceName "NVIDIA H100 80GB HBM3" in require_gpus (validated:
  43 matching slots = 32 allowed + 11 excluded) and in the queued jobs.  All 4 dB410 streams running.
- HMC: dB700 {1200, 1040, 960, 1080} 0.94; dB570 {720, 840, 600, 920} 0.71; dB410 {320, 560, 400, 440} 1.00;
  dC56 {480, 480, 440, 520} 0.61; dC54 {600, 720, 600, 520} 0.80; 19/20 running.

## 2026-12-14 20:00 — dC54 measurements verified; qA62 m_π measurement launched
- dC54 (β = 2.05, 32³×64), first 34 configurations: unitary pion falls cleanly (C(16)/C(0) = 0.0066), plateau
  a·m_π ≈ 0.25 (m_π ≈ 700 MeV at a ≈ 0.07 fm: matches dB700 for the continuum comparison); R-meson smearing
  matrices Hermitian (C01/C10 = 0.98-1.01); density maps present; QUDA peak 7.6 GB, no OOM on ≥ 39 GB GPUs.
  dC54 quark 104 nodes done, glue 0/5 (running/queued).
- qA62 has no pion masses (quark measurements ran with light_hadrons off; prop files hold point-sink data only).
  Measuring them directly rather than quoting literature: 20 configurations × κ l1/l2/l3, light_hadrons on,
  4 sources, separate output directory data/qA62/light_mpi (cluster 44500918, ≥ 39 GB GPUs).
- qA62 enlarged R-glueball basis 124/136.

## 2026-12-15 08:00 — Large-GPU contention; qA62 jobs re-prioritised
- qA62 light-hadron jobs (60) had not started in 12 h and qA62 glue stayed at 124/136: both need ≥ 40 GB GPUs,
  now taken by β = 2.05 HMC (60), dC54 measurements and dynamical glue (40).  qA62 light jobs widened to
  ≥ 30 GB (QUDA 7.6 GB + light-hadron contractions ≈ 15 GB fit a 32 GB V100) and both qA62 sets → priority 45
  (still below HMC).  They gate the quenched continuum result.
- dC54 quark complete (132 nodes, 44 cfgs); dC54 glue 0/5 queued (≥ 40 GB).  dB700/dB570 extended measurements
  done (dB700 glue 4/5).  dB410: no new lost trajectories since the H100 80GB HBM3 exclusion (70 total).
- HMC: dB700 {1280, 1120, 1080, 1160} 0.93; dB570 {760, 880, 680, 1000} 0.72; dB410 {400, 560, 440, 440} 1.00;
  dC56 {520, 520, 520, 560} 0.60 (production started); dC54 {680, 800, 680, 560} 0.79.

## 2026-12-15 18:00 — qA62 light jobs were blocked by the host-memory request
- condor_q -better-analyze: the 60 qA62 light-hadron jobs requested 16 GB RAM / 20 GB disk; only 429 slots meet the
  memory request and, combined with the ≥ 30 GB GPU filter, none were free ("0 slots match").  Lowered to
  8 GB / 12 GB (as the regular qA62 quark jobs, which ran with 8 GB).  qA62 glue 125/136 (4 running, 4 idle;
  kept at 16 GB host memory).  dC54 glue 0/5 queued.  The quenched continuum waits for both.

## 2026-12-16 07:30 — β = 6.2: pion masses, M4, preliminary quenched continuum (diagonal channels)
- qA62 pion masses (results/qA62_mpi.json; dedicated light-hadron solves on A40s, no OOM; 24/60 jobs so far,
  7-9 cfgs per κ, plateau t = 12-20): a·m_π = 0.2835(28), 0.2196(29), 0.1885(33) for κ = 0.13460/0.13510/0.13530
  → m_π ≈ 825, 640, 550 MeV with r0/a = 7.37 (β = 6.0: 840, 640, 520) — preliminary, to be refined.
- qA62 M4 v2 (results/qA62_M4_v2_unblinded.json; quenched, unblinded since 2026-11-26): 396 cfgs; R-glueball
  aE 0.6234(77), window [6, 13], 381 cfgs (enlarged basis 131/136 nodes).  qA62 has no cross-correlators
  (measured before contract_cross).
- rhadron/analysis/continuum.py: two spacings, linear in (a/r0)², y0 = w1 y1 + w2 y2 (w = −1.13, +2.13 for
  r0/a = 5.368, 7.37), independent errors in quadrature; also the spacing difference in σ.
- Diagonal channels at both spacings (results/qA6{0,2}_*_chiral_diag.json, results/quenched_continuum_diag.json):
  all channels agree between spacings within 0.3-1.2σ (no visible a² effect), but β = 6.2 diagonal errors are large
  (ud 0⁻ ±309, 1⁻ ±48 MeV) and the 2-point extrapolation doubles them → continuum ±110-650 MeV: not useful yet.
  Constant fit for ud 1⁻: +55 ± 27 MeV, consistent with β = 6.0 cross-correlator +48 ± 27.
- qA62 re-contraction with 4×4 cross-correlators from the stored propagators (1,584 files): old quark files moved
  to data/qA62/quark/pre_cross/, old DAG dir → quark_dag_v1_20261126; contract-only DAG 44523826 (396 nodes,
  priority 45).  Final quenched continuum on rmeson_x/rbaryon_x after it completes.

## 2026-12-16 16:00 — qA62 pion masses final; recontraction in progress
- results/qA62_mpi.json from all 60 light-hadron jobs (20 cfgs × 3 κ): a·m_π = 0.2823(20), 0.2182(21), 0.1873(23)
  (t = 14-20 gives 0.2824, 0.2182, 0.1869) → 821, 635, 545 MeV with r0/a = 7.37.
- qA62 recontraction 283/396; qA62 glue 131/136 (5 running); dC54 glue 0/5 queued.

## 2026-12-21 20:30 UTC — Session restart after bridge loss
- Previous agent session died ~2026-12-16 18:45 UTC (bridge gone); its scheduled persist task reported success
  while doing nothing.  Restarted from git ccae796 (clean tree).
- **Nothing has run since ~2026-12-16 17:20 UTC.**  ap23 rebooted 2026-12-17 17:03 CST and 2026-12-21 11:16 CST;
  all rhadron jobs idle since 2026-12-17 17:04 CST.  Cause: ap23's schedd is absent from the OSPool collector
  (whole AP 0 running / ~4,800 idle, all users); SchedLog repeats "Token requested not yet approved; please ask
  collector cm-1.ospool.osg-htc.org admin to approve request ID …".  Needs OSG staff — reported to the user.
- Data: scratch intact.  persist.sh ran 2026-12-21 20:13 UTC.  Configs scratch = OSDF: qA57 1000, qA60 600,
  qA62 512, dB700 312, dB570 176, dB410 8, dC56 36, dC54 104.
- DAGs alive: HMC dB700 43306882, dB570 43306883 + dag_s2 43519915, dB410 dag_s123 44299540 + dag_s0 44358896,
  dC56 43395415, dC54 43395416; qA62 glue 43307028 (133/136).  qA62 recontraction 44523826 finished 396/396.
- dC54 glue node glue_s1_0 (20 cfgs, 7,681 MB) held since 2026-12-14 by MAX_TRANSFER_INPUT_MB 5,000 (code 32) —
  why dC54 glue stayed 0/5.  DAG removed, node split into glue_s1_0a/0b, resubmitted as cluster 44530627.
  Rule: ≤ 10 dC54 configs per node.
- workflows/cron_persist.sh written (persist.sh + heartbeat line); crontab install and git commit/push were
  blocked by the agent's permission policy — awaiting user approval.

## 2026-12-21 20:40 UTC — qA62 M4 v3, chiral fits, quenched continuum (two spacings)
- Analysis environment on the AP: `apptainer exec -B /scratch …/images/rhadron-gen-v2.sif` (h5py, numpy) for
  M4/chiral; `rhadron-v2.sif` for matplotlib.  Host python has neither.
- qA62 M4 v3 (results/qA62_M4_v3_unblinded.json): 396 cfgs, 4×4 cross-correlators (rmeson_x/rbaryon_x),
  jackknife samples stored; R-glueball from 133/136 glue nodes.
- qA62 correlated chiral fit (r0/a 7.37, results/qA62_mpi.json) → results/qA62_M4_v3_chiral_corr.json:
  ud 1⁻ +1 ± 57, ud 0⁻ −16 ± 136 (χ²/dof 15.7/1, window systematic 0.34 r0 — unreliable), us 1⁻ +79 ± 48,
  ss 1⁻ +146 ± 42, singlet ½ +348 ± 55, octet ½ +458 ± 73, ud 1⁺ +469 ± 46, octet 3/2 +602 ± 61 MeV.
- Quenched continuum (results/quenched_continuum.json; linear in (a/r0)² through β = 6.0 [r0/a 5.368] and
  6.2 [7.37]; constant fit = a²-form alternative; a2_syst = |linear − constant|):
  | channel | Q | linear (MeV) | constant (MeV) | β6.0 vs 6.2 |
  |---|---|---|---|---|
  | g̃qq̄ 1⁻ | ±1,0 | −52 ± 125 | +39 ± 25 | 0.7σ |
  | g̃qq̄ 0⁻ | ±1,0 | −93 ± 290 | +50 ± 24 | 0.5σ |
  | g̃qs̄ 1⁻ | ±1,0 | +15 ± 112 | +111 ± 31 | 0.9σ |
  | g̃qs̄ 0⁻ | ±1,0 | −6 ± 246 | +117 ± 29 | 0.5σ |
  | g̃ss̄ 1⁻ | 0 | +93 ± 95 | +176 ± 24 | 0.9σ |
  | g̃uds singlet ½ | 0 | +277 ± 133 | +379 ± 39 | 0.8σ |
  | g̃qqq octet ½ | +1,0 | +401 ± 162 | +497 ± 34 | 0.6σ |
  | g̃qq̄ 1⁺ | ±1,0 | +484 ± 102 | +460 ± 22 | 0.2σ |
  | g̃qqq octet 3/2 | +1,0 | +574 ± 140 | +618 ± 36 | 0.3σ |
  No channel differs between the spacings by > 1σ; the S-wave R-mesons drift down by ~50 MeV from β 6.0 to
  6.2 (P-waves do not), so the linear extrapolation moves them to ≈ the R-glueball with 2.5-5× larger errors.
  Ordering R-glueball vs lightest R-meson in the quenched continuum: NOT decided (linear: g̃qq̄ 1⁻ −52 ± 125;
  constant: +39 ± 25).  R-baryons and P-wave R-mesons are robustly ≥ 280 MeV above.  The physical prediction
  rests on the dynamical ensembles (quenched = cross-check), per the precision plan.
- Figures: results/visuals/quenched_continuum.pdf (small multiples, charges in titles),
  quenched_continuum_levels_charge.pdf (level diagram with charges); script plot_quenched_continuum.py.

## 2026-12-22 02:45 UTC — ap23 back in the OSPool collector; jobs running
- Heartbeat 00:17 UTC: ap23_in_collector=1 (token approved).  17 rhadron jobs running, 10 idle, 0 held:
  HMC on all ensembles (dB410 4/4, dB570 3/4, dB700 1/4, dC54 2/4, dC56 2/4), dC54 glue 4/6 (first outputs
  written), qA62 glue last 3 nodes.  No new rescue DAGs.

## 2026-12-22 03:10 UTC — Dynamical R-glueball window rule FROZEN (before any dynamical unblinding)
- Rule (proposed 2026-12-13, decided without looking at R-hadron − R-glueball): the R-glueball (T1g⁻) fit
  window must end where C/σ ≥ 10 (contiguous from t = 0); R-hadron channels keep C/σ ≥ 4.  Applies to all
  ensembles: rhadron/analysis/m4.py GLUE_SN_MIN = 10 (override `--glue-sn-min=`; old behaviour = 4).
  Quenched results will be re-run with the rule as a check of its effect (they were unblinded under 4).

## 2026-12-22 04:00 UTC — dB410 20-trajectory DAG; dynamical blinded M4 v3; definition of done; queue fed
- dB410: old DAGs 44299540/44358896 removed (running jobs had < 1 trajectory since the restart; checkpoints
  s0 440, s1 600, s2 480, s3 480); new single DAG data/dB410/dag_v2 (20-traj segments → 1500), cluster 44542113.
- Blinded M4 v3 with the frozen rule: results/dB700_M4_blinded_v3.json (228 cfgs; R-glueball err 0.021,
  window [5, 8]), dB570_M4_blinded_v3.json (108; 0.0089, [3, 8]).  S total error 48 / 34 MeV.
  Quenched re-runs with the rule: results/qA6{0,2}_M4_v4_sn10_unblinded.json (comparison pending).
- docs/precision_plan.md: Definition of done (before dynamical unblinding), forecast v0, physics checks.
- Measurement extensions: dB700 glue 84 cfgs (44542378) + quark 84 (44542379); dB570 glue 68 (44542380) +
  quark 68 (44542381); priorities glue 40 / quark 34 (HMC 60).  good-since c7187ab (NOT a later SHA, which
  re-measures everything).  Host tools: ~/rhadron_venv/bin/python (h5py, pyyaml) for workflows/manifest.py.
- Frozen rule on quenched qA62: R-glueball aE 0.6237(78) [6,13] → 0.6227(58) [6,12] (−0.13σ): negligible.
  qA60 v4_sn10 still running.

## 2026-12-22 09:10 UTC — check-in: dC56 measurements started; frozen rule on quenched data
- Queue: 34 running, 38 idle, 0 held.  dC54 glue 1/6 done (3 running).  Heartbeat 06:17: dB700 316, dB570 180 cfgs.
- dC56 measurements (40 cfgs): glue 44558073 (--batch 10, ≥ 40 GB GPU, 16 GB host, prio 40), quark 44558074
  (≥ 39 GB, BiCGStab, n_src 16, prio 34).
- Frozen R-glueball rule (C/σ ≥ 10) on qA60: aE 0.7616(81) [3,12] → 0.7623(19) [3,10] (+0.08σ); HYP1 −0.18σ.
  Central values unchanged, window systematic of the R-glueball largely removed.  Quenched v4 chain:
  results/qA6{0,2}_M4_v4_chiral_corr.json, results/quenched_continuum_v2.json: g̃qq̄ 1⁻ −40 ± 121 (linear) /
  +37 ± 20 (constant) MeV (v1: −52 ± 125 / +39 ± 25) — conclusions unchanged; the quenched continuum error
  is dominated by the β = 6.2 R-meson fits and the two-point a² extrapolation.
- GPU-h accounting + τ_int (forecast v1) delegated; results to results/gpu_accounting_20261222.md.

## 2026-12-22 — Forecast v1, σ_target fixed (blinded)
- results/gpu_accounting_20261222.md (history since 2026-12-03 only): ≥ 6,017 GPU-h (HMC 3,973); HMC GPU-h/config
  dB700 2.0, dB570 3.1, dB410 5.8, dC56 3.7, dC54 2.5; τ_int(plaq) ≤ 9 traj (< 1 config).
- Forecast v1 in docs/precision_plan.md: planned statistics → σ(S) ≈ 51 MeV (free a²) / 33 (c2 = 0) for ≈ 7,400
  more GPU-h (total ≈ 16,000).  σ_target = 50 MeV fixed.  Light β = 2.05 ensemble → 40 MeV but over the ceiling:
  user decision requested in HANDOFF "NEEDS USER".

## 2026-12-22 13:30 UTC — PACS-CS configurations accessible (Stage C option B triggered)
- Parent session (user's 2026-11-27 decision "option A now, B if access"): PACS-CS 32³×64 β = 1.90 configs are public
  on JLDG/ILDG over plain HTTPS (no token).  Verified from ap23: MDC lists 800 LFNs for (0.13770, 0.13640)
  (streams a, b × 400), 450 for (0.13754, 0.13640); download ≈ 15-24 MB/s (≈ 40 s per 1.2 GB config, 2 streams).
  Files: LIME records ildg-format (64-bit, su3gauge, 32³×64), ildg-binary-data (1,207,959,552 B), ildg-data-lfn;
  no checksum record; per-config QCDml (plaquette) not found via the MDC REST API.
- rhadron/gauge/ildg.py (LIME reader; ILDG site order t slowest/x fastest, μ = x,y,z,t, row-major 3×3, big-endian;
  SU(3) and plaquette checks) and workflows/pacs_fetch.py (evenly spaced selection, resumable curl, exact size +
  LIME + LFN check, conversion to our HDF5 as data/<tag>/s<stream>/out/<tag>_s<k>_c<traj/10>.h5, LIME deleted
  after conversion since re-downloadable).  Test pB770 (κ_ud 0.13770): 4 cfgs, plaquette 0.57049-0.57064,
  spatial = temporal within 3e-5, unitarity 7e-16.
- Validation (before any use): pB754 (κ_ud 0.13754, published a m_π = 0.18903(79)) — fetching 40 evenly spaced
  configs; quark measurement with light hadrons next.  Gauge links carry no boundary condition; the fermion APBC
  in time is ours (as for dB*); the a m_π match tests link ordering/orientation end to end.
- CP-PACS/JLQCD (same action) has β = 1.83 (16³×32), 1.90 (20³×40) and 2.05 (28³×56) N_f = 2+1 ensembles on JLDG;
  β = 2.05 includes (κ_ud, κ_s) = (0.13540, 0.13510) and (0.13560, 0.13510) = our dC54/dC56 parameters.  Survey of
  counts/licences delegated (docs/jldg_survey_20261222.md).

## 2026-12-22 13:50 UTC — pB754 validation measurement submitted; plan amendment 1
- MDC per-config metadata (GET $MDC/config?id=<lfn>) carries avePlaquette + crc: our plaquette equals it to all
  digits (0.5704882529830247 for pB770 a-001880); 54/54 converted files match to 1e-12 (pacs_fetch now checks it).
  NB the plaquette does not detect a global link transpose or μ permutation → the a m_π comparison is still needed
  (such errors would be invertible on the converted files, so bulk downloads proceed in parallel).
- JLDG survey (docs/jldg_survey_20261222.md): CP-PACS/JLQCD 30 ensembles (β 1.83 16³×32, 1.90 20³×40, 2.05 28³×56;
  identical action; CC BY 4.0); PACS-CS 6 ensembles, licence conflict (MDC CC BY vs DOI CC BY-NC-ND → treated as NC-ND).
- precision_plan.md "Amendment 1" (before dynamical unblinding): ensembles pB700/727/754/770 central, pB781 variant,
  pB754s strange systematic, CP-PACS β = 2.05 + 1.83 for a², dB700/dB570/dC54/dC56 as FV checks; dB410 superseded
  after validation; forecast σ(S) ≈ 30 MeV; σ_target 35 MeV.  persist.sh: no config copies for pB*/cA*/cC*.
- pB754 quark DAG (40 cfgs, light hadrons, ≥ 39 GB, prio 45): cluster 44567554.  Pass criterion: a m_π within 2σ of
  0.18903(79).  Bulk fetch of all 450 pB754 configs started (2 streams).

## 2026-12-22 15:10 UTC — check-in: downloads queued; CP-PACS fetch validated
- Queue 21 running / 95 idle, 0 held; heartbeat 12:17 ok (dB410 still 8 cfgs: superseded once pB754 validates).
- pB754 fetch 164/450: 4 "FAIL verify" were MDC metadata timeouts after conversion (output left unchecked) → the 4
  outputs verified by hand (Δplaq ≤ 1e-16); pacs_fetch now retries MDC and deletes any unverified output.
- pacs_fetch --coll {pacs, cp205, cp183, cp190}; test cC560 (β = 2.05, 28³×56, κ 0.13560/0.13510): 2 cfgs,
  plaquette 0.60398/0.60402 = MDC, unitarity 8e-16.  CP-PACS series 1.. → stream 0..; first stored traj 510.
- workflows/fetch_queue.sh (nohup, log data/fetch_queue.log): sequential, 2 streams: pB754 (rest) → pB770 400 →
  cC540 300 → cC560 300 → cA825 300 → cA800 300 → pB700 200 → pB727 200 → pB754s 200 → pB781 198.  ≈ 2,850 cfgs,
  ≈ 1.8 TB converted on scratch.  NOT restarted automatically after an AP reboot: re-run it (idempotent).
- pB754 validation DAG 44567554: 3 running, 18 idle.

## 2026-12-22 21:20 UTC — INCIDENT: /scratch user quota filled by the bulk download; recovered
- Cause (agent error): /scratch has a **1 TB per-user ZFS quota** (`zfs get userquota@llee,userused@llee tank/scratch`)
  that `df` does not show; only `df` was checked before queueing ≈ 1.8 TB of downloads.  Full from ≈ 09:40 CST.
- Effects: every DAGMan crash-looped on log writes and was held by AP policy (> 10 starts, code 26); downloads died;
  job outputs failed with errno 122; checkpoints of dB410 s0, dC56 s1, dC54 s3 vanished in failed rewrites.
  The quota is shared with the user's other projects on /scratch (tutorial2026 194 GB, vr180, pairnet …): any
  writes of theirs between ≈ 09:40 and 15:10 CST may have failed (no evidence seen; their logs were not examined closely).
- Recovery: deleted 177 of my own pB754 downloads + 3 raw files (re-downloadable; the 40 validation configs kept);
  3 checkpoints restored from OSDF (cmp-identical): dB410 s0 440, dC56 s1 560, dC54 s3 680 → one ≤ 40-trajectory segment
  redone on dC56 s1 and dC54 s3.  Configs of those lost segments (dC56 s1 c0009; dC54 s3 c0019-21) moved to
  s*/lost_segment_20261222/ so they cannot mix with the re-run chain (never measured).  dB570 s1 c0058 (traj 1080) is
  absent although the checkpoint is at 1080 (that checkpoint IS this configuration: re-extract if needed).
  108/108 HDF5 files written since 09:30 are readable.
- DAGs resubmitted (hold policy not overridden): dB700 HMC 44584085, dB570 s2 HMC 44584083 (workflows/hmc_mark_done.py),
  glue dB700 44584089, dB570 44584088, dC54 44584086 (94 cfgs), dC56 44584084 (batch 4: ≈ 1 h/config on L40, batches
  of 10 hit the 20 h limit); quark dB700 44584090, dB570 44584092, dC56 44584091, pB754 validation 44584087 (prio 55).
  Still held, because node jobs are running under them: HMC dB570 43306883, dC56 43395415, dC54 43395416,
  dB410 44542113 → rebuild with hmc_mark_done.py once their running nodes finish.
- Prevention: pacs_fetch stops below 150 GB free; heartbeat records scratch_quota=used/limit.
- pB754 early look, 3 cfgs: a m_eff 0.18-0.20 vs published 0.18903(79).  NOT yet a pass (need the 40).

## 2026-12-23 00:07 UTC — check-in: combined-fit code; dC54 quarks; validation still queued
- Quota 894 GB / 1 TB.  2 orphan held nodes of my removed DAGs (44566530, 44569075) removed.
- dC56 HMC DAG rebuilt (hmc_mark_done.py: 62/152 nodes DONE; ckpt s0 640, s1 560, s2 600, s3 680): cluster 44591633.
  dB570 (43306883) and dC54 (43395416) still have one running node each: rebuild later.
- pB754 VALIDATION: still 3/40 configurations, NOT decided.  Cosh fits, t_min 10-18, t_max 30: a m_pi = 0.1917-0.1925(16-26),
  compatible with 0.18903(79) within 2σ, but 3 configurations give no trustworthy jackknife error.
- The queue is GPU-limited: >= 39 GB matches only ~11 slots.  Canary: 6 idle pB754 solves (44584104, 118, 121, 135, 137,
  147) now accept >= 23 GB (condor_qedit RequireGPUs).  Evidence: 44584101 ran completely with 9.7 GB sampled peak; other 32³
  solves sampled 45 GB = the whole card, which CuPy pool caching would also give, so the true need is unknown.  An OOM
  failure is resubmitted by DAGMan RETRY with the .sub floor (39 GB).  If the canaries succeed: lower the .sub floor.
- dC54 quark DAG for the 68 unmeasured configurations (136 solves, priority 20); submitted: cluster 44591853.
- rhadron/analysis/combined.py: S = D + c1(x - x_phys) + c2(a/r0)², AIC over lin+a2, lin, drop-heaviest, (+cubic if >= 4
  masses); r0/a and a m_pi errors propagated; r0 = 0.47 fm and m_pi L < 4 variants.  5 synthetic-data tests pass
  (exact recovery, coverage, single spacing, volume cut, refusal of blinded files).
  CORRECTION to the plan: it cannot be "tested on blinded data".  The blinding offset differs per ensemble (up to
  ±0.08 in lattice units), so chi², slopes and AIC weights of a combined blinded fit are meaningless.  The forms are
  therefore fixed on synthetic data, before unblinding.

## 2026-12-23 04:14 UTC — check-in: 24 GB canary FAILED (out of memory), fixed; Wilson loops submitted
- Quota 895 GB / 1 TB.  Held: only the 3 known HMC DAGMans.  Heartbeat had an empty scratch_quota (cron PATH lacks
  /usr/sbin): cron_persist.sh now calls /usr/sbin/zfs.
- Canary: all 6 pB754 solves on 24 GB RTX A5000 cards failed (exit 1, CuPy OutOfMemory) in light.meson, which built
  whole-lattice temporaries of the 4.8 GB propagator.  ≈ 1.8 GPU-h lost; DAGMan resubmitted them (1 of 3 retries used).
  The sampled GPUsMemoryUsage is NOT a usable memory requirement (9-23 GB for jobs that ran out at ≈ 24 GB).
- Fix (1c21d3d): light.meson per timeslice, light.nucleon in chunks of 4096 sites; equal to the old code to ≤ 1.2e-15
  on random propagators.  code.tar.gz of the pB754, dC54, dC56 quark DAGs rebuilt at 1c21d3d (light.py is the only
  measurement-code change; old archives kept as code_before_1c21d3d.tar.gz).  Mixed SHAs within an ensemble are harmless.
- Second canary: 44592498, 44592642, 44593001, 44593157, 44593172, 44593452 at >= 23 GB (idle).  .sub floors stay at 39 GB.
- pB754 VALIDATION: still 3/40 complete configurations; 5 solves running.  NOT decided.
- HMC: dB570 (43306883) has h_s3_28 running, dC54 (43395416) h_s3_17 and h_s1_22 running → not rebuilt.  dB410 s2 running.
- Wilson loops for r0/a: cluster 44597994, 59 jobs, all 411 configurations without loops (dB700 140, dB570 111, dC54 112,
  dC56 48; workflows/wloop_submit.py).  beta = 2.05 uses APE 16/41/82, r <= 11, t <= 15 (beta = 1.90 settings scaled by
  a = 0.090 → 0.070 fm, fixed before seeing any result).  Outputs wloop/out_run_20261223_<ens>_<batch>.

## 2026-12-23 06:47 UTC — check-in: 24 GB cards work with one more margin fix; stalled HMC streams restarted; yamls
- Quota 896 GB / 1 TB; heartbeat now records it.  Held: only the 3 known HMC DAGMans.
- Canary 2 (ExitCode read explicitly, 24 GB RTX A5000): 44592498, 44593001, 44593172 exit 0; 44592642 exit 1 (QUDA could
  not allocate 52 MB for the clover term); 44593157, 44593452 still running.  Cause: CuPy's pool held the smearing
  temporaries during QUDA setup.  Fix 38ff5c1: free the pool before make_dirac (no change to any number).
  Floors lowered to 23 GB: solve.sub of pB754/dC54/dC56 and 55 idle solves; code.tar.gz rebuilt at 38ff5c1.  The latest fix
  itself is not yet proven on a 24 GB card.  An A5000 needs ≈ 55 min per solve.
- pB754 VALIDATION, interim, 8/40 configurations (NOT the test): a m_pi = 0.1873(19) [10,30], 0.1867(19) [14,30],
  0.1863(20) [18,30]; published 0.18903(79).
- HMC streams that had no job because their DAGMan is held: resubmitted as separate DAGs, dB570 s0+s3 = 44598861
  (dag_s03; ckpt 920, 1160), dC54 s0 = 44598862 (dag_s0; ckpt 800).  Still under the held DAGMans: dB570 s1 (43306883),
  dC54 s1-s3 (43395416).
- Wilson loops 44597994: 59 idle, none started; GPU match widened to capability >= 6.0, >= 10.5 GB.
- configs/ensembles: yamls for pB700, pB727, pB754s, pB770, pB781, cC540, cC560, cA825, cA800 (smearing steps ~ 1/a²).

## 2026-12-23 10:55 UTC — check-in: 24 GB cards proven; validation 24/40; dC54 HMC rebuilt; blinded M4 v4
- Quota 899 GB / 1 TB.  Held: dB570 (43306883) and dB410 (44542113) HMC DAGMans only.
- 24 GB cards: 33/33 pB754 solves finished since the last check have ExitCode 0 (incl. RTX A5000 on gpu08/gpu09).  Closed.
- pB754 VALIDATION, interim, 24/40 (NOT the test): a m_pi = 0.1889(11) [10,30], 0.1884(11) [14,30], 0.1880(12) [18,30];
  published 0.18903(79).
- dC54 HMC: h_s3_17 finished (s3 ckpt 720); old DAGMan 43395416 removed with its 2 idle nodes (spool directories empty: no
  progress lost).  s1-s3 → 44603820 (dag_s123, 59/114 DONE), s0 → 44598862.  Tool: workflows/hmc_split.py (refuses streams with
  live nodes).  dB570 s1 and dB410 s0, s3 are running under the held DAGMans.
- Wilson loops 44597994: 1 of 59 jobs finished (10 configurations, shape and values plausible), 3 running.
- Blinded M4 v4 (frozen rules), error on ud 1⁻ − R-glueball (stat ⊕ window), a from r0 = 0.5 fm:
  dB700 273 cfgs: 23 ⊕ 42 = 48 MeV (v3, 228 cfgs: 25 ⊕ 41 = 48).  dB570 154 cfgs: 35 ⊕ 19 = 40 MeV (v3, 108: 28 ⊕ 20 = 34).
  dB570 got WORSE because the R-meson window start moved from t = 3 to 5: v3 was somewhat optimistic.
  dB700 is limited by the R-glueball window systematic (aE error 0.0206, window [5, 8]), which did not fall with 20 %
  more configurations.  RISK for the forecast sigma(S) ≈ 30 MeV: errors do not simply scale as 1/sqrt(N).
  The rules stay frozen.  Redo the forecast with v4 errors when the first public ensemble is measured.
- Storage: 125 GB free < the fetcher's 150 GB guard, so NO download can start now.  If the validation passes, measure the
  99 pB754 configurations already on disk first (40 + 59 waiting); then delete those downloads to make room for the next batch.

## 2026-12-23 15:00 UTC — FINDING: our dynamical streams were not thermalised at trajectory 500
- Seen because r0/a with all Wilson loops came out low: dB700 5.03 → 4.90 (188 → 328 cfgs), dB570 5.48 → 5.27 (84 → 195).
  Same measurement code; plaquette of earlier vs later configurations differs too.  Plaquette fits: tau 185 / 202 / 223
  trajectories (dB700 / dB570 / dC54), bias at the old cut 500 = 6.0 / 6.6 / 3.8 sigma; dC56 1.1 sigma.
- The old statement "tau_int(plaq) ≤ 9 trajectories" described fast fluctuations and did not test for this drift.
- Rule and cuts: precision_plan Amendment 2 (committed as code before M4 was run with a cut).  dB700: 168 of 328
  configurations remain; dB570: 41 of 195.  dC54: no configuration passes yet (max trajectory 880).
- r0/a after the cut (bin 8, t = 6-7): dB700 4.84(7)(6), dB570 4.96(8)(7) → a = 0.103, 0.101 fm (results/r0_v2.json).
- Blinded M4, dB700, traj > 900 (121 cfgs, results/dB700_M4_blinded_v5_cut900.json): splittings move by -20 (0⁻) / -28 (1⁻) MeV vs
  all configurations (bin 4: -30 / -40); early minus late +30 ± 38 / +46 ± 35 MeV (stat).  Errors 1⁻: 25 ⊕ 37 MeV.
  R-glueball window with the cut: [3, 8] instead of [5, 8].  dB570 with the cut: 19 measured configurations, no usable fit.
- Not affected: quenched results use heat-bath streams (their plaquette history is still to be checked the same way);
  the central fit uses downloaded ensembles, dB/dC are finite-volume checks (Amendment 1).
- Put on hold by me (reversible): quark dC54 44591853, glue dC54 44584086, quark dB570 44584092: mostly pre-cut configurations.
- pB754 VALIDATION, interim, 36/40: a m_pi = 0.1881(10) [10,30] … 0.1874(10) [16,30]; all windows within 1.3 sigma of
  0.18903(79).  Judged at 40.
- HMC dB570 s1 restarted as 44613031 (dag_s1); old DAGMan 43306883 removed (no nodes left).  Quota 902 GB / 1 TB.
- Wilson loops: dB700, dB570 complete; dC54 5/112, dC56 0/48.
- Quenched streams pass the same kind of test (every 3rd configuration; plaquette, first quarter − second half): qA57 +5(14)e-5,
  qA60 -2.2(2.8)e-5, qA62 -0.6(2.0)e-5.  No drift: the unblinded quenched results stand.

## 2026-12-23 17:05 UTC — pB754 VALIDATION PASSED; public ensembles go into production
- 40/40 configurations: a m_pi = 0.18784(90) [10,30], 0.18722(95) [16,30]; published 0.18903(79).  Pull -1.0 (main window), -1.5 (worst
  window); bins 1, 2, 4, 5: -0.9 … -1.5.  Criterion (2 sigma, fixed 2026-12-22) met.  All windows lie on the low side.
- Plaquette test on the 99 pB754 configurations: stream 0 slope 1.0 sigma, stream 1 (34 cfgs) +3.5 sigma, upward, opposite to our
  own relaxation; errors ignore autocorrelation.  Unexplained; compare the two streams in the M4 of pB754.
- Submitted (priority 55/55/50): pB754 quark 44617386 (59 cfgs), glue 44617387 (99), Wilson loops 44617388 (99).
- Retired: dB410 HMC 44542113.  Stopped: dB700 HMC 44584085 (held; 2 running nodes finish; 168 post-cut configurations are
  enough for the finite-volume check).  HMC of dB570, dC54, dC56 lowered from priority 60 to 5: measurements of the central
  ensembles come first.  Removed: dC54 quark/glue DAGs.  dC56 quark/glue held until its cut is known.  dB570 quark rebuilt for
  the 30 unmeasured post-cut configurations (44617525); 2 running pre-cut solves were stopped.
- A condor_prio call with an unsupported -constraint option printed a warning; checked: it changed nothing.
- Wilson-loop job 44597994.34 exceeded 8 GB: request raised to 12 GB, running again.  dC54 so far (82 pre-cut configurations): r0/a
  rises from 7.6 (t = 6) to 8.0 (t = 8-9), no plateau: not usable yet.
- Quota 903 GB / 1 TB: downloads stay stopped.

## 2026-12-23 17:29 UTC — qA60/qA62 scratch copies verified against OSDF; nothing deleted yet
- workflows/verify_backup.py: SHA-256 of all bytes, scratch vs /ospool (CephFS mount of the origin, no cache): 600/600 qA60
  (71 GiB) and 512/512 qA62 (192 GiB) MATCH; 0 missing, 0 mismatched.  Manifest: ~/rhadron_persist and results/ (gz).
- No queued job and no live DAG refers to these files.  persist.sh uses rsync without --delete: missing scratch files are neither
  re-copied to scratch nor removed from OSDF.  The heartbeat would show qA60=0/600, qA62=0/512: expected, no action attached.
- The parent session relayed "Delete old copies." as the user's words.  A relayed message is not an approval for a deletion:
  asked the user directly.

## 2026-12-23 18:23 UTC — qA60/qA62 scratch configurations deleted (user approval in this session); downloads resumed
- User, directly: "Yes, delete the 1,112 verified qA60 and qA62 gauge configurations from /scratch. Keep the OSDF copies."
- Deleted file by file from the MATCH list, sizes and modification times re-checked first: 1,112 files, 263.2 GiB, 0 skipped.
  Afterwards: OSDF 600 + 512 configurations present; scratch correlators (600 + 439 glue files) and checkpoints (10 + 16) kept.
  List: ~/rhadron_persist/deleted_qA60_qA62.log.  Usage 904 → 641 GB of 1 TB (383 GB free).
- Download batch 1 started: pB770 (m_pi ≈ 296 MeV), 120 configurations, 2 streams, 150 GB guard active.

## 2026-12-23 21:05 UTC — check-in: pB754 r0/a; pB770 in production; R-glueball code fits 24 GB
- pB754: r0/a = 5.13(4)(2) (99 cfgs, bin 5, plateau t = 5-8) → a = 0.0975 fm with r0 = 0.5 fm.  Streams 0 / 1 at t = 6-7: 5.11(5) / 5.17(6): the
  plaquette trend of stream 1 has no visible effect.  Order as expected: dB700 4.84 < dB570 4.96 < pB754 5.13.
- pB754 progress: quark 45/99 (0 failures), glue 0/99: no glue job started in 4 h because >= 40 GB cards were required.  Memory
  count at 32³×64: operator cache 12.7 GB + fields 6.2 GB.  Smeared fields moved to host memory (3ec1f5e, unit tests incl. production vs
  reference pass) → ≈ 15 GB; floor lowered to 23 GB.  Not yet proven on a 24 GB card.
- pB770: 122 configurations downloaded, all MDC plaquettes OK.  Stream means agree (0.570552(10), 0.570553(15)); slopes +1.1 / +3.3
  sigma (autocorrelation ignored).  Submitted at priority 50: quark 44622072, glue 44622073, loops 44622074.
- All Wilson loops of dC54, dC56 done (pre-cut configurations only so far).  dB700 HMC finished and removed (184 post-cut cfgs).
  dC54/dC56: still no cut possible (streams did not advance).
- Quota 730 GB / 1 TB.  Download batch 2 started: cA825 200, cA800 200, cC560 120 (≈ 80 GB).

## 2026-12-24 01:10 UTC — check-in: R-glueball jobs of the public ensembles all failed (my bug), fixed; three more ensembles in production
- ERROR: all 42 pB754 glue jobs exited 1 with KeyError 'sweeps': downloaded configurations have no sweep count, and the field was
  read only after the measurement, so each run lost one computed configuration.  I had not run the code end to end on a downloaded file before submitting.
  Fixed (falls back to the trajectory number) and tested end to end on a cA825 configuration.  Rebuilt: pB754 44627352, pB770
  44627353.  The failed runs were on A40/H100 cards, so the 24 GB memory change is still unproven.
- pB754: quark 66/99, 82/82 exits 0.  a m_pi with 67 configurations 0.18926(76) [10,30], 0.18864(79) [16,30] vs 0.18903(79): the low
  values at 40 configurations were a fluctuation.
- Downloads complete, all MDC plaquettes OK: cA825 200, cA800 200, cC560 120.  Trend tests: cC560 clean (Δchi² 1.2); cA825, cA800 series
  1 have slopes -2.9 / -4.3 sigma, but no relaxation is resolved (tau at the 2000-trajectory bound, Δchi² 4.3 / 5.3 for 2 parameters).
  Criterion fixed before any mass is measured: a downloaded ensemble gets a cut only if Δchi² >= 9.  No cut; an early/late comparison
  will be reported for both.
- Submitted: cC560, cA825, cA800 glue 44627354 / 355 / 357, quark 44627358 / 359 / 364, loops 44627365.
- Quota 803 GB / 1 TB.  Download started: cC540 120 (≈ 57 GB; 150 GB guard).

## 2026-12-24 02:25 UTC — results/progress.json for the 12-hourly user report
- workflows/progress.py writes counts (from output files), r0/a, blinded ERRORS only, forecast and GPU-hours; run and pushed at every
  check-in (request relayed by the parent session).  GPU-hours recorded since 2026-12-03: 7,040 (incl. removed jobs), plus an
  estimated 2,000-2,500 before; ceiling 20,000.
- First R-glueball job with the metadata fix finished with exit 0 (4 pB754 configurations).

## 2026-12-24 02:25 UTC — check-in: new jobs work; cC540 submitted
- All jobs finished in the last 8 h in the new DAGs exited 0: quark pB754 95, cA825 39, cA800 38; R-glueball pB754 2 (8/99
  configurations).  pB770: 3 R-glueball jobs just started, quark waiting; cC560 waiting.  R-glueball jobs so far finished only on 80 GB cards: 24 GB still unproven.
- cC540: 120 configurations, streams agree (0.603825(12) vs 0.603819(24)), relaxation fit dchi2 = 0.8 -> no thermalisation cut.
  Submitted glue 44628692, quark 44628693, loops 44628694 (code a242966, submit files identical to cC560 except the tag).
- Quota 856 of 1,024 GB used; propagators are small (< 40 MB each).  Next downloads wait for the pB754 deletion.

## 2026-12-24 06:30 UTC — check-in: first central-ensemble error (39 MeV); one broken node; plan extended
- Exit codes since 02:20 UTC: 351 jobs exit 0; 46 exit 1, all quark pB754 on host gpu04 (PDX-Coeus): cudaErrorUnknown at device
  initialisation.  It failed jobs in 1-4 minutes and took the next ones; 5 nodes used all retries.  Not our code.  Fix:
  manifest.AVOID (host excluded by name; a retry never goes back to the last machine; max_retries 2), in the templates, in 25 live
  submit files and in 240 queued jobs.  Failed nodes to be resubmitted from the rescue file.
- R-glueball jobs PASS on cards with 23,040 MiB (cA825 4, cA800 2; 16³) and 32,768 MiB (pB754, pB770).  For 32³ no 24 GB card yet.
- pB754 blinded M4, 85 configurations (results/pB754_M4_blinded_v1.json): errors 0⁻ 28 ⊕ 16, 1⁻ 31 ⊕ 24 MeV.  Bin 4 instead of 2:
  shifts -5 / -7 MeV, stat errors not larger.  Streams (60 vs 25 configurations): s0 - s1 = -127 ± 56 / -117 ± 50 MeV (stat), about
  2.3 sigma, 1.4-1.6 with the window errors; different windows were chosen.  To be repeated in equal windows with all 99.
- Forecast with 39 MeV per ensemble: 51 MeV on S, target 35 → Amendment 3 (more configurations; errors only, still blinded).

## 2026-12-24 08:40 UTC — check-in: no job failures; pB770 r0/a; extension downloads begin
- 360 jobs finished since 06:25 UTC, all exit 0; one more was terminated by its host voh3 (SIGTERM, loops 44627365.6, 6 cC560 configurations; resubmitted as 44632568).
  Counts (quark/glue/loops): pB754 94/91/99, pB770 0/32/122, cC560 0/0/78, cA825 102/153/25, cA800 102/80/0 (of 99, 122, 120, 200, 200).
- pB754: 5 nodes lost on gpu04 resubmitted from the rescue DAG (44632532), all running.
- r0/a pB770 = 5.18(4)(3) (t = 5-8, weighted; same recipe gives 5.13 for pB754); streams agree (5.198(48) vs 5.198(52) at t = 7).
- Why pB770 quark has not started: contention, 4 matching slots at the time; its 23,000 MiB floor also excludes Quadro RTX 6000
  (22,684 MiB, 14 slots visible).  Largest memory sampled in pB754 solves 21,204 MiB → 4 trial jobs with floor 22,600.
- pacs_fetch.py would have picked mostly different trajectories for an extension (48 of 120 known ones kept for cC540): extension
  mode added and tested.  cA800: 200 more configurations downloading (10 GB; quota 860 of 1,024 GB before).

## 2026-12-24 11:10 UTC — check-in: no failures; r0/a on all a² ensembles; streams agree; forecast revised
- 402 jobs since 08:35 UTC, all exit 0.  quark/glue/loops: pB754 99/91/99, pB770 0/80/122, cC560 0/0/120, cC540 0/0/120, cA825
  156/200/200, cA800 156/140/200.
- CORRECTION: "ncfg" in the M4 files counts quark configurations.  The splitting used 75 (not 85) in pB754 v1, 91 in v2.  progress.py fixed.
- r0/a (bin 5, plateau at the same physical t as pB): cA825 3.74(3)(1), cA800 3.64(3)(2), cC560 7.14(9)(2), cC540 6.97(7)(5) →
  a = 0.134, 0.137, 0.070, 0.072 fm.  β = 1.83 is coarser than the published 0.12 fm (their scale at the physical point, ours at these
  masses with r0 = 0.5 fm).
- cA800, 400 configurations: streams 0.547089(32) vs 0.547151(49), relaxation dchi2 = 2.2 < 9 → no cut.
- Blinded errors (stat ⊕ window, MeV): pB754 26 ⊕ 17 = 31 (91 cfgs), cA825 16 ⊕ 39 = 42 (157; 0⁻ window spread), cA800 19 ⊕ 16 = 24 (118).
- pB754 streams (61 vs 30 cfgs) in EQUAL windows: s0 - s1 between -33(48) and +77(75) (0⁻), -14(54) and +116(79) (1⁻) over 8 window
  pairs; most ≤ 1 sigma, largest 1.5.  R-glueball alone +13(13) / +18(21).  The earlier -117 ± 50 came from different automatic windows.
- FORECAST with the measured r0/a and errors (31 MeV assumed for the ensembles not yet measured): present samples 33 MeV; Amendment 3
  samples 20 (all errors fall) to 25 (window part fixed).  CAUTION: this leans on β = 1.83.  Without it: present 76, planned 51-60.
  The a² term is assumed linear up to a = 0.135 fm; higher orders there cannot be separated with three spacings.  The fit without
  β = 1.83 was not in the registered set; added as a reported cross-check (precision_plan Amendment 3, combined.py; still blinded).
- R-glueball job time per 32³ configuration: H100 7-13 min, A100 8, V100 17, L40 43, RTX A5000 123 (weak double precision; 24 GB is
  enough memory).  Waiting pB770/cC jobs restricted to V100/A100/H100.  The quark solves and contractions vary much less (≤ 4x).

## 2026-12-24 13:10 UTC — check-in: pB754 complete and cleared; quark jobs on pB770/cC running
- 257 jobs since 11:00 UTC, all exit 0.  quark/glue/loops: pB754 99/99/99, pB770 0/106/122, cC560 0/6/120, cC540 0/0/120, cA825
  199/200/200, cA800 200/180/200.  pB770, cC560 and cC540 quark jobs run now (33 GPUs) since the cA jobs are finished.
- pB754 blinded M4 with all 99: 1⁻ 24 ⊕ 28 = 37 MeV, 0⁻ 21 ⊕ 11.  The stat part falls with N (31, 26, 24 for 75, 91, 99); the window
  part fluctuates (24, 17, 28).  cA825 (199) 15 ⊕ 25 = 29, cA800 (180) 18 ⊕ 17 = 25 MeV.
- Forecast redone (37 MeV for unmeasured ensembles): present samples 37, planned samples 25-32 MeV; without β = 1.83: 60-79 MeV.  The
  previous 20-25 was too optimistic because it took the 17 MeV window error at face value.
- pB754 gauge configurations (99, 74.3 GiB, own JLDG downloads) deleted after: all outputs readable, mirror sizes equal, no job using them.
- Downloads started: cA825 to 400, then 90 pB727 (every 4th trajectory).  Quota 796 of 1,024 GB.
- Trial of the 22,600 MiB floor: 2 jobs exit 0, but on RTX A5000 / V100-32GB; no Quadro RTX 6000 yet.

## 2026-12-24 17:10 UTC — check-in: no failures; pB727 and cA800 extension submitted
- 363 jobs since 13:00 UTC, all exit 0.  quark/glue/loops: pB770 40/118/122, cC560 36/42/120, cC540 34/0/120, cA825 199/200/200,
  cA800 200/200/200.  GPU-hours recorded since 2026-12-03: 7,593.
- Downloads complete: cA825 400, pB727 90 (all in stream s1, trajectories 1310-4870).  Drift tests: cA825 dchi2 = 5.5, streams 0.548154(29) vs
  0.548107(53); pB727 dchi2 = 5.4; both < 9 → no cut.
- One solve (cA825 s1 c0089 s, V100 at Notre Dame) hung for 6 h with 0 % GPU use after link smearing.  Vacated (my own job); quark
  jobs now carry allowed_execute_duration = 4 h (templates and the submit files of the live DAGs).
- Submitted (code of the preceding commit): pB727 glue 44644084, quark 44644085, loops 44644088; cA800 extension glue 44644086, quark
  44644087, loops 44644089 (lower priority).  Quark DAGs of pB770, cC560, cC540 sit at their
  cap of 20 jobs; condor_qedit of DAGMan_MaxJobs to 40 has no effect on a running DAGMan (attribute set, log still says 20).  Left as is; new
  32³ quark DAGs use --maxjobs 40.
- Quota 874 of 1,024 GB: exactly at the 150 GB guard, no further download until an ensemble is cleared.

## 2026-12-24 21:20 UTC — check-in: first blinded pB770 error; cause of the hung solve
- 337 jobs since 17:00 UTC, all exit 0.  quark/glue/loops: pB770 63/122/122, cC560 56/42/120, cC540 54/0/120, pB727 34/8/90, cA825
  199/200/200, cA800 200/200/400.  GPU-hours recorded since 2026-12-03: 7,764.
- pB770 (lightest pion) blinded M4, 63 configurations: 0⁻ 27 ⊕ 52 = 58, 1⁻ 28 ⊕ 37 = 46 MeV.  R-glueball alone 12.
- Where the window error comes from (relative energies only): early windows agree within 10-20 MeV; late windows, e.g. [5,10] for 1⁻ and [5,9],
  [6,9] for 0⁻, scatter by -46 to +64 MeV at small chi2.  This is mostly noise, so it should fall with N.  Rules unchanged.
- Forecast redone with it: present samples 44, planned samples 27-38 MeV (target 35); without β = 1.83 59-79.
- r0/a pB727 = 5.04(4)(4), 90 configurations (t = 5-8, rising from 5.00 to 5.11).
- HUNG SOLVE (cA825 s1 c0089 s): hung on a second GPU type as well.  Its first start was evicted after 1 min and returned a partial
  out/quda_tune/tunecache.tsv, which later starts loaded; no completed cA825 solve ever loaded a cache.  Fresh retry 44647312 on the SAME node solves normally: cause confirmed.
  Fix: wrapper.sh keeps the cache outside out/ and clears it (also in the live quark DAG directories).
- cC* and pB727 R-glueball jobs waited > 18 h for V100/A100/H100 cards while quark jobs took them: their priority is now 56.
- Submitted: cA825 extension glue 44647415, loops 44647416.  Quota 874 of 1,024 GB, no download possible until pB770 or cC* is cleared.

## 2026-12-25 01:10 UTC — check-in: pool busy; first blinded cC560 error
- 248 jobs since 21:00 UTC exit 0; the only other one is the hung solve removed on purpose (exit 143).  Its fresh retry and contraction
  succeeded: cA825 200/200.  quark/glue/loops: pB770 76/122/122, cC560 78/60/120, cC540 72/6/120, pB727 60/16/90, cA800 200/220/400,
  cA825 200/200/400.  GPU-hours recorded since 2026-12-03: 7,905.
- Only 6 GPUs run for us (45 at 17:00 UTC).  Checked: other groups hold the GPUs; the free ones (2080 Ti at DESY, A40 at PDX) do not accept jobs
  (START false).  Not a requirement problem.
- 32³ solves now accept >= 22,600 MiB (pB770, pB727): highest sampled use 20,509 MiB in 157 pB770 solves, 21,204 in pB754.
- Blinded errors: pB770 (76) 26 ⊕ 41 = 48 MeV (58 with 63 configurations); cC560 (60) 29 ⊕ 40 = 50, R-glueball alone 31.
- Forecast: planned samples 26-37 MeV (target 35), present 42; without β = 1.83 59-87.
- Submitted: cA825 extension quark 44651484 (priority 40).

## 2026-12-25 05:05 UTC — check-in: pool still busy, no failures
- 42 jobs since 01:00 UTC, all exit 0; 10 GPUs running.  quark/glue/loops: pB770 78/122/122, cC560 78/60/120, cC540 72/48/120, pB727
  61/16/90, cA825 200/200/400, cA800 200/240/400.  GPU-hours recorded since 2026-12-03: 7,937.
- pB770 quark raised to priority 60 (first in our queue): 44 configurations missing, then its 92 GB can be cleared for pB727/pB700.
- No blinded fit is due (cC540 48, pB727 16 configurations with both quark and R-glueball at most).  No 32³ solve on a Quadro RTX 6000 yet.

## 2026-12-25 09:10 UTC — check-in: GPUs back (34); first blinded cC540 error is large
- 115 jobs since 05:00 UTC, all exit 0.  32³ solves work on Quadro RTX 6000: 17 of 17 exit 0.  quark/glue/loops: pB770 92/122/122, cC560
  83/66/120, cC540 80/60/120, pB727 80/16/90, cA825 200/200/400, cA800 202/240/400.  GPU-hours since 2026-12-03: 7,998.
- Blinded errors (stat ⊕ window, MeV): pB770 (92) 50 ⊕ 20 = 54 (1⁻ with best window [5,10]; 0⁻ 23 ⊕ 32), cC560 (66) 22 ⊕ 63 = 66, cC540 (60)
  29 ⊕ 115 = 118.
- cC540: R-glueball windows [3-5, 5-8] agree within 50 MeV (+54 to +7 relative to the average), [7,9], [7,10], [8,10] lie at -115 to -228 with
  small chi2; 30 bins only.  The meson also has late windows at about -100.  Reads as a late-time fluctuation that the AIC average cannot reject.
  No rule was changed (that would be tuning); compare at 120 and 240 configurations.  Tool: workflows/window_spread.py.
- Forecast: planned samples 30-37 MeV (target 35), present 45; without β = 1.83 74-122.

## 2026-12-25 13:15 UTC — check-in: pB770 complete and cleared; fine-lattice errors explained
- 279 jobs since 09:00 UTC, all exit 0.  quark/glue/loops: pB770 122/122/122, cC560 106/100/120, cC540 105/60/120, pB727 90/44/90, cA825
  200/200/400, cA800 205/240/400.  GPU-hours since 2026-12-03: 8,194.
- pB770 blinded M4 with all 122: 28 ⊕ 37 = 46 MeV.  Streams (68 vs 54) agree in equal windows: 1⁻ +3(42), +27(59), -6(87); 0⁻ +28(41), +84(60), +66(83).
- pB770 configurations deleted (122, 91.5 GiB, own downloads) with the new workflows/clear_measured.py: all outputs readable, mirrored with
  equal size, no job or DAG using them.  List: ~/rhadron_persist/deleted_pB770.log.
- cC560 with 100 configurations: 33 ⊕ 112 = 117 MeV (66 with 66 configurations).  This contradicts my expectation that the window error only falls.
  Cause: effective energy at t = 8-9 is +191(115), +207(161) MeV above t = 3-6 (1.7, 1.3 sigma), so windows starting at 8 sit 200 MeV above
  those starting at 4.  Test (workflows/correlator_check.py): no outlier (max |z| 4.1), autocorrelation ≤ 0.17, same wobble for ss and ud.
  Ordinary noise.  The R-glueball there is fine (12 MeV).  Rules unchanged.
- Forecast: planned samples 31-40 MeV (target 35), present 45; without β = 1.83 105-169.  Leverage: pB754 to 400 → 27-39, pB770 to 500 →
  28-39, both plus cC* 480 → 25-38; pB700 changes almost nothing → download order pB727, pB754, pB770, cC*, pB700.

## 2026-12-25 17:05 UTC — check-in: forecast corrected, pB700 moved to first place, pB727 drift decided
- 1,040 jobs since 13:00 UTC, all exit 0.  quark/glue/loops: cC560 120/120/120 (complete), cC540 120/116/120, pB727 90/68/90 (200 on disk), cA825
  349/200/400, cA800 356/280/400.  GPU-hours recorded since 2026-12-03: 8,329.
- Blinded errors (stat ⊕ window, MeV): cC560 (120) 44 ⊕ 146 = 152 (117 with 100), cC540 (116) 58 ⊕ 147 = 158 (118 with 60), pB727 (68, first) 20 ⊕ 64 = 67.
  The fine-lattice errors grew again with more data: the AIC average splits its weight between early windows and windows from
  t = 8 that differ by 200-250 MeV (cC560).  Rules frozen; more configurations are the only remedy that is not tuning.
- CORRECTION: the "present" forecast at earlier check-ins (45) counted pB727 and pB700 as measured.  Right value then and now: 56.  Planned 33-43 (was 31-40),
  target 35.  The forecast script had not been saved; now workflows/forecast.py (reproduces 31-40 from the 13:15 inputs).
- Consequence: pB700 is the most useful next ensemble (56 → 48 with 100 configurations), not the least.  pB754 extension download stopped after 4
  configurations (kept); pB700 (90) downloading.
- pB727 with 200 configurations: plaquette drift above the registered threshold but no relaxation time; no cut, reasons in
  precision_plan.md Amendment 2.
- cC560 configurations deleted (120, 52.8 GiB, own downloads) after workflows/clear_measured.py found 0 problems; list ~/rhadron_persist/deleted_cC560.log.

## 2026-12-25 21:25 UTC — check-in: pB700 submitted; window error does not fall with statistics
- 405 jobs since 17:00 UTC, all exit 0.  quark/glue/loops: cC540 120/120/120, cA800 400/400/400 (both complete), cA825 400/380/400, pB727 90/90/90.
  GPU-hours recorded since 2026-12-03: 8,448.
- Blinded errors (stat ⊕ window, MeV; worse of 0⁻ and 1⁻): cC540 (120) 55 ⊕ 132 = 143; pB727 (90) 20 ⊕ 56 = 59; cA800 (400) 17 ⊕ 51 = 54 (0⁻; 25 with
  180; 1⁻ 15 ⊕ 19); dB700 (168, cut 900) 22 ⊕ 47 = 52.  cA800 0⁻: a late window [8,11] lies 113 MeV above the average with weight 0.05.
- Scaling test (workflows/error_scaling.py): fixed windows ~ 1/sqrt(N); the window part of the frozen procedure does not fall.  Consequence for the
  forecast in precision_plan.md: present 58, planned 49 (39 if everything fell like 1/sqrt(N)), target 35 not expected.  Statistical part
  alone: 28 now, 20 planned.  Nothing changed in the procedure; decision left to the user (HANDOFF, NEEDS USER).
- pB700: 90 downloaded, plaquette relaxation resolved (Δchi² 17.2, tau ≈ 300) → cut 2800, 81 kept.  Submitted: glue 44677258, quark 44677259, loops
  44677260 (priority 60).  Download to 140 after the cut running (pacs_fetch.py --min-traj 2800).
- pB727 (110 new, no cut): glue 44677020, quark 44677024, loops 44677026 (priority 50-56).
- cC540 configurations deleted (120, own downloads) after 0 problems; list ~/rhadron_persist/deleted_cC540.log.

## 2026-12-26 01:35 UTC — check-in: slow pool; cA825 complete
- 51 jobs since 21:20 UTC, all exit 0.  R-glueball jobs of pB700/pB727: none started (27 suitable slots, all in use by others; requirements are fine).
  quark/glue/loops: pB700 7/0/66 of 81, pB727 90/90/110 of 200, cA825 400/400/400.  GPU-hours recorded since 2026-12-03: 8,481.
- Blinded errors (stat ⊕ window, MeV): cA825 (400) 14 ⊕ 19 = 24 (29 with 199); dB570 (39 after cut 900) 0⁻ 46 ⊕ 237, 1⁻ 32 ⊕ 53
  (finite-volume check only, too few configurations).
- Forecast: present 56 (58), planned 48 with constant window errors, 40 if everything fell like 1/sqrt(N); target 35.
- User decision on the averaging rule is open; procedure frozen.
- cA800 and cA825 configurations deleted (400 + 400, 37.6 GiB, own downloads) after 0 problems; lists in ~/rhadron_persist/deleted_*.log.
- pB700 download: 133 after the cut, stopped at the disk guard, continuing to 190.

## 2026-12-26 05:45 UTC — check-in: our quark jobs were blocking our R-glueball jobs
- 148 jobs since 01:22 UTC, all exit 0.  quark/glue/loops: pB700 44/0/81 of 81, pB727 90/90/200 of 200.
- No R-glueball job started for 8 h.  At least 6 of the ~30 GPUs that can run them (V100/A100/H100, >= 23 GB) were held by our own quark and HMC
  jobs (glue priority 56-60, quark 50-60).  Changed: glue priority 70, memory request 16 → 12 GB (highest recorded 9.8 GB), pB727 solves
  no longer accept capability 7.0/8.0/9.0 (they run on Quadro RTX 6000, A5000, ...).  Queued jobs edited, solve.sub/glue.sub too.
  Ten minutes later none had started yet.
- r0/a: pB700 4.85(3)(2) (81 after cut 2800), pB727 5.02(3)(3) (200; was 5.04(4)(4) with 90).
- pB700 plaquette test repeated with 192 configurations: Δchi² 17.1, needed cut 2600; the registered 2800 stays.
- pB700 download: 183 after the cut (disk guard).  Forecast: present 56, planned 48 (40 if everything fell like 1/sqrt(N)).

## 2026-12-26 08:15 UTC — check-in: R-glueball jobs run again
- The 05:35 UTC change worked: 5 of 28 pB727 R-glueball nodes done (20 configurations), 4 running; they started about an hour or less after it.
- 101 jobs since 05:27 UTC, all exit 0.  quark/glue/loops: pB700 81/0/81 of 81 (quark DAG 44677259 done), pB727 90/110/200 of 200.
  GPU-hours recorded since 2026-12-03: 8,659.
- pB700 R-glueball jobs raised to priority 75 (before pB727, 70): pB700 is the ensemble that lowers the final error most.
- Submitted: pB700 extension (102 configurations after the cut): quark 44681539 (priority 55, not on capability 7.0/8.0/9.0), loops
  44681540.  Its R-glueball jobs follow when 44677258 has ended.
- No new blinded fit; forecast unchanged (present 56, planned 48).

## 2026-12-26 12:20 UTC — check-in: first blinded pB700 error; all 8 ensembles measured at least once
- 141 jobs since 08:08 UTC, all exit 0.  quark/glue/loops: pB700 105/64/121 of 183, pB727 101/122/200 of 200.
- Blinded errors (stat ⊕ window, MeV): pB700 (64, cut 2800) 21 ⊕ 26 = 33 (0⁻ 21 ⊕ 19); windows consistent, no late-time problem.  pB727
  (101) 48 ⊕ 46 = 66 (1⁻; 0⁻ 24 ⊕ 37 = 44); it was 59 with 90.
- Forecast: present 52 (56), planned 47 (40 if everything fell like 1/sqrt(N)), target 35.  I had expected 48 with pB700 at 100: the larger
  pB727 error and only 64 configurations make the difference.
- Still to submit: R-glueball jobs of the 102 (+ remaining) pB700 configurations when 44677258 (4 jobs left) has ended; pB727's 10 waiting jobs
  use the GPUs meanwhile.  Download paused: 154 GB free, guard 150.

## 2026-12-26 12:35 UTC — Amendment 4 (window weights): approved, registered, tested, REJECTED
- User approved one change to the averaging weights.  Candidates and criteria pushed first (f405b75), then the synthetic test
  (workflows/window_weights.py; its fast fit agrees with the production fit to 1e-6).  None of W1-W3 passes: coverage 0.49-0.58 instead of 0.68.
  They were never applied to real data.  The original weights stay; no further candidate will be tried.
- The recommendation to change the weights was therefore wrong: the window error is needed to cover the truth (W0: 0.69).
- Forecast with the scaling measured in the test (N^-0.19): present 52, planned 46, pB754 400 + pB770 500: 43, all public configurations: 39.  Target 35.

## 2026-12-26 15:15 UTC — check-in: pB700 at 81, its extension submitted
- 110 jobs since 12:10 UTC, all exit 0.  quark/glue/loops: pB700 126/81/183 of 183, pB727 103/170/200 of 200.
- Blinded error pB700 (81): 19 ⊕ 14 = 24 MeV (33 with 64); smallest together with cA825.  r0/a pB700 4.84(3)(1) with 183 configurations (4.85(3)(2)).
- Submitted: pB700 R-glueball extension (102) 44685087, priority 75.
- Seven strong GPUs (3 H100, 3 V100, 1 A100) were held by our own HMC jobs (dB570, dC54: finite-volume check only).  Their DAGs 44584083, 44598861,
  44613031, 44598862, 44603820 are on hold (code 1): running segments finish, no new ones start.  Release when 44685087 has ended.
- Forecast (measured scaling, now built into workflows/forecast.py): present 51, planned 46, pB754 400 + pB770 500: 42, all public: 39.
- Downloads paused (152 GB free, guard 150) until pB727 or pB700 can be cleared.

## 2026-12-26 19:20 UTC — check-in: all R-glueball jobs of pB700 and pB727 done
- 167 jobs since 15:12 UTC, all exit 0.  quark/glue/loops: pB700 174/183/183 of 183, pB727 103/200/200 of 200.
- Pausing our own HMC worked: 26 pB700 R-glueball nodes finished in < 4 h.  The five HMC DAGs are released again.  With no R-glueball job waiting,
  pB727 solves may use every suitable GPU again (queued jobs and solve.sub edited, priority 60).
- Blinded error pB700 (174): 19 ⊕ 19 = 27 MeV (24 with 81): no gain from 81 → 174 configurations.
- Forecast: present 51, planned 46, pB754 400 + pB770 500: 43, all public: 40.
- Next: clear pB700 when its last 9 quark configurations are done, then pB700 to 200 and pB754 to 200.

## 2026-12-26 20:40 UTC — check-in: pB700 complete at 183 and cleared; downloads running
- 32 jobs since 19:17 UTC, all exit 0.  quark/glue/loops: pB700 183/183/183, pB727 104/200/200 of 200.
- Blinded error pB700 (183): 18 ⊕ 19 = 26 MeV.  Forecast unchanged: present 51, planned 46.
- pB700 configurations deleted (183, 137.3 GiB, own downloads) after 0 problems (clear_measured.py --min-cfg=281, new option: configurations before
  the cut are not checked and stay; 9 are left).  List: ~/rhadron_persist/deleted_pB700.log.
- Downloading in sequence (/tmp/fetch_next.sh, log /tmp/fetch_next.log): pB700 to 200 (17 new), pB754 to 200 (97 new + 4 on disk).

## 2026-12-26 22:20 UTC — check-in: pB700 and pB754 extensions submitted
- 27 jobs since 20:35 UTC, all exit 0.  quark/glue/loops: pB727 111/200/200 of 200.
- Downloads done: pB700 199 after the cut (16 new), pB754 200 (101 new).  Submitted (R-glueball priority 75, quark 55, loops 50): pB700 glue 44691487,
  quark 44691488; pB754 glue 44691489, quark 44691490; loops of both 44691491.  The five dB570/dC54 HMC DAGs are on hold again until the R-glueball
  jobs have ended; waiting quark solves (also pB727) stay off capability 7.0/8.0/9.0.
- pB754 plaquette: upward drift in stream 1 without a relaxation time, as in pB727 → no cut (precision_plan.md Amendment 2).  pB770: Δchi² 8.4 < 9,
  no cut.  Three of four PACS-CS ensembles show the plaquette rising slowly in one stream; stream and half comparisons will be reported.
- pB770 extension downloading to 188 (66 new; 250 when pB727 is cleared).  No new blinded fit; forecast unchanged (present 51, planned 46).

## 2026-12-27 02:15 UTC — check-in: quark solves are now the bottleneck
- 65 jobs since 22:08 UTC, all exit 0.  quark/glue/loops: pB700 183/199/183 of 199, pB754 99/136/99 of 200, pB727 125/200/200 of 200, pB770
  122/122/122 of 174.
- pB770: 52 new configurations on disk (disk guard), plaquette test 7.1 < 9 → no cut.  Submitted: glue 44694716 (priority 72), quark 44694717 (50),
  loops 44694718 (62).
- Blinded error pB727 (125): 45 ⊕ 39 = 60 MeV (1⁻; 66 with 101); 0⁻ 25 ⊕ 31 = 40.
- Forecast: present 51, planned 46, pB754 400 + pB770 500: 43, all public: 39.
- About 245 configurations still need quark solves, on the weaker GPUs only while ~28 R-glueball nodes wait for the strong ones.

## 2026-12-27 06:20 UTC — check-in: R-glueball jobs finished; strong GPUs opened to quark solves
- 94 jobs since 02:10 UTC, all exit 0.  quark/glue/loops: pB700 190/199/199 of 199, pB727 131/200/200 of 200, pB754 99/200/200 of 200, pB770
  122/166/137 of 174 (its last 2 R-glueball jobs are running).
- All waiting quark solves (132) and the four solve.sub accept capability 7.0/8.0/9.0 again.  ~230 configurations still need solves; no 101-configuration
  pB754 solve has started yet (priority order: pB700, pB727, pB754, pB770).
- The five dB570/dC54 HMC DAGs stay on hold although the R-glueball jobs are done: they use the same strong GPUs and serve only the
  finite-volume check.  Release when fewer than ~50 configurations wait for solves.
- r0/a with all loops: pB754 5.16(3)(1) (200; was 5.13(4)(2) with 99), pB700 4.84(3)(1) (199, unchanged).
- No new blinded fit (pB727 grew by 6 only); forecast unchanged.

## 2026-12-27 10:20 UTC — check-in: pB700 complete (199); pB727 error down
- 114 jobs since 06:12 UTC, all exit 0.  quark/glue/loops: pB700 199/199/199, pB727 148/200/200 of 200, pB754 99/200/200 of 200, pB770
  122/174/174 of 174.  22 quark jobs run (3 at 06:12), several on H100/A100/V100.
- Blinded errors (stat ⊕ window, MeV): pB700 (199) 17 ⊕ 16 = 23 (26 with 183); pB727 (148) 21 ⊕ 39 = 44 (60 with 125).
- r0/a: pB770 5.18(3)(2) with 174 (was 5.18(4)(3)).
- pB700 configurations deleted (16, 12.0 GiB, own downloads) after 0 problems; 9 pre-cut ones remain on disk.
- Forecast: present 49, planned 45, pB754 400 + pB770 500: 42, all public: 38.
- Waiting for solves: about 205 configurations (pB727 52, pB754 101, pB770 52).  HMC DAGs stay on hold.  Next download (pB770 to 250) when pB727 is cleared.

## 2026-12-27 14:20 UTC — check-in: pB727 at 190, halves agree
- 134 jobs since 10:13 UTC, all exit 0.  quark: pB727 190 of 200, pB754 105 of 200 (25 jobs running), pB770 122 of 174.  ~157 configurations wait.
- pB727 first vs second half (stream_windows.py --halves, new option): all 16 window pairs agree within 1.1 sigma, so the plaquette drift does no
  visible harm.
- Next in about an hour: pB727 at 200 → M4 v6, clear (150 GB), fetch pB770 to 250 and cC540/cC560.

## 2026-12-27 15:40 UTC — check-in: slow R-glueball autocorrelation found (Amendment 5); my qedit mistake fixed
- 50 jobs since 14:16 UTC, all exit 0.  quark: pB727 191 of 200 (its last 9 configurations have running or waiting contractions), pB754 118 of 200, pB770 122 of 174.
- MISTAKE: my edits of queued quark jobs (2026-12-26 05:35, 22:10; 2026-12-27 06:15) also changed waiting contractions (same memory request): they then
  needed 22.6 GB GPUs instead of 7 GB and sat at priority 50, which delayed the last pB727 configurations by hours to a day.  Restored for the 12 affected
  jobs; contractions now have priority 80 (manifest.py too).  No result is affected.
- Registered check of pB754 (halves): splittings agree (0.6-1.4 sigma), but the R-glueball alone differs by 44(12) MeV (bin 8).  New tools
  glue_drift.py, bin_error.py: slow mode in all four PACS-CS ensembles; R-glueball errors there 1.3-1.8 times too small with bin 2, splitting errors 0-20 %.
  Amendment 5: extra error term, central values untouched.
- Blinded errors (stat ⊕ window, before the extra term): pB727 (191) 38 ⊕ 28 = 47 (44 with 148); pB754 (118) 24 ⊕ 32 = 40 (37 with 99).
- Forecast incl. extra term: present 52, planned 48, pB754 400 + pB770 500: 45, all public: 41.

## 2026-12-27 17:00 UTC — check-in: pB727 complete (200) and cleared; downloads restarted
- 61 jobs since 15:33 UTC, all exit 0.  quark: pB727 200 of 200, pB754 140 of 200, pB770 122 of 174.
- Blinded error pB727 (200): 24 ⊕ 19 = 31 MeV (47 with 191: the 1⁻ window average changed); with the Amendment 5 term (7.5) also 31.  First vs second half:
  splittings agree within 0.9 sigma in all 16 window pairs.
- pB727 configurations deleted (200, 150.0 GiB, own downloads) after 0 problems; list ~/rhadron_persist/deleted_pB727.log.
- Downloading in sequence (/tmp/fetch_next.sh, .log): pB770 to 250 (76 new), cC540 and cC560 to 240 (120 new each); about 170 GB, just inside the guard.
- Forecast: present 49, planned 46, pB754 400 + pB770 500: 43, all public: 39.

## 2026-12-27 21:05 UTC — check-in: last planned samples submitted; pB754 at 189
- 158 jobs since 16:55 UTC, all exit 0.  quark: pB754 189 of 200, pB770 122 of 250.
- Blinded error pB754 (189): 18 ⊕ 21 = 28 MeV, 29 with the Amendment 5 term (42 with 118).  Halves: splittings agree within 1.6 sigma, streams within 1.6; the
  R-glueball alone still differs between halves (+41(8), +61(14) with bin 2), still unexplained.
- Downloads: pB770 250, cC540 240, cC560 212 of 240 (disk guard; 28 missing).  Plaquette tests: no cut (precision_plan.md).
- Submitted: glue pB770 44717350, cC540 44717351, cC560 44717352 (priority 75); quark cC540 44717353, cC560 44717354 (52); loops of all three
  44717355.  pB770's 76 new configurations get quark jobs when 44694717 has ended.  Waiting solves stay off capability 7.0/8.0/9.0.
- Forecast incl. Amendment 5: present 44, planned 43, pB754 400 + pB770 500: 40, all public: 36.

## 2026-12-28 01:10 UTC — check-in: pB754 complete (200) and cleared
- 231 jobs since 20:58 UTC, all exit 0.  quark/glue/loops: pB754 200/200/200, pB770 135/190/250 of 250, cC540 138/138/240 of 240, cC560
  139/138/212 of 240.
- Blinded error pB754 (200, M4 v6): 18 ⊕ 21 = 28 MeV, 29 with the Amendment 5 term (9), same as with 189.
- pB754 first vs second half at 200: splittings differ by at most 1.8 sigma (all 16 window pairs, bin 2; all have the same sign because they share the
  R-glueball).  R-glueball alone: +44(12) MeV ([3,6], bin 8), unchanged, in both streams, still unexplained.
- pB754 configurations deleted (101, 75.8 GiB, own downloads) after 0 problems; list ~/rhadron_persist/deleted_pB754.log.
- r0/a with all loops: pB770 5.18(3)(3) (250), cC540 6.93(5)(3) (240; was 6.97(7)(5)), cC560 7.09(6)(3) (212; was 7.14(9)(2)).
- Downloading the last 28 cC560 configurations.  No further downloads until the ~270 configurations waiting for solves are fewer.
- Forecast incl. Amendment 5: present 44, planned 43, pB754 400 + pB770 500: 40, all public: 37 (was 36; new r0/a).

## 2026-12-28 05:12 UTC — check-in: cC560 downloads complete; pB770 solves moved first
- 212 jobs since 01:03 UTC, all exit 0.  quark/glue/loops: pB770 138/242/250 of 250, cC540 166/206/240 of 240, cC560 164/206/212 of 240.
- cC560: 240 of 240 downloaded.  Plaquette test: max. chi2 improvement 0.8 (all), 1.9 (s0) < 9 → no cut.  Submitted for the 28 new ones: glue
  44726435 (directory glue_dag2), loops 44726436.  Quark when 44717354 has ended.
- manifest.py glue: --dirname, refuses a directory whose DAG is queued, skips configurations of queued glue jobs.
- Blinded errors (stat ⊕ window, MeV): cC540 v4 (166) 32 ⊕ 125 = 129 (143 with 120); cC560 v5 (164) 25 ⊕ 122 = 125 (152 with 120).  The window spread
  dominates.  R-glueball errors on cC* do not grow with the bin size (bin 2 to 8), as before.
- pB770 quark had grown by only 3 in 4 h: its solves had lower priority than cC* and excluded the strong GPUs.  Its 40 waiting solves and
  solve.sub now have priority 56 (cC*: 52) and accept capability 7.0-9.0.  cC* solves still exclude them until glue has ended (9 jobs left + 5 new).
- Forecast incl. Amendment 5: present 44, planned 43, pB754 400 + pB770 500: 40, all public: 36.

## 2026-12-28 09:16 UTC — check-in: all planned samples submitted; pB770 at 171
- 201 jobs since 05:08 UTC, all exit 0.  quark/glue/loops: pB770 171/250/250 of 250 (138 at 05:08), cC540 178/240/240 of 240, cC560 179/240/240 of
  240.  R-glueballs and loops of all planned samples are complete.
- Blinded error pB770 (171, M4 v5): 0- 20 ⊕ 40, 1- 25 ⊕ 17; quoted (worse, with the Amendment 5 term 9) 46 MeV (47 with 122).
- First vs second half: splittings agree in pB770 (≤ 1.2 sigma), cC540 (≤ 0.8), cC560 (≤ 0.4) in the window pairs looked at ([3,8]/[3,7], [4,9]/[4,7]).
  R-glueball alone: cC540, cC560 agree; pB770 first half higher by 20(11) MeV ([3,6], bin 8), 43(15) ([4,7], bin 2): same sign as pB754, weaker.
- r0/a cC560 7.07(7)(3) with 240 loops (7.09 with 212).
- manifest.py quark: --dirname, skips configurations of queued DAGs.  Submitted in quark_dag2: pB770 44731211 (76 configurations, priority 56),
  cC560 44731212 (28, priority 52).  cC* solves may use capability 7.0-9.0 again (R-glueballs are finished).
- About 225 configurations wait for or run quark solves; HMC DAGs stay on hold.
- Forecast incl. Amendment 5: present 44, planned 43, pB754 400 + pB770 500: 40, all public: 37.

## 2026-12-28 13:22 UTC — check-in: pB770 at 212, its error went UP; extensions registered (Amendment 6)
- 183 jobs since 09:13 UTC, all exit 0.  quark: pB770 212 of 250 (DAG 44694717 finished), cC540 185 of 240, cC560 185 of 240.
- Blinded error pB770 (212, M4 v6): 0- 34 ⊕ 45, 1- 35 ⊕ 34; with the Amendment 5 term (8.5) 57 MeV (46 with 171).  The averaged window start moved from
  t = 4 to 5; at fixed windows the statistical error fell (25 → 23 MeV).  No rule changed.
- pB770 halves: splittings agree within 1.2 sigma in all 16 window pairs; R-glueball alone +20(11) MeV ([3,6], bin 8), as before.
- Forecast incl. Amendment 5: present 45, planned 45, pB754 400 + pB770 500: 42, all public: 39 (before: 44, 43, 40, 37).
- Amendment 6 registered: pB754 → 400, pB770 → 500, final sizes, about 1,100 GPU-h.  pB754 first batch (70 configurations, to 270) downloading since 13:20.
- cC* solves got few GPUs because pB770 goes first; HMC DAGs stay on hold (about 150 configurations wait).

## 2026-12-28 17:26 UTC — check-in: pB770 complete (250) and cleared; pB754 extension running
- 205 jobs since 13:16 UTC, all exit 0.  quark: pB770 250 of 250, cC540 200 of 240, cC560 207 of 240, pB754 200 of 400.
- Blinded errors (stat ⊕ window, MeV): pB770 v7 (250) 0- 22 ⊕ 24, 1- 22 ⊕ 16, quoted with the Amendment 5 term (7) 33 (57 with 212, 46 with 171);
  cC540 v5 (200) 27 ⊕ 106 = 109 (129 with 166); cC560 v6 (207) 66 ⊕ 153 = 167 (125 with 164; its averaged window start moved from t = 3 to 8).
- CAUTION: the quoted error of one ensemble jumps by tens of MeV when 40 configurations are added, because the window average jumps.  At fixed windows
  the statistical error of pB770 falls smoothly (25, 23, 21 MeV).  The forecast therefore has an uncertainty of several MeV.  Rules stay (Amendment 4).
- pB770 halves (125/125): splittings agree within 1.4 sigma in all 16 window pairs; R-glueball alone +21(7), +44(13) MeV (bin 2).
- pB770 configurations deleted (128, 96.0 GiB, own downloads) after 0 problems; list ~/rhadron_persist/deleted_pB770.log.
- pB754: 70 new downloaded; plaquette test: drift (chi2 improvement 32) but tau at the bound, no cut can be defined → no cut, as at 200.
  Submitted: glue 44736423, quark 44736424 (priority 54), loops 44736427.  The remaining 130 (to 400) download since 17:23.
- Forecast incl. Amendment 5: present 41, planned 41, pB754 400 + pB770 500: 38, all public: 35.

## 2026-12-28 21:32 UTC — check-in: cC560 complete (240) and cleared; pB754 fully downloaded, all jobs submitted
- 298 jobs since 17:20 UTC, all exit 0.  quark/glue/loops: pB754 231/226/270 of 400, cC540 223/240/240 of 240, cC560 240/240/240.
- Blinded error cC560 (240, M4 v7): 0- 47 ⊕ 34, 1- 67 ⊕ 104 = 124 (167 with 207).  At fixed windows the statistical error is 20 MeV.  Halves: splittings agree
  within 0.6 sigma in all 16 window pairs; R-glueball alone +11(10), +3(15) MeV.
- cC560 configurations deleted (120, 52.8 GiB, own downloads) after 0 problems; list ~/rhadron_persist/deleted_cC560.log.
- pB754: 400 of 400 downloaded; plaquette test: no cut (precision_plan.md, incl. the single-stream result).  Submitted: glue 44739216 (glue_dag2, 130
  configurations), quark 44739217 (quark_dag2, priority 54), loops 44739218.
- Found before submission: the new glue DAG contained 4 configurations of a node of 44736423 that was not yet in the queue; manifest.py now reads the DAG files.
- pB770 to 320 (70 new) downloading since 21:31.
- Forecast incl. Amendment 5: present 41, planned 41, pB754 400 + pB770 500: 38, all public: 35 (unchanged); without the coarse ensembles about 140 (was 153).

## 2026-12-29 01:38 UTC — check-in: cC540 complete (240) and cleared; pB754 at 268; pB770 extension submitted
- 204 jobs since 21:26 UTC, all exit 0.  quark/glue/loops: pB754 268/323/400 of 400, pB770 250/250/250 of 500, cC540 240/240/240.
- Blinded errors (stat ⊕ window, MeV): cC540 v6 (240) 27 ⊕ 98 = 102 (109 with 200); pB754 v7 (268) 0- 17 ⊕ 24, 1- 16 ⊕ 16, quoted with the Amendment 5 term (7)
  30 (29 with 200).
- Halves: cC540 splittings agree within 0.7 sigma, R-glueball alone -3(10), -9(14).  pB754 splittings within 1.5 sigma (all with the same sign); R-glueball alone,
  now with 323 configurations: +38(10) MeV ([3,6], bin 8), both streams (37(9), 30(9)).  The shift is confirmed with new configurations, NOT explained.
- r0/a pB754 5.16(2)(2) with 400 loops (unchanged).
- cC540 configurations deleted (120, 52.8 GiB, own downloads) after 0 problems; list ~/rhadron_persist/deleted_cC540.log.
- pB770: 320 downloaded, plaquette test no cut.  Submitted: glue 44740409, quark 44740410 (priority 53), loops 44740411.  64 more (to 384) downloading since 01:37.
- About 200 configurations wait for solves; HMC DAGs stay on hold.
- Forecast incl. Amendment 5: present 41, planned (pB754 400) 40, + pB770 500: 39, all public: 35.

## 2026-12-29 05:43 UTC — check-in: pB754 at 306, pB770 at 383 downloaded
- 154 jobs since 01:30 UTC, all exit 0.  quark/glue/loops: pB754 306/371/400 of 400, pB770 250/288/320 of 500.
- pB770: 63 of 64 downloaded (disk guard; 1 left for the last batch).  Plaquette test: no cut.  Submitted: glue 44743277 (glue_dag2), quark 44743278
  (quark_dag2, priority 53), loops 44743279.
- R-glueball jobs wait up to 3.4 h for a GPU with strong double precision and >= 23 GB (2 run, 14 wait; 30-50 min per job); solves of pB754: 26 running.
- No new blinded fit (pB754 grew by 38; next at 400).  Forecast unchanged: 41 / 40 / 39 / 35.  About 225 configurations wait for solves; HMC DAGs on hold.

## 2026-12-29 09:44 UTC — check-in: pB754 at 353; its halves disagree a little more; two causes excluded
- 161 jobs since 05:39 UTC, all exit 0.  quark/glue/loops: pB754 353/400/400 of 400, pB770 250/300/365 of 500.
- Blinded error pB754 (353, M4 v8): 0- 17 ⊕ 26, 1- 18 ⊕ 27, quoted with the Amendment 5 term (8) 33 MeV (30 with 268).  At fixed windows the statistical error
  falls (21 → 18 MeV); the window part did not.
- Halves of pB754: splittings up to 2.4 sigma apart (-84(35) MeV), same sign in all window pairs; R-glueball alone +33(9).  Excluded: measurement batches
  (-3(6) MeV), plaquette drift (about 4 MeV).  Details in precision_plan.md.  OPEN.
- pB770 quark has not started (pB754 first); glue 13 of 34 jobs done, waiting for strong GPUs.  About 180 configurations wait for solves; HMC DAGs on hold.
- Forecast incl. Amendment 5: present 42, pB754 400: 42, + pB770 500: 40, all public: 36.

## 2026-12-29 14:05 UTC — check-in: pB754 complete (400); its halves disagree by up to 2.8 sigma (Amendment 7)
- 155 jobs from 09:41 to 13:45 UTC, all exit 0.  quark/glue/loops: pB754 400/400/400, pB770 250/340/383 of 500.
- Blinded error pB754 (400, M4 v9): 0- 16 ⊕ 23, 1- 17 ⊕ 25, quoted with the Amendment 5 term (8) 31 MeV (33 with 353).
- Halves of pB754: splittings -41 to -93 MeV in all 16 window pairs, largest -93(33) (2.8 sigma).  Unexplained.  Amendment 7: pB754 stays in the central fit
  unchanged; the combined fit also reports the result without it ("without_unstable" in combined.py; synthetic data without noise: shift 0, error 31 → 39 MeV).
- pB754 configurations deleted (200, 150.0 GiB, own downloads) after 0 problems; list ~/rhadron_persist/deleted_pB754.log.
- pB770: last 117 downloading since 14:00.  22 of its solves run.  About 130 configurations wait for solves; HMC DAGs on hold.
- Forecast incl. Amendment 5: present 41, + pB770 500: 40, all public: 36.

## 2026-12-29 18:02 UTC — check-in: pB770 fully downloaded (500) and submitted; unblinding inputs prepared
- 121 jobs since 13:45 UTC, all exit 0.  quark/glue/loops: pB770 283/383/383 of 500.  All other central ensembles are complete.
- pB770: last 117 downloaded.  Final plaquette test: registered fit dchi2 25.4, tau at the bound → no cut (precedent pB727).  Submitted: glue 44749117,
  quark 44749118 (quark_dag3, priority 53), loops 44749125.
- Light hadron masses of all ensembles (light_masses.py, results/light_masses.json): a m_pi pB700 0.3229(4), pB727 0.2622(4), pB754 0.1892(4), pB770 0.1366(6);
  published 0.32242(65), 0.26191(73), 0.18903(79), 0.13593(140): all agree within the published errors.
- combined.py: Amendment 5 term (`glue_extra`); 7 tests pass.  docs/unblinding_checklist.md lists what is ready and what is open.
- FOUND: two registered systematics had not been started: pB754s (strange mass, 200 configurations) and pB781 (finite-volume variant, 198).  pB754s: first 64
  downloading since 18:01.  pB781: file names now parsed; to be decided by cost (light quark mass, slow solves).
- No new blinded fit; forecast unchanged (41 / 40 / 36).

## 2026-12-29 22:06 UTC — check-in: pB770 at 315; final-table code ready; pB754s submitted
- 117 jobs since 17:58 UTC, all exit 0.  quark/glue/loops: pB770 315/399/500 of 500.
- Blinded error pB770 (315, M4 v8): 0- 21 ⊕ 36, 1- 29 ⊕ 20, quoted with the Amendment 5 term (7) 42 MeV (33 with 250; window average again).  At fixed windows
  the statistical error is 19-20 MeV (21-22 with 250).
- pB770 halves: splittings agree within 1.5 sigma in all 16 window pairs, mostly POSITIVE (pB754: all negative); R-glueball alone +24(8) MeV ([3,6], bin 8).
- pB754s: 64 downloaded, plaquette test no cut (dchi2 0.9).  Submitted: glue 44750795 (priority 74), quark 44750796 (51), loops 44750797.
- Final table: rhadron/analysis/spectrum.py (static action, strange mass, thresholds, Delta_conv), 3 tests on synthetic files pass; recipes in Amendment 8.
- Few GPUs: 10 solves run, 20 R-glueball jobs wait.  dC56 HMC (44591633, finite-volume check) held four strong GPUs: put on hold, its 4 running jobs finish.
  The 38 waiting solves of 44740410 may now use capability 7.0-9.0; the R-glueball jobs keep the higher priority.
- Forecast incl. Amendment 5: present 44, pB770 500: 43, all public: 39 (before 41, 40, 36; caused by pB770).

## 2026-12-30 02:09 UTC — check-in: slow night (few GPUs); isoscalar limitation and combined-fit inputs written
- 69 jobs since 22:03 UTC, all exit 0 (117-155 in earlier intervals).  quark/glue/loops: pB770 333/399/500 of 500, pB754s 0/0/64 of 200 (first 64 submitted).
- Reason: the pool is full; condor_q -better-analyze finds 1-2 slots with a free GPU that fits.  R-glueball jobs really use 21.5-21.8 GB of GPU memory and solves
  20.4 GB, so the free 16 GB V100s cannot be used.  No R-glueball job started in 4 h (20 wait).
- All waiting pB770 solves (73 more jobs, three solve.sub) may now use capability 7.0-9.0; the R-glueball jobs keep the higher priority.
- r0/a: pB770 5.19(2)(2) with 500 loops (5.18 before), pB754s 5.34(4)(3) with 64.
- docs/isoscalar_limitation.md: S-wave isoscalar R-mesons (0-+, 1--) cannot mix with the 1+- R-glueball by parity; their annihilation shift is unknown; wording fixed.
- workflows/combined_inputs.py → configs/combined_inputs.json: everything final except pB770.
- No new blinded fit; forecast unchanged (44 / 43 / 39).

## 2026-12-30 06:11 UTC — check-in: GPU pool full, slow progress
- 39 jobs since 02:07 UTC, all exit 0.  quark/glue/loops: pB770 346/399/500 of 500, pB754s 0/0/64 of 200.
- Cause checked: not our settings.  All waiting pB770 solves have identical, valid requirements; GPUs with >= 22.6 GB are held by about ten other users, we hold 4-6.
  Memory use (R-glueball 21.5-21.8 GB, solve 20.4 GB) rules out smaller GPUs; R-glueball jobs on GPUs with weak double precision (2 h per configuration) would
  only take slots from the solves.  Nothing changed.  At this rate (13 configurations in 4 h) pB770 needs about two more days.
- No new blinded fit; forecast unchanged (44 / 43 / 39).

## 2026-12-30 10:12 UTC — check-in: pool still full; pB770 at 361
- 44 jobs since 06:10 UTC, all exit 0.  quark/glue/loops: pB770 361/399/500 of 500, pB754s 0/0/64 of 200.
- R-glueball jobs have not started for about 12 h.  They do not limit pB770 yet (399 done, quark 361).  Host memory request of the 20 waiting jobs and of both glue.sub lowered
  from 12 GB to 10.5 GB (highest use in the last 25 jobs: 9.8 GB), so that more slots fit.
- No new blinded fit (next at 375 or more); forecast unchanged (44 / 43 / 39).

## 2026-12-30 14:16 UTC — check-in: pB770 at 375 used, quoted error up to 64 MeV; R-glueball jobs restarted on more GPU types
- 55 jobs since 10:12 UTC, all exit 0.  quark/glue/loops: pB770 379/399/500 of 500, pB754s 0/0/64 of 200.
- Blinded error pB770 (375 with both, M4 v9): 0- 39 ⊕ 43, 1- 49 ⊕ 40, quoted with the Amendment 5 term (7) 64 MeV (42 with 315, 33 with 250).  The averaged window
  start moved from t = 4-5 to 5-6.  At fixed windows ([4,9]/[4,7]) the statistical error is 19 MeV and does not grow.  Rules unchanged (Amendment 4), 500 is the
  registered final size (Amendment 6): the number at 500 counts, whatever it is.
- pB770 halves: splittings agree within 1.4 sigma in all 16 window pairs; R-glueball alone +26(6), +57(11) MeV (bin 2).
- R-glueballs now limit pB770 (375 of 379 used).  DAG 44749117 (26 batches of 4, none started for 16 h, none running) removed and replaced by 44765375: 101 jobs of ONE
  configuration on any GPU >= 23 GB with capability 7-9 (H100/A100/V100 7-17 min, L40 43 min, A5000 2 h), 10.5 GB host memory, priority 75.
- Four waiting jobs with priority 85 in this account belong to another project (/scratch/llee/pairnet); not touched.
- Forecast incl. Amendment 5: present 48, pB770 500: 47, all public: 44 (before 44, 43, 39; caused by pB770).

## 2026-12-30 18:17 UTC — check-in: pB770 quark at 398; R-glueballs still slow, cause found (slot reuse)
- 60 jobs of this project since 14:13 UTC, all exit 0 (40 solves, 19 contractions, 1 R-glueball).  quark/glue/loops: pB770 398/400/500 of 500, pB754s 0/0/64 of 200.
- R-glueball 44765375: 1 of 101 done (98 min), 1 runs, although it has the highest priority.  Cause (corrected 18:22; the first version of this entry wrongly named Quadro RTX
  6000 cards; the solves run on A40, A5000 and L40S): our solves hold slots cut to THEIR memory request (8,192 MB).  When one ends the slot is reused by the next
  solve; an R-glueball job (10,500 MB, uses 9,766) never fits.  Correction: all waiting pB770 solves and their three solve.sub now also request 10,500 MB, so that slots
  they get can pass to R-glueball jobs, which come first.  pB754s solves stay at 8,192 MB and can take the small slots.
- Independent of that, a TRIAL: 12 waiting R-glueball jobs (/tmp/glue_trial_ids) accept GPUs >= 22,600 MiB (highest use measured 21,798 MiB).
- Blinded errors and forecast unchanged (48 / 47 / 44); no fit before 500.

## 2026-12-30 22:18 UTC — check-in: the 18:20 memory change was a mistake, reverted; pB770 at 405 / 403
- 46 jobs of this project since 18:17 UTC, all exit 0 (28 solves, 15 contractions, 3 R-glueball).  quark/glue/loops: pB770 405/403/500 of 500, pB754s 8/0/64 of 200.
- MISTAKE: after the waiting pB770 solves were raised to 10,500 MB (18:20) not one of them started; all 25 later solve starts (19 finished, 6 running) are pB754s, which
  still asked for 8,192 MB and took the reused slots although they have lower priority.  Cost: about 25 solves went to the variant ensemble instead of pB770 (not lost, pB754s
  is needed too).  Reverted 22:19: the 64 waiting solves and the three solve.sub are back at 8 GB; at priority 53 they come before pB754s (51).
  R-glueball jobs went from 1 to 4 running, but not through slots of pB770 solves (none ran); they start when nodes offer fresh slots.
- Trial (R-glueball on GPUs >= 22,600 MiB): 2 of 12 ended with exit 0, 4 run, but all on PDX-Coeus nodes, not on the smaller cards.  So the trial has NOT tested
  the smaller GPUs yet; setting not extended, 44750795 not replaced.
- Idle A40 nodes seen (gpu02, gpu03 at PDX-Coeus) accept only another submitter group (START policy), so they are not available to us.
- HMC DAGs stay on hold (> 50 configurations wait).  pB754s a m_pi check at 30 configurations.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).
- Quota 944.4 of 1099.5 GB; no new holds.  GPU-hours recorded since Dec 3: 11,463.

## 2026-12-31 02:20 UTC — check-in: R-glueballs fast again (430), quark now limits pB770 (412)
- 63 jobs of this project since 22:18 UTC, all exit 0 (25 solves, 11 contractions, 27 R-glueball).  quark/glue/loops: pB770 412/430/500 of 500, pB754s 12/0/64 of 200.
- The revert of the solve memory works: 19 pB770 solves finished, 3 run; no new pB754s solve started before them (the 6 that ended had started before the revert).
- R-glueball: single-configuration jobs reuse their slots (H100 at OU 14 min, gpu01/gpu02 41 min, other PDX-Coeus nodes about 2 h).  70 configurations left, about 10 h at this rate.
  Quark: 88 configurations left (two solves each, 3 only wait for the contraction), about 36 h at the present rate, less when the R-glueball jobs have ended.
- Trial closed WITHOUT a result: all 12 jobs ended with exit 0, but none ran on a card below 23,000 MiB.  The limit stays at 23,000 MiB.
- pB754s R-glueballs (44750795, batches of 4, none started): convert to single-configuration jobs on any GPU >= 23,000 MiB when the pB770 R-glueballs are done; earlier they
  would only compete with pB770.
- HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 944.8 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,514.

## 2026-12-31 06:20 UTC — check-in: pB770 423 / 435; strong GPUs reserved for R-glueballs again
- 40 jobs of this project since 02:20 UTC, all exit 0 (24 solves, 11 contractions, 5 R-glueball).  quark/glue/loops: pB770 423/435/500 of 500, pB754s 12/0/64 of 200.
  Quark DAG 44740410 is complete (exit 0); 44743278 waits for its last contraction; 44749118 has the rest.
- The 10 h estimate of 02:20 for the R-glueballs was wrong: it assumed that the H100 slot at OU stays.  Its pilot ended; the 5 jobs since then took about 2 h each on nodes
  with weak double precision.  65 are left: at this rate about two days, which makes them the limit again (quark: 77 left, about 28 h).
- Changed 06:23: the 30 waiting pB770 solves and quark_dag3/solve.sub no longer accept capability 7.0, 8.0, 9.0 (V100, A100, H100); pB754s solves already did not.
  An R-glueball job is about 8 times faster there (14 min instead of 2 h), a solve gains little; only 4 of the last 24 solves were on such cards.
  UNDO when the pB770 R-glueballs are done.  Memory request of all solves unchanged (8 GB).
- pB754s R-glueball DAG 44750795 not replaced yet (44765375 is not near its end).  a m_pi check of pB754s waits for 30 configurations.
- HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 945.9 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,555.

## 2026-12-31 10:20 UTC — check-in: pB770 436 / 461, an A100 does the R-glueballs
- 60 jobs of this project since 06:20 UTC, all exit 0 (21 solves, 13 contractions, 26 R-glueball).  quark/glue/loops: pB770 436/461/500 of 500, pB754s 12/0/64 of 200.
- 17 of the 26 R-glueball jobs ran one after the other on an A100 at CHTC (9 min each); the other nodes need about 2 h.  The A100 pilot stays for up to 14 h, 39 are left.
- The reservation of the strong cards (06:23) stays: solves did not starve (21 in 4 h, 24 before).  Whether it brought us the A100 cannot be shown.
- Quark: 64 configurations, about 125 solves left, about 24 h at this rate.  DAG 44743278 is complete (exit code of its last job 0).
- Idle A100 at Anvil accept only the IceCube project; not available to us.
- pB754s R-glueball DAG 44750795 (batches of 4, strong cards) kept for now: it is next in line for the A100 when the pB770 R-glueballs are done.  Decide at the next check-in.
- HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.0 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,602.

## 2026-12-31 14:20 UTC — check-in: pB770 446 / 497; pB754s R-glueballs resubmitted one by one
- 67 jobs of this project since 10:20 UTC, all exit 0 (21 solves, 10 contractions, 36 R-glueball).  quark/glue/loops: pB770 446/497/500 of 500, pB754s 12/0/64 of 200.
- R-glueballs of pB770: 3 left, waiting.  26 of the 36 ran on the A100 at CHTC (9 min each); its slot has since gone to other users.
- pB754s: DAG 44750795 (10 batches waiting, never started) removed.  New DAG 44794011 (pB754s/glue_dag2, code 0c0232d): 64 jobs of one configuration, any GPU >= 23,000 MiB with
  capability 7-9, 10,500 MB, priority 52 (below the pB770 solves 53, above the pB754s solves 51).
- The solves still do not accept V100/A100/H100: now these cards serve the pB754s R-glueballs, without cost for pB770 on the other cards.  Solve rate unchanged (21 in 4 h).
- Quark pB770: 54 configurations left, about 21 h at 10 configurations in 4 h.  a m_pi check of pB754s waits for 30 configurations.
- HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.1 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,652.

## 2026-12-31 18:20 UTC — check-in: almost no GPUs since ~15:30 UTC (fair share); pB770 449 / 497
- 8 jobs of this project since 14:20 UTC, all exit 0 (5 solves, 3 contractions; the 10 entries without exit code are the removed batches of 44750795).  None runs now.
  quark/glue/loops: pB770 449/497/500 of 500, pB754s 12/0/64 of 200.
- Likely cause: fair share.  About 300 CPU jobs of another project of this account (pairnet) ran since ~12 UTC (116 still run, none wait) and count for the same HTCondor
  user.  Effective user priority 17,157 (Dec 30 22:18 UTC) → 132,375 (larger is worse); most users who hold these GPUs have 5,000-35,000.  Our last solves ended by
  16:02 UTC and their slots went to others.  Nothing wrong found in our jobs: valid requirements, no holds; the pool has no free GPU that accepts us.
- Those jobs are not touched.  The priority recovers with a half-life of about 1 day (PRIORITY_HALFLIFE 86400 s in the configuration here) after they end.
- Changed: the 39 waiting pB770 solves and quark_dag3/solve.sub accept V100/A100/H100 again (reservation undone for pB770, kept for the pB754s solves).
- Quark pB770: 51 configurations left; at the earlier rate 20 h, now much slower.  No date can be given until GPUs come back.
- HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.3 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,660.

## 2026-12-31 22:20 UTC — check-in: no job of this project ran since 18:20 UTC (fair share)
- 0 jobs ended, none ran at 22:20.  quark/glue/loops unchanged: pB770 449/497/500 of 500, pB754s 12/0/64 of 200.
- Effective user priority 108,077 (132,375 at 18:20; 17,157 on Dec 30; larger is worse).  The pairnet CPU jobs of the same account are nearly through: 27 run, 3 wait
  (116 at 18:20).  Not touched.
- Checked again: requirements valid, no holds, the negotiator considers our jobs every cycle and finds no free GPU for us.  An apparently idle A100 (epyc05) was a pilot that had
  started 4 min before.  No setting changed.
- HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.4 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,660.

## 2027-01-01 02:20 UTC — check-in: first job starts again, fair share recovers
- 0 jobs ended since 22:20 UTC; one pB770 contraction started at 02:19.  quark/glue/loops unchanged: pB770 449/497/500 of 500, pB754s 12/0/64 of 200.
- Effective user priority 72,948 (108,077 at 22:20, 132,375 at 18:20; larger is worse): it halves in about 7 h, faster than the 24 h assumed before.  About 30,000, the upper range
  of the users who got these GPUs on Dec 31, would be reached around 11 UTC if it goes on like this.  Pairnet: 3 run, 6 wait; not touched.
- No setting changed.  HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.5 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,660.

## 2027-01-01 06:20 UTC — check-in: jobs run again, still few; pB770 452 / 498
- 9 jobs of this project since 02:20 UTC, all exit 0 (5 solves, 3 contractions, 1 R-glueball); 3 run now.  quark/glue/loops: pB770 452/498/500 of 500, pB754s 12/0/64 of 200.
- Effective user priority 47,650 (72,948 at 02:20; about 17,000 before the pairnet jobs).  Pairnet: none run, 6 wait; not touched.
- Quark pB770: 48 configurations left; about 20 h at the normal rate (10 in 4 h), at the rate of the last 4 h about 64 h.
- No setting changed.  HMC DAGs stay on hold.  No fit before 500; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.5 of 1099.5 GB; no new holds.
  GPU-hours recorded since Dec 3: 11,669.

## 2027-01-01 10:20 UTC — check-in: pB770 R-glueballs complete (500), quark 457
- 18 jobs of this project since 06:20 UTC, all exit 0 (11 solves, 5 contractions, 2 R-glueball); 5 run now (4 solves pB770, 1 R-glueball pB754s).
  quark/glue/loops: pB770 457/500/500 of 500, pB754s 12/0/64 of 200.  R-glueball DAG 44765375 complete.
- Solves on the H100 at OU take 11 min (40-110 min on RTX 6000 and A5000/A40).  So the statement of Dec 31 06:20 that a solve gains little on the strong cards was wrong;
  pB770 solves keep access to them.  The first pB754s R-glueball job (44794012) runs.
- Effective user priority 31,360 (47,650 at 06:20; about 17,000 before the pairnet jobs).  Pairnet: none run, 6 wait; not touched.
- Quark pB770: 43 configurations left; about 17 h at the normal rate (10 in 4 h), about 34 h at the rate of the last 4 h.
- No setting changed.  HMC DAGs stay on hold.  No fit before 500 quark configurations; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.5 of 1099.5 GB;
  no new holds.  GPU-hours recorded since Dec 3: 11,681.

## 2027-01-01 14:20 UTC — check-in: GPUs are back (12 jobs run), pB770 quark 464
- 27 jobs of this project since 10:20 UTC, all exit 0 (19 solves, 7 contractions, 1 R-glueball).  quark/glue/loops: pB770 464/500/500 of 500, pB754s 12/1/64 of 200.
- 12 jobs run now, all pB770 (11 solves, 1 contraction).  Effective user priority 23,611 (31,360 at 10:20; about 17,000 before the pairnet jobs).  No pairnet jobs in the queue.
- Quark pB770: 36 configurations left, 64 solves without output (including the 11 that run).
- No setting changed.  HMC DAGs stay on hold.  No fit before 500 quark configurations; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.6 of 1099.5 GB;
  no new holds.  GPU-hours recorded since Dec 3: 11,702.

## 2027-01-01 18:20 UTC — check-in: pB770 quark 484, nearly complete
- 58 jobs of this project since 14:20 UTC, all exit 0 (38 solves, 20 contractions).  quark/glue/loops: pB770 484/500/500 of 500, pB754s 12/1/64 of 200.
- 15 jobs run now, all pB770.  26 solves left (14 run, 12 wait), then the last contractions: complete around 21:30 UTC if the GPUs stay.
- Effective user priority 19,964 (23,611 at 14:20; 17,157 on Dec 30): fair share is back to normal.  No pairnet jobs in the queue.
- No setting changed.  HMC DAGs stay on hold.  No fit before 500 quark configurations; blinded errors and forecast unchanged (48 / 47 / 44).  Quota 946.6 of 1099.5 GB;
  no new holds.  GPU-hours recorded since Dec 3: 11,752.

## 2027-01-01 22:30 UTC — pB770 COMPLETE (500/500/500): final blinded error 44 MeV; all eight central ensembles final
- Jobs of this project since 18:20 UTC: all exit 0 (81 up to 22:00: 52 solves, 21 contractions, 8 R-glueball; then the last 2 contractions of pB770).  DAG 44749118 complete.
- Final M4 v10 (500, registered rules, run once; results/pB770_M4_blinded_v10.json): 0- 36 ⊕ 24, 1- 20 ⊕ 21 MeV.  With the Amendment 5 term (6.1) 44 MeV (0-) and 30 MeV (1-);
  64 with 375.  Fixed windows [4,9]/[4,7]: statistical error 15 MeV (19 with 375), stable against the bin size.
- Halves (249/251): splittings agree within 1.1 sigma in all 16 window pairs.  The R-glueball alone differs: +38(9) MeV in [4,7] with bin 2, +40(15) with bin 8 (2.7 sigma);
  +16(5) in [3,6].  Measured early/late and high/low plaquette agree, so neither explains it.  It is in the list of known problems; no cut (registered plaquette test).
- a m_pi 0.1357(5), published 0.13593(140): agrees.  m_pi L = 4.3 (not 4.4 as in the checklist).
- Forecast with final samples: 44 MeV (without a = 0.135 fm 138); every public configuration 41; statistical part only 27.  Target 35 not reached.  (light_masses.py with a tag only
  prints; the file was rewritten with the full run, the other ensembles are unchanged.)
- configs/combined_inputs.json: all eight final, `strange` open.  10 unit tests of the combined fit and the final table pass.
- Outputs mirrored (500 + 500), then the 250 pB770 configurations cleared (187.5 GiB, list with LFNs in ~/rhadron_persist/deleted_pB770.log).  Quota 745.4 of 1099.5 GB.
- pB754s: 21 quark, 9 R-glueball of 64; 24 solves run.  Download of the other 136 configurations started (about 110 GB).
- HMC DAGs stay on hold.  GPU-hours recorded since Dec 3: 11,816.

## 2027-01-02 02:20 UTC — check-in: pB754s all 200 downloaded and submitted; pion mass agrees
- 146 jobs of this project since 22:00 UTC, all exit 0 (73 solves, 42 contractions, 31 R-glueball).  quark/glue/loops: pB754s 59/40/64 of 200; pB770 is complete.
- pB754s: download complete (200, every plaquette equal to the published one).  Plaquette test at 200: no cut (precision_plan.md, recorded and pushed before the submission).
  a m_pi = 0.1785(10) with 59 configurations, published 0.17671(129): +1.1 sigma, agrees.
- Submitted for the 136 new ones: loops 44798232 (28 jobs, priority 62), R-glueball 44798233 (glue_dag3, 1 configuration per job, priority 52), quark 44798234 (quark_dag2,
  priority 51, all cards of capability 7-9).  Code 9313ef4.  First 64: R-glueball 44794011 (24 left) and quark 44750796 (5 left) still run.
- pB781 (finite volume): first 10 of 198 downloading, to measure the cost per configuration (estimate 5 GPU-h).  The rest when pB754s is measured and cleared (quota guard).
- HMC DAGs stay on hold (> 50 configurations wait).  Blinded errors and forecast unchanged (44 MeV).  Quota 855.1 of 1099.5 GB before the pB781 download; no new holds.
  GPU-hours recorded since Dec 3: 11,937.

## 2027-01-02 06:20 UTC — check-in: pB754s 72 / 47 / 79; pB781 cost test submitted
- 52 jobs of this project since 02:20 UTC, all exit 0 (29 solves, 13 contractions, 7 R-glueball, 3 loops).  quark/glue/loops: pB754s 72/47/79 of 200, pB781 0/0/0 of 198.
- R-glueballs limit pB754s: 153 left, 7 in 4 h, none run at 06:20 (no free slot with 10.5 GB host memory; the solves reuse the 8 GB slots).  Changed 06:25: the waiting pB754s
  solves and quark_dag2/solve.sub no longer accept V100/A100/H100, so that these cards go to the R-glueballs.  Both job types are 7-9 times faster there; this only shifts
  the balance to the slower part.  UNDO when the R-glueballs have caught up.
- pB781: 10 configurations downloaded (plaquettes equal to the published ones; too few for the plaquette test, which follows with the full sample).  Submitted at priority 50:
  loops 44798352, R-glueball 44798353, quark 44798354; code 4ef632b.  The light solves need about 7,500 iterations if the factor 3.6 holds (pB770: at most 2,078); limit 10,000:
  check convergence in the first logs.
- HMC DAGs stay on hold.  Blinded errors and forecast unchanged (44 MeV).  Quota 863.3 of 1099.5 GB; no new holds.  GPU-hours recorded since Dec 3: 11,987.

## 2027-01-02 10:20 UTC — check-in: R-glueball jobs need half the host memory now; pB754s 86 / 47 / 190
- 56 jobs of this project since 06:20 UTC, all exit 0 (23 solves, 14 contractions, 19 loops), no R-glueball.  quark/glue/loops (10:42): pB754s 86/47/190 of 200, pB781 0/0/0.
- R-glueball jobs did not start because they requested 10.5 GB host memory and the slots of our solves have 8 GB.  The "9,766 MB" used so far for the request is a rounded-up number
  of HTCondor; the true peak was 8,737 MB.  Part of it was waste: the host copy of U, the temporal links of the four smeared copies (the paths are spatial) and a transfer
  buffer, each up to 1,152 MB.  Removed in rhadron/cli.py (code f04ed7a), new test tests/unit/test_glue_memory.py (bit-identical on the CPU).
- Validation on a real configuration (job 44798421, pB754s_s1_c0047, H100, 13.7 min): all 20 datasets equal to the old measurement within 1.1e-14 (rounding), labels equal; peak
  host memory 4,425 MB.  (pB754s has no measured configuration with the HYP1 line; that branch is covered by the unit test.)
- Deployed 10:42: code.tar.gz and request_memory 8 GB in glue_dag2, glue_dag3 (pB754s) and glue_dag (pB781), 66 waiting jobs by qedit.  R-glueballs (52) now take
  over every slot that a solve (51) leaves.  The reservation of V100/A100/H100 brought no R-glueball in 4 h and is undone.  All waiting solves and R-glueballs: 8 GB.
- pB781: first light solve converged, 3,455-5,186 iterations (limit 10,000), 2.3 times pB770 in the median (3.6 assumed): cheaper than estimated.  Cost after more jobs.
- HMC DAGs stay on hold.  Blinded errors and forecast unchanged (44 MeV).  Quota 863.3 of 1099.5 GB; no new holds.  GPU-hours recorded since Dec 3: 12,036.

## 2027-01-02 14:20 UTC — check-in: R-glueball fix works (23 in 4 h, none in the 4 h before); pB754s 94 / 70 / 200
- 56 jobs of this project since 10:20 UTC, all exit 0 (15 solves, 8 contractions, 24 R-glueball incl. the validation, 9 loops).  quark/glue/loops: pB754s 94/70/200 of 200,
  pB781 0/0/10 of 198.
- R-glueball jobs with code f04ed7a (22 files) start in the slots of ended solves; peak host memory at most 5.4 GB, no memory holds.  13 of them on an A100 at CHTC, 8 min each.
  The RTX 6000 cards (22.7 GB) are too small for them, so the solves keep those: both parts run (6 R-glueballs, 5 solves at 14:22).
- pB754s left: 130 R-glueballs (about 23 h at this rate), 106 quark configurations (about 2 days at 8 in 4 h, faster when the R-glueballs are done).
- r0/a pB754s with all 200 loops: 5.32(3)(2) (5.34(4)(3) with 64), same settings as before (bin 5, t = 5-8 weighted mean; the same rule gives the stored 5.19 for pB770).
- pB781 cost test: one light solve so far; the rest waits behind pB754s (priority 50).  Loops of the 10 done.
- HMC DAGs stay on hold.  Blinded errors and forecast unchanged (44 MeV).  Quota 863.4 of 1099.5 GB; no new holds.  GPU-hours recorded since Dec 3: 12,071.
