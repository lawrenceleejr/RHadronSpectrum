# Checklist for the single dynamical unblinding (started 2026-12-29; nothing is unblinded yet)
Rules: docs/precision_plan.md ("Definition of done", Amendments 1-7).  This file only tracks what is ready.

| Item | State |
|---|---|
| Final blinded M4 per central ensemble | done: pB700 v5 (--min-cfg=281), pB727 v7, pB754 v9, cC540 v6, cC560 v7, cA825 v3, cA800 v3, pB770 v10 (500) |
| r0/a (results/r0_v2.json) | done for all central ensembles |
| a m_pi, a m_N, a m_etas (results/light_masses.json, workflows/light_masses.py) | done (pB770 at 500).  pB700, pB727, pB754, pB770 agree with the published a m_pi within its error |
| Amendment 5 term: `glue_extra` in combined.load_points | code done, tested; values from bin_error.py at the final samples (about 8 MeV, in lattice units) |
| Combined fit, scale variant (r0 = 0.47 fm), without_coarse, without_unstable | code done, tested on synthetic data |
| Static action HYP1 vs HYP2 | code done (rhadron/analysis/spectrum.py), tested on synthetic files |
| Decay thresholds and Δ_conv | code done (spectrum.py, experimental light-hadron masses), tested on synthetic files |
| Strange-mass mistuning | recipe: Amendment 8, code done.  pB754s: all 200 downloaded and submitted 2027-01-02 |
| Finite volume | central ensembles have m_pi L ≥ 4.3.  Registered variant pB781 (m_pi L = 2.3): first 10 submitted 2027-01-02 as cost test (198 public, five short streams; about 1,000 GPU-h; after pB770 and pB754s).  dB700 (168), dB570 (49) vs pB700, pB727 blinded until the unblinding; dC54, dC56: no post-cut sample |
| Channels not computed | isoscalar R-mesons: docs/isoscalar_limitation.md (written 2026-12-30; fixes the wording) |
| Known problems to be reported | pB754 halves (Amendment 7), R-glueball drift pB754/pB770, no plaquette cut on pB* although a drift is seen, about -13 MeV bias of the window average on coarse ensembles (synthetic), errors that jump with the window average, sigma_target 35 MeV not reached |
| Input file configs/combined_inputs.json | written by workflows/combined_inputs.py; all 8 ensembles final, the pB754s entry OPEN |
| Trigger | target not reachable (44 MeV with the final samples): the stopping rule then unblinds at the GPU ceiling or a limit agreed with the USER.  Ask the user before unblinding |
