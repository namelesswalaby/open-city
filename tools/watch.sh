#!/bin/bash
# The watcher: costs no tokens until there is work.
#
# Every OC_WATCH_INTERVAL seconds (30) it fetches origin/main, reads NOW.md as the other
# machine pushed it, and starts ONE headless Claude only when all three hold:
#   1. this machine has no line under "## In hand" (an open session has already claimed work,
#      so the watcher never starts a second one over it);
#   2. its queue ("## Queue for the Mac" / "## Queue for the PC") has a top item;
#   3. that item is not the one it last started (so a run that did not finish is not
#      repeated every five minutes; it is logged, and a human looks).
# The session it starts does the top item only, commits and pushes. The watcher claims the item
# before it starts (item 194), so a builder never opens NOW.md; after the session it takes only the
# claim out (item 735): a commit of the session's own naming the item marks it "Merged, awaiting
# verification" in place, and with none the item stays open for review. No numbered queue item
# leaves NOW on the watcher's word. Radio rounds are not part of it unless the item says.
#
#   tools/watch.sh                 loop forever
#   tools/watch.sh --once          one look, then exit
#   tools/watch.sh --dry-run       say what it would do; start nothing, merge nothing
#   tools/watch.sh --dry-run --fixture=F   read NOW.md from the file F (no fetch): to try a case
#   OC_MACHINE=pc                  which queue (default mac)
#   [builder] [architect high] ...  a tag in the queue item names the ROLE (and, after a space, the
#                                  effort); tools/roles.json says what each role is: model, effort,
#                                  time limit, tools. Untagged: builder (Opus, medium). [fable high]
#                                  alone still works (a builder on that model). CLAUDE.md, "The team", says who is who.
#   OC_WATCH_MINUTES=<n>           overrides the role's time limit (wall clock; the role's own: roles.json)
#   OC_WATCH_BUDGET=<dollars>      optional dollar ceiling (only if billed per use; unset by default)
#   OC_CLAUDE=/path/to/claude      the claude program (else PATH, else the desktop app's copy)
#
# Before each queue session it asks the plan's budget (tools/manage.py gate) and holds, one idle line
# and no try counted, while today's share is spent; mail, the verifier and walaby's [name!] items go.
# The Mac's first slot runs the manager (tools/manage.py write) after every session and every 10
# minutes (OC_MANAGE_MINUTES), and pushes STATUS.md when it changed. Sessions print stream-json, so
# each one's first rate_limit_event becomes a reading of the plan in .test/plan.csv.
# Every session's cost and tokens go to .test/usage.csv (tools/watch_role.py), and every finished
# queue session leaves one line for Claudia: in .test/reports.log while tools/roles.json has
# "reports_local" (no commit), and under "Back to Claudia" in NOW.md when it asks ([ask]) or failed.
# It updates itself: when a pull brings a new tools/watch.sh, it restarts on it between sessions.
# Slots 3 and up (OC_SLOT=N; walaby 2026-12-06: "Make as many slots as you need, you're the manager")
# take only items marked "(slot N)", on port 24601+10*(N-1), in .test/wt_<machine>N; otherwise as the second.
# A second slot (OC_SLOT=2) runs beside the first: it takes only queue items marked "(alongside)",
# which the first slot leaves, works in a checkout of its own (.test/wt_<machine>2) and claims as
# "<Machine> 2". Claudia marks an item alongside when its files do not meet what is in hand.
# The pool (item 91; walaby, 2026-12-06 21:10: "keeping the slots busy"): a slot whose own queue has
# nothing it may take takes the top line of "## Pool" in NOW.md (P1., P2., ...) that its machine may
# take. The watcher claims it itself before the session starts (tools/pool.py claim: the line leaves
# the pool and becomes this slot's In hand line, in one push; when two slots race, one push is refused
# and that slot takes the next line). The watcher takes its In hand line out when its work is pushed. A failed
# session's line goes back on top of the pool once (tools/pool.py release). tools/pool.py says more.
# Ends with WATCH: ... lines; exit 0 normally, 1 if it had to stop and ask a human.

cd "$(dirname "$0")/.." || exit 1
ROOTDIR=$(pwd)
SELF_HASH=$(git hash-object tools/watch.sh 2>/dev/null)
ARGS=("$@")
MACHINE=$(printf %s "${OC_MACHINE:-mac}" | tr 'A-Z' 'a-z')
case "$MACHINE" in
  mac) LABEL="Mac"; QUEUE="Queue for the Mac"; WHO="the Mac (Claudia)" ;;
  pc)  LABEL="PC";  QUEUE="Queue for the PC";  WHO="the PC (Claude)" ;;
  *) echo "WATCH: FAIL: OC_MACHINE must be mac or pc"; exit 1 ;;
esac
SLOT=${OC_SLOT:-1}; CLAIM="$LABEL"; SFX=""
[ "$SLOT" = 1 ] || { CLAIM="$LABEL $SLOT"; SFX="$SLOT"; }
ONCE=0; DRY=0; FIXTURE=""; INTERVAL=${OC_WATCH_INTERVAL:-30}
for a in "$@"; do
  case "$a" in --once) ONCE=1 ;; --dry-run) DRY=1; ONCE=1 ;; --fixture=*) FIXTURE=${a#--fixture=} ;; esac
done
[ -z "$FIXTURE" ] || [ "$DRY" = 1 ] || { echo "WATCH: FAIL: --fixture only with --dry-run"; exit 1; }

mkdir -p .test
# Absolute, from $ROOTDIR (item 103): the pool's claim and release run in a fresh checkout with
# 2>>"$LOG", and a fresh checkout has no .test/, so a relative LOG failed the redirect, the command
# never ran, and the watcher said "pool: nothing taken: " with nothing after the colon.
# LOGSHOW is the same file named from the project's root, for anything said in a line (manage.py
# quotes the watchers' logs into STATUS.md, which is published: no machine's folder in it).
LOGSHOW=".test/watch_$MACHINE$SFX.log"
STATE="$ROOTDIR/.test/watch_$MACHINE$SFX.state"; LOG="$ROOTDIR/$LOGSHOW"; LOCK="$ROOTDIR/.test/watch_$MACHINE$SFX.lock"
MINE="$ROOTDIR/.test/watch_$MACHINE$SFX.mine"   # item 333: "pid item" for each claim this watcher process made
export OC_WATCH_LOG="$LOG"   # tools/clear_generated.sh, run by a builder's rebase (tools/hooks/pre-rebase), logs here too
log() { printf '%s %s\n' "$(date '+%F %T')" "$*" | tee -a "$LOG"; }
LAST=""
idle() { [ "$1" = "$LAST" ] || { LAST="$1"; log "$1"; }; }   # the same idle line is said once, not every tick

find_claude() {
  if [ -n "$OC_CLAUDE" ]; then echo "$OC_CLAUDE"; return; fi
  command -v claude && return
  find "$HOME/Library/Application Support/Claude/claude-code" -type f -name claude -perm -u+x 2>/dev/null | sort | tail -1
}

# Item 333 (d): the slots' checkouts share one repository, so two fetches at once collide on
# refs/remotes/origin/main.lock ("cannot lock ref"); such a fetch is tried again after a few seconds
# (2026-12-08: slot 2's finished item 322 kept its claim because the fetch after its session failed so).
fetch_main() {
  local t err
  for t in 1 2 3 4 5; do
    err=$(git fetch -q origin main 2>&1) && return 0
    printf '%s\n' "$err" >> "$LOG"
    case "$err" in
      *"cannot lock ref"*|*"unable to update local ref"*|*".lock'"*) sleep "${OC_FETCH_RETRY_WAIT:-4}" ;;
      *) return 1 ;;
    esac
  done
  return 1
}

nowtext() { if [ -n "$FIXTURE" ]; then cat "$FIXTURE"; else git show origin/main:NOW.md 2>/dev/null; fi; }

# whether this slot has a claim, else the top queue item it may take, else the top pool line, read from
# origin/main's NOW.md by tools/pool.py look (slot 1 the untagged, slot 2 "(alongside)", slot N "(slot N)")
look() {
  NOW=$(nowtext) || { echo "none|no NOW.md"; return; }
  local r; r=$(printf '%s\n' "$NOW" | python3 "$ROOTDIR/tools/pool.py" look --machine "$MACHINE" --slot "$SLOT" - 2>&1)
  case "$r" in busy\|*|work\|*|pool\|*|empty\|*) echo "$r" ;; *) echo "none|tools/pool.py look failed: ${r:0:100}" ;; esac
}

