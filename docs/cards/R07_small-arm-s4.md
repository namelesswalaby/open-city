# R07: the smaller arm runs on west past `row_3_1` (piece S4)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** R06 is on main.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_arm.py`, the arm's own game check (made in R04), `tools/sweep.json`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, `tools/make_oxgate_water.py` and `tools/make_oxgate_river.py`, the plan tools, the other pieces' numbers. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-3489, 5082) to (-4212, 4559), 1.15 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretch "smaller arm, north and east". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water 44 to 54 m wide. Bed at -4 m, water at 0. Tightest bend: never under 1.96 widths.
- Natural banks: 27.5 degrees at the steepest. The land is 15 to 17 m over the water, so the bank's top stands 38 to 44 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-67, 66), 3,039 m. Nearest square still to land when the plan was drawn: (-61, 52), the highway places, 1,906 m. No square is wet and none has to move.
- Crossing 10: `row_3_1`, road, at (-4101, 4750). 46 m over water, 127 m bank to bank, the land 15.7 m up.

**Do**
1. Open R06's end at (-3489, 5082) and dig on.
2. End at (-4212, 4559) in a rounded, planted natural slope of 27.5 degrees at most. Never a wall. That end is 165 m from the planned passenger railway.
3. **No bridge is built before this cut is on main.** The bridge is a separate card, not written yet. Until then the road ends at both banks with a barrier (E), the cheap way: Bottom Road at the gorge shows how (Windows 724 on `origin/oxgate/gorge-line-b`: each part ends on a map corner, `kit_type3_barricade` and `crash_barrier.glb` behind it, both solid, and the cut lists both parts as its own ways).
4. Extend the arm's own checks, `OXGATE_ARM` and `OXGATE_ARM_GAME` (names (E), from R04), and the boat's trip over the new water.

**Done when**
- A boat goes from the lake up the arm to within 55 m of (-4212, 4559) and back. Swimmers walk out on natural banks.
- A car driven at each closed end of the road is stopped by the barrier, short of the drop.
- **Check:** `python3 tools/make_oxgate_arm.py` prints `OXGATE_ARM: PASS`. `-- --host --oxarm --map=base:region` prints `OXGATE_ARM_GAME: PASS`, W4m in it.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at (-3489, 5082), and a bank too steep to walk, each FAIL. The barrier's solid shapes taken away FAILs the car's line.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** a plain natural bank on both sides (E). If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** R08, without asking.
