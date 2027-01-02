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

# Amendment 1 to the Definition of done (2026-12-22, BEFORE any dynamical unblinding)
Trigger: public N_f = 2+1 configurations of the SAME action (Iwasaki + NP clover) on JLDG/ILDG
(docs/jldg_survey_20261222.md; user decision 2026-11-27 "option A now, B if access").
## Ensembles (central fit = m_πL ≥ 4; every downloaded ensemble is validated before use: LIME/size/LFN,
## plaquette = MDC avePlaquette to 1e-12, and the published a m_π reproduced within 2σ on pB754)
| tag | source | β | lattice | (κ_ud, κ_s) | m_π (MeV) | m_πL | role |
|---|---|---|---|---|---|---|---|
| pB700 | PACS-CS | 1.90 | 32³×64 | 0.13700, 0.13640 | 702 | 10.3 | central |
| pB727 | PACS-CS | 1.90 | 32³×64 | 0.13727, 0.13640 | 570 | 8.4 | central |
| pB754 | PACS-CS | 1.90 | 32³×64 | 0.13754, 0.13640 | 411 | 6.0 | central; validation |
| pB770 | PACS-CS | 1.90 | 32³×64 | 0.13770, 0.13640 | 296 | 4.4 | central |
| pB781 | PACS-CS | 1.90 | 32³×64 | 0.13781, 0.13640 | 156 | 2.3 | variant fit only (FV) |
| pB754s | PACS-CS | 1.90 | 32³×64 | 0.13754, 0.13660 | 385 | 5.6 | strange-mass systematic |
| cC540, cC560 | CP-PACS/JLQCD | 2.05 | 28³×56 | 0.13540/0.13560, 0.13510 | ~700/~620 (measure) | ≥ 6 | a² (fine) |
| cA… (2 lightest) | CP-PACS/JLQCD | 1.83 | 16³×32 | κ_s 0.13710 | ~620-700 (measure) | ≥ 5.5 | a² (coarse) |
| dB700, dB570 | own HMC | 1.90 | 24³×48 | = pB700, ≈ pB727 | 702, 570 | 8, 6 | finite-volume check vs 32³ |
| dC54, dC56 | own HMC | 2.05 | 32³×64 | = cC540, cC560 | ~700, ~620 | ≥ 7 | FV check vs 28³ + statistics |
dB410 (own, 24³, κ_ud 0.13754) is superseded by pB754: HMC stopped after the pB754 validation.
Lattice spacings: our own r0/a (variational Wilson loops) on every ensemble, as before.
## Forecast (blinded, design-matrix, equal σ_e per ensemble)
σ_e = 25 MeV: 4 PACS-CS + β = 2.05 + β = 1.83 (+ dC54/dC56) → σ(S) ≈ 30 (28) MeV with a free a² term; without
β = 1.83: 68 MeV.  σ_e = 20: 24 (22) MeV.  Three spacings remove the dominant a² term of forecast v1.
Cost (measurement only for downloaded ensembles, ≈ 4-6 GPU-h per 32³×64 config, less for 28³/16³):
≈ 7,000-8,000 GPU-h → total ≈ 16,000 of the 20,000 ceiling; dB410 HMC (≈ 2,600) no longer needed.
**σ_target(S) = 35 MeV** (replaces 50 MeV; fixed before unblinding).  Stopping rule and wording unchanged.
## Data licence (conservative)
PACS-CS: MDC XML says CC BY 4.0 but the DOI/DataCite records say CC BY-NC-ND → treated as CC BY-NC-ND until
JLDG clarifies: non-commercial research use, configurations (raw or converted) are NOT redistributed and NOT
copied to OSDF/public storage; only derived correlators/results are published, with citations (PRD 79 034503,
DOIs 10.34845/PACS-CS.000001-6, ILDG, JLDG).  CP-PACS/JLQCD: CC BY 4.0 (PRD 78 011502; PRD 65 094507;
PRD 73 034501; PoS LAT2006 181).  Blinding: blind.offset(tag) applies to the new tags unchanged.

