# R08: the smaller arm runs on west to x -5403 (piece S5)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** R07 is on main.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_arm.py`, the arm's own game check (made in R04), `tools/sweep.json`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, `tools/make_oxgate_water.py` and `tools/make_oxgate_river.py`, the plan tools, the other pieces' numbers. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-4212, 4559) to (-5403, 4250), 1.45 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretch "smaller arm, north and east". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water 44 to 52 m wide. Bed at -4 m, water at 0. Tightest bend: never under 1.96 widths.
- Natural banks: 27.5 degrees at the steepest. The land is 14 to 15 m over the water, so the bank's top stands 35 to 38 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-67, 66), 2,588 m. Nearest square still to land when the plan was drawn: (-61, 52), the highway places, 1,084 m. No square is wet and none has to move.
- Crossing 9: the passenger railway, rail, planned, not in the map, at (-4448, 4540). 52 m over water, 130 m bank to bank, the land 14.7 m up.

**Do**
1. Open R07's end at (-4212, 4559) and dig on.
2. End at (-5403, 4250) in a rounded, planted natural slope of 27.5 degrees at most. Never a wall. That end is 500 m from `row_3_1`.
3. Build nothing for the railway. It is planned and not in the map, so nothing is cut. **No bridge is built before this cut is on main**; the crossing is a separate card, not written yet.
4. Extend the arm's own checks, `OXGATE_ARM` and `OXGATE_ARM_GAME` (names (E), from R04), and the boat's trip over the new water.

**Done when**
- A boat goes from the lake up the arm to within 55 m of (-5403, 4250) and back. Swimmers walk out on natural banks.
- **Check:** `python3 tools/make_oxgate_arm.py` prints `OXGATE_ARM: PASS`. `-- --host --oxarm --map=base:region` prints `OXGATE_ARM_GAME: PASS`, W4m in it.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at (-4212, 4559), and a bank too steep to walk, each FAIL.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** a plain natural bank on both sides (E). If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** R09, without asking.
