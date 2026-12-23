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

Last update: 2026-12-23 17:05 UTC (next check-in ~21:00 UTC).  Branch `claude/osg-execution`.  Full history: docs/logbook.md.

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

## In flight (DAGMan cluster IDs; directories under /scratch/llee/rhadron/data)
| DAG | cluster | when done |
|---|---|---|
| pB754/quark_dag (59 cfgs), pB754/glue_dag (99), wloop run_20261223_pB754 (99) | 44617386, 44617387, 44617388 | first central ensemble: blinded M4, r0/a, new forecast; then delete the pB754 configs (own downloads) to make room |
| dB700/quark_dag, dB570/quark_dag (post-cut only) | 44584090, 44617525 | blinded M4 with --min-cfg=41 |
| wloop run_20261223 (dC54, dC56 left) | 44597994 | r0/a (dC: --rmin 2.6 --rmax 10.6 --bin 8), only post-cut configurations count |
| HMC dB570 s2 / s0+s3 / s1; dC54 s0 / s1-s3; dC56 (priority 5) | 44584083, 44598861, 44613031; 44598862, 44603820; 44591633 | finite-volume check only |
| HELD on purpose (code 1): dB700 HMC; dC56 quark, dC56 glue | 44584085; 44584091, 44584084 | dB700 HMC: STOPPED (168 post-cut cfgs suffice), condor_rm once h_s2_31, h_s3_33 are done; dC56: wait for its cut |
Retired: dB410 HMC (superseded by pB754).  Removed: dC54 quark/glue (no post-cut configuration yet).
Finished: qA62 recontraction 44523826 (396/396, cross-correlators in data/qA62/quark/out).

## Next actions (plan = precision_plan.md "Amendment 1")
0. THERMALISATION (found 2026-12-23): our own HMC streams still relax after trajectory 500 (tau ≈ 185-225).  FROZEN cut
   (precision_plan Amendment 2, workflows/therm_cut.py): dB700, dB570 traj > 900 (--min-cfg=41 in m4/r0); dC54, dC56 not
   yet determined (≥ 800 likely for dC54).  Earlier dB M4/r0 numbers are superseded (results/*_v5_cut900.json, r0_v2.json).
   dC54/dC56: rerun therm_cut.py as the streams grow; then manifest.py quark/glue --min-cfg, wloop_submit.py <tag>:<min cfg>.
1. pB754 validation PASSED 2026-12-23 (40/40: a m_pi 0.18784(90) vs 0.18903(79), -1.0 sigma; worst window -1.5).  Public ensembles
   may be used.  Run the plaquette test on each (pB754 stream 1 has an unexplained upward trend, 3.5 sigma).
2. Downloads STOPPED (quota; 125 GB free < 150 GB guard).  The 99 pB754 cfgs on disk are being measured.  Do NOT run fetch_queue.sh as is (1.8 TB > quota).  Plan: batches of ≤ 100 GB, measure,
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
