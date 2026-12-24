# R04: the smaller arm opens from the lake and runs up between concrete walls (piece S1)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. The lake shore it opens is on main (Iteration 935), and the arm's own generator too (Iteration 941).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_arm.py`, the arm's own game check (new, with the line in `core/main.gd` that starts it), `tools/sweep.json`, `mods/base/maps/region.json` (made again, never merged by hand).
**Must not touch:** any square, any road or railway outside the cut, `tools/make_oxgate_water.py` and `tools/make_oxgate_river.py`, the plan tools, the other pieces' numbers. No bridge.

**What is true today** (from the manager's notes unless another place is named)
- The piece runs from (-2100, 8150) to (-2013, 6731), 1.46 km. Its middle line and width are in `docs/cards/data/oxgate_ring.json`, stretches "smaller arm, mouth", "smaller arm, between walls" and the last 0.43 km of "smaller arm, north and east". Use the points as they stand. They run the way the water flows; you dig the other way.
- Water mouth 40 to 60, walls 40, first bend 41 to 54 m wide. Bed at -4 m, water at 0. Tightest bend: never under 1.96 widths.
- Three parts. The mouth, natural: (-2100, 8150) to (-2085, 8000), 0.15 km. The walls, concrete: (-2085, 8000) to (-2085, 7120), 0.88 km, 40 m wide, 4 m deep right across. The first bend, natural: (-2085, 7120) to (-2013, 6731), 0.43 km.
- The walls stand upright to 4 m over the water, with a 45 degree concrete slope above. That shape is the plan's assumption. How the game holds an upright wall in dug ground is NOT KNOWN. Ladders or steps out of the water: none are planned.
- The mouth opens a shore already dug. The lake's line has a place at (-2080, 8110) (`tools/make_oxgate_water.py`). That bank must be cut again there.
- At least 430 m of land stands between this arm and today's river. Keep it. (As dug it is 426.5 m at z 6848, waterline to waterline, 3.5 m short. It stays so: Emmett, 2026-12-23. The map's check allows no less than 426.4.)
- Natural banks: 27.5 degrees at the steepest. The land is 10 to 13 m over the water, so the bank's top stands 25 to 34 m behind the water's edge. The face from bed to top is 2.88 times (land + 4) m, so the lake's 66 m face is right only where the land is about 19 m.
- Nearest built square to the water: (-58, 79), 3,625 m. Nearest square still to land when the plan was drawn: (-26, 76), the college, 445 m from the walls, and their slope's top 433 m. No square is wet and none has to move.
- By the lake's rule a map corner goes down only when 200 m of ground round it is bed. This arm is never that wide, so no corner would go down. What the far view then shows of it is NOT KNOWN. Look at W4 first.
- No road or railway crosses it.

**Do**
1. Land it as three commits, each with its own checks: the mouth, then the walls, then the first bend.
2. Open the lake's shore at the mouth from the arm's own generator. Leave no reef and no notch.
3. Dig the walls' stretch at one depth from side to side. Give a swimmer a way out.
4. End at (-2013, 6731) in a rounded, planted natural slope of 27.5 degrees at most. Never a wall. That end is 381 m from `row_4_1`.
5. Write the arm's own check on the lake's pattern, W1 to W9 and W4m: a map half in `tools/make_oxgate_arm.py`, a game half beside `tools/oxgate_water.gd`. Names (E): `OXGATE_ARM`, `OXGATE_ARM_GAME`, `--oxarm`. W3 and W8 are about the launch and do not apply.

**Done when**
- A boat goes from the lake, in at the mouth, between the walls and round the first bend. A swimmer between the walls can get out. On natural banks a swimmer walks out.
- **Check:** `python3 tools/make_oxgate_arm.py` prints `OXGATE_ARM: PASS`. `-- --host --oxarm --map=base:region` prints `OXGATE_ARM_GAME: PASS`, W4m in it.
- The lake still passes: `python3 tools/make_oxgate_water.py` prints `OXGATE_WATER: PASS`, and `-- --host --oxwater --map=base:region` prints `OXGATE_WATER_GAME: PASS`.
- `tools/check_earth.py` and `tools/check_ways.py`: count the failing lines before and after, and write both counts in the DEVLOG. No new line may fail. On main at 8d600d382 they were 5 (from the manager's notes, not counted again) and 1 (counted).
- **Shown to fail:** a reef left at the mouth, and a bank too steep to walk, each FAIL.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** pictures from Paul, the Windows checks, and a guest's ground, water and boat trip. They do not hold it.

**If a choice comes up:** for the walls, one plain concrete wall section, made by a script in `art/` and repeated, stood in front of the cut (E). A way out on each side every 200 m (E). If the walls take long, land the mouth first. If the cut would wet a square or a road not named here, stop there and give Emmett the place and height. Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** R05, without asking.
