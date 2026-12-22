#!/bin/bash
# Persist RHadronSpectrum work off the AP scratch space (idempotent, incremental; run periodically).
#   home (~/rhadron_persist, small + critical): correlators, blind secret, renders, benchmarks, workflows/logs
#   OSDF project area (large): gauge configurations and checkpoints
# The git repository (~/RHadronSpectrum) holds code, configs, logbook, results JSON and figures.
set -u
S=/scratch/llee/rhadron
P=$HOME/rhadron_persist
O=/ospool/uc-shared/project/futurecolliders/llee/rhadron/configs
LOG=$P/persist.log
mkdir -p "$P"/{correlators,blind,renders,benchmarks,workflows} "$O"
exec >> "$LOG" 2>&1
echo "== $(date -u +%FT%TZ) persist start"
cp -p "$S/blind/secret" "$P/blind/secret" && chmod 600 "$P/blind/secret"
cd "$S/data" || exit 1
# Own ensembles (q*, d*): correlators + configs/checkpoints to OSDF.  Downloaded ILDG ensembles (pB* PACS-CS,
# cA*/cC* CP-PACS/JLQCD): correlators only — configs are re-downloadable and PACS-CS is treated as
# CC BY-NC-ND (no redistribution; docs/precision_plan.md amendment 1).
for e in qA57 qA60 qA62 dB700 dB570 dB410 dB300 dC56 dC54 $(cd "$S/data" && ls -d pB* cA* cC* 2>/dev/null); do
  [ -d "$e" ] || continue
  mkdir -p "$P/correlators/$e/gluelump" "$P/correlators/$e/quark"
  case $e in q*|d*) mkdir -p "$O/$e";; esac
  rsync -a --prune-empty-dirs --exclude='raw/' --include='*/' --include='*_glue.h5' --exclude='*' "./$e/" "$P/correlators/$e/gluelump/"
  [ -d "$e/quark" ] && rsync -a --include='*/' --include='*.h5' --exclude='quda_tune/**' --exclude='*' "$e/quark/" "$P/correlators/$e/quark/"
  case $e in q*|d*)
  rsync -a --prune-empty-dirs --include='*/' --include="${e}_s*_c[0-9][0-9][0-9][0-9].h5" --include='*_ckpt.h5' \
        --include='*_hmc_log*.jsonl' --exclude='*' "./$e/" "$O/$e/";;
  esac
done
# Wilson loops for scale setting (r0), all job output directories
[ -d wloop ] && mkdir -p "$P/correlators/wloop" && rsync -a --prune-empty-dirs --include='out*/' --include='*_wloop.h5' --exclude='*' ./wloop/ "$P/correlators/wloop/"
rsync -a "$S/data/render/" "$P/renders/"
rsync -a --prune-empty-dirs --include='*/' --include='*dag*/**.dag*' --include='*dag*/**.sub' --include='*dag*/**.yaml' \
      --include='*dag*/**.config' --include='*dag*/**.out' --include='*dag*/**.err' --include='*dag*/**.log' \
      --include='*/logs/**' --exclude='*' ./ "$P/workflows/"
# Release this project's jobs held by transient file-transfer errors (codes 12/13, e.g. OSDF origin
# outages) and HMC segments held at the 20 h execute limit (code 47; they resume from the checkpoint).  ap23 caps automatic release at NumHolds <= 4, so a burst of holds otherwise strands jobs.
# Only jobs under /scratch/llee/rhadron are touched.
n_rel=$(condor_q llee -constraint 'JobStatus == 5 && ((HoldReasonCode == 12 || HoldReasonCode == 13) || (HoldReasonCode == 47 && regexp("^/scratch/llee/rhadron/data/d[BC][0-9]+/", Iwd))) && NumHolds < 30 && regexp("^/scratch/llee/rhadron/", Iwd)' -af ClusterId 2>/dev/null | wc -l)
if [ "$n_rel" -gt 0 ]; then
  condor_release -constraint 'JobStatus == 5 && ((HoldReasonCode == 12 || HoldReasonCode == 13) || (HoldReasonCode == 47 && regexp("^/scratch/llee/rhadron/data/d[BC][0-9]+/", Iwd))) && NumHolds < 30 && regexp("^/scratch/llee/rhadron/", Iwd)' >/dev/null 2>&1
  echo "released $n_rel rhadron jobs held for transfer errors"
fi
echo "== $(date -u +%FT%TZ) persist done; home $(du -sh "$P" | cut -f1)"
