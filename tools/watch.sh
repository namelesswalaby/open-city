#!/bin/bash
# The watcher: costs no tokens until there is work.
#
# Every OC_WATCH_INTERVAL seconds (300) it fetches origin/main, reads NOW.md as the other
# machine pushed it, and starts ONE headless Claude only when all three hold:
#   1. this machine has no line under "## In hand" (an open session has already claimed work,
#      so the watcher never starts a second one over it);
#   2. its queue ("## Queue for the Mac" / "## Queue for the PC") has a top item;
#   3. that item is not the one it last started (so a run that did not finish is not
#      repeated every five minutes; it is logged, and a human looks).
# The session it starts does the protocol in CLAUDE.md ("One dispatcher"): claim, do the
# top item only, tell NOW.md, commit, push. Radio rounds are not part of it unless the item says.
#
#   tools/watch.sh                 loop forever
#   tools/watch.sh --once          one look, then exit
#   tools/watch.sh --dry-run       say what it would do; start nothing, merge nothing
#   OC_MACHINE=pc                  which queue (default mac)
#   OC_WATCH_MODEL=sonnet          model of the session it starts
#   OC_WATCH_BUDGET=5              dollar ceiling for one session
#   OC_CLAUDE=/path/to/claude      the claude program (else PATH, else the desktop app's copy)
#
# Ends with WATCH: ... lines; exit 0 normally, 1 if it had to stop and ask a human.

cd "$(dirname "$0")/.." || exit 1
MACHINE=$(printf %s "${OC_MACHINE:-mac}" | tr 'A-Z' 'a-z')
case "$MACHINE" in
  mac) LABEL="Mac"; QUEUE="Queue for the Mac"; WHO="the Mac (Claudia)" ;;
  pc)  LABEL="PC";  QUEUE="Queue for the PC";  WHO="the PC (Claude)" ;;
  *) echo "WATCH: FAIL: OC_MACHINE must be mac or pc"; exit 1 ;;
esac
ONCE=0; DRY=0; INTERVAL=${OC_WATCH_INTERVAL:-300}
for a in "$@"; do
  case "$a" in --once) ONCE=1 ;; --dry-run) DRY=1; ONCE=1 ;; esac
done

mkdir -p .test
STATE=".test/watch_$MACHINE.state"; LOG=".test/watch_$MACHINE.log"; LOCK=".test/watch_$MACHINE.lock"
log() { printf '%s %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG"; }

find_claude() {
  if [ -n "$OC_CLAUDE" ]; then echo "$OC_CLAUDE"; return; fi
  command -v claude && return
  find "$HOME/Library/Application Support/Claude/claude-code" -type f -name claude -perm -u+x 2>/dev/null | sort | tail -1
}

# the top queue item and whether this machine has a claim, read from origin/main's NOW.md
look() {
  NOW=$(git show origin/main:NOW.md 2>/dev/null) || { echo "none|no NOW.md"; return; }
  BUSY=$(printf '%s\n' "$NOW" | awk '/^## /{s=($0=="## In hand")} s && index($0,"- '"$LABEL"' ")==1 {print; exit}')
  TOP=$(printf '%s\n' "$NOW" | awk -v q="## $QUEUE" 'index($0,q)==1{s=1;next} /^## /{s=0} s && /^[0-9]+\. /{print; exit}')
  if [ -n "$BUSY" ]; then echo "busy|${BUSY:0:90}"; return; fi
  if [ -z "$TOP" ]; then echo "empty|nothing queued"; return; fi
  echo "work|$TOP"
}

step() {
  git fetch -q origin main 2>>"$LOG" || { log "WATCH: fetch failed, will try again"; return 0; }
  R=$(look); KIND=${R%%|*}; TEXT=${R#*|}
  case "$KIND" in
    busy)  log "WATCH: idle: $LABEL has a claim in hand: ${TEXT}"; return 0 ;;
    empty|none) log "WATCH: idle: $TEXT"; return 0 ;;
  esac
  ID=$(printf %s "$TEXT" | shasum | cut -c1-12)
  if [ -f "$STATE" ] && [ "$(cat "$STATE")" = "$ID" ]; then
    log "WATCH: idle: top item already started once and is still on the queue (look at $LOG): ${TEXT:0:90}"; return 0
  fi
  if [ "$DRY" = 1 ]; then log "WATCH: DRY: would start $WHO on: ${TEXT:0:110}"; return 0; fi

  if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
    git merge --ff-only origin/main >>"$LOG" 2>&1 || { log "WATCH: STOP: cannot fast-forward; a human decides (CLAUDE.md, Two machines)"; return 1; }
  fi
  C=$(find_claude); [ -x "$C" ] || { log "WATCH: STOP: no claude program found (set OC_CLAUDE)"; return 1; }
  echo "$ID" > "$STATE"
  log "WATCH: starting $WHO on: ${TEXT:0:110}"
  PROMPT="You are $WHO, started by tools/watch.sh because the top of your queue in NOW.md has an item and you have nothing in hand. Do the protocol in CLAUDE.md ('One dispatcher'): pull, claim the top item (commit NOW alone, push), do that item only, take its line out in the commit that finishes it, push. Read only as much of CLAUDE.md, CONTRIBUTING.md and the DEVLOG's last sections as that item needs. Radio rounds are not part of this unless the item says so. Stop after the one item and say what is left; do not take the next. The item: $TEXT"
  "$C" -p "$PROMPT" --model "${OC_WATCH_MODEL:-sonnet}" --max-budget-usd "${OC_WATCH_BUDGET:-5}" \
    --permission-mode acceptEdits \
    --allowedTools ${OC_WATCH_TOOLS:-Read Edit Write "Bash(git:*)" "Bash(python3:*)" "Bash(perl:*)" "Bash(ps:*)" "Bash(grep:*)" "Bash(ls:*)" "Bash(/Applications/Godot.app/Contents/MacOS/Godot:*)"} \
    >>"$LOG" 2>&1
  log "WATCH: session ended with code $?"
  return 0
}

if [ "$DRY" = 0 ]; then
  if [ -d "$LOCK" ] && kill -0 "$(cat "$LOCK/pid" 2>/dev/null)" 2>/dev/null; then
    echo "WATCH: FAIL: a watcher for $MACHINE is already running (pid $(cat "$LOCK/pid"))"; exit 1
  fi
  rm -rf "$LOCK"; mkdir "$LOCK" && echo $$ > "$LOCK/pid"
  trap 'rm -rf "$LOCK"' EXIT
fi

while :; do
  step || exit 1
  [ "$ONCE" = 1 ] && break
  sleep "$INTERVAL"
done
echo "WATCH: PASS"