# Amendment 2: thermalisation cut (2026-12-23, BEFORE any dynamical unblinding)
Trigger: r0/a of dB700/dB570 fell by 3-4 % when later configurations were added; the plaquette of all 8 streams still relaxes
after n_therm = 500 (tau ≈ 185-200 trajectories; fitted bias at 500 = 6 sigma of the mean plaquette).
Rule (plaquette only; frozen before the effect on any mass was looked at): fit P_inf + A exp(-t/tau) to 50-trajectory blocks,
t > 300, all streams; the cut is the smallest multiple of 100 with mean bias ≤ 1 sigma (workflows/therm_cut.py).
Result: dB700 900, dB570 900.  dC54, dC56: determined by the same rule when their streams are long enough.  Once set for an
ensemble the cut is not changed.  Applies to all quantities (masses, m_pi, r0/a).  Bin size: r0/a uses bin 8 (Wilson loops
correlated over ≈ 3.5 configurations); splittings keep bin 2 (bin 8 gives the same error on dB700).
The downloaded ensembles are thermalised by their authors; the same plaquette fit is run on them before use and a cut is applied
only if it resolves a relaxation (Δchi² >= 9 for its 2 parameters; fixed 2026-12-24 before any of their masses except m_pi of
pB754 was measured).
Application to pB727 (2026-12-25 17:05 UTC, blinded; the only case so far where the literal rule fails).  With 90 configurations the fit
gave Δchi² 5.4 → no cut.  With 200 (one stream, trajectories 1310-5290) it gives 28.5 (12-18 with blocks of 100-500 trajectories), above
the threshold.  But tau runs to its upper bound (2000): the data show an upward drift over the whole stream, not a decay to a
plateau, so P_inf and the bias are not determined and no cut <= 3000 satisfies "bias <= 1 sigma".  DECISION: no cut; pB727 uses all its
configurations.  Reasons, none of which uses a mass splitting: (a) the rule cannot produce a cut; (b) size: ± 6e-5 in the plaquette
corresponds to ± 0.2 % in r0/a (slope from pB727, pB754, pB770), below its 1 % error; (c) first vs second half of the 90 measured: a m_pi
0.26268(65) vs 0.26164(66), r0/a at t = 6 5.03(5) vs 5.06(5).  This is a judgement, not the literal rule, and is to be stated
in the paper.  Fixed check, REPORTED and never used to choose: the pB727 splitting from the first and second half of its trajectories.
Result of the pB727 check (2026-12-27, 190 of 200, equal windows, differences only): first minus second half of the splitting between +2(46) and
+47(54) MeV in 16 window pairs, at most 1.1 sigma; R-glueball alone -15(9), -24(15).  The drift has no visible effect.
Application to pB754 (2026-12-26 22:15 UTC, before the 101 new configurations were measured; workflows/plaq_drift.py, all 322 plaquettes ever
downloaded): Δchi² 28.8 (11-22 with blocks of 100-400), all of it from stream 1 (22.7; stream 0: 3.4).  As for pB727 tau runs to its bound
(2000): an upward drift over the whole stream, no plateau, no cut can be defined.  Same DECISION as for pB727, by precedent: no cut.  Size:
± 1.2e-4 in stream 1, about ± 0.4 % in r0/a.  Fixed check, REPORTED and never used to choose: stream 0 vs stream 1, and first vs second half.
Application to pB770 (2026-12-27 02:15 UTC, 174 configurations, before the 52 new ones were measured): Δchi² 7.1 < 9 → no cut by the rule.
Repeated for the extensions (2026-12-27 21:05 UTC, before their measurement): cC540 (240) Δchi² 0.6, cC560 (212) 0.2 → no cut.  pB770 (250) 16.5, above
the threshold; tau at its bound (2000), stream 1 drifts upward (about ± 9e-5), no cut can be defined → no cut, by the pB727 precedent; stream and
half comparisons are reported.  All four PACS-CS ensembles have now shown a drift or relaxation, the CP-PACS/JLQCD ones none.
Application to pB700 (2026-12-25 21:25 UTC, before any measurement; 90 configurations, one stream, trajectories 2510-6400): Δchi² 17.2 with the
registered 50-trajectory blocks (8-11 with 100-300), tau ≈ 300: a relaxation is resolved.  CUT: trajectory > 2800 (bias 0.77 sigma), 81 of 90
kept (--min-cfg=281).  Planned 200 counts configurations after the cut.

