#!/bin/bash
# Wakes Claudia only when there is something for her (walaby, 2026-12-06 15:08: "make token usage most
# efficient"). Since item 389 (docs/org/plan.md, section 5, row 3) it reads only the Rounds, the block at the
# top of STATUS.md that tools/manage.py writes: a new line that needs her judgment wakes her, the same line
# again does not, and Rounds older than 30 minutes (the manager dead or not pushing) wake her once.
# tools/check_wake.py decides, and its self-test shows how. What should wake her becomes a Rounds line in
# tools/manage.py; the two-hour look and the separate greps of NOW.md and the watch logs are gone.
# Its live copy is .test/claudia_wake.sh in the main folder (item 322 put this one in the repository, so a
# change to it is seen and kept): it runs from either place, the folder above its own being the main one.
#   bash tools/claudia_wake.sh
cd "$(dirname "$0")/.." || exit 1
D=$(dirname "$0"); PY="$D/check_wake.py"; [ -f "$PY" ] || PY=tools/check_wake.py
T=$(mktemp -d) || exit 1; trap 'rm -rf "$T"' EXIT
snap() { git show origin/main:STATUS.md > "$T/status.md" 2>/dev/null || : > "$T/status.md"; }
git fetch -q origin main 2>/dev/null; snap
python3 "$PY" arm "$T/status.md" > "$T/base" || exit 1
while :; do
  sleep 20
  git fetch -q origin main 2>/dev/null; snap
  python3 "$PY" decide "$T/base" "$T/status.md" && exit 0
done
