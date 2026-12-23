# HANDOFF — current state (update at the end of every working turn and check-in)

## NEEDS USER
- STORAGE (2026-12-22): /scratch has a 1 TB per-user quota, shared with your other projects; it is ~890 GB full, and my
  downloads filled it today (logbook "INCIDENT").  Finishing the plan needs more room.  Either (a) ask
  support@osg-htc.org to raise the ap23 /scratch quota to ~3 TB, or (b) approve deleting the scratch copies of the
  qA60 + qA62 gauge configs (~285 GB with outputs; copies on OSDF, to be checksum-verified first).  Default: neither;
  downloads run in small measure-then-delete batches (slower).
- Please check your other /scratch jobs (tutorial2026 etc.) for failed writes on 2026-12-22 09:40-15:10 CST.
- (resolved 2026-12-22) Budget question: public same-action ensembles (PACS-CS + CP-PACS/JLQCD) bring the
  forecast to σ(S) ≈ 30 MeV within the 20,000 GPU-h ceiling; σ_target now 35 MeV (precision_plan amendment 1).
- (optional, licence) PACS-CS configs: MDC XML says CC BY 4.0, the DOI/DataCite records say CC BY-NC-ND.  We treat
  them as CC BY-NC-ND (research use, no redistribution of configs).  If you want CC BY confirmed, JLDG contact is
  listed in docs/jldg_survey_20261222.md.

GOAL (user, 2026-12-22): "Keep working on this until I get definitive answers for the physical mass spectrum."
Done = docs/precision_plan.md "Definition of done".  Check-ins must ADVANCE the work, not only monitor.
Push this file at least every 24 h (a watchdog reads "Last update").  The parent session cannot be messaged;
this file is the channel to the user.

Last update: 2026-12-23 15:00 UTC (next check-in ~17:00 UTC).  Branch `claude/osg-execution`.  Full history: docs/logbook.md.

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
| DAG (dir under /scratch/llee/rhadron/data) | cluster | when done |
|---|---|---|
| pB754/quark_dag (40-cfg VALIDATION, prio 55) | 44584087 | a m_π vs 0.18903(79), 2σ |
| dB700/dag, dB570/dag_s2 (HMC) | 44584085, 44584083 | 400 cfgs → stop |
| dC56/dag (HMC, rebuilt) | 44591633 | 400 cfgs → stop |
| wloop (r0/a, 59 jobs, no DAG) | 44597994 | rhadron.analysis.r0 per ensemble (dC: --rmin 2.6 --rmax 10.6) → results/r0.json |
| dC54/quark_dag (68 cfgs, prio 20) | 44591853 | blinded M4 |
| dB570/dag_s03, dC54/dag_s0, dC54/dag_s123 (HMC, split off with hmc_split.py) | 44598861, 44598862, 44603820 | 400 cfgs → stop |
| dB570/dag_s1 (HMC) | 44613031 | see thermalisation |
| dB410/dag_v2 (HMC) | 44542113 | DAGMan HELD (code 26): when no node is running → condor_rm, hmc_mark_done.py, archive lock/nodes.log, resubmit; dB410 only if validation FAILS |
| dB700, dB570, dC54, dC56 glue_dag | 44584089, 44584088, 44584086, 44584084 | blinded M4 |
| dB700, dB570, dC56 quark_dag | 44584090, 44584092, 44584091 | blinded M4 |
Finished: qA62 recontraction 44523826 (396/396, cross-correlators in data/qA62/quark/out).

## Next actions (plan = precision_plan.md "Amendment 1")
0. THERMALISATION (found 2026-12-23): our own HMC streams still relax after trajectory 500 (tau ≈ 185-225).  FROZEN cut
   (precision_plan Amendment 2, workflows/therm_cut.py): dB700, dB570 traj > 900 (--min-cfg=41 in m4/r0); dC54, dC56 not
   yet determined (≥ 800 likely for dC54).  Earlier dB M4/r0 numbers are superseded (results/*_v5_cut900.json, r0_v2.json).
   Held by me on purpose (code 1, release with condor_release): dC54 quark 44591853, dC54 glue 44584086, dB570 quark
   44584092 (mostly pre-cut configurations).  TO DO: add a min-cfg option to manifest.py and rebuild these three for post-cut
   configurations; decide on dC56 quark/glue; check the plaquette history of the quenched qA60/qA62 streams.
   After the pB754 validation decide whether dB700/dB570 HMC should continue at all (pB700/pB727 are the central ones).
1. pB754 validation (36/40 measured: 0.1881(10), interim; judge at 40): 40 cfgs fetched (data/pB754) → quark DAG (light hadrons; manifest quark, gpureq ≥ 39 GB,
   prio 34) → a m_π vs published 0.18903(79) (2σ).  Re-check MDC plaquettes of pB754 files converted before the
   MDC check was added (loop in logbook 2026-12-22).  Then: stop dB410 HMC (DAG 44542113), log it.
2. Downloads STOPPED (quota; 125 GB free < 150 GB guard).  After a pass: first measure the 99 pB754 cfgs already on disk.  Do NOT run fetch_queue.sh as is (1.8 TB > quota).  Plan: batches of ≤ 100 GB, measure,
   delete configs, repeat; check `zfs get -H userused@llee tank/scratch` (NOT df) first.  59 more pB754 configs wait
   in data/pB754/awaiting_validation (move to s*/out after the validation passes).
3. Measurements per downloaded ensemble (yamls DONE for all 9 further tags): glue --batch 4 for 32³
   (converted h5 0.8 GB; 5 GB input limit), 8 for 28³, 20 for 16³
   + quark + Wilson loops (r0/a); dC54 glue regen when 44530627 finishes.
4. Combined fit code DONE (rhadron/analysis/combined.py, synthetic tests).  It cannot run on blinded data: the offsets
   differ per ensemble.  Its inputs need r0/a per ensemble.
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