# Amendment 3: more configurations per ensemble (2026-12-24, BEFORE any dynamical unblinding; based on ERRORS only)
Trigger: first blinded M4 on a central ensemble.  pB754, 85 configurations: error on S 31 (stat) ⊕ 24 (window) = 39 MeV (1⁻; 0⁻ 28 ⊕ 16);
the forecast of Amendment 1 assumed 25 MeV per ensemble.  Propagated with the same linear + a² fit (8 ensembles, equal errors;
this re-computation gives 33 MeV for σ_e = 25, Amendment 1 quoted 30): σ_e = 39 → σ(S) ≈ 51 MeV, above σ_target = 35.
The R-meson dominates (28 stat, R-glueball 18), so both more configurations and more sources would help; configurations help all channels.
Measured cost for 32³×64: 2 × 0.54 (solves) + 0.43 (contraction) + 0.29 (R-glueball) ≈ 1.8 GPU-h per configuration, not 4-6.
New planned sizes (public totals in brackets): pB754 200 (450), pB770 250 (800), pB727 200 (400), pB700 200 (399), cC540 and cC560 240,
cA825 and cA800 400 (800).  Cost of everything still to measure ≈ 3,000 GPU-h → total ≈ 12,500 of 20,000.
New forecast: σ(S) ≈ 33 MeV if all errors fall as 1/sqrt(N), ≈ 41 MeV if the window part does not fall at all.  The target stays
35 MeV; fit rules, cuts, channels and the stopping rule are unchanged.  Redo the forecast when pB754 has 99 and 200 configurations.
Order: finish the present samples and clear them from disk first (150 GB guard); then pB727, pB700, then the extensions (new
trajectories between the present ones), starting with those that reduce σ(S) most per GPU-h: cA800/cA825, pB770, pB754.
Addition (2026-12-24 11:15 UTC, still blinded): measured spacings are 0.135 (β = 1.83), 0.097 and 0.071 fm.  The forecast is 20-25 MeV with the
planned samples but 51-60 MeV without β = 1.83, so the result leans on an a² law that holds up to 0.135 fm.  The combined fit therefore
also REPORTS the result without β = 1.83 (combined.full → "without_coarse").  It never enters the average or the error; a shift
above 2σ of the difference is quoted as evidence for higher-order cutoff effects, next to the main result.
Correction and new order (2026-12-25 17:05 UTC, still blinded; workflows/forecast.py, errors only): the "present samples" figures quoted at
check-ins up to 13:15 UTC (45 MeV on 12-25) assumed that pB727 and pB700 were already measured as well as pB754.  With only what is measured it was 56
MeV, and is 56 MeV now.  pB700 was put last because DOUBLING it gains little; HAVING it gains most: 56 → 48 with 100 configurations
(pB754 to 200: 50, pB727 to 200: 50, pB770 to 250: 54).  New order: pB700 (90, then 200), pB754, pB770, cC*.  Planned sizes unchanged.
Scaling of the errors (2026-12-25 21:25 UTC, blinded, errors only; workflows/error_scaling.py on thinned subsets of cA800, cA825, pB770): in FIXED
windows the statistical error falls roughly like 1/sqrt(N) (cA800 31 → 13 MeV from 50 to 400 configurations).  In the frozen procedure the
statistical part falls more slowly (26 → 15-17) and the window part does not fall (0⁻ 23 → 51, 1⁻ 25 → 19).  Cause: the AIC weight of a window does not
depend on the size of its error, and more data let later, noisier windows in.  The "low" forecasts (all errors ~ 1/sqrt(N)) are
therefore not supported; the "high" ones (window constant) are the realistic ones: 49 MeV with the planned samples, 47 with pB754 400 and
pB770 500.  The target of 35 MeV is NOT expected to be reached with the frozen procedure by adding configurations.  The procedure stays
frozen; changing it while blinded would be a new amendment and is left to the user.

