# Q28: the big river goes on north of the park (the west arm, first of three pieces)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q27 and Q58 are on main (the gorge, and the lake that feeds it). It does not wait for the lake's last piece.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_river.py`, `tools/oxgate_gorge.gd`, the river's line (`RING`) in `tools/plan_oxgate_town.py`.
**Must not touch:** the park and everything south of z 7600, Main Street's bridge, Water Street, `row_4_1`, any Oxgate square, `core/`. No bridge.

**What is true today** (each fact with where it was read)
- The gorge ends at z 7550 in a closing slope (Windows 723 to 728 on `origin/oxgate/gorge-line-b`).
- The river's final drawing gives this piece's middle line and width (x, z, width): (-8300, 7600, 144) (-8302, 7501, 147) (-8306, 7401, 151) (-8316, 7302, 160) (-8336, 7204, 169) (-8366, 7108, 170) (-8404, 7016, 165) (-8451, 6928, 158) (-8502, 6842, 154) (-8555, 6757, 154) (-8608, 6672, 159). It bends, as line B does (from the manager's notes).
- No road crosses it. A freight railway is planned at (-8303, 7487) and is not in the map (Q37). The next road, `row_4_1`, crosses at z 6350.
- The nearest square still to land is 104 m from the bank's top (from the manager's notes).
- The plan holds the river as one closed ring. The final drawing splits it in two lines, west and north-east (from the manager's notes).

**Do**
1. Dig this line by line B's method: one closed line of water, two banks that differ, the outside of a bend steep, no bank over 27.5 degrees. The bed is at -4 m.
2. End it at z 6672 in a planted natural slope, never a wall.
3. Change the plan's line for this stretch only, so the plan and the dig agree.
4. Extend the checks north, and the boat's trip from under Main's bridge to z 6750 and back.

**Done when**
- A boat goes from the lake, up the gorge, under Main Street and round the first bend north.
- **Check:** `OXGATE_RIVER: PASS`, `PLAN_TOWN: PASS`, `-- --host --gorge --map=base:region --gorge-alone` prints `GORGE: PASS`.
- **Shown to fail:** a reef left at z 7550, the piece stopped 200 m short, and a bank too steep to walk each FAIL.
- **Guest:** a guest rides the boat north.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the new stretch from above, from Water Street looking west, the join at z 7550 from a boat, the north end, one in rain.

**If a choice comes up:** high banks both sides, as the gorge has. If the cut would lower Water Street or a road, stop there and give Emmett the place and height (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the second piece, z 6672 to the split at (-8772, 5579), with `row_4_1`'s bridge. It needs a card; ask Emmett.
