# Q27: the gorge, its park and Main Street's bridge are on main

**Who:** Paul, "Oxgate gorge: line B". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `origin/oxgate/gorge-line-b` brought onto main: `tools/make_oxgate_river.py`, `tools/oxgate_gorge.gd`, the gorge's blocks, `tools/plan_oxgate_town.py`; `tools/make_region.py`'s lines; `region.json` made again.
**Must not touch:** the lake's tool and check, any Oxgate square, the lift at Main's park (its own job, below), `core/`.

**What is true today** (each fact with where it was read)
- The branch is at 1e578d94e: the gorge from z 7550 to the shore, high banks on BOTH sides, a shelf inside the big bend, the park, the stair, Main Street's bridge. The notch by the park is mended (Windows 728 on that branch).
- It is the version that lands. The low west bank is a separate commit and does not land (Emmett's ruling, from the manager's notes).
- On the branch: `OXGATE_RIVER: PASS` with 21 verdicts, all 35 made faults fail, `GORGE: PASS` 16 of 16 on the host, load 311/77 (Windows 728).
- The branch is 29 commits behind main (git, 2026-12-23, afternoon). On main the gorge is switched off: `IN_THE_MAP` is False.
- Bottom Road is cut at the gorge and closed at both rims; a car is stopped short of the drop (line G13, Windows 724 and 727).
- The park's lift says it travels 26.0 m and the drop is 28.43 m (from the manager's notes).

**Do**
1. Bring main in. Join both water tools' lines in `tools/make_region.py` by hand if the lake has landed. Make the map again.
2. Run the tool, the gorge check with `--gorge-alone`, the load check, `check_earth.py`, `check_ways.py`. Compare with main's own reds.
3. Switch `oxgate_river` and `oxgate_gorge` on in `tools/sweep.json`. Land, with the next free number and build.

**Done when**
- A player drives over Main Street's bridge, walks down the stair to the park and swims in the river.
- **Check:** `python tools/make_oxgate_river.py` prints `OXGATE_RIVER: PASS`. `-- --host --gorge --map=base:region --gorge-alone` prints `GORGE: PASS`.
- **Shown to fail:** `--break=notch` and the other made faults fail; `--gorge-no-closed` fails G13.
- **Guest:** owed to Mark after the landing: `--gorge` with a guest joined. It does not hold the landing.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: Windows 728's three stand; add one of the bridge from the driver's seat after the landing.

**If a choice comes up:** land the gorge as soon as it passes. Bottom Road stays closed at both rims until Q23 bridges it, and the gorge's south end stays closed by its slope until Q58 (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q21, then Q23, without asking.