# Amendment 4: weights of the fit-window average (2026-12-26, BEFORE any dynamical unblinding; approved by the user on 2026-12-26)
Written and pushed BEFORE the synthetic test was run and before any candidate was applied to real data.
Trigger: blinded ERRORS only (Amendment 3, "Scaling of the errors"): with the frozen weights w ~ exp(-(chi² + 2k - 2n)/2) the window error does not fall
with more configurations, because the weight ignores the size sigma_i of each window's jackknife error.
Known at this point, to be disclosed: errors, and differences between windows of the same channel, of all ensembles.  Not known: any
unblinded dynamical splitting or ordering.
What may change: ONLY the window weights.  Unchanged: S/N cuts (4; R-glueball 10), plateau onset, windows (>= 3 points), correlated one-state fits,
binning, stat = jackknife with fixed weights, window error = weighted spread, error = stat ⊕ window, the combined fit.
Scope: dynamical ensembles only (all channels, both static actions).  The unblinded quenched results are not touched.
Candidates (no others will be tried):
  W0 frozen: exp(-AIC/2);  W1: exp(-AIC/2) / sigma_i;  W2: exp(-AIC/2) / sigma_i²;  W3: p-value(chi², dof) / sigma_i².
Synthetic test (workflows/window_weights.py): splitting meson - R-glueball with a known answer for each of the 8 ensembles.  Correlator =
ground state × [1 + r1 exp(-D1 t) + r2 exp(-D2 t)], drawn independently for the two channels: r1, r2 uniform in [0, 0.3], D1 uniform in 350-900 MeV,
D2 = D1 + 600 MeV.  Noise: relative fluctuations of the real binned correlators around their mean, resampled with common bins for both
channels, so the central values of the data do not enter.  300 experiments per ensemble at the present n; same with 4n for the scaling.
Stress test: r1 uniform in [0.3, 0.6].
A candidate PASSES if (a) the truth lies within the total error in >= 68 % of all experiments and >= 60 % in every ensemble; (b) |mean
bias| <= 0.3 × mean total error in every ensemble; (c) >= 60 % coverage over all experiments in the stress test.
SELECTION: among W1-W3 that pass, the smallest rms total error, averaged over ensembles (each relative to W0); it must be >= 10 % below W0, otherwise,
or if none passes, W0 stays.  The choice is final; results with W0 are always reported next to it, also after unblinding.
RESULT (2026-12-26 12:35 UTC; results/window_weights_test.json, 8 × 300 experiments per setting): NO CANDIDATE PASSES → W0 STAYS, final.
  rule | coverage all / worst ensemble (>= .68 / .60) | worst |bias|/error (<= .30) | stress coverage (>= .60) | rms error relative to W0
  W1   | .575 / .480 | 0.81 | .570 | 0.74
  W2   | .489 / .383 | 1.15 | .494 | 0.61
  W3   | .563 / .437 | 0.98 | .552 | 0.70
  W0   | .687 / .600 | 0.45 | .657 | 1.00   (reference; it would itself fail (b), on cA825 and cA800, and (c))
The new weights reduce the QUOTED error but hardly the real deviation from the truth (e.g. pB754 44 → 42 MeV rms), so they would only make
the result overconfident.  The window error of W0 is needed; the Amendment 3 reading "the weights are at fault" was wrong.  In the test W0's
error falls like N^-0.19 and its real deviation like N^-0.24 (factor 0.76 and 0.72 for 4 N): slowly, but it falls.
Finding to carry into the final error budget: on the coarse ensembles the test shows a bias of about -13 MeV (0.4-0.45 of the error) from
excited states of the assumed size.  It depends on the assumed contamination, so no correction is applied; it is to be discussed with the result.
Observed errors of cC540/cC560 (143, 152) are far above the typical 60 of the test: unusual noise, or something the model lacks.

