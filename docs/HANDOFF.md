# HANDOFF — current state (update at the end of every working turn and check-in)

## NEEDS USER
- DECISION (budget, 2026-12-22): forecast v1 (docs/precision_plan.md) gives σ(lightest R-meson − R-glueball)
  ≈ 50 MeV at the physical point within the 20,000 GPU-h ceiling (≈ 16,000 total, 2-3 weeks).  A third,
  light β = 2.05 ensemble (32³, m_π ≈ 410 MeV) would bring it to ≈ 40 MeV for ≈ 6,000 more GPU-h (total ≈ 22,000)
  and ≥ 4 more weeks.  Default if no answer: stay within 20,000, target 50 MeV.

GOAL (user, 2026-12-22): "Keep working on this until I get definitive answers for the physical mass spectrum."
Done = docs/precision_plan.md "Definition of done".  Check-ins must ADVANCE the work, not only monitor.
Push this file at least every 24 h (a watchdog reads "Last update").  The parent session cannot be messaged;
this file is the channel to the user.

Last update: 2026-12-22 09:10 UTC (next check-in 15:10 UTC).  Branch `claude/osg-execution`.  Full history: docs/logbook.md.

## Restart checklist (fresh session, no old context)
1. Read CLAUDE.md, this file, the last ~5 logbook entries; `git status` → commit leftovers.
2. `tail ~/rhadron_persist/heartbeat.log` (cron every 6 h at :17; `ap23_in_collector=0` = AP cannot run jobs).
3. `condor_q llee -dag -nobatch`, `condor_q llee -hold -af ClusterId HoldReasonCode HoldReason`.
   Codes 12/13/47 are auto-released by cron; anything else (e.g. 32 = input > 5,000 MB) needs action.
4. Rescue DAGs: `ls /scratch/llee/rhadron/data/*/*dag*/*.rescue*` → fix cause, `condor_submit_dag` again.
5. Compare config counts scratch vs OSDF (heartbeat line does this: `ens=scratch/osdf`).
6. Write a dated logbook entry, update this file, commit, push.

## Milestones / gates
- M0–M3 passed.  M4 passed and unblinded once (2026-11-26, quenched β = 6.0); user review done.
- M2/M4 quenched continuum: DONE (two spacings β = 6.0, 6.2; ordering g̃g vs g̃qq̄ 1⁻ undecided, see logbook 2026-12-21).
- M5 Stage B (dB700, dB570) + Stage C (dB410; β = 2.05 dC56/dC54 second spacing): HMC + measurements,
  dynamical M4 BLINDED; R-glueball window rule C/σ ≥ 10 FROZEN 2026-12-22 (m4.GLUE_SN_MIN).

## BLOCKER resolved 2026-12-22 00:17 UTC (ap23 back in the collector; jobs running).

## In flight (DAGMan cluster IDs; all idle while the blocker lasts)
| DAG (dir under /scratch/llee/rhadron/data) | cluster | produces | when done |
|---|---|---|---|
| dB700/dag | 43306882 | HMC 4 streams, configs | extend measurements (manifest quark/glue) |
| dB570/dag, dB570/dag_s2 | 43306883, 43519915 | HMC | same |
| dB410/dag_v2 | 44542113 | HMC 20-traj segments to 1500, light_split 2, n_outer 12; excludes H100 80GB HBM3, rails06 | first measurements when ≥ 40 cfgs (now 8) |
| dC56 glue_dag / quark_dag | 44558073 / 44558074 | 40 cfgs (first dC56 measurements) | dC56 m_π, blinded M4 |
| dB700 glue_dag / quark_dag | 44542378 / 44542379 | 84 new cfgs | dB700 blinded M4 v4 |
| dB570 glue_dag / quark_dag | 44542380 / 44542381 | 68 new cfgs | dB570 blinded M4 v4 |
| dC56/dag | 43395415 | HMC β = 2.05 | start measurements (≤ 10 cfgs/glue node!) |
| dC54/dag | 43395416 | HMC β = 2.05 | extend measurements |
| qA62/glue_dag | 43307028 | enlarged R-glueball basis 133/136 | rerun qA62 M4 v3 |
| dC54/glue_dag | 44530627 | R-glueball, 44 cfgs, 6 nodes | dC54 blinded M4 |
Finished: qA62 recontraction 44523826 (396/396, cross-correlators in data/qA62/quark/out).

## Next actions
1. Forecast v1 (precision_plan): GPU-h spent (results/gpu_accounting_20261222.md, being produced), HMC
   cost/config per ensemble, τ_int per stream, then fix σ_target and log it BEFORE unblinding.
2. dC54: when glue DAG 44530627 finishes → regenerate glue (--batch 10!, ≥ 40 GB, --mem 16GB) + quark DAGs
   (gpureq ≥ 39 GB) for the 60 new cfgs; add `priority = 40/34` to the generated .sub files before submitting.
3. dB410: first measurements at ≥ 40 cfgs (quark gpureq ≥ 20 GB; MG may pay off at this mass).
4. (done) frozen rule on quenched: negligible shift; quenched_continuum_v2.json.
5. Combined chiral-continuum fit code (rhadron/analysis: AIC over forms in Definition of done), tested on blinded data.
Tools: `~/rhadron_venv/bin/python workflows/manifest.py …` (host h5py+git); analysis in
`apptainer exec -B /scratch …/rhadron-gen-v2.sif python3 -m rhadron.analysis.…`; plots in rhadron-v2.sif.

## Open decisions
- Dynamical R-glueball window rule (C/σ ≥ 10) — freeze before unblinding (agent decides, logged).
- dB300 dropped unless PACS-CS configs via ILDG (user decision 2026-11-27).

## Where data lives
- Scratch: /scratch/llee/rhadron/data/<ens>/{s*/out, quark/out, *dag*}; blind secret /scratch/llee/rhadron/blind/secret.
- Persist (home): ~/rhadron_persist/{correlators,blind,renders,benchmarks,workflows}; heartbeat.log, persist.log.
- OSDF: /ospool/uc-shared/project/futurecolliders/llee/rhadron/{configs,images}.
- Git: code, configs, results JSON, figures (results/visuals).

## Safety net
ap23 crontab: `17 */6 * * * $HOME/RHadronSpectrum/workflows/cron_persist.sh` (persist + release 12/13/47 +
heartbeat).  Other crontab lines belong to another project — leave them.
