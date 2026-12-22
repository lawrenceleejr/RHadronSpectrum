# GPU-hour accounting — R-hadron lattice project (2026-12-22)

Source: `condor_history llee` + `condor_q llee`, jobs with Iwd under `/scratch/llee/rhadron/`; GPU-h = RemoteWallClockTime×RequestGPUs/3600 (cumulative over restarts/evictions, so includes lost work). 3308 jobs (3219 history, 89 queued).

History window: completions from 2026-12-03 04:31 to now (older history rotated away → all totals are lower bounds).

**Total: 6017 GPU-h** (of which 39 GPU-h in currently queued/running jobs)

## 1. GPU-h by ensemble and job type

| ensemble | hmc | glue | solve | contract | wloop | gen | other | total | jobs |
|---|---|---|---|---|---|---|---|---|---|
| qA57 | – | – | – | – | – | – | – | **0** | 0 |
| qA60 | – | – | 49 | 36 | – | – | – | **85** | 330 |
| qA62 | – | 795 | 136 | 225 | – | – | – | **1156** | 859 |
| dB700 | 783 | 173 | 179 | 57 | – | – | – | **1193** | 1047 |
| dB570 | 893 | 72 | 107 | 32 | – | – | – | **1104** | 632 |
| dB410 | 792 | – | – | – | – | – | – | **792** | 96 |
| dC56 | 785 | – | – | – | – | – | – | **785** | 64 |
| dC54 | 702 | 30 | 67 | 19 | – | – | – | **817** | 220 |
| other | 18 | – | – | – | 68 | – | – | **85** | 60 |
| **total** | 3973 | 1069 | 538 | 369 | 68 | 0 | 0 | **6017** | 3308 |

## 2. HMC cost per trajectory / per saved configuration

**Caveat:** the schedd history only reaches back to 2026-12-03 04:31 (history files rotated), so jobs before that are missing from all GPU-h numbers (all quenched generation, early HMC, qA57/qA60 measurements). HMC cost per trajectory is therefore computed **within the accounting window**: trajectories covered by HMC segments (`--until N`, segment = (previous until, N], capped at trajectories actually done) of jobs present in history/queue, divided by those jobs' GPU-h.

Trajectories so far = unique `traj` across all `*_hmc_log_from*.jsonl` of a stream (re-run trajectories counted once). s/traj from the `sec` field.

| ensemble | trajs so far per stream | total trajs | HMC GPU-h (window) | trajs in window | GPU-h/traj | save_every | GPU-h/saved cfg | median s/traj | eff.¹ |
|---|---|---|---|---|---|---|---|---|---|
| dB700 | s0:1400, s1:1280, s2:1240, s3:1280 | 5200 | 783 | 3880 | 0.202 | 10 | 2.02 | 440 | 61% |
| dB570 | s0:880, s1:1040, s2:840, s3:1120 | 3880 | 893 | 2920 | 0.306 | 10 | 3.06 | 651 | 59% |
| dB410 | s0:439, s1:596, s2:478, s3:476 | 1989 | 792 | 1360 | 0.582 | 10 | 5.82 | 939 | 45% |
| dC56 | s0:640, s1:560, s2:560, s3:640 | 2400 | 785 | 2120 | 0.370 | 10 | 3.70 | 787 | 59% |
| dC54 | s0:760, s1:880, s2:720, s3:680 | 3040 | 702 | 2760 | 0.254 | 10 | 2.54 | 611 | 67% |

¹ (trajs in window × median s/traj) / HMC GPU-h — fraction of billed GPU time that is productive trajectory time (rest = startup, I/O, evicted/re-run work).

Median seconds per trajectory by GPU type (trajectories found in job stdout, last attempt of each segment):