# Amendment 5: slow autocorrelation of the R-glueball on the PACS-CS ensembles (2026-12-27 15:40 UTC, BEFORE any dynamical unblinding)
Trigger: the registered half-versus-half check of pB754.  The R-glueball energy is higher in the first than in the second half of its trajectories
by 44(12) MeV ([3,6], bin 8; 37(7) with bin 2), in both streams (35(11), 40(9)); pB770 20(12), pB727 -13(12), pB700 5(11).  The
plaquette drift is too small to explain it (about 6 MeV).  In all four the sixths of the streams scatter by about twice their bin-2 errors: a slow mode
that bin 2 does not cover.  Known: errors and these differences.  Not known: any unblinded dynamical splitting.
Size (workflows/bin_error.py, bin 2 → 8): the R-glueball error grows by 1.3-1.8 on pB*, not on cA* and cC*; the statistical error of the splitting grows by
0-20 % because the meson dominates it.  The splittings of the halves agree (pB754: 0.6-1.4 sigma, pB727: ≤ 1.1).
RULE: fits, windows, weights and central values stay as they are (bin 2).  For the pB ensembles the statistical error of every splitting to the R-glueball
gets an extra term in quadrature: sqrt(max(0, e8² - e2²)), where e_b is the R-glueball error with bin b in window [4,7] of bin_error.py.  Present size:
8-12 MeV per ensemble.  It can only enlarge the error.  The half-versus-half and stream comparisons are reported with the result.
OPEN: the pB754 difference is 3.7 sigma even with bin 8 (four ensembles were looked at).  Repeat with every later extension.

# Amendment 6: extensions pB754 → 400 and pB770 → 500 (2026-12-28 13:20 UTC, BEFORE any dynamical unblinding; based on ERRORS only)
Known: errors, half-versus-half differences.  Not known: any unblinded dynamical splitting.
Reason: σ(S) 45 MeV with the planned samples (pB770 at 212 has 57 MeV, more than at 171, because its window average moved to later times);
42 MeV with both extensions; no other pair of ensembles gains as much per GPU-h.  Cost: 450 configurations x 2.4 GPU-h (measured today: solve
0.86 h x 2, contraction 0.35 h, R-glueball 0.29 h) ≈ 1,100 GPU-h → total ≈ 14,000 of 20,000.
RULE: the sizes 400 and 500 are final numbers; the run is not stopped earlier or later because of a result, except for the GPU ceiling or missing files.
Fits, windows, weights, cuts and Amendment 5 unchanged; plaquette test (Amendment 2) and half-versus-half check repeated at the final size.  The 35 MeV
target is still not expected.  Order: pB754 in batches that fit the disk guard, pB770 after its present 250 are cleared.
Plaquette test of pB754 at 270 (2026-12-28 17:22 UTC): dchi2 11-32, tau at the bound 2000, no cut definable → no cut (precedent pB727); final test at 400.
Final plaquette test of pB754 at 400 (2026-12-28 21:30 UTC, before the last 130 were measured): registered fit (all streams, 50-trajectory blocks) dchi2 32.4,
tau at the bound 2000 → no cut (precedent pB727).  Stated for completeness: stream 1 ALONE in 50-trajectory blocks gives tau 461 and a cut at 3300, but not in
200-trajectory blocks (tau at the bound); per-stream fits are not the registered rule, so no cut follows.  The half-versus-half comparison covers this.
Plaquette test of pB770 at 320 (2026-12-29 01:33 UTC, before the 70 new ones were measured): registered fit dchi2 19.1, tau at the bound 2000 → no cut
definable → no cut (precedent pB727); final test at 500.
Plaquette test of pB770 at 383 (2026-12-29 05:42 UTC, before the 63 new ones were measured): registered fit dchi2 21.5, tau at the bound → no cut, as before.
Half-versus-half check of pB754 (2026-12-29 09:44 UTC; 353 configurations, 400 for the R-glueball alone; differences only).  Splittings: first minus second half
negative in all 16 window pairs, largest -84(35) MeV (1⁻, [4,9]/[4,7]; 2.4 sigma; was 1.8 at 200, 1.5 at 268).  R-glueball alone +33(9) MeV ([3,6], bin 8).
Tested causes (workflows/glue_drift.py): measurement batch, late minus early -3(6) MeV → excluded; plaquette, high minus low -9(6) MeV per 15.5e-5, and the halves
differ by -6.1e-5 → about 4 MeV, too small.  Unexplained.  No rule, window or cut is changed; to be reported with the result, and repeated at 400.

