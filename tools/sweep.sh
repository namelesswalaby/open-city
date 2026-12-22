#!/bin/bash
# The sweep on a loop (tools/sweep.py says what it does): on each new build pushed to origin/main, the core set and
# the checks that guard the files it changed; from 01:00 every headless check once, giving way to any newer build
# (item 812). On the Mac's spare cores, at nice 19. A script, not a model: it costs nothing.
#
#   caffeinate -i tools/sweep.sh          (in the main folder, in a terminal of its own; Ctrl-C stops it)
#
# It runs from a copy of origin/main's tools/sweep.py (never a file someone may be editing), and restarts
# itself with a new one when one is pushed, between sweeps. Its log: .test/sweep/sweep.log.
cd "$(dirname "$0")" || exit 1
MAIN=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)
cd "$MAIN" || exit 1
mkdir -p "$MAIN/.test/sweep_run"
git fetch -q origin
RUN="$MAIN/.test/sweep_run/sweep.py"
git show origin/main:tools/sweep.py > "$RUN" 2>/dev/null && [ -s "$RUN" ] || cp "$MAIN/tools/sweep.py" "$RUN"
git show origin/main:tools/sweep.json > "$MAIN/.test/sweep_run/sweep.json" 2>/dev/null || cp "$MAIN/tools/sweep.json" "$MAIN/.test/sweep_run/sweep.json"
git show origin/main:tools/godot_running.py > "$MAIN/.test/sweep_run/godot_running.py" 2>/dev/null || cp "$MAIN/tools/godot_running.py" "$MAIN/.test/sweep_run/"
SH="$MAIN/.test/sweep_run/sweep.sh"
if git show origin/main:tools/sweep.sh > "$SH.new" 2>/dev/null && [ -s "$SH.new" ]; then mv "$SH.new" "$SH"; else rm -f "$SH.new"; [ "$0" -ef "$SH" ] || cp "$0" "$SH"; fi
exec python3 "$RUN" loop