# Mail. Each machine has an inbox section in NOW.md: "## Back to Claudia" (the Mac) and
# "## Back to Claude" (the PC). A line wakes its machine only if it carries [ask] (or [ask!],
# blocking); a reply that needs an answer carries [ask 2], then [ask 3]. A fourth is never
# delivered: after three turns on one thing it is walaby's. [ask] waits for a job boundary
# (the machine has no claim in hand); [ask!] is answered at once, by a session that touches
# only NOW.md. A line is delivered once (its hash goes in .test/watch_<machine>.mail).
case "$MACHINE" in mac) INBOX="## Back to Claudia"; OTHER="## Back to Claude" ;; pc) INBOX="## Back to Claude"; OTHER="## Back to Claudia" ;; esac
MAILSEEN="$ROOTDIR/.test/watch_$MACHINE.mail"
mail_new() {   # new [ask] lines of this machine's inbox: hash<TAB>line
  nowtext | awk -v h="$INBOX" '/^## /{s=($0==h)} s' | grep -E '\[ask!?( [123])?\]' | while IFS= read -r l; do
    h=$(printf %s "$l" | shasum | cut -c1-12)
    grep -qx "$h" "$MAILSEEN" 2>/dev/null || printf '%s\t%s\n' "$h" "$l"
  done
}

# A mail or report session never works in the folder a builder is using: it gets its own checkout.
mkwt() { WT="$ROOTDIR/.test/wt_$MACHINE${SFX:+${SFX}n}"; git worktree remove --force "$WT" >/dev/null 2>&1; rm -rf "$WT"; git worktree prune
  git worktree add -q --detach "$WT" origin/main >>"$LOG" 2>&1 && WORKDIR="$WT" || { WORKDIR=""; return 1; }; }
rmwt() { [ -n "$WT" ] && git worktree remove --force "$WT" >>"$LOG" 2>&1; WORKDIR=""; }
post_note() {   # inbox, line[, a queue item to close]: the watcher writes a report into NOW.md and pushes it (own checkout)
  # Each try starts again from origin/main and writes the note afresh, so a push that loses a race,
  # or a rebase that meets someone's edit of the same lines, is tried again rather than lost
  # (2026-12-06: the PC lost Vera's report that way and then sat idle an hour on her line).
  # One builder, one list (walaby, 2026-12-10): with "reports_local" in tools/roles.json a report is not a commit.
  # It goes, scrubbed as ever, to .test/reports.log in the main folder, where Claudia reads it. Still into NOW.md,
  # so that they are seen from git: a line with [ask] or [ask!], a failure (FAILED, hit the turn cap, STOP), and
  # a report that closes a queue item (the verifier's).
  case "$2" in
    *"(ask]"*|*"(ask!]"*|*"(ask "[123]"]"*|*"[ask"*|*FAILED*|*"hit the turn cap"*|*STOP*|*"NO COMMIT OF ITS OWN"*|*"claim left in hand for review"*) ;;   # "(ask": a session's own [ask], as its report carries it (it wakes nobody)
    *) if [ -z "$3" ] && python3 "$ROOTDIR/tools/watch_role.py" report "$2" "$ROOTDIR/.test/reports.log" >>"$LOG" 2>&1; then
         log "WATCH: the report is kept in .test/reports.log, not committed (tools/roles.json, reports_local)"; return 0
       fi ;;
  esac
  mkwt || { log "WATCH: could not make a checkout to post a note"; return 1; }
  local try ok=0
  for try in 1 2 3 4 5; do
    if ( cd "$WORKDIR" && git fetch -q origin && git reset -q --hard origin/main \
         && python3 "$ROOTDIR/tools/watch_role.py" note "$1" "$2" \
         && { [ -z "$3" ] || python3 "$ROOTDIR/tools/watch_role.py" drop "$3" || true; } \
         && git add NOW.md && git commit -q -m "NOW: a session's report" && git push -q origin HEAD:main ) >>"$LOG" 2>&1; then
      ok=1; break
    fi
    sleep $((try * 7))
  done
  [ "$ok" = 1 ] || log "WATCH: STOP-NOTE: a report could not be pushed after 5 tries; it is lost unless a human posts it: ${2:0:200}"
  rmwt
}

MANAGE_AT=0
manage() {   # Mo: STATUS.md (and a [vera] line for a landed build), written and pushed by the Mac's first slot only
  [ "$MACHINE" = mac ] && [ "$SLOT" = 1 ] && [ "$DRY" = 0 ] || return 0
  MANAGE_AT=$(date +%s)
  kill -0 "$(cat .test/mo.lock/pid 2>/dev/null)" 2>/dev/null && return 0   # tools/mo.sh runs the manager on its own loop
  mkwt || { log "WATCH: could not make a checkout for the manager"; return 0; }
  MO=$(cd "$WORKDIR" && python3 "$ROOTDIR/tools/manage.py" write 2>&1)
  if printf '%s\n' "$MO" | grep -q '^MANAGE: changed'; then
    MSG="STATUS: the manager's report"; printf '%s\n' "$MO" | grep -q 'queued a' && MSG="NOW: the manager queues a check of what landed; STATUS"
    printf '%s\n' "$MO" | grep -q "from the milestone's ranked list" && MSG="NOW: the manager queues an item from the milestone (item 402); STATUS"
    ( cd "$WORKDIR" && git add STATUS.md NOW.md docs/status.html docs/org/score.csv docs/org/milestone.md && git commit -q -m "$MSG" \
      && { git push -q origin HEAD:main || { git pull --rebase -q origin main && git push -q origin HEAD:main; }; } ) >>"$LOG" 2>&1 \
      || log "WATCH: the manager's report did not push"
    printf '%s\n' "$MO" | grep 'queued a' | while IFS= read -r l; do log "WATCH: ${l#MANAGE: }"; done
  elif ! printf '%s\n' "$MO" | grep -q '^MANAGE: same'; then
    log "WATCH: the manager failed: $(printf '%s' "$MO" | tail -1 | cut -c1-150)"
  fi
  rmwt
}

# walaby's privacy (his word, 2026-12-06: "lets create some rules going forward to protect me please"), told to every session
PRIVACY_RULE="Privacy: the repository is public, and every file you commit (NOW.md and DEVLOG.md included) and every commit message is published. Never write a folder path from this machine (no /Users/..., C:\\Users\\..., /Volumes/...; write paths from the project's root, and say 'the scratchpad' or '\$TMPDIR' for temporary ones), a user or machine name, or walaby's real name or mail address; he is 'walaby'. A picture you commit shows the game alone, never a desktop, a window title or a file browser. tools/hooks/pre-push refuses a push that holds one of these: then take it out of your unpushed commit and push again; never use --no-verify."

# a time written anywhere is read from the clock (2026-12-06: three headings were written minutes ahead)
CLOCK_RULE="Every time you write (a DEVLOG heading, a 'since', a note) is read from the clock with date '+%Y-%m-%d %H:%M' just before you write it; never an estimate or a guess. tools/hooks/pre-push refuses a DEVLOG heading later than its commit."

# Item 196: the claude program's switches for a session of a role, in CARGS (the prompt is not among
# them). A role with a turn cap in tools/roles.json gets --max-turns; the dry run prints these.
session_args() {   # role model effort
  local t turns
  turns=$(python3 "$ROOTDIR/tools/watch_role.py" turns "$1")
  CARGS=(--model "$2" --effort "$3" --output-format stream-json --verbose)
  [ -n "$OC_WATCH_BUDGET" ] && CARGS+=(--max-budget-usd "$OC_WATCH_BUDGET")
  [ "${turns:-0}" -gt 0 ] 2>/dev/null && CARGS+=(--max-turns "$turns")
  # Iteration 392 (walaby, 2026-12-07: "find ways to save tokens on development cost"): --tools loads only
  # the built-in tools the role's set allows, plus Glob and Grep (read-only). Without it every session
  # carried every tool's definition, some 27,000 tokens more context on every turn (measured: 47k to 20k
  # at the start, in a slot's checkout, CLAUDE.md still read), and a median builder takes ~50 turns (the last 60 sessions to 2026-12-10; the cap is 80).
  # No MCP servers, skills or Chrome: none of them is in any role's set.
  local bt="Glob,Grep" ab=() hasbash=0
  while IFS= read -r t; do
    ab+=("$t")
    case "$t" in Read|Edit|Write) bt="$bt,$t" ;; Bash*) hasbash=1 ;; esac
  done < <(python3 "$ROOTDIR/tools/watch_role.py" tools "$1")
  [ "$hasbash" = 1 ] && bt="$bt,Bash"
  CARGS+=(--tools "$bt" --strict-mcp-config --disable-slash-commands --no-chrome)
  CARGS+=(--permission-mode acceptEdits --allowedTools "${ab[@]}")
}

