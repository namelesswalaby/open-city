# H03: how much of the city a player's copy builds again after an update (measure only)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate's pieces come first; this starts when a machine has room. Steps 1 to 3 are run on the Windows PC, one copy at a time through `.test/checks/room.py`.
**Lands on:** main: one DEVLOG entry, tests and tools only. No game file changes and no version step.

**Touches:** one new counting tool in `tools/` (name (E): `tools/stamp_moves.py`), a scratch copy of the game that is never committed, the DEVLOG.
**Must not touch:** `tools/pack.ps1`, the updater (`core/updater.gd`, `launcher/`, `launcher.json`), `core/baked.gd` and the other 13 shaping scripts on main. Choosing a cure: this card reports two and picks neither. Putting the city in the zip: that job is dropped.

**What is true today** (each fact with where it was read; `origin/main` 78ca6c474)
- The game looks for kept squares in one place: `user://baked/<map>/<x>_<z>.res` and `index.res` there (`core/baked.gd:765`, `:807`, `:811`). Nothing reads a bake from the game's own folder.
- Fresh or stale is told by a stamp (`core/baked.gd:33`, rule F7). A stale square is built live and never shown.
- The stamp's world part (`core/baked.gd:156`) holds: the file's form, 8 (`:57`); the engine's version (`:160`); the code of 14 shaping scripts with comments, blank lines and line ends left out (`:58` to `:60`, `:188`, `:202`); the map's settings that are not places; the ways, street, facades, shopfronts and brands data (`:168` to `:172`); the mods that are on with their versions; and most switches on the command line. Any change to one of these makes every kept square stale. Each square adds a part of its own (`:528`).
- An update is not a new zip. A copy fetches changed files from the repository (`tools/pack.ps1`, header; `core/updater.gd`). The bake is not in the repository.
- A handed-out copy follows the branch `approved` unless it was made with `-FollowMain` (`tools/pack.ps1`, header). No branch `approved` is at origin today (looked after a fetch), so such a copy fetches nothing yet. The launcher walaby tests through follows main (the project's rules).
- In the 14 days to 2026-12-23 16:14, 48 commits on main touched one of the 14 scripts, on 13 of the days. 15 commits touched the five data folders the stamp holds (some may be the same commits). In the last 7 days: 29 commits on all 7 days (`git log`). The draft of this card said 28 on 6 days, at an older tip.
- How many of those moved the stamp: NOT KNOWN. That is step 4.
- "Every build that changes a shaping script moves every square's stamp, and he updates almost every time he plays" (DEVLOG, Iteration 539). How many squares that is in ten minutes of play: NOT MEASURED.
- A kept square costs 9.6 ms of work when reached, against 21.2 ms built on the spot (DEVLOG, Iteration 942, 99 squares, the Mac). On Windows, and on a hard disk: NOT MEASURED.
- A stamp costs about 1 ms to work out (DEVLOG, Iteration 623, the Mac). On Windows: NOT MEASURED.
- On Windows a new file renamed over an old one can fail, and then the stale file stays. "Not seen, only possible" (DEVLOG, Iteration 539).
- The counts are already kept: squares read and built live, the live ones by why, in `city.bake_stats` (`core/city.gd:2337` to `:2341`, `:2476`) and in the lag report's `kept_city` (`core/lag_recorder.gd:442`, `:729`).
- A fixed ten-minute drive exists: `--longdrive`, with `--longdrive-route=` for a line of its own (`core/main.gd:1180`; `tools/longdrive.gd`, header).
- `tools/bake_stamp.gd` already shows that a comment keeps the kept city and a line of code throws it away. It plays an edit without changing the file (`core/baked.gd:190`).
- The bake's size: 5,287 files, 95.4 MB (DEVLOG, Iteration 226); 5,530 squares kept by Iteration 623. Today's: NOT MEASURED.
- The user folder on Windows is on the system disk. `tools/files.py` moves it to a scratch home (DEVLOG, Iterations 939 and 951). Its Windows run is still owed (Iteration 939).

**Do**
1. Measure first. A copy made as players get it, an empty scratch user folder, a fixed ten-minute route (E: `--longdrive`): squares read against built live, and one square's read time, mean and most. That is the first start.
2. The same copy, the same route again, nothing changed. That is a return with no update.
3. Play an update. In the scratch copy only, change one line of code in one shaping script. Drive the route again. Give: the squares built live in the ten minutes, by why; the frame time of a frame that builds a square against one that reads one, mean, 99th centile and worst; the frames over 16.7 and over 33 ms in each of the three drives.
4. Count the stamp's moves. For each commit on main in the last 14 days, work out the world part before and after by the stamp's own rule: the 14 scripts' code with comments left out, the five data folders, the form, the engine's version, the mods' versions. Give: the commits that moved it, the days it moved on, and the longest run of days it stood still.
5. Report two ways a cure could go, with what each would need, and choose neither. One: a fresh bake delivered with each update (who makes it and when, the minutes to bake on the Windows PC, the megabytes a player fetches, where it is hosted, what the updater must learn). Two: a stamp that goes stale square by square (which scripts shape which squares, how a wrong guess would show an old square, the check that would hold it).

**Done when**
- The DEVLOG entry holds the numbers of steps 1 to 4, each with its machine, its disk and the window's size, and step 5's two lists.
- **Check:** `python3 tools/stamp_moves.py --selftest` prints `STAMP_MOVES: PASS` (names (E)): a commit that changes only a comment is counted as not moving the stamp, and one that changes a character of code as moving it. Its answer for the 14 scripts at the tip agrees with the game's own `code_hash`.
- **Shown to fail:** `--break=bytes` compares the files' bytes, comments and all, and prints `STAMP_MOVES: FAIL`.
- **Guest:** a guest builds its own squares from its own kept files. Not measured here; the entry says so.
- No game file has changed: `git diff --stat` against main shows only `tools/` and the DEVLOG. The scratch copy is deleted.
- The entry says what was not verified: a second machine, a hard disk if none was used, a real update fetched by a real copy.

**If a choice comes up:** if one drive does not leave the route's squares kept, bake them first with `tools/bake.py --parts 1` into the scratch folder and say so (E). If the drive cannot be run in a window, run it headless and say the frame times are not a player's (E). If a number points plainly at one cure, say so in one line and still choose neither. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
