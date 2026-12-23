# 667: the saved-files check runs on Windows without touching the real saves (red)

**Who:** not yet given. It must be run on Paul. **Model:** Sonnet, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. The manager's notes put it after 710.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/files.py` only.
**Must not touch:** `core/`, the game's own saves, what the check asks of the game.

**What is true today** (each fact with where it was read)
- The check looks for the game's saved files under a Mac's folder. On Windows they are elsewhere, so the seed run finds none and says "missing" for all five kinds (`tools/files.py`, line 44, `UD`; `staging/gemini/red_files.md`).
- It sets `HOME` to a scratch folder, which only a Mac follows. On Windows the run used the machine's real saves (DEVLOG, Windows 386's note on `files`; `docs/archive/now_2026-12-23.md`, item 667).
- On a Mac it passes: 26 of 26 cases (`staging/gemini/red_files.md`).
- Until this is mended nobody runs `files` on the PC without `APPDATA` set to a scratch folder.

**Do**
1. On Windows, point `UD` at Godot's folder under the scratch home, and set `APPDATA` and `USERPROFILE` there for every run it starts.
2. Before the seed run, note what is in the real saves folder. Stop with a FAIL if anything in it changes or appears.
3. Run it on the PC, then again on a Mac.

**Done when**
- The check passes on Windows and on a Mac, and the real saves are byte for byte as they were.
- **Check:** `python tools/files.py --godot=<godot> --jobs=3` prints `FILES: PASS` on Paul.
- **Shown to fail:** `--fault=options`, `--fault=index` and `--fault=squares` still print FAIL.
- **Guest:** none; the check has no guest.
- No game file changes, so the load check is not needed and no version is taken. The DEVLOG entry says what was not verified.

**If a choice comes up:** `--jobs=1` on the PC, because it runs one copy of the game at a time; allow the longer time in `tools/sweep.json` (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** tell Emmett it is green.