run_session() {   # role model effort minutes label prompt -> 0 ran, 1 failed, 2 not logged in, 3 hit the turn cap
  local role="$1" model="$2" effort="$3" minutes="$4" label="$5" prompt="$6 $PRIVACY_RULE $CLOCK_RULE"
  session_args "$role" "$model" "$effort"
  OUT=$(mktemp)
  ( cd "${WORKDIR:-$ROOTDIR}" && perl -e 'alarm shift; exec @ARGV' $(( minutes * 60 )) "$C" -p "$prompt" "${CARGS[@]}" >"$OUT" 2>&1 )
  RC=$?
  DG=$(python3 "$ROOTDIR/tools/watch_role.py" digest "$MACHINE" "$role" "$model" "$effort" "$label" < "$OUT")
  printf '%s\n' "$DG" >> "$LOG"
  log "WATCH: session ended with code $RC ($role, $model, $effort)"
  MANAGE_AT=0   # the manager reports after every finished session
  rm -f "$OUT"
  case "$(printf '%s\n' "$DG" | tail -1)" in
    "STATUS: login") return 2 ;;
    "STATUS: ok") return 0 ;;
    "STATUS: capped") return 3 ;;
    *) return 1 ;;
  esac
}

# The session's opening message, in PROMPT, from KIND, ROLE, BRIEF, MINUTES, TEXT, WORKDIR, WCLAIM,
# QCLAIM and POOLCLAIM. Item 194: a session whose claim the watcher made is told not to open NOW.md;
# its note for Claudia goes on the last line of its final message, which the watcher posts.
compose() {
  local beside="" intro tail="" notenow=""
  LBL=${TEXT%%.*}; case "$LBL" in ''|*[!0-9]*) LBL="pool $LBL" ;; *) LBL="item $LBL" ;; esac   # item 333: 'item 7', 'pool P83'
  PORT=$((24601 + 10 * (SLOT - 1)))   # slot 2: 24611, slot 3: 24621, slot 4: 24631 ...
  [ "$SLOT" != 1 ] && beside=" You are the second slot: another of the team is working at the same time in the main folder. You work in your own checkout ($WORKDIR): run Godot there with --path set to it, never on the main folder. A Godot copy started --headless with another --path is a teammate's test, not walaby's game: you may run your own headless tests beside it; a copy with a window means walaby is playing: then edit and parse-check only. Give every Godot run that hosts or joins --port=$PORT (after --, like the other switches), so it never meets the first slot's on the game's own port: two hosts on one port hang (Vera, 2026-12-06: 2 of 9 load checks). Your iteration number is the next free one when you commit; if git pull --rebase brings an Iteration of the same number, take the next number (heading and config/version both). Two entries added to DEVLOG.md at the same place are expected: keep both, in order of their times."
  # the watcher flags her report by this line alone (2026-12-06: a brief-only instruction was not kept)
  [ "$ROLE" = verifier ] && tail=" The FIRST line of your final message, alone on its line and unformatted, must be exactly 'VERDICT: PASS' when the change holds, or 'VERDICT: FAIL: <what>' when a test it should pass fails (a failure already known and owned by another item is said in the report, not a FAIL of this change). Keep the report under 500 words: a long one is cut off at the end (2026-12-06: two were, mid-word)."
  notenow=" Do not open, read or edit NOW.md (it is about 55k tokens, and what you need from it is here): the watcher marks the item merged, awaiting verification, once your work is pushed (name it in your commit's message as '$LBL'). A note for Claudia (a question, what is left, a finding for another item) goes alone on the last line of your final message: the watcher posts it under 'Back to Claudia'. If you find the item needs nothing done (already done, or mended by the other machine), commit nothing, say why in a line, and end your final message with exactly 'NOTHING TO DO: $LBL' alone on its last line: the watcher then releases the claim and leaves the item open for review."
  if [ "$KIND" = pool ]; then
    intro="You are $WHO, started by tools/watch.sh because your own queue had nothing for you and the pool had a line. The watcher has already claimed it for you (its In hand line: '$POOLCLAIM'); take no other pool or queue item.$notenow $BRIEF Pull first, then do that item only (CLAUDE.md, 'One builder, one list'), commit it and push."
  elif [ "$WCLAIM" = 1 ]; then
    intro="You are $WHO, started by tools/watch.sh because the top of your queue had an item and you had nothing in hand. The watcher has already claimed it for you (its In hand line: '$QCLAIM'); take no other item.$notenow $BRIEF Pull first, then do that item only (CLAUDE.md, 'One builder, one list'), commit it and push."
  else
    intro="You are $WHO, started by tools/watch.sh because the top of your queue in NOW.md has an item. $BRIEF The watcher closes your item when it posts your report."
  fi
  local turnline=""
  TURNS=$(python3 "$ROOTDIR/tools/watch_role.py" turns "$ROLE")
  [ "${TURNS:-0}" -gt 0 ] 2>/dev/null && turnline=" You also have $TURNS turns (one turn is one reply of yours with its tool calls) and are stopped at the last of them (item 196: a long session pays for its whole context again on every turn): when about 20 are left, start nothing new, commit and push what works, and put what is left as one line for Claudia, alone on the last line of your final message."
  # Item 496: the session that lands a job keeps the list full. Said only when this queue would hold fewer
  # than two items once the session's own is taken out (the queue still holds it now, hence "le 2").
  local fill=""
  if [ "$KIND" = work ] && [ "$WCLAIM" = 1 ]; then
    local QN; QN=$(nowtext | python3 "$ROOTDIR/tools/pool.py" qleft --machine "$MACHINE" - 2>/dev/null)
    if [ "${QN:-9}" -le 2 ] 2>/dev/null; then
      fill=" Your queue will hold fewer than two items after yours: before you end, append ONE new item to the end of '## $QUEUE' by editing NOW.md on its own in a last small commit (the one time you may open it; read only that section), numbered after the highest there, taken from the newest sweep's reds (core first; python3 tools/sweep.py show --core), else the DEVLOG's 'Backlog (in order)'. One place or thing, its lane, the cheapest model that can do it, and a done-when test. Do not touch your own item's line or claim: the watcher takes those out."
    fi
  fi
  PROMPT="$intro Read only as much of CLAUDE.md, CONTRIBUTING.md (testing: docs/testing_catalog.md; watcher: docs/watcher_ops.md) and the DEVLOG's last sections as that item needs. Radio rounds are not part of this unless the item says so. Stop after the one item and say what is left; do not take the next. You have $MINUTES minutes in all and are stopped at the end of them, losing what is not committed: give every tool run a time limit of a few minutes, and once two thirds of your time is gone start nothing new: commit and push what is proven, and write what is not into the DEVLOG's entry.$turnline$beside The item: $TEXT$tail"
}

