# The watcher: operations

**The watchers are off (`CLAUDE.md`). This is how they worked.**

Moved whole from `CONTRIBUTING.md` (item 447).

## The watcher (`tools/watch.sh`)

Fetches `origin/main` every five minutes and reads `NOW.md` as pushed. It starts one
headless Claude only when this machine has no line under "In hand", its queue has a top
item, and that item is not the one it last started; otherwise it costs no tokens. The
session does the "One dispatcher" protocol for that item and stops. `--dry-run` says what
it would do, `--once` looks once; a `[role]` or `[role effort]` tag on a queue item picks who does it (`tools/roles.json`; no tag: builder; the team is in `CLAUDE.md`, "The team"; a tag may be a name, `[bea high]`); `python3 tools/watch_role.py selftest` ends `WATCHROLE: PASS`; every session's cost goes to `.test/usage.csv`;
`OC_MACHINE`, `OC_WATCH_MINUTES`, `OC_WATCH_TOOLS`, `OC_CLAUDE` are the settings (top of the script). Log: `.test/watch_<machine>.log`.
The inboxes are trimmed by `tools/trim_inbox.py`: `python3 tools/trim_inbox.py` moves the dated lines
of "Back to Claudia" and "Back to Claude" older than `--hours=8` (the default), unchanged, into
`docs/archive/inbox_YYYY-MM-DD.md`, so every session rereads a smaller `NOW.md`; `--dry` only counts.
Ends `TRIM_INBOX: PASS` or `FAIL`.

