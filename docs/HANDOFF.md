# HANDOFF — current state (update at the end of every working turn and check-in)

## NEEDS USER
- INFORM (Dec 31): ~300 pairnet CPU jobs of the same account lowered our fair share; almost no GPUs since ~15:30 UTC.  Check `condor_userprio -allusers | grep llee` when nothing starts.
- (closed 2026-12-26) Averaging rule: user approved a change; the pre-registered synthetic test rejected all candidates (Amendment 4), so the
  ORIGINAL weights stay, final.  Do not try further weights.
- INFORM: forecast 47 MeV with the extensions of Amendment 6, 44 with all public (uncertain by several MeV) configurations; the 35 MeV target is not reachable by configurations alone.
- STORAGE: (done 2026-12-23) qA60/qA62 scratch configs deleted with the user's direct OK (263 GiB; OSDF copies kept and verified).
  Still useful: a quota increase to ~3 TB (support@osg-htc.org); without it the public ensembles go through in ~100 GB batches.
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

Last update: 2027-01-01 18:24 UTC (next check-in ~22:00 UTC: final pB770 analysis).  Branch `claude/osg-execution`.  Full history: docs/logbook.md.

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
| pB754 DONE 400/400/400, M4 v9 31 MeV, cleared; run halves differ by up to 2.8 sigma → Amendment 7 (also report the result without it) | - | |
| dB570/dC54 HMC DAGs 44584083 44598861 44613031 44598862 44603820 ON HOLD (code 1) | same | condor_release when < ~50 configurations wait for quark solves |
| pB770 to 500 (Amendment 6; loops done, no cut; M4 v9 at 375: 64 MeV, window average jumps): glue; quark (priority 53; any capability 7.0-9.0 again since Dec 31 18:23; pB754s solves not on 7.0/8.0/9.0, reserved for R-glueballs) | 44765375 DONE 500/500 (1 configuration per job, any GPU >= 23 GB; trial with >= 22,600 MiB closed without a test on a smaller card); 44740410 and 44743278 done, 44749118 | final M4 v10 at 500, halves, r0/a, clear |
| pB754s (strange-mass systematic, registered 200, no cut at 64): glue; quark (priority 51); loops | 44794011 (glue_dag2, 1 configuration per job, priority 52); 44750796; 44750797 | validate a m_pi (published 0.17671(129)); download the other 136 when the guard allows |
| UNBLINDING PREPARATION: docs/unblinding_checklist.md (what is ready, what is open) | - | final table: rhadron/analysis/spectrum.py (Amendment 8); inputs: workflows/combined_inputs.py; wording: docs/isoscalar_limitation.md; open: pB770, pB754s, pB781 |
| cC540 DONE 240/240/240, M4 v6 102 MeV, halves agree, cleared | - | |
| cC560 DONE 240/240/240, M4 v7 124 MeV, halves agree, cleared | - | |
| loops of cC560, cC540, cA825, cA800: DONE; r0/a in results/r0_v2.json | - | |
| HMC dB570 s2 / s0+s3 / s1; dC54 s0 / s1-s3; dC56 (ON HOLD since Dec 29 22:05) | 44584083, 44598861, 44613031; 44598862, 44603820; 44591633 | finite-volume check only |
| HELD on purpose (code 1): dC56 quark, dC56 glue | 44584091, 44584084 | wait for the dC56 cut |
Retired: dB410 HMC (superseded by pB754), dB700 HMC (184 post-cut cfgs).  Removed: dC54 quark/glue (no post-cut configuration yet).
Finished: qA62 recontraction 44523826 (396/396, cross-correlators in data/qA62/quark/out).

