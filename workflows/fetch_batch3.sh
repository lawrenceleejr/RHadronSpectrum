#!/bin/bash
# Amendment 3, batch 3: cA825 extension (10 GB), then the first 90 pB727 configurations (68 GB; every 4th).  The rest of pB727
# (200) and pB700 follow when pB770 / cC* are measured and cleared.  pacs_fetch.py stops below 150 GB free.
cd "$(dirname "$0")/.." || exit 1
P=$HOME/rhadron_venv/bin/python
$P workflows/pacs_fetch.py cA825 0.13825 0.13710 400 --coll cp183 --streams 2
$P workflows/pacs_fetch.py pB727 0.13727 0.13640 90 --streams 2
echo "batch 3 finished $(date -u +%FT%TZ)"