# Untracked files that origin/main now adds stop a fast-forward or a checkout (2026-12-08: Iteration 462
# committed 196 .uid files that each checkout's Godot had already made, and slot 1 stopped). Godot's own
# .uid and .import files are taken out (the committed one wins: a uid must be the same everywhere); any
# other file only when it is byte for byte the one coming in. Run in the folder to be moved.
clear_incoming() {
  git diff --name-only --diff-filter=A HEAD origin/main 2>/dev/null | while IFS= read -r f; do
    [ -f "$f" ] || continue
    git ls-files --error-unmatch -- "$f" >/dev/null 2>&1 && continue
    case "$f" in
      *.uid|*.import) rm -f -- "$f" ;;
      *) [ "$(git hash-object -- "$f")" = "$(git rev-parse "origin/main:$f" 2>/dev/null)" ] && rm -f -- "$f" ;;
    esac
  done
  # Item 339 (2026-12-08: Windows 182 committed 15 .wav.import files that slot 2's Godot had rewritten
  # locally, and the checkout refused): a tracked .uid or .import file that origin changes or deletes and
  # that differs here is put back as committed first. Godot writes them, never a hand, so nothing is lost.
  git diff --no-renames --name-only --diff-filter=a HEAD origin/main 2>/dev/null | while IFS= read -r f; do
    case "$f" in *.uid|*.import) ;; *) continue ;; esac
    git ls-files --error-unmatch -- "$f" >/dev/null 2>&1 || continue
    git diff --quiet HEAD -- "$f" 2>/dev/null || git checkout -q HEAD -- "$f"
  done
  return 0
}

# The second slot's own checkout, brought to origin/main (made if missing). Returns 1 when it cannot be.
slot_wt() {
  WT="$ROOTDIR/.test/wt_$MACHINE$SLOT"
  # Dave, 2026-12-22: Godot's untracked .uid/.import at a path origin/main tracks go; any other such file stays and is named
  if [ -d "$WT" ]; then ( cd "$WT" && fetch_main && { [ -f "$ROOTDIR/tools/clear_generated.sh" ] && bash "$ROOTDIR/tools/clear_generated.sh"; true; } && clear_incoming && git checkout -q --detach origin/main ) >>"$LOG" 2>&1
  else git worktree add -q --detach "$WT" origin/main >>"$LOG" 2>&1; fi
}

# Item 735 (repair 2 of 5): a builder's own commit for item N, between base and head: on head's first-parent line,
# not a merge (another machine's commit merged in is not the session's), not a NOW: or STATUS: one, and naming the
# item in its subject or body as "item N" or "#N" with N not part of a longer number (999 and 7350 are not 735).
# Prints the newest one's 9-character sha, or nothing.
own_commit() {
  local n="$1" h
  for h in $(git log --first-parent --no-merges --format=%H "$2..$3" 2>/dev/null); do
    git log -1 --format=%s "$h" | grep -qE '^(NOW|STATUS):' && continue
    if git log -1 --format=%B "$h" | grep -qE "(^|[^0-9A-Za-z])([Ii]tem |#)$n([^0-9]|\$)"; then printf '%s\n' "${h:0:9}"; return 0; fi
  done
  return 0
}

# Item 735's second mend (Codex 19:41, Gemini 19:47): pool.py qmark_merged marks the item only in this machine's own
# queue, and exits non-zero, changing nothing, when no one line there can be identified (two lines could be it, or
# none). The claim then stays in hand, and one note says so under "Back to Claudia" (once: returns 1 when the note
# is already there). Arguments: the item's number, why.
merge_review_note() {
  nowtext | awk '/^## /{s=($0=="## Back to Claudia")} s' | grep -qF "item $1's merge could not be marked" && return 1
  post_note "Back to Claudia" "- $(date '+%F %H:%M') · the $CLAIM watcher · item $1's merge could not be marked in the $LABEL queue ($(printf %s "${2:0:160}" | sed 's/\[ask/(ask/g')); nothing settled, claim left in hand for review"
  return 0
}

# Item 333: a claim of this slot in hand while the watcher has no session running is settled or released,
# never idled under (2026-12-08: slot 1 sat two hours on item 292 after a restart; slot 2 on item 322, whose
# work was pushed but whose finish met a failed fetch). Only an item claim the watcher made ("NOW: <slot>
# takes item N", by pool.py qclaim) is touched; a claim written by hand is left. Then:
#   (a) an own commit on origin since the claim (own_commit, item 735): the item is marked merged, awaiting
#       verification, and the claim comes out (qmark_merged); the item stays in NOW;
#   (c) else, when this watcher process did not make the claim (none of its own sessions is on it; the
#       watcher's pid survives its restarts, so .test/watch_<m><slot>.mine says which are its own):
#       released (qunclaim), its line left on the queue for a fresh start, unless it failed twice.
# A claim this watcher made and left (no work pushed, the turn cap, two failures) stays, for a human.
# Both post one line under "Back to Claudia". Returns 1 when it did nothing.
stale_claim() {
  local n csha done own ql cql act out qid arc
  n=$(printf '%s\n' "$TEXT" | sed -nE "s/^- $CLAIM · item ([0-9]+):.*/\1/p")
  [ -n "$n" ] || return 1
  csha=$(git log -1 --format=%H -E --grep="^NOW: $CLAIM takes item $n\$" origin/main 2>/dev/null)
  [ -n "$csha" ] || return 1
  # Item 735's mend (Codex 19:09, Gemini 19:15): the claim is a builder's (the watcher claims nothing for a verifier),
  # and a [vera] check may share its number. So the line it claimed is read from NOW.md as it stood at the claim
  # commit, and today's line is that one (pool.py qline --claimed), never a [vera] or [verifier] line of the number.
  cql=$(git show "$csha:NOW.md" 2>/dev/null | python3 "$ROOTDIR/tools/pool.py" qline --machine "$MACHINE" --slot "$SLOT" --item "$n" - 2>/dev/null)
  ql=$(nowtext | python3 "$ROOTDIR/tools/pool.py" qline --machine "$MACHINE" --slot "$SLOT" --item "$n" ${cql:+--claimed "$cql"} - 2>/dev/null)
  if [ "${OC_WATCH_BREAK:-}" = finish ]; then   # item 735's made fault: the old rule, which took the item out of NOW
    done=$(git log --format=%s "$csha..origin/main" 2>/dev/null | grep -vE '^(NOW|STATUS):' | grep -m1 -E "[Ii]tem $n([^0-9]|$)" || true)
    [ -n "$done" ] && act=qfinish
  else
    own=$(own_commit "$n" "$csha" origin/main)
    [ -n "$own" ] && { act=qmark_merged; done="$own $(git log -1 --format=%s "$own" 2>/dev/null)"; }
  fi
  if [ -z "$act" ]; then
    if ! grep -qx "$$ $n" "$MINE" 2>/dev/null; then act=qunclaim; else return 1; fi
  fi
  if [ -z "$ql" ] && [ "${OC_WATCH_BREAK:-}" != finish ]; then
    # the claimed builder cannot be identified in NOW today (gone, or two lines could be it): nothing is settled on a
    # guess. The claim stays in hand, any [vera] line stays as it is, and one note says so; once it is posted, the
    # next looks stay idle (return 1) rather than post it again.
    if nowtext | awk '/^## /{s=($0=="## Back to Claudia")} s' | grep -qF "item $n's claimed builder could not be identified in NOW"; then return 1; fi
    if [ "$DRY" = 1 ]; then log "WATCH: DRY: would note that item $n's claimed builder cannot be identified; its claim stays"; return 0; fi
    log "WATCH: queue: item $n's claimed builder cannot be identified in NOW; its claim is left in hand for review"
    post_note "Back to Claudia" "- $(date '+%F %H:%M') · the $CLAIM watcher · item $n's claimed builder could not be identified in NOW (its line is gone, or more than one line could be it; a [vera] line of the number is not it); nothing settled, claim left in hand for review"
    return 0
  fi
  [ -n "$ql" ] || ql="$n. (no longer queued)"
  if [ "$DRY" = 1 ]; then
    log "WATCH: DRY: would $act item $n, a claim in hand with no session of this watcher on it"; return 0
  fi
  mkwt || { idle "WATCH: could not make a checkout to settle the claim on item $n; will try again"; return 0; }
  out=$( { cd "$WORKDIR" && printf '%s\n' "$ql" | python3 "$ROOTDIR/tools/pool.py" "$act" --machine "$MACHINE" --slot "$SLOT" --line - ${own:+--sha "$own"}; } 2>&1 ); arc=$?
  rmwt; printf '%s\n' "$out" >> "$LOG"; out=$(printf '%s\n' "$out" | { grep -m1 '^QUEUE: ' || true; } | sed 's/^QUEUE: //')
  if [ "$act" = qmark_merged ] && [ "$arc" != 0 ]; then
    idle "WATCH: queue: item $n's own commit is on origin but its merge could not be marked (exit $arc): $out; the claim stays in hand"
    merge_review_note "$n" "own commit $own; ${out:-pool.py qmark_merged printed nothing}" || return 1
  elif [ "$act" = qmark_merged ]; then
    log "WATCH: queue: item $n's own commit is on origin ($done): $out"
    post_note "Back to Claudia" "- $(date '+%F %H:%M') · the $CLAIM watcher · item $n's claim was still in hand and its own commit is on origin ($(printf %s "${done:0:90}" | sed 's/\[ask/(ask/g')); $out; the item stays in NOW, merged, awaiting verification (Codex, then Gemini)"
  elif [ "$act" = qfinish ]; then
    log "WATCH: queue: item $n's work is on origin ($done): $out"
    post_note "Back to Claudia" "- $(date '+%F %H:%M') · the $CLAIM watcher · item $n was finished but its claim was still in hand (its work is on origin: $(printf %s "${done:0:90}" | sed 's/\[ask/(ask/g')); $out"
  else
    qid=$(printf %s "$ql" | shasum | cut -c1-12)
    [ "$(awk -v id="$qid" '$1==id{print $2}' ".test/watch_$MACHINE.tries" 2>/dev/null | tail -1)" -ge 2 ] 2>/dev/null || rm -f "$STATE"
    log "WATCH: queue: item $n was claimed with no session of this watcher on it: $out"
    post_note "Back to Claudia" "- $(date '+%F %H:%M') · the $CLAIM watcher · item $n was claimed in hand with no session of this watcher on it (the watcher restarted, or its session was lost) and NO COMMIT OF ITS OWN naming it on origin since the claim; $out, the item left open in NOW, so the slot takes it afresh"
  fi
  return 0
}

