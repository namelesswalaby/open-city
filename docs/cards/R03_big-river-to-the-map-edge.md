# R03: the big river comes in from the map's west edge (piece W3)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** R02 is on main.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_bigriver.py` (the big river's generator, on `origin/oxgate/bigriver-w1` until R01 lands; one line dug from the gorge upstream, so R03 is `BUILT = 3` and its rows fill `RIVER_BEFORE_SPLIT`; R03 cannot be dug from the map edge inward before R02), `tools/oxgate_bigriver.gd`, the river's line in `tools/plan_oxgate_town.py`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, the park, Main Street's bridge, the lake's tool, `tools/make_oxgate_arm.py`, the other pieces' numbers, `core/`. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-8772, 5579) to (-10049, 5504), 1.32 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretch "the river, before the split". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water 150 to 170 m wide. Bed at -4 m, water at 0. Tightest bend: 2.3 widths, at (-8911, 5501).
- Natural banks: 27.5 degrees at the steepest. The land is 18 to 22 m over the water, so the bank's top stands 46 to 57 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-70, 66), 1,897 m. Nearest square still to land when the plan was drawn: (-81, 64), the north side, 911 m. No square is wet and none has to move.
- The ring runs through the planned "Far bank plots". They are a drawing only. Which piece meets them is NOT KNOWN.
- Whether anything stands at the map's edge where the river comes in is NOT KNOWN. Nobody has looked.
- Crossing 1: `col_-6_1`, road, at (-9650, 5584). 169 m over water, 270 m bank to bank, the land 19.6 m up.

**Do**
1. Open R02's end at the split and dig on west.
2. Run the water past the map's west edge, as the lake runs past the south edge (`PAST_EDGE` in `tools/make_oxgate_water.py`).
3. **No bridge is built before this cut is on main.** The bridge is a separate card, not written yet. Until then the road ends at both banks with a barrier (E), the cheap way: Bottom Road at the gorge shows how (Windows 724 on `origin/oxgate/gorge-line-b`: each part ends on a map corner, `kit_type3_barricade` and `crash_barrier.glb` behind it, both solid, and the cut lists both parts as its own ways).
4. The plan's `RING` is one closed line and cannot hold a split. Make it two, the big river and the smaller arm (E). Its bridge list, its two sets of home plots and its check that the ring starts at today's river change with it.
5. Extend the gorge's checks and the boat's trip over the new water.

**Done when**
- A boat goes from the lake to the map's west edge, and the water goes on past it. Swimmers walk out on natural banks.
- A car driven at each closed end of the road is stopped by the barrier, short of the drop.
- **Check:** `python3 tools/make_oxgate_bigriver.py` prints `OXGATE_BIGRIVER: PASS`, and its `seamreef` fault at R02's end FAILs. `-- --host --gorge --map=base:region --gorge-alone` prints `GORGE: PASS`. `python3 tools/plan_oxgate_town.py` prints `PLAN_TOWN: PASS`.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at (-8772, 5579), and a bank too steep to walk, each FAIL. The barrier's solid shapes taken away FAILs the car's line.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** if something at the map's edge stops the water, end it there in a planted slope and report it (E). If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