## Next actions (plan = precision_plan.md "Amendment 1")
-1. pB754 DONE at 99/99 (M4 v3: 24 + 28 = 37 MeV blinded).  Its 99 configurations were deleted 13:05 UTC (list with LFNs:
   ~/rhadron_persist/deleted_pB754.log); outputs kept on /scratch and mirrored.
   Hung solve explained: a QUDA tune cache returned by an evicted start; wrapper.sh now uses a fresh cache at every start.
   pB770 DONE at 122/122 (46 MeV blinded), configurations cleared 13:03 UTC.  Use workflows/clear_measured.py <tag> [--delete] for this
   (it refuses unless everything is measured, mirrored and unused).  pB700: CUT traj > 2800 (ALWAYS --min-cfg=281;
   wloop pB700:281; fetch --min-traj 2800, n counts post-cut only; delete nothing pre-cut yet).  183 measured and cleared (clear_measured.py pB700 --min-cfg=281), ENSEMBLE DONE: 199/199/199, M4 v5 23 MeV, cleared.  pB727 DONE 200/200/200, NO CUT (Amendment 2), M4 v7 31 MeV, halves agree, cleared.
   cC560, cC540 DONE 120/120, cleared; cA800 (M4 v3), cA825 (M4 v3) DONE 400/400, cleared.  dB570 M4 v6 (39 cfgs, cut 900) done.
   ORDER (workflows/forecast.py, errors only): pB770 to 250, cC* to 240 (pB700, pB754 submitted).
   r0/a updated Dec 28 (cC540 6.93, cC560 7.07: 2735 and 2790 MeV per lattice unit).  Forecast: present 48 MeV, extensions 47, target 35 not expected (see NEEDS USER).  Update INPUT in forecast.py
   after each blinded M4.  Tools: window_spread.py, correlator_check.py, error_scaling.py.
   "ncfg" in the M4 json counts QUARK configurations; the number used in the splitting is channels["HYP2/gluelump/T1g-"]["n"].
   Streams: workflows/stream_windows.py (equal windows): agree.  FORECAST depends on the coarse cA ensembles, see logbook 11:10.
   pacs_fetch.py: n = NEW TOTAL (`--dry` shows counts).  manifest.py glue/quark refuse a directory whose DAG is queued: use --dirname.
   qedit of queued quark jobs: select solves with regexp("^solve",Args); contractions need only 7 GB and priority 80.
   Memory of ALL waiting solves must be equal (8 GB): on Dec 30 raising only the pB770 solves to 10,500 MB stopped them (lower-priority pB754s took the slots); reverted.
   Amendment 5: pB ensembles get an extra R-glueball error (bin_error.py) in the final splitting; NOT in m4.py output.
   R-GLUEBALL FIRST: glue priority 70 (pB700 75) and --mem 12GB (10500MB since Dec 30; use 9.8 GB); while glue jobs wait: quark solves exclude Capability 7.0, 8.0, 9.0 and hold the dB570/dC54 HMC DAGs.
   R-glueball jobs on 32^3/28^3: use --gpureq "((Capability == 7.0) || (Capability == 8.0) || (Capability == 9.0)) && (GlobalMemoryMb >=
   23000)" (28^3: 15500): strong double precision only; A5000 needs 2 h per configuration, H100/A100/V100 7-17 min.
   32^3 solves accept >= 22,600 MiB since 2026-12-25 (highest use 20,509 MiB in 157 pB770 solves, 21,204 in pB754); works on Quadro RTX 6000 (17 of 17 exit 0).
0. THERMALISATION (found 2026-12-23): our own HMC streams still relax after trajectory 500 (tau ≈ 185-225).  FROZEN cut
   (precision_plan Amendment 2, workflows/therm_cut.py): dB700, dB570 traj > 900 (--min-cfg=41 in m4/r0); dC54, dC56 not
   yet determined (≥ 800 likely for dC54).  Earlier dB M4/r0 numbers are superseded (results/*_v5_cut900.json, r0_v2.json).
   dC54/dC56: rerun therm_cut.py as the streams grow; then manifest.py quark/glue --min-cfg, wloop_submit.py <tag>:<min cfg>.
1. pB754 validation PASSED 2026-12-23 (40/40: a m_pi 0.18784(90) vs 0.18903(79), -1.0 sigma; worst window -1.5).  Public ensembles
   may be used.  Run the plaquette test on each (pB754 stream 1 has an unexplained upward trend, 3.5 sigma).
2. Downloads in batches ≤ 100 GB (guard: stop below 150 GB free; quota via zfs, NOT df; never run fetch_queue.sh as is).
   Complete: pB770 122, cA825 200, cA800 200, cC560 120, cC540 120 (all measured or submitted).  168 GB free on 2026-12-24.
   qA60/qA62 configs, if ever needed again: copy back from OSDF.  Heartbeat shows qA60=0/600 qA62=0/512: expected.
3. Measurements per downloaded ensemble (yamls DONE for all 9 further tags): glue --batch 4 for 32³
   (converted h5 0.8 GB; 5 GB input limit), 8 for 28³, 20 for 16³
   + quark + Wilson loops (r0/a).
4. Combined fit code DONE (rhadron/analysis/combined.py, synthetic tests).  It cannot run on blinded data: the offsets
   differ per ensemble.  Its inputs need r0/a per ensemble.
Every check-in: `~/rhadron_venv/bin/python workflows/progress.py` → results/progress.json, push (read by the 12-hourly user report).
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
