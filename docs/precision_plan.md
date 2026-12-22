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
