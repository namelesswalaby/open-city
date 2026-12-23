# Q29: Main Street's sixteen plain blocks wear their painted buildings

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now, if Wren's chat has not taken it with the town's other pieces. Ask that first.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `origin/ready/oxgate-main-street` (789d6d0c5) brought onto main: 16 block scenes and the names on the screen.
**Must not touch:** the blocks' layout, any square off Main, the gorge and its bridge, `core/`. No new building.

**What is true today** (each fact with where it was read)
- Main Street is on main. Sixteen of its blocks still name plain models where painted ones exist (DEVLOG, Windows 674; from the manager's notes).
- The branch also makes the screen say Oxgate downtown and Oxgate University on the campus. Its Python checks pass; no game check was run (its DEVLOG entry).
- The painted brick church may have no back wall from the ground to 8.8 m. Nobody has looked (from the manager's notes).

**Do**
1. Bring it onto main's tip. Make the map again; never merge it by hand. Run `python tools/make_oxgate_main.py` and see that no block changes.
2. Look at the church from behind. If the wall is missing, paint one flat wall in its maker, and nothing more.
3. Run the walks and the drive. Measure the frame time at Main's busiest place, before and after, twice each.
4. Land it.

**Done when**
- Every shop on Main is painted and can still be walked into.
- **Check:** `OXGATE_MAIN: PASS`, `OXGATE_MAIN_WALK: PASS`, `OXGATE_DOWNTOWN_WALK: PASS`, and `OXGATE_TRIP: PASS` with `--oxgate-trip-main`.
- **Shown to fail:** `python tools/make_oxgate_main.py --break=name` prints FAIL.
- **Guest:** a guest walks into two shops.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: Main from above; one spot on foot by day and by night, beside the plain blocks from the same camera; one in rain.

**If a choice comes up:** a painted model that is missing or faces the wrong way: leave that one block as main has it, land the rest, and name it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q30, if nobody has it.
