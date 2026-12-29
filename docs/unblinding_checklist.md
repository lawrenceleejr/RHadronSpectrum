# Checklist for the single dynamical unblinding (started 2026-12-29; nothing is unblinded yet)
Rules: docs/precision_plan.md ("Definition of done", Amendments 1-7).  This file only tracks what is ready.

| Item | State |
|---|---|
| Final blinded M4 per central ensemble | done: pB700 v5 (--min-cfg=281), pB727 v7, pB754 v9, cC540 v6, cC560 v7, cA825 v3, cA800 v3; pB770: OPEN until 500 |
| r0/a (results/r0_v2.json) | done for all but the last pB770 loops |
| a m_pi, a m_N, a m_etas (results/light_masses.json, workflows/light_masses.py) | done; rerun for pB770 at 500.  pB700, pB727, pB754, pB770 agree with the published a m_pi within its error |
| Amendment 5 term: `glue_extra` in combined.load_points | code done, tested; values from bin_error.py at the final samples (about 8 MeV, in lattice units) |
| Combined fit, scale variant (r0 = 0.47 fm), without_coarse, without_unstable | code done, tested on synthetic data |
| Static action HYP1 vs HYP2 | HYP1 channels are in every M4 file; the difference of the combined results enters the budget: script OPEN |
| Decay thresholds and Δ_conv at the physical point | m_pi, m_N, kaon from m_K² = (m_pi² + m_etas²)/2: chiral extrapolation of a m_N and script OPEN |
| Strange-mass mistuning | registered ensemble pB754s (kappa_s 0.13660, 200 configurations): NOT measured; first 64 downloading.  Same-sea estimate from the us, ss channels: script OPEN |
| Finite volume | central ensembles have m_pi L ≥ 4.4.  Registered variant pB781 (m_pi L = 2.3): NOT downloaded (pacs_fetch.py cannot parse its two-letter stream names).  dB700 (168), dB570 (49) vs pB700, pB727 blinded until the unblinding; dC54, dC56: no post-cut sample |
| Channels not computed | isoscalar R-meson and its mixing with the R-glueball: limitation, estimate to be written BEFORE unblinding: OPEN |
| Known problems to be reported | pB754 halves (Amendment 7), R-glueball drift pB754/pB770, no plaquette cut on pB* although a drift is seen, about -13 MeV bias of the window average on coarse ensembles (synthetic), errors that jump with the window average, sigma_target 35 MeV not reached |
| Trigger | target not reachable (forecast about 40 MeV): the stopping rule then unblinds at the GPU ceiling or a limit agreed with the USER.  Ask the user before unblinding |
