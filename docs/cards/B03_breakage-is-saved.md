# B03: what a player broke is still broken after quitting and coming back (saving only)

**Who:** not yet given. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** B02's first kind (the sign post) is on main. Oxgate's pieces come first; this starts when a machine has room.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/world_save.gd` (`FIELDS`), `core/main.gd` (`_keep_world`, `keep_back`), `core/city.gd` (`break_thing`, for the day), `tools/world_keeps.py` and `tools/world_keeps.gd`, `tools/sweep.json`.
**Must not touch:** mending. Nothing is put right by the game's clock: that is not ordered. A quick save of loose bodies and wrecks: the dear way, not ordered. `FORM` in `core/world_save.gd:58`. How shop locks are saved. The worlds in `tools/save_compat/`. A guest's machine writes no world file.

**What is true today** (each fact with where it was read; `origin/main` 78ca6c474)
- The world file keeps ten named parts: form, id_form, world, map, players, clock, trains, hours_broken, money, flybys (`core/world_save.gd:51` to `:54`). Broken street things are not among them.
- Broken street things are one table, `broken_things`, key "cx,cz,n" to true (`core/square.gd:124`). The host adds to it and shares it whole on every break (`core/city.gd:3816` to `:3825`). A new game takes it from what is shared, and nothing reads it from a file (`core/city.gd:286`).
- So a broken fence is whole again after a restart. Read from the code, not run.
- After B02, a thing knocked loose is in the same table.
- The file's own rules: a part added goes in `FIELDS`, an older file lacks it, and it begins as a new world would. No new form (`core/world_save.gd:41`, `:42`).
- `tools/save_compat.gd` holds to those rules with worlds saved by Iteration 250 and 280. It is in the core set (`tools/sweep.json:451`).
- The broken shop locks show the way. They are written in `_keep_world` (`core/main.gd:2722` to `:2725`) and read back, each entry checked, in `keep_back` (`core/main.gd:2776` to `:2783`). The made fault is `--world-drop=locks` (`core/main.gd:2705`).
- `tools/world_keeps.py` already saves a world, starts a fresh host on it and has a guest join after: K1 to K8 and G1 to G6, in the core set (`tools/sweep.json:449`).
- The file is written whole, by the host only: on a change at most every 3 s, every 30 s, and on quitting (`core/world_save.gd:23` to `:25`, `:60`, `:61`).
- Only a real game keeps a file. A test names its own folder (`core/world_save.gd:27` to `:31`).
- A key is the thing's number in its square's list (`core/square.gd:2514`). Nothing ties it to what stood there. After a map change, the same number may be another thing.
- A broken thing has no day on it: the value is `true`.
- A kept square is not written while a thing on it is broken (`core/baked.gd:1031`). One that was kept before is read, and the thing taken out after (`core/city.gd:2614`). With breakage saved and never mended, a square first seen broken is built live at every visit: 21.2 ms against 9.6 (DEVLOG, Iteration 942, the Mac).
- The file's size and write time with 1,000 broken things, and the bytes of sharing a table that long: NOT MEASURED.

**Do**
1. Measure first, headless, in a test's own world folder: the file's size and its write time, the mean and the most of ten writes, with 0 and with 1,000 broken things. And the bytes one break sends a guest when the table holds 1,000.
2. Save it. `broken_things` goes in `FIELDS`. In the file each key holds the thing's kind and the day it broke (E: `{"id": "base:fence", "day": 12}`; the day is the world clock's). Written in `_keep_world`, read in `keep_back` after the clock.
3. Check each entry on reading. An entry of the wrong shape is left out. An entry whose square now holds another kind at that number is left out and said in the log in one line (E).
4. What machines share while playing stays as it is: key to true.
5. Add to `tools/world_keeps`: K9, the fresh host finds the broken things broken; G7, the guest who joins after sees them broken. And the made fault `--world-drop=broken`.
6. Run `--savecompat`. An old save must load with nothing broken and nothing said.
7. Count the squares that step 1's 1,000 things would keep from being kept. Put the number in the DEVLOG. Do not mend it here.

**Done when**
- A player drives through a fence, and after B02 through a sign, quits, starts the game again, and both are still down. A guest who joins after sees the same.
- The loose sign itself is not saved: after a restart the post is gone and nothing lies there (E). The DEVLOG says so.
- **Check:** `python3 tools/world_keeps.py` prints `WORLDKEEPS: PASS` with K9 and G7 among its lines. `-- --host --savecompat` prints `SAVECOMPAT: PASS`.
- **Shown to fail:** `--world-drop=broken`, the list left out of the save, prints `WORLDKEEPS: FAIL`.
- **Guest:** G7 above. A guest's machine has written no world file.
- Step 1's numbers are in the DEVLOG, with the machine and the disk.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** if 1,000 things make one write take over 5 ms, write the list only when it has changed and say so (E). If sharing the whole table at 1,000 costs a guest over 10 kB a break, stop and tell Emmett the number; do not change how it is shared here. A broken thing in a mod that is no longer on is kept and written back as it was (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
