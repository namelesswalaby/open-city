#!/bin/bash
# wakes Claudia only when there is something for her (walaby, 2026-12-06 15:08: "make token usage most
# efficient"): a builder or architect session ends, stops or fails on any Mac slot (1 to 6), a verifier
# reports a FAIL (a PASS wakes nobody: the tracker shows it), the PC pushes a build or an alarm, the
# PC's heartbeat goes over 20 minutes old, something has waited on Claudia over 2 hours (item 322:
# tools/manage.py marks it **OVERDUE** in STATUS.md), or two hours pass.
# Its live copy is .test/claudia_wake.sh in the main folder (item 322 put this one in the repository, so a
# change to it is seen and kept): it runs from either place, the folder above its own being the main one.
#   NOIDLE=1 bash tools/claudia_wake.sh
cd "$(dirname "$0")/.." || exit 1
PAT='WATCH: STOP|FAILED TWICE|hit the turn cap'   # 2026-12-07 18:10 (walaby: save tokens): a session ending well wakes nobody
logf() { [ "$1" = 1 ] && echo .test/watch_mac.log || echo ".test/watch_mac$1.log"; }
cnt() { grep -cE "$PAT" "$(logf $1)" 2>/dev/null || echo 0; }
failist() { git show origin/main:NOW.md 2>/dev/null | grep -E 'A TEST FAILED|VERDICT: FAIL' | cut -c1-80 | sort; }
asklist() { git show origin/main:NOW.md 2>/dev/null | sed -n '/^## Back to Claudia/,/^## Back to Claude$/p' | grep -E '^- [0-9-]+ [0-9:]+ · [^·]*\(PC[^)]*\)[^·]* · \[ask!?( [0-9])?\]' | cut -c1-100 | sort; }   # 2026-12-07 20:10: the PC's playtest report sat 40 minutes unread
over() { git show origin/main:STATUS.md 2>/dev/null | grep -F -- '- **OVERDUE** waits on Claudia' | sed -E 's/ \([0-9]+ (h|min)\)//' | cut -c1-140 | sort; }   # item 322: tools/manage.py marks what has waited on Claudia over 2 hours
newover() { comm -13 <(printf '%s\n' "$o0") <(over) | head -1; }
newask() { comm -13 <(printf '%s\n' "$a0") <(asklist) | head -1; }
claimed() { local t="Mac $1 "; [ "$1" = 1 ] && t="Mac "; git show origin/main:NOW.md 2>/dev/null | sed -n '/^## In hand/,/^## Queue/p' | grep -q "^- $t·"; }   # 2026-12-08: a quiet log only matters under a claim
newfail() { comm -13 <(printf '%s\n' "$f0") <(failist) | head -1; }   # a failing line that was not there when armed
declare -a n; for s in 1 2 3 4 5 6; do n[$s]=$(cnt $s); done
git fetch -q origin main; pc0=$(git log --format=%h -1 origin/main --grep='^Windows' 2>/dev/null); f0=$(failist); a0=$(asklist); o0=$(over)
beat_age() { git fetch -q origin heartbeat/pc 2>/dev/null; echo $(( $(date +%s) - $(git log -1 --format=%ct origin/heartbeat/pc 2>/dev/null || echo 0) )); }
fresh0=0; [ "$(beat_age)" -lt 1200 ] && fresh0=1   # wake on a beat going stale only if it was fresh when armed
al0=$(git log --format=%h -1 origin/main --grep="^NOW: the PC's watcher: " 2>/dev/null)
start=$(date +%s); end=$(( start + 7200 ))
while [ "$(date +%s)" -lt "$end" ]; do
  sleep 20
  for s in 1 2 3 4 5 6; do
    [ "$(cnt $s)" != "${n[$s]}" ] && { echo "WAKE: Mac slot $s: $(grep -E 'WATCH' "$(logf $s)" | tail -1 | cut -c1-160)"; exit 0; }
  done
  git fetch -q origin main 2>/dev/null   # a PC build wakes nobody (2026-12-07 18:10): its failures do, by the verifier and alarm lines
  na=$(newask); [ -n "$na" ] && { echo "WAKE: the PC asks Claudia: $na"; exit 0; }
  no=$(newover); [ -n "$no" ] && { echo "WAKE: waits on Claudia over 2 hours: $no"; exit 0; }
  nf=$(newfail); [ -n "$nf" ] && { echo "WAKE: a verifier reported a new FAIL: $nf"; exit 0; }
  al=$(git log --format=%h -1 origin/main --grep="^NOW: the PC's watcher: " 2>/dev/null)
  [ "$al" != "$al0" ] && { echo "WAKE: the PC's watcher raised an alarm: $(git log --format='%h %s' -1 $al | cut -c1-160)"; exit 0; }
  if [ "$fresh0" = 1 ] && [ $(( $(date +%s) % 120 )) -lt 20 ]; then a=$(beat_age); [ "$a" -ge 1200 ] && { echo "WAKE: the PC's heartbeat is $((a/60)) minutes old: $(git log -1 --format='%cd %s' origin/heartbeat/pc | cut -c1-160)"; exit 0; }; fi
  if [ -z "$NOIDLE" ] && [ $(( $(date +%s) % 300 )) -lt 20 ]; then idle=0; for s in 1 2 3 4 5 6; do tail -1 "$(logf $s)" 2>/dev/null | grep -q 'idle: nothing queued' && idle=$((idle+1)); done; [ "$idle" -ge 4 ] && [ $(( $(date +%s) - start )) -ge 1800 ] && { echo "WAKE: $idle Mac slots idle with nothing queued"; exit 0; }; fi
  if [ $(( $(date +%s) % 600 )) -lt 20 ]; then for s in 1 2 3 4 5 6; do lf=$(logf $s); a=$(( $(date +%s) - $(stat -f %m "$lf" 2>/dev/null || echo 0) )); [ "$a" -ge 6000 ] && claimed $s && { echo "WAKE: Mac slot $s's log is $((a/60)) minutes old (a dead watcher or a stale claim?)"; exit 0; }; done; fi
done
echo "WAKE: two hours, a routine look"
