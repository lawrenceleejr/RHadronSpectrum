#!/bin/bash
# Sequential download queue for the public same-action ensembles (precision_plan.md amendment 1).
# NOTE 2026-12-22: the full list exceeds the 1 TB /scratch user quota; do not run as is (docs/HANDOFF.md).
echo "disabled: exceeds /scratch quota, see docs/HANDOFF.md"; exit 1
# One ensemble at a time, 2 streams (shared academic server).  Idempotent: re-run resumes.
cd "$(dirname "$0")/.." || exit 1
PY=$HOME/rhadron_venv/bin/python
while pgrep -f 'pacs_fetch.py pB754 ' >/dev/null; do sleep 300; done
while read -r tag kud ks n coll; do
  [ -z "$tag" ] && continue
  echo "$(date -u +%FT%TZ) start $tag"
  nice $PY workflows/pacs_fetch.py "$tag" "$kud" "$ks" "$n" --streams 2 --coll "$coll"
  echo "$(date -u +%FT%TZ) done $tag"
done <<'Q'
pB754 0.13754 0.13640 450 pacs
pB770 0.13770 0.13640 400 pacs
cC540 0.13540 0.13510 300 cp205
cC560 0.13560 0.13510 300 cp205
cA825 0.13825 0.13710 300 cp183
cA800 0.13800 0.13710 300 cp183
pB700 0.13700 0.13640 200 pacs
pB727 0.13727 0.13640 200 pacs
pB754s 0.13754 0.13660 200 pacs
pB781 0.13781 0.13640 198 pacs
Q