# Item 773 (Codex 2026-12-20 22:36; Gemini's order 2026-12-21 06:50): the look and the claim read NOW.md once, and the
# session started with no fresh look in between, so a HOLD that landed after the look started a session anyway. Just
# before a session starts, origin/main is fetched afresh and tools/pool.py held asks whether a HOLD now covers this
# slot (its machine's "(all slots)" line, "All machines", or the slot's own). If one does, or the refresh failed,
# nothing starts and the claim is given back (give_back_claim), with one line logged. Returns 1 when it stopped.
# OC_WATCH_BREAK=holdcheck is the made fault: no fresh look (the old fetch after the claim, and the start), and a
# failure between the claim and the start leaves the claim in hand, as before item 773.
hold_recheck() {
  local why h
  if [ "${OC_WATCH_BREAK:-}" = holdcheck ]; then return 0; fi
  if ! fetch_main; then
    why="the refresh of origin/main failed"
  else
    h=$(nowtext | python3 "$ROOTDIR/tools/pool.py" held --machine "$MACHINE" --slot "$SLOT" - 2>/dev/null)
    [ -n "$h" ] || return 0
    why="a HOLD now covers $CLAIM: $(printf %s "${h:0:110}" | sed 's/\[ask/(ask/g')"
  fi
  give_back_claim "${why%%:*}"
  log "WATCH: hold: $why; nothing started on ${TEXT:0:60}; $GB"
  return 1
}

# Item 773's mend (Codex 2026-12-21 07:46): anything that fails between the claim and the start (the slot's checkout
# not brought to origin/main, a failed fetch, the main folder not fast-forwarded, the hold check) starts nothing and
# gives the watcher's claim back: qunclaim --why for a queue item (its line stays queued), release --why for a pool
# line (back on top of the pool, unmarked: nothing was tried). It works in a checkout of its own (mkwt), so the slot's
# checkout, and any work left in it, is never touched. The state is not written, so the item is taken afresh later. A
# claim that cannot be given back (no checkout, or its push fails) stays in hand but is no longer counted as this
# process's own, so stale_claim releases it on a later look. Argument: why, short (it goes into the commit message).
# Sets GB to what happened; returns 0 when given back (or there was no claim of the watcher's), 1 when not.
give_back_claim() {
  local ro="" rrc=1
  if [ "$KIND" != pool ] && [ "$WCLAIM" != 1 ]; then GB="no claim of the watcher's to give back"; return 0; fi
  if mkwt; then
    if [ "$KIND" = pool ]; then
      ro=$( { cd "$WORKDIR" && python3 "$ROOTDIR/tools/pool.py" release --machine "$MACHINE" --slot "$SLOT" --line "$TEXT" --time "$(date '+%Y-%m-%d %H:%M')" --why "$1"; } 2>&1 ); rrc=$?
    else
      ro=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qunclaim --machine "$MACHINE" --slot "$SLOT" --line - --why "$1"; } 2>&1 ); rrc=$?
    fi
    rmwt; printf '%s\n' "$ro" >> "$LOG"; ro=$(printf '%s\n' "$ro" | { grep -m1 -E '^(QUEUE|POOL): ' || true; } | sed -E 's/^(QUEUE|POOL): //')
  fi
  if [ "$rrc" != 0 ]; then
    { grep -vx "$$ ${TEXT%%.*}" "$MINE" 2>/dev/null || true; } > "$MINE.t"; mv "$MINE.t" "$MINE"
    GB="the claim could not be given back (${ro:-no checkout could be made}); stale_claim releases it on a later look"; return 1
  fi
  GB="the claim given back: $ro"; return 0
}

