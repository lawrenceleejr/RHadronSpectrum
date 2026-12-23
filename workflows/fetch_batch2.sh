#!/bin/bash
# Download batch 2 (sequential, 2 streams, ~80 GB; pacs_fetch.py stops below 150 GB free quota).  Restartable.
cd "$HOME/RHadronSpectrum" || exit 1
PY=$HOME/rhadron_venv/bin/python
$PY workflows/pacs_fetch.py cA825 0.13825 0.13710 200 --coll cp183 --streams 2
$PY workflows/pacs_fetch.py cA800 0.13800 0.13710 200 --coll cp183 --streams 2
$PY workflows/pacs_fetch.py cC560 0.13560 0.13510 120 --coll cp205 --streams 2
echo "batch 2 done $(date -u +%FT%TZ)"