| ensemble | GPU | n traj | median s/traj |
|---|---|---|---|
| dB700 | NVIDIA A100 80GB PCIe | 360 | 517 |
| dB700 | NVIDIA A100-SXM4-40GB | 7 | 269 |
| dB700 | NVIDIA A100-SXM4-80GB | 439 | 490 |
| dB700 | NVIDIA H100 80GB HBM3 | 1130 | 276 |
| dB700 | NVIDIA H100 NVL | 560 | 296 |
| dB700 | NVIDIA H100 PCIe | 878 | 433 |
| dB700 | Tesla V100-PCIE-16GB | 40 | 736 |
| dB700 | Tesla V100-PCIE-32GB | 1719 | 1036 |
| dB570 | NVIDIA A100 80GB PCIe | 279 | 771 |
| dB570 | NVIDIA A100-SXM4-80GB | 119 | 751 |
| dB570 | NVIDIA H100 80GB HBM3 | 832 | 414 |
| dB570 | NVIDIA H100 NVL | 200 | 436 |
| dB570 | NVIDIA H100 PCIe | 922 | 648 |
| dB570 | Tesla V100-PCIE-16GB | 119 | 566 |
| dB570 | Tesla V100-PCIE-32GB | 1133 | 1569 |
| dB410 | NVIDIA A100 80GB PCIe | 29 | 1780 |
| dB410 | NVIDIA A100-SXM4-80GB | 40 | 216 |
| dB410 | NVIDIA H100 80GB HBM3 | 361 | 635 |
| dB410 | NVIDIA H100 NVL | 121 | 962 |
| dB410 | NVIDIA H100 PCIe | 373 | 1356 |
| dB410 | Tesla V100-PCIE-16GB | 99 | 715 |
| dB410 | Tesla V100-PCIE-32GB | 105 | 1248 |
| dC56 | NVIDIA A100 80GB PCIe | 200 | 1314 |
| dC56 | NVIDIA A100-SXM4-80GB | 400 | 1269 |
| dC56 | NVIDIA H100 80GB HBM3 | 720 | 703 |
| dC56 | NVIDIA H100 NVL | 480 | 771 |
| dC56 | NVIDIA H100 PCIe | 600 | 1118 |
| dC54 | NVIDIA A100 80GB PCIe | 280 | 1037 |
| dC54 | NVIDIA A100-SXM4-80GB | 560 | 989 |
| dC54 | NVIDIA H100 80GB HBM3 | 1280 | 554 |
| dC54 | NVIDIA H100 NVL | 440 | 609 |
| dC54 | NVIDIA H100 PCIe | 480 | 887 |

Quenched ensembles (heatbath/OR): no generation jobs in the history window — cost not recoverable from condor_history.

