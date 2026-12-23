# Q34: the newer bridge to Walaby's stands high enough for boats

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. The river under it is today's and no cut touches it.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/make_oxgate_newer_bridge.py`, read by `tools/make_region.py`; `row_3_1` from x -1397.5 to -782.5.
**Must not touch:** the river, its banks and bed; Walaby's; Tolvermill's dam and pond; the other crossings of `row_3_1`.

**What is true today** (each fact with where it was read)
- Today's bridge crosses at (-1086, 4750). Its road is 4.8 m over the water (from the manager's notes).
- Five models are on main and placed nowhere: `art/oxgate_newer_bridge_span.py`, `_span_20`, `_pier`, `_west_end`, `_east_end`. The first says where each goes: eighteen 30 m spans, three of 20 m, two ends.
- The road's heights: 4.70 m at the west end, up 1 in 25 to 11 m, level from x -1240 to -960, down to 4.20 m at the east end. A boat has 9 m under it. The path for walkers is on the south side (the same file; from the manager's notes).
- The model's two lanes are centred 1.75 m north of its own middle line. Traffic runs on the road's middle (the same).
- Which boats today's bridge stops: NOT KNOWN. Step 1 finds out.

**Do**
1. Drive the houseboat and the motorboat under today's bridge and write down what happens.
2. Write the maker. It gives the road its heights over those 615 m and places the models in block scenes, as `bridge_scene()` does in the gorge's tool.
3. Set the models 1.75 m south, so traffic drives in the painted lanes.
4. Take away the road's own rails and piers under the model, as Main Street's bridge does.
5. Drive a car across both ways, walk the path, take both boats under.

**Done when**
- Cars cross in their lanes, people walk on the south side, and both boats go under.
- **Check:** `python tools/make_oxgate_newer_bridge.py` prints `OXGATE_NEWER_BRIDGE: PASS`. `BRIDGES: PASS` for `row_3_1` and the whole region. `-- --host --boat` passes.
- **Shown to fail:** a stretch with no height, the deck at today's 4.8 m, and a pier in the channel each FAIL.
- **Guest:** a guest drives across and sees no gap.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: from above; the driver's seat at the top; a boat under the middle; the west end where it meets the land; one in rain.

**If a choice comes up:** no current in the water. If a junction is nearer than the bridge's end, stop and give Emmett the distance; do not shorten the bridge. If the 1.75 m puts a pier wrong, leave the models on the middle line and say so (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q35, if nobody has it.
