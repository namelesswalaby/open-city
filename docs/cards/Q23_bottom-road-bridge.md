# Q23: Bottom Road crosses the gorge on a bridge

**Who:** Paul, "Oxgate gorge: line B". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q27 is on main. Until then, prepare it on the gorge's branch.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_oxgate_river.py` (`bridge`, `cut_bottom`), `tools/make_region.py`'s call to it, Bottom Road (`row_6_1`).
**Must not touch:** Main Street's bridge and its numbers, the gorge's shape, Water Street, `core/ways.gd`.

**What is true today** (each fact with where it was read)
- Bottom Road is cut in two and closed at both rims, at x -8450 and x -8050 (Windows 724 on the gorge's branch).
- The water under it is 144 m wide at (-8227, 9550), 286 m from bank top to bank top. The land stands 26 to 28 m over the water (from the manager's notes, the river's final drawing).
- An unfinished start is on `origin/pc/wip-bottom-road-bridge` (5ae0cdc04). It turns `bridge()` into a list, `CROSSINGS`, and adds the faults `deck6`, `noy6` and `sag6`. It was written before the road was cut and before the river moved.
- No model of this bridge exists in `art/`. The road system draws a plain deck with piers (from the manager's notes).

**Do**
1. Bring the `CROSSINGS` list over by hand; do not merge that branch. Set its numbers from the river as dug.
2. Join the two halves of the road. Take away both closures, their blocks and their check lines. Name each in the DEVLOG.
3. Make the map. Drive a car across both ways. Drive a motorboat under it.

**Done when**
- A car drives Bottom Road from end to end. A boat goes under with 7.5 m or more clear at the middle.
- **Check:** `OXGATE_RIVER: PASS`; `-- --host --bridges --map=base:region --bridges-only=row_6_1` prints `BRIDGES: PASS`, and so does the whole region.
- **Shown to fail:** `deck6`, `noy6` and `sag6` fail in the tool; `--bridges-no-deck` fails in the game.
- **Guest:** a guest drives across behind the host. Owed to Mark; it does not hold the landing.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the bridge from above, from the driver's seat on the deck, from a boat under it, where the deck meets the west bank, one in rain.

**If a choice comes up:** a plain straight deck between the two banks, with the road's own piers and rails, and none in the middle 40 m of water. If the piers cannot be kept out, leave them and say so (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett for the gorge's next piece.
