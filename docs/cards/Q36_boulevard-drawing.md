# Q36: a drawing of the one street in Oxgate with trees down its middle

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/plan_oxgate_boulevard.py`, one picture in `art/map/`, `tools/sweep.json`. Nothing is built.
**Must not touch:** the map, any block, any road. Main Street and the highway get no median.

**What is true today** (each fact with where it was read)
- One scenic boulevard with a couple of lights is wanted. The big through roads are to have no median, so that people can turn (from the manager's notes).
- College Avenue is proposed: x -7150, from the university's door at z 7850, over Main, to Viaduct Street at z 8750. 900 m, with lights at Main and Viaduct (`docs/towns/oxgate_design.md`, `tools/plan_oxgate_routes.py`).
- That page says nothing is built on it. Whether `origin/ready/oxgate-quad-porch` puts something there: NOT KNOWN. Step 1 looks.
- The other candidate, Water Street at x -8050, is a main road, which speaks against it (the same page).

**Do**
1. List what stands on both streets today, on main and on the `ready/oxgate-*` branches.
2. Draw both to scale, side by side: the trees, the two lights, what is on each side, and what would have to move.
3. Under each, one line for and one line against.
4. Write on the drawing what it leaves out.

**Done when**
- One picture at 1920x1080 that reads without zooming.
- **Check:** `python tools/plan_oxgate_boulevard.py` prints `PLAN_BOULEVARD: PASS`: the widths fit between the lots.
- **Shown to fail:** a street too narrow and a light missing each FAIL.
- No game file changes, so the load check is not needed and no version is taken. The DEVLOG entry says what was not verified.

**If a choice comes up:** College Avenue. If neither street has the width, draw what would have to move (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** building it, which needs a card; ask Emmett.
