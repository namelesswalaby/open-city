# R01: the big river runs on north of the park, round its first bend (piece W1)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q27 and Q58 are on main (the gorge, and the lake that feeds it).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_river.py`, `tools/oxgate_gorge.gd`, the river's line in `tools/plan_oxgate_town.py`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, the park, Main Street's bridge, the lake's tool, `tools/make_oxgate_arm.py`, the other pieces' numbers, `core/`. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-8300, 7600) to (-8608, 6672), 1.0 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretch "west arm, split to the park". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water 144 to 170 m wide. Bed at -4 m, water at 0. Tightest bend: never under 1.96 widths; the west arm's is 2.3 widths, in R02.
- Natural banks: 27.5 degrees at the steepest. The land is 26 to 28 m over the water, so the bank's top stands 67 to 73 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-86, 79), 282 m. Nearest square still to land when the plan was drawn: (-81, 69), the north side, 175 m, and its bank top 104 m. No square is wet and none has to move.
- Q28, which was a second card for this same job, is gone: this is the one. The gorge's closing slope starts at z 7550.
- Crossing 3: the freight railway, rail, planned, not in the map, at (-8303, 7487). 151 m over water, 299 m bank to bank, the land 28.2 m up.

**Do**
1. Open the gorge's closing slope at z 7550. Dig the piece by the gorge's method: one closed line of water, two banks that differ.
2. End at (-8608, 6672) in a rounded, planted natural slope of 27.5 degrees at most. Never a wall. That end is 322 m from `row_4_1`.
3. Build nothing for the railway. It is planned and not in the map, so nothing is cut. **No bridge is built before this cut is on main**; the crossing is a separate card, not written yet.
4. Change the plan's line for this stretch only.
5. Extend the gorge's checks and the boat's trip over the new water.

**Done when**
- A boat goes from the lake, up the gorge, under Main Street and round the first bend north. Swimmers walk out on natural banks.
- **Check:** `python3 tools/make_oxgate_river.py` prints `OXGATE_RIVER: PASS`. `-- --host --gorge --map=base:region --gorge-alone` prints `GORGE: PASS`. `python3 tools/plan_oxgate_town.py` prints `PLAN_TOWN: PASS`.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`, and `-- --host --oxwater --map=base:region` prints `OXGATE_WATER_GAME: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at z 7550, and a bank too steep to walk, each FAIL.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** high banks both sides, as the gorge has (E). If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** R02, without asking.
