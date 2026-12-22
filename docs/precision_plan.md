# Path to a physical prediction with reduced errors (user request 2026-11-27)

User: "Do whatever you need to do to get to a solid physics prediction for the physical mass
splittings and ordering … get the error bars reduced."  Interpreted as approval of Stage C (lighter
dynamical pions, second dynamical spacing) within the 20,000 GPU-h ceiling.

## Error budget at M4 (β = 6.0, 293 cfgs)
Splittings to the R-glueball: total ≈ 0.13–0.18 r0, dominated by the fit-window systematic (≈ 2×
statistical), mainly from the R-glueball reference (aE error 0.0215).  → better operators (earlier
plateaus) matter more than raw statistics.

## Actions
A. Quenched β = 6.0: quark data on all 600 cfgs (16 sources for the new 300). [DAG qA60_quark_all]
B. Enlarged R-glueball basis on all quenched cfgs: 4 smearing levels, + rectangle loop, t_max + 2.
   [DAGs q*_glue_v2]  Old (2-level) files kept in ~/rhadron_persist/correlators/*/gluelump_v1;
   analyses never mix bases (modal-shape filter).
C. Cross-correlators between equivalent quark operators → 4×4 GEVP (R-mesons per j^P and flavour,
   R-baryon groups (8,½), (8,3/2), (1,½)); re-contraction of stored propagators. [qA60_recontract_x]
D. Stage C dynamical ensembles: dB410 (κ_ud 0.13754, 24³×48) generated here; dB300 dropped (cost, wall-clock) unless PACS-CS 32³×64 configs are obtained via ILDG;
   HMC benchmarks first (cluster 43307054).
E. Second dynamical lattice spacing (continuum limit): parameters from docs/stageC_parameters.md
   (literature lookup in progress).
F. Final analysis: splittings ΔΛ̄ in r0 (or w0) units, combined fit
   ΔΛ̄(m_π, a) = ΔΛ̄_phys + c1 (m_π² − m_π,phys²) + c2 a² (+ alternative forms for the model
   average), AIC model averaging over fit forms; errors: stat ⊕ fit-window ⊕ chiral-form ⊕ a² form ⊕
   static action (HYP1 vs HYP2) ⊕ scale ⊕ finite volume (m_πL ≥ 4).  Quenched results serve as a
   cross-check (they do not enter the physical prediction).
G. Statistical improvements if still needed: all-mode averaging (cheap sloppy solves on many more
   source sites + exact bias correction), more sources per configuration.

## Budget (estimate, GPU-h)
Spent so far ≈ 1,500.  A ≈ 150, B ≈ 200, C ≈ 50; Stage B (dB700, dB570) ≈ 250 HMC + 600 measurements;
Stage C dB410 ≈ 400 + 300, dB300 ≈ 1,500 + 800 (to be measured); second spacing ≈ 4,000–6,000.
Total ≈ 10,000–12,000 GPU-h < 20,000.

# Definition of done (fixed 2026-12-22, before any dynamical unblinding)
User (2026-12-22): "Keep working on this until I get definitive answers for the physical mass spectrum."

## Deliverable
Splittings Λ̄_i − Λ̄_{R-glueball 1⁺⁻} at the physical pion mass and a → 0, N_f = 2+1 (dynamical ensembles
only; quenched = cross-check), for every PLAN §1.3 channel that is computed, each with the full error budget
stat ⊕ fit window ⊕ chiral form ⊕ a² form ⊕ static action (HYP1 vs HYP2) ⊕ scale (r0) ⊕ finite volume ⊕
strange-mass mistuning.  Plus Δ_conv and the strong-decay thresholds (lightest state + π, + K, + η, + N for
R-baryon conversion) evaluated AT the physical pion mass, so every level is labelled "stable" or "above
threshold".  The table is also re-expressed relative to whichever state is lightest.
Channels not computed (isoscalar g̃(uū+dd̄)/√2 disconnected diagrams and its mixing with the R-glueball;
decuplet R-baryon if absent) are listed explicitly as limitations, with a quoted estimate of their likely
effect, unless they are computed before unblinding.

## Extrapolation (fixed now)
Combined fit ΔΛ̄(m_π, a) = ΔΛ̄_phys + c1 (r0²m_π² − r0²m_π,phys²) + c2 (a/r0)², alternatives:
(i) + c3 (r0 m_π)³ when ≥ 4 pion masses, (ii) c2 = 0, (iii) drop the heaviest pion mass.  Central value and
"chiral form" / "a² form" systematics from AIC model averaging over these forms (spread of the weighted models).
r0 = 0.5 fm (scale systematic: r0 = 0.47–0.50 fm).  Finite volume: m_π L ≥ 4 required for the central fit;
ensembles below are kept only in a variant fit (spread → FV systematic).

## Stopping rule (precision, never significance)
- Primary quantity: S = Λ̄(lightest g̃qq̄, S-wave, max of 1⁻ and 0⁻ errors) − Λ̄(R-glueball).
- A target total error σ_target on S is chosen from the BLINDED error budget forecast (logged before
  unblinding, with the GPU-h it costs).  Unblind once, when σ_total(S) ≤ σ_target, or when the
  20,000 GPU-h ceiling or the calendar limit agreed with the user is reached — whichever comes first —
  reporting the precision achieved.
- No data are added and no cut, window or fit form is changed because of the unblinded value.  Post-
  unblinding changes are allowed only to fix demonstrated bugs, are logged, and the pre-fix result is kept.

## Pre-committed wording (|S| and σ = total error, after unblinding)
- |S| ≥ 3σ: "ordering resolved: the lightest R-hadron is X, by S ± σ MeV".
- 2σ ≤ |S| < 3σ: "X is favoured to be lightest (S ± σ MeV)".
- |S| < 2σ: "the R-glueball and the lightest R-meson are degenerate within D MeV (95% CL)", with
  D = |S| + 2σ.  A small quantified D is a definitive answer; an ordering is not claimed.
Same three categories for Δ_conv (sign of R-meson + N → R-baryon + π) and for each level vs its threshold.

## Why these choices (vs the parent session's draft)
- The total error includes strange-mass mistuning (self-generated PACS-CS κ_s gives m_K not tuned).
- "Degenerate" is given a 95% CL bound D so that it is a number, not a non-result.
- Unblinding can also be triggered by the budget/calendar cap, so the stopping rule cannot run forever.

# Forecast v0 (2026-12-22, blinded errors only; to be refined with GPU-h accounting and dB410/β=2.05 data)
Blinded per-ensemble total error on S (ud S-wave − R-glueball, HYP2, rule C/σ ≥ 10):
dB700 48 MeV (228 cfgs; stat 0.013, window 0.021 a⁻¹ → window dominates), dB570 34 MeV (108 cfgs; stat
0.013, window 0.009).  dB410: 8 cfgs, not yet measured.  dC54: 44 quark cfgs, R-glueball in progress.
Propagation (equal per-ensemble error σ_e): linear chiral fit 700/570/410 → physical point ×1.5 σ_e;
a² term from one β = 2.05 pair (two-point extrapolation weights −1.13/+2.13 as quenched) ×≈2.4 →
(a) planned statistics (σ_e ≈ 30 MeV): ≈ 45 MeV with c2 = 0, ≈ 100 MeV with free c2; AIC-averaged ≈ 60-80 MeV.
(b) AMA / more sources: reduces stat only; window systematic is comparable → ≲ 25% gain.
(c) m_π ≈ 300 MeV point: needs m_πL ≥ 4 → L ≥ 2.6 fm → 32³ at a ≈ 0.09 fm; est. several thousand GPU-h and
    weeks of HMC; chiral lever ×1.5 → ×1.2 only.
Dominant terms: (1) the a² extrapolation (only one finer-spacing pair, at heavy pions), (2) fit-window
systematic (R-glueball plateau).  Effort goes first to dC54/dC56 statistics + measurements and to the
R-glueball operator/plateau, not to a 300 MeV ensemble.  σ_target to be fixed after forecast v1.

# Physics checks for a physical claim (status 2026-12-22)
- 410 → 135 MeV extrapolation: lever ratio x_phys/x_min = 0.12; model dependence via the AIC forms above.
- Finite volume: L ≈ 2.2 fm everywhere: m_πL ≈ 4.5 (dB410), 6.3 (dB570), 7.9 (dB700), ≈ 7.9 (dC54), dC56 TBD.
  All ≥ 4; direct volume check not planned unless a FV-sensitive channel appears (estimate ∝ e^{-m_πL}).
- Autocorrelation: configs every 10 trajectories, 4 streams: τ_int of plaquette and of C_RG(t=4) per stream —
  TO DO (forecast v1); bin size chosen ≥ 2 τ_int.
- Strange mass: PACS-CS κ_s = 0.13640 vs physical-point 0.13663 (0911.2561): heavy by ~10% in m_s; affects
  us/ss channels directly, ud only via the sea → strange-mistuning systematic from κ_s interpolation of the
  valence s channels.
- Isoscalar g̃(uū+dd̄) and mixing with the R-glueball (PLAN §1.3): not computed (disconnected loops);
  stated as a limitation with an estimate unless computed before unblinding.

# Forecast v1 and σ_target (2026-12-22, blinded; supersedes v0) — results/gpu_accounting_20261222.md
Measured costs (GPU-h per saved config, HMC + measurement): dB700 2.0 + 1.7, dB570 3.1 + 1.9, dB410 5.8 + ~3 (est.),
dC54 2.5 + ~4 (est.; glue cost not yet representative), dC56 3.7 + ~4 (est.).  HMC duty: 45-67% of billed GPU
time is trajectories (rest startup/I-O/eviction rework).  Plaquette τ_int ≤ 9 traj < 1 saved config (every 10):
configurations ≈ independent; bin size 2 is conservative.
Spent ≥ 6,017 GPU-h since 2026-12-03 (history before that rotated away) + ≈ 2,000-2,500 earlier (resources_used.md)
→ ≈ 8,000-8,500 of the 20,000 GPU-h ceiling.
Combined-fit projection (design matrix of the Definition-of-done fit, equal per-ensemble errors σ_e on S):
| scenario | σ(S_phys) free a² | c2 = 0 |
|---|---|---|
| current-ish (σ_e ≈ 40 MeV) | 81 | 53 |
| planned: dB700/dB570 400, dB410/dC54/dC56 300 cfgs (σ_e ≈ 25) | 51 | 33 |
| planned with σ_e ≈ 20 | 41 | 26 |
| + light β = 2.05 point (m_π ≈ 410, 32³) | 40 | — |
| + 300 MeV at β = 1.90 | 46 | — |
| without dB410 | 64 | — |
Planned statistics cost ≈ 7,400 GPU-h more (dB410 ≈ 2,600, dC56 ≈ 2,100, dC54 ≈ 1,300, dB570 ≈ 1,100, dB700 ≈ 300)
→ total ≈ 16,000 GPU-h, calendar ≈ 2-3 weeks (dB410/dC56 HMC at ~20 cfgs/day across 4 streams).
A light β = 2.05 ensemble (32³, m_π ≈ 410) would cost ≈ 6,000+ GPU-h and ≥ 4 weeks: exceeds the ceiling.
Dominant term: the a² coefficient (the β = 2.05 points sit at heavy pions only); then per-ensemble window systematics.
**σ_target(S) = 50 MeV total** (fixed now, before unblinding), reachable within the ceiling with the planned
statistics.  If the user authorises the light β = 2.05 ensemble, σ_target becomes 40 MeV.
