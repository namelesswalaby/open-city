# Q62: the player's zip is smaller and follows main

**Who:** Paul, "Windows checks for today's landings". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q61 is on main, so the zip has it.
**Lands on:** main for `launcher.json`. The zip itself stays on Paul and is given to nobody; handing it out is walaby's.

**Touches:** `launcher.json` (`leave_out`) and a run of `tools/pack.ps1`.
**Must not touch:** `core/updater.gd`, the `.bat` and `.exe` launchers, the default branch written in `tools/pack.ps1`, `docs/` and `pictures/` in the repository.

**What is true today** (each fact with where it was read)
- The zip built on 2026-12-23 is 1,427 MB at version 0.1.862. It carries `docs/` (142 MB) and `pictures/` (124 MB), which a player does not need (from the manager's notes).
- `leave_out` in `launcher.json` names what a copy leaves out. `docs/` and `pictures/` are not in it on main; the two lines are written on Paul and not pushed (`launcher.json`, git, 2026-12-23, afternoon).
- By default a zip follows a branch named `approved`, which does not exist on origin. `-FollowMain` makes one that follows main (`tools/pack.ps1`).
- The last zip was not unzipped, not opened in a window and not tried on a second machine (from the manager's notes).

**Do**
1. Search `core/` and `mods/` for anything that reads `docs/` or `pictures/` while the game runs. None may.
2. Add the two folders to `leave_out`. Land that.
3. Build with `powershell -File tools/pack.ps1 -Zip -FollowMain`.
4. Unzip it into an empty folder under `.test/`, start it in a window, reach the title, start a game, and let it look for a newer version once.

**Done when**
- The zip starts from an empty folder on its own, with nothing from the repository beside it. Its size is given before and after.
- **Check:** `tools/pack.ps1` prints `RESULT: PASS`, and the unzipped copy prints its `LOAD` line with no `ERROR`.
- **Shown to fail:** a copy with `core/` left out fails the pack's own first line.
- The repository's load check passes. The DEVLOG entry says what was not verified: a second machine, and a real update from an older copy. No version is taken for repacking.

**If a choice comes up:** the zip follows main. If anything in the game reads one of the two folders, leave that folder in and say which file reads it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the Windows half of Iteration 932 and the made faults skipped this morning, then ask Emmett.
