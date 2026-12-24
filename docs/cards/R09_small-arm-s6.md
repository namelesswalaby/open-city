# R09: the smaller arm runs on west past the highway (piece S6)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** R08 is on main.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_arm.py`, the arm's own game check (made in R04), `tools/sweep.json`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, `tools/make_oxgate_water.py` and `tools/make_oxgate_river.py`, the plan tools, the other pieces' numbers. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-5403, 4250) to (-6627, 4347), 1.5 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretch "smaller arm, north and east". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water 46 to 53 m wide. Bed at -4 m, water at 0. Tightest bend: never under 1.96 widths.
- Natural banks: 27.5 degrees at the steepest. The land is 14 to 19 m over the water, so the bank's top stands 37 to 49 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-67, 66), 2,178 m. Nearest square still to land when the plan was drawn: (-64, 52), the highway places, 797 m. No square is wet and none has to move.
- Crossing 8: `col_-4_2`, the highway, road, at (-6450, 4274). 50 m over water, 144 m bank to bank, the land 18.1 m up.

**Do**
1. Open R08's end at (-5403, 4250) and dig on.
2. End at (-6627, 4347) in a rounded, planted natural slope of 27.5 degrees at most. Never a wall. That end is 177 m from `col_-4_2`, the highway.
3. **No bridge is built before this cut is on main.** The bridge is a separate card, not written yet. Until then the road ends at both banks with a barrier (E), the cheap way: Bottom Road at the gorge shows how (Windows 724 on `origin/oxgate/gorge-line-b`: each part ends on a map corner, `kit_type3_barricade` and `crash_barrier.glb` behind it, both solid, and the cut lists both parts as its own ways).
4. Extend the arm's own checks, `OXGATE_ARM` and `OXGATE_ARM_GAME` (names (E), from R04), and the boat's trip over the new water.

**Done when**
- A boat goes from the lake up the arm to within 55 m of (-6627, 4347) and back. Swimmers walk out on natural banks.
- A car driven at each closed end of the road is stopped by the barrier, short of the drop.
- **Check:** `python3 tools/make_oxgate_arm.py` prints `OXGATE_ARM: PASS`. `-- --host --oxarm --map=base:region` prints `OXGATE_ARM_GAME: PASS`, W4m in it.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at (-5403, 4250), and a bank too steep to walk, each FAIL. The barrier's solid shapes taken away FAILs the car's line.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** a plain natural bank on both sides (E). If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**The bridge, when this water is on main (E, Emmett's ruling):** a `kit_bridge_road_180` over `col_-4_2` as it is today, a 2-lane country road, deck flush with the land (about 18.1 m), made by `tools/make_oxgate_arm_bridges.py` (`oxgate_arm_bridge_col_m4_2`); delete this road's row from the arm generator's ROADS to open it. The `kit_bridge_highway_150` waits for the day the highway's four lanes are carried along `col_-4_2`.
**Then:** R10, without asking.
