# HANDOFF — current state (update at the end of every working turn and check-in)

Last update: 2026-12-21 20:45 UTC (check-in scheduled 2026-12-22 02:44 UTC).  Branch `claude/osg-execution`.  Full history: docs/logbook.md.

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
  dynamical M4 still BLINDED (R-glueball window proposal C/σ ≥ 10 pending freeze, logbook 2026-12-13).

## BLOCKER (2026-12-21)
ap23 schedd not in the OSPool collector (token request awaiting OSG admin approval; SchedLog
"Token requested not yet approved").  Nothing has run since ~2026-12-16 17:20 UTC.  Reported to the user;
OSG support must fix.  Check `condor_status -schedd -af Name | grep ap23`.

## In flight (DAGMan cluster IDs; all idle while the blocker lasts)
| DAG (dir under /scratch/llee/rhadron/data) | cluster | produces | when done |
|---|---|---|---|
| dB700/dag | 43306882 | HMC 4 streams, configs | extend measurements (manifest quark/glue) |
| dB570/dag, dB570/dag_s2 | 43306883, 43519915 | HMC | same |
| dB410/dag_s123, dB410/dag_s0 | 44299540, 44358896 | HMC light_split 2, n_outer 12; excludes H100 80GB HBM3, rails06 | first measurements when ≥ 40 cfgs |
| dC56/dag | 43395415 | HMC β = 2.05 | start measurements (≤ 10 cfgs/glue node!) |
| dC54/dag | 43395416 | HMC β = 2.05 | extend measurements |
| qA62/glue_dag | 43307028 | enlarged R-glueball basis 133/136 | rerun qA62 M4 v3 |
| dC54/glue_dag | 44530627 | R-glueball, 44 cfgs, 6 nodes | dC54 blinded M4 |
Finished: qA62 recontraction 44523826 (396/396, cross-correlators in data/qA62/quark/out).

## Next actions
1. DONE 2026-12-21: qA62 M4 v3, chiral, quenched continuum (results/quenched_continuum.json, figures) —
   reported to the user.  Redo when qA62 glue reaches 136/136 (tiny change expected).
2. Watch for ap23 back in the collector (heartbeat `ap23_in_collector=1`); then verify HMC resumes,
   dC54 glue (44530627) runs, extend dynamical measurements (≤ 10 32³×64 cfgs per glue node).
3. Freeze the dynamical R-glueball window rule (C/σ ≥ 10) and run dynamical M4 (blinded) on all cfgs.
4. Rebuild dB410 DAG with shorter segments (40 traj ≈ 20 h limit).
5. qA62 ud 0⁻ chiral fit χ²/dof 15.7: inspect window choice per κ (quenched cross-check only).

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