# Amendment 7: pB754, halves of the run disagree; what will be reported (2026-12-29 14:02 UTC, BEFORE any dynamical unblinding)
Final half-versus-half check of pB754 (400, 199/201; differences only): splittings first minus second half negative in all 16 (correlated) window pairs, -41 to
-93 MeV, largest -93(33) (0⁻, [4,9]/[4,7]; 2.8 sigma; 1.8 at 200, 1.5 at 268, 2.4 at 353).  R-glueball alone +33(9) ([3,6], bin 8), R-meson alone -8 to -48,
≤ 1.6 sigma.  Streams 0 and 1 agree on the splitting (≤ 0.8 sigma).  Causes excluded: see above (batches, plaquette).  Unexplained; one of eight ensembles was
expected to show 2.8 sigma by chance with about 4 % probability, so a fluctuation is possible but not likely.
Known: this difference and all errors.  Not known: any unblinded dynamical splitting, or in which direction pB754 pulls the combined result.
RULE: pB754 stays in the central fit with all 400 configurations, its error and window rule unchanged.  Next to the result the combined fit ALSO REPORTS the value
without pB754 (combined.full → "without_unstable"), its shift and error.  It never enters the average or the error, and never decides which number is
quoted as central.  A shift beyond 1 sigma of the quoted error is stated in the abstract of the result, not only in a table.

Final plaquette test of pB770 at 500 (2026-12-29 18:00 UTC, before the last 117 were measured): registered fit dchi2 25.4, tau at the bound → no cut (precedent pB727).
Final plaquette test of pB754s at 200 (2027-01-02 02:22 UTC, before the 136 new ones were measured): registered fit dchi2 10.3 (threshold 9), tau at the bound 2000 →
no cut (precedent pB727).  Stated for completeness: stream 1 ALONE in 50-trajectory blocks gives tau 247 and a cut at 800, not in 200-trajectory blocks; per-stream fits
are not the registered rule, so no cut follows.

# Amendment 8: strange-mass systematic, static action and thresholds, exact recipes (2026-12-29 22:06 UTC, BEFORE any dynamical unblinding)
Known: errors only.  Nothing of pB754s has been measured.  Code: rhadron/analysis/spectrum.py (tested on synthetic files; refuses blinded ones).
- Strange mass: the simulated m_s - m_ud is too heavy by a fraction f = 0.165 (from kappa_s 0.13640 vs 0.13663).  Systematic of every channel = f x |E(us) - E(ud)|
  of the same J^P (twice that for ss; J^P = 1- for R-baryons): valence slope, also taken as the bound of the sea effect in ud channels.  Direct check: pB754s
  minus pB754, scaled to the physical kappa_s, is REPORTED with its error; it replaces the systematic only if it is larger AND above 2 sigma.  Reason: its
  expected error (about 45 MeV) is far larger than the expected effect; using |difference| always would add noise to the budget.
- Static action: |HYP1 - HYP2| of the combined results, in quadrature.
- Thresholds: R-glueball + pi (ud), + K (us), + eta (ss), + N (R-baryon), with EXPERIMENTAL light-hadron masses (they are the values at the physical point);
  Delta_conv = E(R-baryon) + m_pi - E(R-meson) - m_N from jackknife differences.  Categories: the pre-committed wording, with the total error.
- pB781 (registered finite-volume variant): estimated 5 GPU-h per configuration (light solve about 3.6 times pB770), about 1,000 GPU-h for 198.  Measured after
  pB770 and pB754s; the first 10 configurations test the cost.