The manager, `tools/manage.py` (Mo, a script; no tokens): `python3 tools/manage.py` prints the report
from `origin/main`, the watch logs and the cost logs (claims and what is wrong with them, what landed,
what failed or stalled, cost today, the plan's budget, loose ends in the DEVLOG, and what needs walaby);
`write` puts it in `STATUS.md` (`tools/mo.sh` does this on every push to origin/main, looked at each
minute, and every 10 minutes, in a terminal of its own on the Mac: `caffeinate -i tools/mo.sh`; while it
is not running, the Mac's first watcher slot does it between sessions; nobody else writes that file;
walaby reads it on GitHub as his tracker; the same report is written as `docs/status.html`, one page with "For you" first (can he play on the PC now, what waits on his eye, his questions with their defaults), then who is doing what, served by GitHub Pages at https://namelesswalaby.github.io/open-city/status.html and reloading itself every minute) and queues a `[vera]` check of a build that has
landed; `gate <role|queue line>` exits 1 to hold a session when today's share of the plan is spent
(`[bea!]` items, mail and the verifier always go; the figures are `tools/roles.json`, "budget");
`history 24` replays a day of `NOW.md`; `selftest` ends `MANAGE: PASS`, and `OC_MANAGE_BREAK=<rule>`
shows it fails. Readings of the plan go in `.test/plan.csv`: one from every watcher session (its
stream's `rate_limit_event`), and any Claudia reads off the app. Words that must never be pushed go in
`.git/info/private_words` on each machine (never committed; `.test/private_words.txt` is read too),
and the push guard refuses them (`CLAUDE.md`, "walaby's privacy").
Mail: a line tagged `[ask]` / `[ask!]` in a machine's inbox section of `NOW.md` wakes that machine's watcher once (rules in `CLAUDE.md`, "One dispatcher"); delivered lines are remembered in `.test/watch_<machine>.mail`.

**The pool** (Iteration 234, item 91): `## Pool` in `NOW.md` holds lines `P1. [bea] ...`, `P2. ...` that any idle
slot may take, so that no slot waits for Claudia overnight. A slot takes the top pool line only when its own queue
has nothing it may take (its own item always comes first). A line marked `(pc)` is the PC's, `(any)` either
machine's, any other the Mac's; slot tags mean nothing there. The watcher claims the line itself before the session
starts (`tools/pool.py claim`: the line leaves the pool and becomes the slot's `In hand` line,
`- Mac 3 · pool P2: ... · since ...`, in one push; when two slots race, one push is refused and that slot takes the
next line), and tells the session its claim is made. The session takes its `In hand` line out when the job is done.
A failed session's line goes back on top of the pool once, marked `(failed once ...)`; a second failure is not put
back. Each pool session's report under "Back to Claudia" says `pool P2, 34 min`; `tools/manage.py` shows the pool's
length and today's pool minutes (idle time removed) in `STATUS.md`. Both watchers read their queue through
`python3 tools/pool.py look` now (the same rule as before for queue items). Checks: `python3 tools/pool.py selftest`
ends `POOL: PASS` (with a real two-clone push race; `--break own-first|machine|push-race|fetch-reason` shows it fails).
It also runs the real `tools/watch.sh --once` as slot 9 on a private origin with a stand-in `claude` that fails, and
checks that it claims the pool line and gives it back; `--watch <a copy of watch.sh>` points that at another copy,
so the old one can be shown to fail (item 103: with a relative `LOG`, the claim's `2>>"$LOG"` in a fresh checkout,
which has no `.test/`, failed before `pool.py` ran, and the slot sat idle saying `pool: nothing taken: `). A claim
that fails now says why (`pool: nothing taken (pool.py claim exit N): <reason>`), and `tools/manage.py` lists a
slot whose last word has been that for over 10 minutes under "Stopped" in `STATUS.md`.
`tools/watch.sh --dry-run --fixture=<NOW.md copy>` (with `OC_SLOT`) says what a slot would take without touching git;
`tools/check_watch_slot.ps1` has five pool cases for the PC's watcher.

**The watcher claims and releases queue items too, so a session never opens `NOW.md`** (item 194; on the Mac,
`tools/watch.sh`; the PC's `tools/watch.ps1` is asked to follow once this has measured well). `NOW.md` is some 55k
tokens, and a session that read it paid for it on every later turn. Before a builder, architect or scribe session
starts, the watcher commits the claim itself (`tools/pool.py qclaim`: `NOW: Mac 2 takes item 194`, the line
`- Mac 2 · item 194: ... · since ...` added to `In hand`; the queue line stays in its queue while the job is in hand,
and the slot is busy by its claim). The session's opening message gives the item's whole text, says the claim is
made, and tells it not to open `NOW.md`; a note for Claudia goes alone on the last line of its final message, and
the watcher's report under "Back to Claudia" ends `its note: ...`. (One builder, one list, 2026-12-10: while
`tools/roles.json` has `"reports_local": true` that report is one line in `.test/reports.log` of the main folder and
no commit; a report with `[ask]`, a failure (`FAILED`, `hit the turn cap`, `STOP`) or one that closes a queue item is
still committed into `NOW.md`. The budget gate, `tools/manage.py gate`, builds its figure on the Mac from
`.test/usage.csv`, `usage_pc.csv` and `plan.csv`, and needs no published `STATUS.md` (it reads the published one only where those logs are missing or cannot be read).) When the session ends well and its checkout's
`HEAD` is on `origin/main` with a commit of its own since the claim (item 735, Windows 602 to 604: a first-parent,
non-merge commit, not a `NOW:` or `STATUS:` one, that names the item as `item N` or `#N`), one watcher commit
(`tools/pool.py qmark_merged`) takes the claim out and marks the item's line in the claiming machine's own queue
`**Merged, awaiting verification: <sha>; primary reader Codex, acceptance Gemini.**`. The line stays in `NOW.md` until
it is independently accepted; `is_settled()` makes `look()` skip it, so no slot takes it again. If that line cannot be
found once and only once in the machine's own queue, nothing is marked, the claim stays in hand and one note goes under
"Back to Claudia" for review. A pool session's claim is still finished by `qfinish`. A session that ends well with no
commit of its own (none, `NOTHING TO DO:`, or only another's merged work) has its claim taken out (`qunclaim`, item
395: one once sat 6.5 hours in hand), its line staying open on the queue, a "NO COMMIT OF ITS OWN" note under "Back to
Claudia", and is not started again by itself. `stale_claim()` follows the same rules, settling the builder line it
claimed and never a `[vera]` line of the same number. Check: `python3 tools/watch_finish_test.py` ends
`WATCH_FINISH: PASS (14 cases)`; `OC_WATCH_BREAK=finish` brings the old removal back and fails it. If the
line `qclaim` took is not the one the watcher looked at (a line pushed on top in between, as the manager's
`0. [vera]` lines are), the role was read from the wrong line: the claim is given back and the next cycle looks
again (`python3 tools/check_watch_vera.py`, `WATCHVERA: PASS`; `--break=race` undoes both). A failed
session: the tries are counted as before; when the watcher will start it again (the first failure, or a lost
login) it takes the claim out (`tools/pool.py qunclaim`), the line staying on the queue; after a second failure the
claim stays, for a human. The verifier's item is closed by her report, as before. Check:
`python3 tools/check_watch_claim.py` ends `WATCHCLAIM: PASS`: a dry run on a fixture (the claim commit it would make,
the prompt free of any instruction to edit `NOW.md`) and the real `tools/watch.sh --once` as slot 2 on a private
origin with a stand-in `claude` that pushes work, then one that fails. `--watch <a copy of watch.sh>` runs it on
another copy: the watcher before item 194 fails 13 of its 15 checks.
A turn cap per role (item 196): `"turns"` in `tools/roles.json` (builder 150, architect 80, verifier 60; a role
without one has no cap; `OC_WATCH_TURNS` overrides) goes to the claude program as `--max-turns`, and the session's
opening message says how many turns it has and to push what works and hand on what is left when about 20 remain.
A session the program stops at the cap (its result's subtype `error_max_turns`) is `STATUS: capped` from
`tools/watch_role.py digest`, not a failure: the report under "Back to Claudia" says `hit the turn cap (N turns)`,
no try is counted, and the item is never started again by itself. If it pushed work of its own, its item and claim
are taken out as for a finished session (its last line says what is left, for Claudia to queue); if not, its claim
stays in hand for a human. `tools/watch.sh --dry-run` prints the command line too (`WATCH: DRY: command: ...`).
Check: `python3 tools/check_watch_turns.py` ends `WATCHTURNS: PASS` (the dry run's `--max-turns 80` and the
prompt; a stand-in `claude` that sees the flag and ends capped, once after pushing work and once with nothing
pushed); the watcher before item 196 fails 10 of its 11 checks.
Every PowerShell script parses (Iteration 397): `python3 tools/ps_parse.py` (or `... FILE ...` for given files) ends
`PS_PARSE: PASS (N files)`, each fault a `PS_PARSE: FAIL <file>:<line>: <message>` line; in the sweep as `ps_parse`
(lane PC), so a broken `tools/watch.ps1` is red on the Mac before the PC's watcher restarts on it. Without `pwsh` it
passes, skipped. It runs its parse as a file (`pwsh -File`): words after `pwsh -Command` are run, not passed.
Slots pull their own work (item 402, `docs/org/plan.md` steps 10 and 11; it retired item 153's hand-written seed,
`pool_seed.md` in `tools/`, since deleted). `tools/roles.json`'s `"slots"` says how many standing slots each machine runs (the Mac 2, the PC 0
while it is held) and lists any batch with its `until`. Only a standing slot, or one in an open batch, is in "Idle now",
the Rounds and the day's idle minutes. When a standing Mac slot has sat idle 10 minutes (from its watch log and claim)
with nothing queued for it, `tools/manage.py write` takes the top line of `docs/org/milestone.md`'s ranked list not yet
marked `[queued as N]` that it may take (slot 1 any; slot 2 only a line marked `(parallel)`; never `(by hand)`, nor a
line with no `(M1.n)`, `(red)` or `(play fix)` tag), writes it at the end of the Mac's queue as item N (one above the
highest item number in `NOW.md`, the DEVLOG and the ranked list), marks the ranked line and posts one line under "Back
to Claudia". A standing Mac slot still idle past 30 minutes with nothing it may take is a Rounds line (the ranked list is
dry for it); one idle 20 minutes while the list holds a line for it is under "Needs Claudia" (the feeding failed). The
scorecard's `idle_standing_min` holds each standing slot's minutes with no session today. Checks: `manage_milestone_seed`,
`manage_parallel`, `manage_standing` and `manage_idle_rounds` in `tools/sweep.json` (the selftest, broken by
`OC_MANAGE_BREAK=seed`, `parallel`, `standing`, `idle_rounds`).

The PC's twin is `tools/watch.ps1` (`powershell -File tools/watch.ps1`, with `-Once`, `-DryRun`, and `-Fixture <NOW.md copy>` to try a case without touching git; `OC_MACHINE` defaults to `pc`). A `[model]` or `[model effort]` tag in a queue item picks the model and effort of the session it starts, and an untagged item is Opus at medium, as in `watch.sh`. It reads only bullet lines (`- ...`) of an inbox as mail, and a session that runs over `OC_WATCH_MINUTES` is stopped by its process id; its log (`.test/watch_pc.log`) shows a `WATCH: started (pid N, ...)` line at each start, so a restart can be told from a repeated idle line. To start it on the PC, run `tools\watch_pc.cmd` (the starter): it opens the watcher minimized in a window titled "Open City watcher: do not close". Closing that window stops the watcher without a stop line; the next start then posts one line under "Back to Claudia" saying when the log was last written and that the last run was not stopped cleanly. A normal end logs `WATCH: stopped cleanly (pid N)`.

**The PC's watcher starts by itself at sign-in** (item 344, Windows 192: the PC restarted in the night and sat silent two hours). Once, on the PC: `powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Install` puts a shortcut, "Open City watcher", in the signed-in user's Startup folder: at sign-in it waits 60 s (`-Delay`) for the network, then runs `tools\watch_pc.cmd`, exactly as by hand (minimized, its window titled "Open City watcher: do not close"). `-Install -Slot 2` adds a second slot's own shortcut; `-Remove [-Slot N]` takes one out; `-Status` says which are there and Windows Update's active hours. A start over a running watcher is harmless: `watch.ps1` refuses a second copy for one slot, and since item 344 it treats a lock written before Windows last started as stale (after a restart its pid may name some other program). `-Why [-Hours 24]` lists what shut or restarted the PC (System events 1074, 6008, 41, 6005/6006, and Windows Update's installs), with the user and machine names taken out. `-ActiveHours 18-12`, in an administrator's PowerShell, sets Windows Update's active hours (at most 18 of them), in which it does not restart by itself. It only helps once someone signs in: after a restart with nobody at the PC, the watcher waits for a sign-in (or for Windows' own "use my sign-in info to finish setting up after an update", if that is on). `python3 tools/check_watch_autostart.py` (`watch_autostart` in the sweep, lane PC) checks the shortcuts it would write, without writing them, and ends `WATCH_AUTOSTART: PASS`; `--break` points it at a starter that is not there and must fail.
