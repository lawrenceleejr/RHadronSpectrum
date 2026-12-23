#!/bin/bash
# Cluster-side safety net, run from ap23's own crontab (independent of any agent session):
#   1. persist.sh (rsync correlators/blind/renders/logs to ~/rhadron_persist, configs to OSDF;
#      releases rhadron jobs held for transfer errors 12/13 and HMC 20 h limit 47)
#   2. one heartbeat line in ~/rhadron_persist/heartbeat.log
# Installed with:  0 */6 * * * $HOME/RHadronSpectrum/workflows/cron_persist.sh
set -u
export PATH=/usr/local/bin:/usr/bin:/bin:$PATH
P=$HOME/rhadron_persist
HB=$P/heartbeat.log
exec 9>"$P/.cron_persist.lock"
flock -n 9 || { echo "$(date -u +%FT%TZ) SKIP previous run still active" >> "$HB"; exit 0; }
timeout 3h bash "$HOME/RHadronSpectrum/workflows/persist.sh"
rc=$?
S=/scratch/llee/rhadron/data
O=/ospool/uc-shared/project/futurecolliders/llee/rhadron/configs
counts=""
for e in qA57 qA60 qA62 dB700 dB570 dB410 dC56 dC54; do
  a=$(find "$S/$e" -path '*/out/*' -name "${e}_s*_c[0-9][0-9][0-9][0-9].h5" 2>/dev/null | wc -l)
  b=$(find "$O/$e" -name "${e}_s*_c[0-9][0-9][0-9][0-9].h5" 2>/dev/null | wc -l)
  counts="$counts $e=$a/$b"
done
q=$(timeout 300 condor_q llee -constraint 'JobUniverse != 7 && regexp("^/scratch/llee/rhadron/", Iwd)' -af JobStatus 2>/dev/null |
    awk '{n[$1]++} END {printf "run=%d idle=%d held=%d", n[2]+0, n[1]+0, n[5]+0}')
held=$(timeout 300 condor_q llee -constraint 'JobStatus == 5 && regexp("^/scratch/llee/rhadron/", Iwd)' -af ClusterId HoldReasonCode 2>/dev/null | tr '\n' ' ')
sched=$(timeout 120 condor_status -schedd -af Name 2>/dev/null | grep -c '^ap23\.') # 1 = ap23 schedd visible in the OSPool collector
quota=$(/usr/sbin/zfs get -Hp -o value userquota@llee,userused@llee tank/scratch 2>/dev/null | tr '\n' ' ' | awk '{printf "%d/%dGB", $2/2^30, $1/2^30}') # per-user quota, not shown by df
echo "$(date -u +%FT%TZ) scratch_quota=$quota persist_rc=$rc cfgs(scratch/osdf):$counts | jobs $q | held: ${held:-none} | ap23_in_collector=$sched" >> "$HB"
