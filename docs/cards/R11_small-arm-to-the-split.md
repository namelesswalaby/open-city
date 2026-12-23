# R11: the smaller arm meets the big river, and the ring is whole (piece S8)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** R10 is on main. The split itself opens when R02 is on main too; see the default below.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_arm.py`, the arm's own game check (made in R04), `tools/sweep.json`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, `tools/make_oxgate_water.py` and `tools/make_oxgate_river.py`, the plan tools, the other pieces' numbers. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-7573, 5131) to (-8771, 5577), 1.5 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretch "smaller arm, north and east". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water 43 to 56 m wide. Bed at -4 m, water at 0. Tightest bend: never under 1.96 widths.
- Natural banks: 27.5 degrees at the steepest. The land is 22 to 23 m over the water, so the bank's top stands 57 to 60 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-70, 66), 1,485 m. Nearest square still to land when the plan was drawn: (-74, 60), the north side, 801 m. No square is wet and none has to move.
- The ring runs through the planned "Far bank plots". They are a drawing only. Which piece meets them is NOT KNOWN.
- Crossing 6: `col_-5_1`, road, at (-8050, 5273). 46 m over water, 169 m bank to bank, the land 23.2 m up.

**Do**
1. Open R10's end at (-7573, 5131) and dig on to the split.
2. Open the split into the big river. No reef.
3. **No bridge is built before this cut is on main.** The bridge is a separate card, not written yet. Until then the road ends at both banks with a barrier (E), the cheap way: Bottom Road at the gorge shows how (Windows 724 on `origin/oxgate/gorge-line-b`: each part ends on a map corner, `kit_type3_barricade` and `crash_barrier.glb` behind it, both solid, and the cut lists both parts as its own ways).
4. Extend the arm's own checks, `OXGATE_ARM` and `OXGATE_ARM_GAME` (names (E), from R04), and the boat's trip over the new water.

**Done when**
- A boat goes all the way round: up the smaller arm, through the split, down the big river to the lake. Swimmers walk out on natural banks.
- A car driven at each closed end of the road is stopped by the barrier, short of the drop.
- **Check:** `python3 tools/make_oxgate_arm.py` prints `OXGATE_ARM: PASS`. `-- --host --oxarm --map=base:region` prints `OXGATE_ARM_GAME: PASS`, W4m in it.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at (-7573, 5131), and a bank too steep to walk, each FAIL. The barrier's solid shapes taken away FAILs the car's line.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** whichever lands second, this piece or R02, opens the split (E). If R02 is not on main, end this piece short of it in a planted slope and open it in a second commit. If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett. The crossings' cards come next.
