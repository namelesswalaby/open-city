# Q31: a drawing of which downtown lots get a tall building (old item 552)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/plan_oxgate_tall.py` and two drawings in `art/map/`. Nothing is built.
**Must not touch:** the map, any block, any model, any other district.

**What is true today** (each fact with where it was read)
- Oxgate has almost no tall offices or apartments. The bank tower is on Main (`oxgate_main_12n`; from the manager's notes).
- Seven more models exist in `art/` and stand nowhere on main: the centre tower (14 floors), the senior tower (11), four old institutions made into flats, and the parking garage (from the manager's notes; `docs/archive/now_2026-12-23.md`, item 552).
- Four of them are placed on branches still to land: one block on `ready/oxgate-cereal-works-freight-row`, three on `ready/oxgate-north-side` (from the manager's notes).
- The downtown drawing is `tools/plan_oxgate_downtown.py`; the newer layout is `docs/towns/oxgate_town.md`.

**Do**
1. List every downtown lot between x -8050 and -7200 that is empty or holds a stand-in, with its size. Read the two branches first, so nothing is planned twice.
2. Fit the models to lots by their real footprints. Do not line them up or space them evenly.
3. For each, one line: who built it and why, what it is now, who rents it. If nobody would have built it, leave it out.
4. Draw it to scale from above and as a skyline from Main's bridge. Write on it what it leaves out.

**Done when**
- Both drawings are in `art/map/` and readable at 1920x1080.
- **Check:** `python tools/plan_oxgate_tall.py` prints `PLAN_TALL: PASS`: nothing overlaps a street, a lot line or another building.
- **Shown to fail:** two buildings overlapping, one over a street, and two alike side by side each FAIL.
- No game file changes, so the load check is not needed and no version is taken. The DEVLOG entry says what was not verified.

**If a choice comes up:** three tall buildings besides the bank tower (the centre tower, the senior tower, one converted institution) and one garage. The rest stays low (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** build them, one lot a commit, once Emmett has settled the drawing.
