# Q37: a freight track comes into Oxgate from the west and bridges the river

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q28 is on main: the bridge comes after the cut it crosses.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/make_oxgate_rail.py`, read by `tools/make_region.py`.
**Must not touch:** the river's banks and bed, Main Street's bridge, Union Station, the passenger line, `core/`. No new route along the river.

**What is true today** (each fact with where it was read)
- No railway of Oxgate's is in the map. The plan's freight line is (-10000, 7250), (-8500, 7450), (-8230, 7500), (-7780, 7540), then on east (`FREIGHT` in `tools/plan_oxgate_town.py`).
- It crosses the west arm at (-8303, 7487): 151 m of water, 299 m from bank top to bank top (from the manager's notes, the river's final drawing).
- `core/freight.gd` runs a freight train on a track given as points, with its crossings. It is used nowhere yet (`mods/base/freight/README.md`).
- There is no rail bridge model in `art/`. The road system draws a rail deck with piers, checked by `tools/rail_bridge.gd`.

**Do**
1. Lay the track from (-10000, 7250) to (-7780, 7540): 2.2 km, no steeper than 1 in 100, smoothed as the plan smooths it.
2. Its bridge: the plain rail deck, level with the land on both banks, 7.5 m or more over the water, no pier in the middle 40 m.
3. One level crossing at Water Street, x -8050, with gates that shut.
4. A buffer stop at x -7780 until the next piece.

**Done when**
- A car crosses the track at Water Street. A boat goes under the bridge.
- **Check:** `python tools/make_oxgate_rail.py` prints `OXGATE_RAIL: PASS`; `RAILBRIDGE: PASS`. `check_earth.py` and `check_ways.py` name nothing new.
- **Shown to fail:** a gap in the track, a slope of 1 in 50, and a pier in the channel each FAIL.
- **Guest:** a guest crosses the track and rides under the bridge.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the track from above; the bridge from a boat; the crossing from the driver's seat; where the deck meets the bank; one in rain.

**If a choice comes up:** no train yet. If the map's record for lines cannot hold a freight line, stop there and give Emmett what `core/` would need. If the track meets a built square, stop there and give the place (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the track on to the yards, with the train. It needs a card; ask Emmett.
