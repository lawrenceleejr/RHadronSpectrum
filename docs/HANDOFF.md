# HANDOFF — current state (update at the end of every working turn and check-in)

## NEEDS USER
- (resolved 2026-12-22) Budget question: public same-action ensembles (PACS-CS + CP-PACS/JLQCD) bring the
  forecast to σ(S) ≈ 30 MeV within the 20,000 GPU-h ceiling; σ_target now 35 MeV (precision_plan amendment 1).
- (optional, licence) PACS-CS configs: MDC XML says CC BY 4.0, the DOI/DataCite records say CC BY-NC-ND.  We treat
  them as CC BY-NC-ND (research use, no redistribution of configs).  If you want CC BY confirmed, JLDG contact is
  listed in docs/jldg_survey_20261222.md.

GOAL (user, 2026-12-22): "Keep working on this until I get definitive answers for the physical mass spectrum."
Done = docs/precision_plan.md "Definition of done".  Check-ins must ADVANCE the work, not only monitor.
Push this file at least every 24 h (a watchdog reads "Last update").  The parent session cannot be messaged;
this file is the channel to the user.

Last update: 2026-12-22 15:10 UTC (next check-in ~20:50 UTC).  Branch `claude/osg-execution`.  Full history: docs/logbook.md.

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

## Next actions (plan = precision_plan.md "Amendment 1")
1. pB754 validation: 40 cfgs fetched (data/pB754) → quark DAG (light hadrons; manifest quark, gpureq ≥ 39 GB,
   prio 34) → a m_π vs published 0.18903(79) (2σ).  Re-check MDC plaquettes of pB754 files converted before the
   MDC check was added (loop in logbook 2026-12-22).  Then: stop dB410 HMC (DAG 44542113), log it.
2. Downloads: workflows/fetch_queue.sh running (nohup; log /scratch/llee/rhadron/data/fetch_queue.log;
   per-ensemble data/<tag>/fetch.log).  If the AP rebooted or it died: `nohup workflows/fetch_queue.sh &` (idempotent).
   Tags: pB754 pB770 pB700 pB727 pB754s pB781 (PACS-CS β1.90 32³), cC540 cC560 (β2.05 28³), cA825 cA800 (β1.83 16³).
3. Measurements per downloaded ensemble (yaml per tag, like configs/ensembles/pB754.yaml): glue --batch 4 for 32³
   (converted h5 0.8 GB; 5 GB input limit), 8 for 28³, 20 for 16³
   + quark + Wilson loops (r0/a); dC54 glue regen when 44530627 finishes.
4. Combined chiral-continuum fit code (AIC over forms), tested on blinded data.
5. dC54/dC56 HMC: keep (FV check + statistics) unless budget tightens.
Tools: `~/rhadron_venv/bin/python workflows/manifest.py …`; analysis in `apptainer exec -B /scratch
…/rhadron-gen-v2.sif python3 -m rhadron.analysis.…`; plots in rhadron-v2.sif.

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