| ensemble | gen GPU-h | cfgs on disk (s*/out/*_cNNNN.h5) | GPU-h/cfg |
|---|---|---|---|
| qA57 | 0 | 1000 | 0.000 |
| qA60 | 0 | 600 | 0.000 |
| qA62 | 0 | 512 | 0.000 |

## 3. Measurement cost per configuration

File counts: n_glue = `<ens>/s*/out/*_glue.h5`, n_quark = `<ens>/quark/out/*_quark.h5`. Because of the history window, per-config cost uses the number of **distinct configs processed by completed jobs in the window** (glue `--configs`, contract `--config`); file counts shown for reference. GPU-h include failed/re-run jobs.

| ensemble | glue GPU-h | glue cfgs (window / files) | glue GPU-h/cfg | solve GPU-h | contract GPU-h | quark cfgs (window / files) | solve+contract GPU-h/cfg | meas GPU-h/cfg² |
|---|---|---|---|---|---|---|---|---|
| qA57 | – | – / 1000 | – | – | – | – / 0 | – | – (all before window) |
| qA60 | 0 | 0 / 600 | – | 49 | 36 | 119 / 600 | 0.71 | 0.71 |
| qA62 | 795 | 393 / 439 | 2.02 | 136 | 225 | 396 / 396 | 0.91 | 2.93 |
| dB700 | 173 | 236 / 236 | 0.73 | 179 | 57 | 236 / 238 | 1.00 | 1.73 |
| dB570 | 72 | 108 / 108 | 0.67 | 107 | 32 | 115 / 118 | 1.21 | 1.88 |
| dB410 | – | – / 0 | – | – | – | – / 0 | – | – (all before window) |
| dC56 | – | – / 0 | – | – | – | – / 0 | – | – (all before window) |
| dC54 | 30 | 4 / 4 | 7.49 | 67 | 19 | 44 / 44 | 1.94 | 9.43 |

² glue GPU-h/cfg + (solve+contract) GPU-h/cfg (window-based).

## 4. Plaquette integrated autocorrelation time

Sokal windowed estimator, c=5, W = smallest window with W ≥ c·τ_int(W); error = τ·sqrt(2(2W+1)/N). Units: trajectories (all, incl. rejected).

| ensemble | stream | trajs | discarded | N used | τ_int(plaq) | W | acc. rate |
|---|---|---|---|---|---|---|---|
| dB700 | s0 | 1399 | n_therm=500 | 899 | 7.6 ± 3.2 | 39 | 0.83 |
| dB700 | s1 | 1279 | n_therm=500 | 779 | 5.0 ± 1.8 | 26 | 0.86 |
| dB700 | s2 | 1240 | n_therm=500 | 740 | 17.4 ± 12.0 | 87 | 0.85 |
| dB700 | s3 | 1279 | n_therm=500 | 779 | 7.0 ± 3.0 | 35 | 0.87 |
| dB570 | s0 | 871 | n_therm=500 | 371 | 11.4 ± 9.0 | 57 | 0.59 |
| dB570 | s1 | 1038 | n_therm=500 | 538 | 18.4 ± 15.2 | 92 | 0.67 |
| dB570 | s2 | 830 | n_therm=500 | 330 | 4.4 ± 2.3 | 22 | 0.68 |
| dB570 | s3 | 1116 | n_therm=500 | 616 | 4.5 ± 1.7 | 23 | 0.67 |
| dC56 | s0 | 640 | n_therm=500 | 140 | 2.2 ± 1.3 | 12 | 0.60 |
| dC56 | s1 | 560 | 20% (=112; n<n_therm+100) | 448 | 26.0 ± 28.2 | 131 | 0.57 |
| dC56 | s2 | 560 | 20% (=112; n<n_therm+100) | 448 | 12.3 ± 9.2 | 62 | 0.62 |
| dC56 | s3 | 640 | n_therm=500 | 140 | 6.1 ± 5.9 | 32 | 0.59 |
| dC54 | s0 | 760 | n_therm=500 | 260 | 1.7 ± 0.7 | 9 | 0.78 |
| dC54 | s1 | 880 | n_therm=500 | 380 | 3.1 ± 1.3 | 16 | 0.79 |
| dC54 | s2 | 720 | n_therm=500 | 220 | 1.0 ± 0.4 | 7 | 0.78 |
| dC54 | s3 | 680 | n_therm=500 | 180 | 3.0 ± 1.8 | 15 | 0.77 |

Pooled over streams (autocovariances averaged across streams, only streams with ≥100 trajs after n_therm):

| ensemble | streams | N | τ_int(plaq) | W | τ_int in saved cfgs (÷save_every) |
|---|---|---|---|---|---|
| dB700 | 4 | 3197 | 8.6 ± 2.0 | 43 | 0.86 |
| dB570 | 4 | 1855 | 9.0 ± 2.8 | 45 | 0.90 |
| dC56 | 2 | 280 | 4.6 ± 2.7 | 24 | 0.46 |
| dC54 | 4 | 1040 | 2.3 ± 0.5 | 12 | 0.23 |

Caveats: dC56 s1/s2 have <600 trajs, so only 20% (112) were discarded although n_therm=500 — those τ values are likely inflated by residual thermalisation drift. dC56/dC54 post-therm samples are short (140–380), so τ errors are large.
