#!/bin/bash
# Mo, the manager, on a loop of its own: it writes STATUS.md with tools/manage.py on every push to
# origin/main and pushes it when it changed, whatever the watchers are doing. walaby reads
# STATUS.md on GitHub as his tracker (2026-12-06: "so I'm not constantly bugging you"); before this,
# only the Mac's first watcher slot ran the manager, between its sessions, so a 90-minute session
# left the tracker 90 minutes old. While this loop runs, the watcher leaves the manager to it.
#
#   OC_MANAGE_MINUTES=10 caffeinate -i tools/mo.sh      (in the main folder; Ctrl-C stops it)
#   tools/mo.sh --once                                  one report, then stop
cd "$(dirname "$0")" || exit 1
MAIN=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)
cd "$MAIN" || exit 1
# It runs from a copy of origin/main's version, never from a file someone may be editing (bash reads a
# script as it runs, so an edit under a running loop can break it), and restarts itself on a new one.
RUN="$MAIN/.test/mo_run.sh"
if [ "$MO_RUN" != 1 ]; then
  git fetch -q origin; mkdir -p "$MAIN/.test"
  git show origin/main:tools/mo.sh > "$RUN" 2>/dev/null && [ -s "$RUN" ] || cp "$0" "$RUN"
  MO_RUN=1 exec bash "$RUN" "$@"
fi
LOG="$MAIN/.test/mo.log"; LOCK="$MAIN/.test/mo.lock"; WT="$MAIN/.test/wt_mo"
mkdir -p "$MAIN/.test"
log() { echo "$(date '+%F %H:%M:%S') $*" >> "$LOG"; echo "$(date '+%H:%M:%S') $*"; }
if mkdir "$LOCK" 2>/dev/null; then echo $$ > "$LOCK/pid"
elif kill -0 "$(cat "$LOCK/pid" 2>/dev/null)" 2>/dev/null; then echo "MO: already running (pid $(cat "$LOCK/pid"))"; exit 1
else echo $$ > "$LOCK/pid"; fi
trap 'rm -rf "$LOCK"; git worktree remove --force "$WT" >/dev/null 2>&1; log "MO: stopped"; exit 0' INT TERM EXIT

once() {
  git worktree remove --force "$WT" >/dev/null 2>&1; rm -rf "$WT"; git worktree prune
  git fetch -q origin 2>>"$LOG"   # main and heartbeat/pc
  git worktree add -q --detach "$WT" origin/main >>"$LOG" 2>&1 || { log "MO: could not make a checkout"; return; }
  local mo msg try st="$MAIN/.test/manage_state.json"
  # the manager remembers what it has seen as it writes; a retry after a lost race must see the same
  # builds again, or their [vera] lines are lost (2026-12-06: Iterations 137 and 139)
  cp "$st" "$st.before" 2>/dev/null
  mo=$(cd "$WT" && python3 tools/manage.py write 2>&1)
  if printf '%s\n' "$mo" | grep -q '^MANAGE: changed'; then
    msg="STATUS: the manager's report"; printf '%s\n' "$mo" | grep -q 'queued a \[vera\]' && msg="NOW: the manager queues a check of what landed; STATUS"
    printf '%s\n' "$mo" | grep -q "queued a \[bea\] item for the sweep" && msg="NOW: the manager queues a check the sweep saw go red; STATUS"
    printf '%s\n' "$mo" | grep -q "from the milestone's ranked list" && msg="NOW: the manager queues an item from the milestone (item 402); STATUS"
    printf '%s\n' "$mo" | grep -q "answered asks\? from Back to Claudia" && msg="NOW: the manager takes answered asks out of Back to Claudia (item 322); STATUS"
    # A plain report goes out once an hour at most (Dave, 2026-12-22: 955 of 2,866 commits on main since
    # December 15 were this report). A report that queues something still goes at once. A held report puts
    # the manager's memory back, so the next look sees the same changes again.
    local last now
    last=$(git log -1 --format=%ct --grep="^STATUS: the manager's report\$" origin/main 2>/dev/null); now=$(date +%s)
    if [ "$msg" = "STATUS: the manager's report" ] && [ -n "$last" ] && [ $((now - last)) -lt "${OC_STATUS_EVERY:-3600}" ]; then
      cp "$st.before" "$st" 2>/dev/null
      log "MO: held, the last report went $(( (now - last) / 60 )) minutes ago"
      git worktree remove --force "$WT" >/dev/null 2>&1
      return
    fi
    for try in 1 2 3; do
      if ( cd "$WT" && git add STATUS.md NOW.md docs/status.html docs/org/score.csv docs/org/milestone.md && git commit -q -m "$msg" \
           && { git push -q origin HEAD:main || { git pull --rebase -q origin main && git push -q origin HEAD:main; }; } ) >>"$LOG" 2>&1; then
        log "MO: pushed ($msg)"; break
      fi
      # a lost race: start again from origin, write the report afresh
      ( cd "$WT" && git fetch -q origin && git reset -q --hard origin/main ) >>"$LOG" 2>&1
      cp "$st.before" "$st" 2>/dev/null
      mo=$(cd "$WT" && python3 tools/manage.py write 2>&1)
      printf '%s\n' "$mo" | grep -q '^MANAGE: changed' || break
      [ "$try" = 3 ] && log "MO: the report did not push after 3 tries"
    done
  elif printf '%s\n' "$mo" | grep -q '^MANAGE: same'; then
    log "MO: nothing changed"
  else
    log "MO: the manager failed: $(printf '%s' "$mo" | tail -1 | cut -c1-150)"
  fi
  git worktree remove --force "$WT" >/dev/null 2>&1
}

# It looks at origin every minute and writes the report as soon as anything new is pushed there (a claim,
# a report, a build: walaby, 2026-12-06: "isnt the git being pulled or pushed roughly every 30s, why cant
# we update from that"), and every OC_MANAGE_MINUTES anyway, for the PC's heartbeat and the watchers.
# Its own report commits do not count as new. The manager is a script, not a model: it costs nothing.
log "MO: started (pid $$): on every push to origin/main, looked at each minute, and every ${OC_MANAGE_MINUTES:-10} minutes"
once
[ "$1" = "--once" ] && exit 0
seen=$(git rev-parse origin/main); last=$(date +%s)
while sleep 60; do
  git fetch -q origin 2>>"$LOG"
  head=$(git rev-parse origin/main)
  if ! git show origin/main:tools/mo.sh 2>/dev/null | cmp -s - "$RUN"; then
    log "MO: a new tools/mo.sh is on origin: restarting with it"
    # $0 is the copy; MO_RUN=0 there takes the new one from origin. (It was exported as 1 by the first exec,
    # so a bare `exec bash "$0"` ran the old copy again: 2026-12-06, Iteration 163's docs/status.html was left
    # out of the manager's commit by the old script after the restart.)
    trap - INT TERM EXIT; rm -rf "$LOCK"; MO_RUN=0 exec bash "$0"
  fi
  new=$(git log --format=%s "$seen..$head" 2>/dev/null | grep -vc "^STATUS: the manager's report$")
  if [ "${new:-0}" -gt 0 ] || [ $(( $(date +%s) - last )) -ge $(( ${OC_MANAGE_MINUTES:-10} * 60 )) ]; then
    once; last=$(date +%s)
  fi
  seen=$(git rev-parse origin/main)
done