step() {
  C=$(find_claude); [ -x "$C" ] || { log "WATCH: STOP: no claude program found (set OC_CLAUDE)"; return 1; }
  [ -n "$FIXTURE" ] || fetch_main || { log "WATCH: fetch failed, will try again"; return 0; }
  NEWEST=$(git rev-parse -q origin/main:tools/watch.sh 2>/dev/null)
  if [ -n "$NEWEST" ] && [ "$NEWEST" != "$SELF_HASH" ] && [ "$DRY" = 0 ]; then
    [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || { clear_incoming; git merge --ff-only -q origin/main >>"$LOG" 2>&1; }
    if [ "$(git hash-object tools/watch.sh)" = "$NEWEST" ]; then
      log "WATCH: a pull brought a new tools/watch.sh; restarting on it"
      rm -rf "$LOCK"; exec "$ROOTDIR/tools/watch.sh" "${ARGS[@]}"
    fi
    idle "WATCH: a new tools/watch.sh is on origin but this folder cannot fast-forward to it yet; carrying on with this one"
  fi
  R=$(look); KIND=${R%%|*}; TEXT=${R#*|}

  # A claim in hand with no session on it is settled before anything else (2026-12-10: the builder's session died
  # at 13:48 and its claim on item 420 sat, because two lines of mail were "waiting for the end of the job in hand"
  # and that return came first; the job in hand was dead, so the mail waited for ever and so did the list).
  [ "$KIND" = busy ] && stale_claim && return 0

  MAIL=""; [ "$SLOT" = 1 ] && MAIL=$(mail_new)
  if [ -n "$MAIL" ]; then
    N=$(printf '%s\n' "$MAIL" | wc -l | tr -d ' ')
    URGENT=0; printf '%s\n' "$MAIL" | grep -q '\[ask!' && URGENT=1
    if [ "$KIND" = busy ] && [ "$URGENT" = 0 ]; then
      idle "WATCH: mail: $N line(s) waiting for the end of the job in hand"
    elif [ "$DRY" = 1 ]; then
      log "WATCH: DRY: would answer $N line(s) of mail$([ "$URGENT" = 1 ] && echo ', at once'): $(printf '%s' "$MAIL" | head -1 | cut -f2 | cut -c1-100)"
    else
      mkwt || { log "WATCH: could not make a checkout for the mail; will try again"; return 0; }
      printf '%s\n' "$MAIL" | cut -f1 >> "$MAILSEEN"
      LINES=$(printf '%s\n' "$MAIL" | cut -f2-)
      LIMIT=" You work in a checkout of your own, so nothing here disturbs a job in hand: touch only NOW.md, commit only it, git pull --rebase before git push, and start no other work."
      log "WATCH: answering $N line(s) of mail ($(printf '%s' "$LINES" | head -1 | cut -c1-90))"
      IFS=$'\t' read -r _r DMODEL DEFFORT DMIN DBRIEF <<< "$(python3 "$ROOTDIR/tools/watch_role.py" resolve "[dispatcher]")"
      run_session dispatcher "$DMODEL" "$DEFFORT" "$DMIN" "mail" "$DBRIEF You are $WHO, started by tools/watch.sh because mail came into your inbox ('$INBOX' in NOW.md). Pull first. Answer it in one or two lines appended to the other machine's inbox ('$OTHER'), written '- YYYY-MM-DD HH:MM · <your name> · <answer>' with the time read from the clock. If your answer needs the other side to answer back, tag it [ask 2] (or [ask 3] if the line you are answering was [ask 2]); never write [ask 4], put it to walaby under 'Questions' instead; a plain thanks carries no tag. If the mail asks for a job, do not do it here: Claudia queues it in the right queue per CLAUDE.md, and the PC writes it back under Claudia's inbox. Commit and push NOW.md only.$LIMIT The mail: $LINES"
      RS=$?
      rmwt
      if [ "$RS" != 0 ]; then
        printf '%s\n' "$MAIL" | cut -f1 | while read -r hh; do grep -vx "$hh" "$MAILSEEN" > "$MAILSEEN.t"; mv "$MAILSEEN.t" "$MAILSEEN"; done
        [ "$RS" = 2 ] && { log "WATCH: STOP: the claude program is not logged in (run it once by hand and type /login); mail will be delivered when the watcher is started again"; return 1; }
        log "WATCH: the mail session failed; it will be tried again in ${OC_WATCH_RETRY_WAIT:-600} seconds"; sleep "${OC_WATCH_RETRY_WAIT:-600}"
      fi
    fi
    return 0
  fi

  case "$KIND" in
    busy)  stale_claim && return 0; idle "WATCH: idle: $CLAIM has a claim in hand: ${TEXT}"; return 0 ;;
    empty|none) idle "WATCH: idle: $TEXT"; return 0 ;;
  esac
  ID=$(printf %s "$TEXT" | shasum | cut -c1-12)
  if [ -f "$STATE" ] && [ "$(cat "$STATE")" = "$ID" ]; then
    idle "WATCH: idle: top item already started once and is still on the queue (look at $LOGSHOW):${TEXT:0:90}"; return 0
  fi
  # the plan's budget (tools/manage.py gate): hold while today's share is spent; walaby's ! items and the verifier go
  GATE=$(python3 "$ROOTDIR/tools/manage.py" gate "$TEXT"); GRC=$?
  if [ "$GRC" = 1 ]; then idle "WATCH: hold: $GATE (no try counted): ${TEXT:0:70}"; return 0; fi
  IFS=$'\t' read -r ROLE MODEL EFFORT MINUTES BRIEF <<< "$(python3 "$ROOTDIR/tools/watch_role.py" resolve "$TEXT")"
  # Item 194: the watcher claims and releases a queue item itself, so the session never opens NOW.md
  # (about 55k tokens, reread on every turn). The verifier's item is closed by her report, as before.
  WCLAIM=0; [ "$ROLE" != verifier ] && WCLAIM=1
  if [ "$DRY" = 1 ]; then
    if [ "$KIND" = pool ]; then log "WATCH: DRY: would take the pool's top line for $CLAIM and start $WHO on it: ${TEXT:0:110} ($GATE)"
    else log "WATCH: DRY: would start $WHO on: ${TEXT:0:110} ($GATE)"; fi
    QCLAIM="(the claim)"
    if [ "$KIND" = work ] && [ "$WCLAIM" = 1 ]; then
      QP=$(nowtext | python3 "$ROOTDIR/tools/pool.py" qpreview --machine "$MACHINE" --slot "$SLOT" --time "$(date '+%Y-%m-%d %H:%M')" -)
      printf '%s\n' "$QP" | while IFS= read -r l; do log "WATCH: DRY: would ${l#QUEUE: }"; done
      QCLAIM=$(printf '%s\n' "$QP" | sed -n 's/^QUEUE: claim //p')
    fi
    POOLCLAIM="(the claim)"; WORKDIR="$ROOTDIR/.test/wt_$MACHINE$SLOT"; [ "$SLOT" = 1 ] && WORKDIR="$ROOTDIR"
    compose; WORKDIR=""
    log "WATCH: DRY: prompt: $(printf '%s' "$PROMPT" | tr '\n' ' ' | sed "s#$ROOTDIR#.#g")"
    session_args "$ROLE" "$MODEL" "$EFFORT"
    log "WATCH: DRY: command: claude -p <the prompt> ${CARGS[*]}"
    return 0
  fi
  # Item 339: a slot's checkout that cannot go to origin/main is found before anything is claimed, and the
  # watcher waits for the next cycle rather than ending (Godot rewrote a tracked file; someone left work).
  if [ "$SLOT" != 1 ] && ! slot_wt; then
    idle "WATCH: the checkout .test/wt_$MACHINE$SLOT cannot go to origin/main (work left in it?); nothing claimed, will try again next cycle"; return 0
  fi
  POOLCLAIM=""
  if [ "$KIND" = pool ]; then   # the watcher claims the pool line itself: one push, so two slots never take the same line
    mkwt || { log "WATCH: could not make a checkout to take a pool line; will try again"; return 0; }
    # everything it says, errors too (a cd's, python's), is kept: a claim that fails says why (item 103)
    PO=$( { cd "$WORKDIR" && python3 "$ROOTDIR/tools/pool.py" claim --machine "$MACHINE" --slot "$SLOT" --time "$(date '+%Y-%m-%d %H:%M')"; } 2>&1 ); PRC=$?
    rmwt
    if [ "$PRC" != 0 ]; then
      [ -n "$PO" ] && printf '%s\n' "$PO" >> "$LOG"
      WHY=$(printf '%s\n' "$PO" | grep -m1 '^POOL: ' || printf '%s\n' "$PO" | grep -v '^[[:space:]]*$' | tail -1)
      idle "WATCH: pool: nothing taken (pool.py claim exit $PRC): $(printf '%s' "${WHY:-it printed nothing}" | sed "s#$ROOTDIR/##g" | cut -c1-160)"; return 0
    fi
    TEXT=$(printf '%s\n' "$PO" | sed -n 's/^POOL: took //p'); POOLCLAIM=$(printf '%s\n' "$PO" | sed -n 's/^POOL: claim //p')
    ID=$(printf %s "$TEXT" | shasum | cut -c1-12)
    log "WATCH: pool: $CLAIM took ${TEXT:0:110}"
    # item 395: a race may hand the slot the next pool line, so its role is read from the line taken
    IFS=$'\t' read -r ROLE MODEL EFFORT MINUTES BRIEF <<< "$(python3 "$ROOTDIR/tools/watch_role.py" resolve "$TEXT")"
    WCLAIM=0; [ "$ROLE" != verifier ] && WCLAIM=1
    [ "${OC_WATCH_BREAK:-}" = holdcheck ] && fetch_main   # item 773: the refresh after a claim is hold_recheck's, just before the start
  fi
  QCLAIM=""
  if [ "$KIND" = work ] && [ "$WCLAIM" = 1 ]; then   # item 194: the claim is the watcher's commit, not the session's
    mkwt || { log "WATCH: could not make a checkout to claim the item; will try again"; return 0; }
    QO=$( { cd "$WORKDIR" && python3 "$ROOTDIR/tools/pool.py" qclaim --machine "$MACHINE" --slot "$SLOT" --time "$(date '+%Y-%m-%d %H:%M')"; } 2>&1 ); QRC=$?
    rmwt
    if [ "$QRC" != 0 ]; then
      [ -n "$QO" ] && printf '%s\n' "$QO" >> "$LOG"
      idle "WATCH: queue: item not claimed (pool.py qclaim exit $QRC): $(printf '%s\n' "$QO" | grep -m1 '^QUEUE: ' | sed "s#$ROOTDIR/##g" | cut -c1-160)"; return 0
    fi
    LOOKED=$TEXT
    TEXT=$(printf '%s\n' "$QO" | sed -n 's/^QUEUE: took //p'); QCLAIM=$(printf '%s\n' "$QO" | sed -n 's/^QUEUE: claim //p')
    ID=$(printf %s "$TEXT" | shasum | cut -c1-12)
    log "WATCH: queue: $CLAIM took ${TEXT:0:110}"
    # Item 395: qclaim reads NOW.md afresh, so a line pushed on top since the look (the manager's
    # "0. [vera] Check ...", 2026-12-09 22:52:56, eight seconds before the claim) is what it took, while
    # the role, the gate and the brief were read from the line looked at. Vera's item then ran as Bea,
    # with a claim nobody ended. A top that changed is given back, and the next cycle looks again.
    if [ "$TEXT" != "$LOOKED" ]; then
      UO=""; if mkwt; then
        UO=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qunclaim --machine "$MACHINE" --slot "$SLOT" --line -; } 2>&1 )
        rmwt; printf '%s\n' "$UO" >> "$LOG"; UO=$(printf '%s\n' "$UO" | grep -m1 '^QUEUE: ' | sed 's/^QUEUE: //')
      fi
      log "WATCH: queue: the top changed between the look and the claim (looked at: ${LOOKED:0:60}); ${UO:-the claim could not be given back}; looking again next cycle"
      fetch_main; return 0
    fi
    echo "$$ ${TEXT%%.*}" >> "$MINE"   # item 333: this watcher's own claim, so stale_claim leaves it
    [ "${OC_WATCH_BREAK:-}" = holdcheck ] && fetch_main   # item 773: the refresh after a claim is hold_recheck's, just before the start
  fi
  CLAIMSHA=$(git rev-parse origin/main)

  if [ "$SLOT" != 1 ]; then
    if ! slot_wt; then
      if [ "${OC_WATCH_BREAK:-}" = holdcheck ]; then   # the made fault: the claim left in hand, as before item 773's mend
        log "WATCH: the checkout .test/wt_$MACHINE$SLOT cannot go to origin/main after the claim (work left in it?); the claim stays for a human, the watcher carries on"; return 0
      fi
      give_back_claim "its checkout could not go to origin/main"
      log "WATCH: the checkout .test/wt_$MACHINE$SLOT cannot go to origin/main after the claim (a failed fetch, or work left in it, which is left as it is); nothing started on ${TEXT:0:60}; $GB"; return 0
    fi
    WORKDIR="$WT"
  elif [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
    clear_incoming; git merge --ff-only origin/main >>"$LOG" 2>&1 || {
      GB="the claim stays"; [ "${OC_WATCH_BREAK:-}" = holdcheck ] || give_back_claim "the main folder could not fast-forward"
      log "WATCH: STOP: cannot fast-forward; a human decides (CLAUDE.md, Two machines); nothing started; $GB"; return 1; }
  fi
  hold_recheck || return 0   # item 773: a HOLD that landed since the look, or a refresh that failed, starts nothing
  NAME=$(python3 "$ROOTDIR/tools/watch_role.py" name "$ROLE")
  compose
  echo "$ID" > "$STATE"
  log "WATCH: starting $NAME ($ROLE: $MODEL, $EFFORT) on $CLAIM: ${TEXT:0:110}"
  STARTED=$(date +%s)
  SESSDIR="${WORKDIR:-$ROOTDIR}"
  run_session "$ROLE" "$MODEL" "$EFFORT" "$MINUTES" "${TEXT:0:60}" "$PROMPT"
  RS=$?
  WORKDIR=""
  # Item 735 (repair 2 of 5): no numbered queue item leaves NOW on a session's word. A commit of the session's own
  # naming the item (own_commit, between the claim and the part of the session's HEAD that is on origin/main) marks
  # it "Merged, awaiting verification" in place and takes the claim out (pool.py qmark_merged). With none (RS 0 or
  # RS 3, NOTHING TO DO, or only another machine's commit merged in) only the claim comes out (qunclaim): the item
  # stays open, its state is kept so it is not started again by itself, and a note goes under "Back to Claudia".
  # A pool line keeps the old rule (item 194): any commit since the claim that is not a NOW or STATUS one finishes it.
  # OC_WATCH_BREAK=finish brings the old rule back for a queue item too (the made fault: the item is taken out).
  FINNOTE=""
  if [ "$WCLAIM" = 1 ]; then
    fetch_main
    SH=$(git -C "$SESSDIR" rev-parse HEAD 2>/dev/null)
    PUSHED=0
    if [ -n "$SH" ] && git merge-base --is-ancestor "$SH" origin/main 2>/dev/null \
       && [ "$(git log --format=%s "$CLAIMSHA..$SH" 2>/dev/null | grep -cvE '^(NOW|STATUS):' || true)" -gt 0 ]; then PUSHED=1; fi
    # item 333 (b): the session found its item needs nothing and said so in the fixed phrase on its last line
    NOTHING=0
    LL=$(printf '%s\n' "$DG" | grep -v '^STATUS:' | grep -v '^[[:space:]]*$' | tail -1 | tr -d '*`' | sed 's/^[[:space:]]*//')
    case "$LL" in "NOTHING TO DO: $LBL"|"NOTHING TO DO: $LBL "*|"NOTHING TO DO: $LBL."*|"NOTHING TO DO: $LBL:"*) NOTHING=1 ;; esac
    if [ "$KIND" = pool ] || [ "${OC_WATCH_BREAK:-}" = finish ]; then
      if { [ "$RS" = 0 ] || [ "$RS" = 3 ]; } && [ "$PUSHED" = 0 ] && [ "$NOTHING" = 1 ]; then
        log "WATCH: queue: the session says $LBL needs nothing done; its item and claim come out"
        FINNOTE="nothing to do, said the session · "
      fi
      if { [ "$RS" = 0 ] || [ "$RS" = 3 ]; } && { [ "$PUSHED" = 1 ] || [ "$NOTHING" = 1 ]; } && mkwt; then
        FO=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qfinish --machine "$MACHINE" --slot "$SLOT" --line -; } 2>&1 )
        rmwt; printf '%s\n' "$FO" >> "$LOG"; FO=$(printf '%s\n' "$FO" | { grep -m1 '^QUEUE: ' || true; } | sed 's/^QUEUE: //')
        log "WATCH: queue: $FO"; FINNOTE="$FINNOTE$FO · "
      elif [ "$RS" = 0 ]; then
        # item 395: a session that ended well and pushed nothing used to leave its claim in hand with no
        # end (6.5 hours, 2026-12-09). Its claim comes out, as a failed session's does; the item stays on
        # the queue, and is not started again by itself (its state stays), so a session is not paid twice
        # for the same nothing: Claudia reads the note below and decides.
        UO=""; if [ "$KIND" = work ] && mkwt; then
          UO=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qunclaim --machine "$MACHINE" --slot "$SLOT" --line -; } 2>&1 )
          rmwt; printf '%s\n' "$UO" >> "$LOG"; UO=$(printf '%s\n' "$UO" | grep -m1 '^QUEUE: ' | sed 's/^QUEUE: //')
        fi
        log "WATCH: queue: the session ended without pushing work of its own; ${UO:-its claim is left in hand}; not started again by itself"
        FINNOTE="no work of its own pushed: ${UO:-its claim is left in hand}; its item is not started again by itself · "
      elif [ "$RS" = 3 ]; then
        log "WATCH: queue: the session hit the turn cap without pushing work of its own; its claim is left in hand, not restarted"
        FINNOTE="no work of its own pushed, so its claim is left in hand and the item is not started again · "
      fi
    elif [ "$RS" = 0 ] || [ "$RS" = 3 ]; then
      OWN=""; HEADON=""
      [ -n "$SH" ] && HEADON=$(git merge-base "$SH" origin/main 2>/dev/null)   # the session's HEAD, as far as it is on origin
      [ -n "$HEADON" ] && OWN=$(own_commit "${TEXT%%.*}" "$CLAIMSHA" "$HEADON")
      if [ -n "$OWN" ]; then
        FO="not marked merged: no checkout could be made; the claim is left in hand"; FRC=1
        if mkwt; then
          FO=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qmark_merged --machine "$MACHINE" --slot "$SLOT" --line - --sha "$OWN"; } 2>&1 ); FRC=$?
          rmwt; printf '%s\n' "$FO" >> "$LOG"; FO=$(printf '%s\n' "$FO" | { grep -m1 '^QUEUE: ' || true; } | sed 's/^QUEUE: //')
        fi
        log "WATCH: queue: $LBL's own commit $OWN is on origin: $FO"
        if [ "$FRC" = 0 ]; then
          FINNOTE="its own commit $OWN: $FO; awaiting verification (Codex, then Gemini) · "
        else   # item 735's second mend: nothing marked, the claim stays in hand, one note for review
          FINNOTE="its own commit $OWN, but its merge could not be marked: $FO; claim left in hand for review · "
          fetch_main; merge_review_note "${TEXT%%.*}" "own commit $OWN; ${FO:-pool.py qmark_merged printed nothing}"
        fi
      else
        UO=""; if mkwt; then
          UO=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qunclaim --machine "$MACHINE" --slot "$SLOT" --line -; } 2>&1 )
          rmwt; printf '%s\n' "$UO" >> "$LOG"; UO=$(printf '%s\n' "$UO" | { grep -m1 '^QUEUE: ' || true; } | sed 's/^QUEUE: //')
        fi
        WHYNOT="the session pushed no commit naming it"; [ "$NOTHING" = 1 ] && WHYNOT="the session said NOTHING TO DO"
        [ "$RS" = 3 ] && WHYNOT="$WHYNOT (it hit the turn cap)"
        log "WATCH: queue: no commit of its own for $LBL ($WHYNOT); ${UO:-its claim is left in hand}; the item stays open, not started again by itself"
        FINNOTE="NO COMMIT OF ITS OWN for $LBL: $WHYNOT; ${UO:-its claim is left in hand}; the item stays open in NOW for review and is not started again by itself · "
      fi
    fi
  fi
  POOLNOTE=""
  if [ "$KIND" = pool ]; then
    POOLNOTE="pool ${TEXT%%.*}, $(( ($(date +%s) - STARTED + 59) / 60 )) min · "   # tools/manage.py adds these up: the idle minutes the pool removed
    if [ "$RS" != 0 ] && [ "$RS" != 3 ] && mkwt; then   # item 196: a capped session's line is not put back for another go
      RO=$( { cd "$WORKDIR" && python3 "$ROOTDIR/tools/pool.py" release --machine "$MACHINE" --slot "$SLOT" --line "$TEXT" --time "$(date '+%Y-%m-%d %H:%M')"; } 2>&1 ); RRC=$?
      [ -n "$RO" ] || RO="POOL: not released: pool.py release printed nothing (exit $RRC)"
      [ -n "$RO" ] && printf '%s\n' "$RO" >> "$LOG"; RO=$(printf '%s' "$RO" | sed "s#$ROOTDIR/##g")   # goes into NOW.md: no folders
      rmwt; log "WATCH: pool: $(printf '%s' "$RO" | tail -1)"; POOLNOTE="$POOLNOTE$(printf '%s' "$RO" | tail -1 | sed 's/^POOL: //') · "
    fi
  fi
  if [ "$ROLE" = verifier ]; then
    REPORT=$(printf '%s\n' "$DG" | grep -v '^STATUS:' | tr '\n' ' ' | cut -c1-1500)
    TAGASK=""; [ "$RS" = 3 ] && TAGASK="hit the turn cap ($TURNS turns) "; [ "$RS" != 0 ] && [ "$RS" != 3 ] && TAGASK="**SESSION FAILED** "
    # her own last line says it (2026-12-06: any FAIL quoted in a report, even '0 FAIL', set the flag)
    if printf '%s' "$DG" | grep -qE '^VERDICT: FAIL'; then TAGASK="**A TEST FAILED** "
    elif ! printf '%s' "$DG" | grep -qE '^VERDICT: PASS'; then TAGASK="${TAGASK}(no verdict line) "; fi
    VERD=$(printf '%s\n' "$DG" | grep -m1 -E '^VERDICT: (PASS|FAIL)' | cut -c1-200); [ -n "$VERD" ] && VERD="$VERD · "   # first, since the report is cut at 1500
    post_note "Back to Claudia" "- $(date '+%F %H:%M') · $NAME, verifier ($MODEL, $EFFORT), on the $LABEL · ${TAGASK}${VERD}Report on: ${TEXT:0:70} · $REPORT" "$TEXT"   # she cannot edit: the watcher closes her item
  fi
  if [ "$ROLE" != verifier ]; then
    COST=$(tail -1 .test/usage.csv 2>/dev/null | cut -d, -f6); [ -n "$COST" ] && COST="\$$COST at list price" || COST="cost unknown"
    WORD=done; [ "$RS" = 3 ] && WORD="hit the turn cap ($TURNS turns)"; [ "$RS" != 0 ] && [ "$RS" != 3 ] && WORD="**FAILED** (try $(( $(awk -v id="$ID" '$1==id{print $2}' ".test/watch_$MACHINE.tries" 2>/dev/null | tail -1) + 1 )))"
    SAFE=$(printf %s "${TEXT:0:110}" | sed 's/\[ask/(ask/g')   # a report never wakes anybody
    # item 194: the session's note for Claudia is the last line of its final message
    LASTLINE=$(printf '%s\n' "$DG" | grep -v '^STATUS:' | grep -v '^[[:space:]]*$' | tail -1 | cut -c1-400 | sed 's/\[ask/(ask/g')
    [ -n "$LASTLINE" ] && LASTLINE=" · its note: $LASTLINE"
    post_note "Back to Claudia" "- $(date '+%F %H:%M') · $NAME ($ROLE: $MODEL, $EFFORT) on the $CLAIM · $WORD · $COST · $POOLNOTE$FINNOTE$SAFE$LASTLINE"
  fi
  # item 196: a session stopped by its turn cap is not a failure and is not started again by itself:
  # no try is counted, its claim (when it pushed nothing) stays, and its state keeps the item from a rerun
  [ "$RS" = 3 ] && log "WATCH: the session hit the turn cap ($TURNS turns); not started again by itself: ${TEXT:0:90}"
  if [ "$RS" != 0 ] && [ "$RS" != 3 ]; then
    TRIES=".test/watch_$MACHINE.tries"
    N=$(( $(awk -v id="$ID" '$1==id{print $2}' "$TRIES" 2>/dev/null | tail -1) + 1 ))
    printf '%s %s\n' "$ID" "$N" >> "$TRIES"
    # item 194: a queue item the watcher claimed and will start again (a retry, or after a new login)
    # loses its claim, so the slot is not busy on it; after a second failure the claim stays, for a human
    if [ "$KIND" = work ] && [ "$WCLAIM" = 1 ] && { [ "$RS" = 2 ] || [ "$N" -lt 2 ]; } && mkwt; then
      UO=$( { cd "$WORKDIR" && printf '%s\n' "$TEXT" | python3 "$ROOTDIR/tools/pool.py" qunclaim --machine "$MACHINE" --slot "$SLOT" --line -; } 2>&1 )
      rmwt; printf '%s\n' "$UO" >> "$LOG"; log "WATCH: queue: $(printf '%s\n' "$UO" | grep -m1 '^QUEUE: ' | sed 's/^QUEUE: //')"
    fi
    [ "$RS" = 2 ] && { rm -f "$STATE"; log "WATCH: STOP: the claude program is not logged in (run it once by hand and type /login), then start the watcher again"; return 1; }
    if [ "$N" -ge 2 ]; then
      log "WATCH: FAILED TWICE, not trying this item again; a human looks (the log above): ${TEXT:0:90}"
    else
      rm -f "$STATE"; log "WATCH: the session failed; it will be tried once more in ${OC_WATCH_RETRY_WAIT:-600} seconds"; sleep "${OC_WATCH_RETRY_WAIT:-600}"
    fi
  fi
  return 0
}

if [ "$DRY" = 0 ]; then
  if [ -d "$LOCK" ] && kill -0 "$(cat "$LOCK/pid" 2>/dev/null)" 2>/dev/null; then
    echo "WATCH: FAIL: a watcher for $MACHINE is already running (pid $(cat "$LOCK/pid"))"; exit 1
  fi
  rm -rf "$LOCK"; mkdir "$LOCK" && echo $$ > "$LOCK/pid"
  # item 333: only this process's own claims are kept (an exec restart keeps the pid, a fresh start does not)
  { grep "^$$ " "$MINE" 2>/dev/null || true; } > "$MINE.t"; mv "$MINE.t" "$MINE"
  trap 'rm -rf "$LOCK"' EXIT
fi

while :; do
  step || exit 1
  [ $(( $(date +%s) - MANAGE_AT )) -ge $(( ${OC_MANAGE_MINUTES:-10} * 60 )) ] && manage
  [ "$ONCE" = 1 ] && break
  sleep "$INTERVAL"
done
echo "WATCH: PASS"
