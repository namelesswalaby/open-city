# Q63: the 21 places elsewhere on the map where something stands in a street

**Who:** not yet given. **Model:** Sonnet (one place at a time; Opus only if a place turns out to be a block's own design). **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Oxgate is done (Emmett, E). It is held until then.
**Lands on:** main, one place at a time, as soon as that place's own check and the load check pass.

**Touches:** whatever the place's own maker writes: `tools/make_*.py` for a block or the map, `core/square.gd` for a rule of the squares' pieces, a block scene for a scene block. One place changes one thing. Never `mods/base/maps/*.json` by hand.
**Must not touch:** Oxgate's four corners (Windows 722 mended them: (-80, 90), (-80, 94), (-78, 94), (-80, 100)), a way, a bridge, a deck's rail, `core/ways.gd`, any place not on the list below, the whole map at once. Not a sweeping pass: "Small changes" in `CLAUDE.md`.

**What is true today** (each fact with where it was read; `origin/main`)
- The check is `lanes`: `godot --headless --path . -- --host --lanes --map=base:region` (`tools/lanes.gd`; the sweep's `lanes`, weight 2, 900 s, made fault `--lanes-fault`). It asks every road a car drives on, point by point, whether a fixed solid stands from 0.25 m to 2.2 m over it (a thing "in the lane"), or whether the road has a hole in it. `--lanes-all` lists every thing found, not only the first 40.
- Windows 722 (DEVLOG, 2026-12-23 01:00) mended four dry-wall corners in Oxgate's river flats and said what was left: "the 28 other things `lanes` finds, field gates first". The manager's count was 29 places elsewhere; Iteration 997 then mended the one that was Oxgate's, leaving 28.
- The list is `docs/cards/data/lanes_places.txt`, from one run of `--lanes --lanes-all` on 2026-12-23 (415 s): `LANES: FAIL (29 things in lanes over 9248 squares ... and 147 at a lane's edge, 2 low over)`. The run found 29; Iteration 997 moved the trailer of `base:oxgate_edge_e6` (street (-59, 82)-(-58, 82), Oxgate's own) out of its lane, so 28 are open. 20 of the 28 are the ground of open country 1.4 to 3.1 m into a lane of a way (most are the ways that join the ring: `ring_to_east_west_2`, 28 points, is the biggest); 7 are a street's piece of open country; 1 is a way's deck (`WayDecks`). The 147 at a lane's edge and the 2 low over are not failures.
- The map is mended one section at a time: `tools/map_sections.json` (CLAUDE.md, "The map is changed one section at a time"), checked by `python3 tools/check_section.py <name>`.

- Mended: the 7 Street places are one cause: a field gate's open leaf, 3.7 m of it, swung into the lane (core/square.gd, Iteration pending); (9649.5, -367.4) first (27 left in the list)
- Mended: (-1652.3, -9449.9) on way col_-1_1 (a field gate's leaf, Iteration 1031's rule) (26 left in the list)
- Mended: (-849.9, -6447.7) on way row_-4_2 (a field gate's leaf, Iteration 1031's rule) (25 left in the list)
- Mended: (-2649.9, -4847.7) on way row_-3_1 (a field gate's leaf, Iteration 1031's rule) (24 left in the list)
- Mended: (-8249.9, 4752.3) on way row_3_1 (a field gate's leaf, Iteration 1031's rule) (23 left in the list)
- Mended: (-4852.3, 150.1) on way col_-3_1 (a field gate's leaf, Iteration 1031's rule) (22 left in the list)
- Mended: (9547.7, -1449.9) on way col_6_2 (a field gate's leaf, Iteration 1031's rule) (21 left in the list)

**What step 1 and a first try found** (2026-12-23). 20 of the 28 are one cause, not 20: the ground of open country stands at least 0.25 m over a way's road inside its lane (1.4 to 3.1 m in), at the ways that join the ring and a few service roads. The smallest, `north_south_to_plat_1` at (408, -1061) (1 point, `--lanes-at=408,-1061 --lanes-shapes`, 0.3 s), shows the ground's triangle over the ramp's top of 8.10. The ramp's record in `region.json` (made by `tools/make_region.py`, about line 2549) holds nothing that moves the ground; how ground meets a way is `shaped` in `core/ways.gd` and `_cell_height` in `core/square.gd`. So the mend is one rule in those two files, a game change with a version step, proven by `lanes` going from 28 to 8 or fewer (the other 8: 7 street pieces of open country and 1 deck). It is not a place-by-place job: after the rule, mend what is left a place at a time.

**Do**
1. Done: the list of the 28 is in `docs/cards/data/lanes_places.txt` (place, square, section, what stands there, road, size). Take places out of it as they land.
2. Take one place first: a field gate if the list has one (Windows 722's note). Say what stands there and why (a block's door, a gate, a post, a stair), mend it in its maker (the way Windows 722 did in `core/square.gd`, or the block's script), picture it from the road at 1920 x 1080 before and after, and land it with the place's section's check.
3. The rest, a section at a time, each its own commit: the places of one section, `check_section.py <that section>` passing, pictures posted, then the next section.
4. When none is left, take the places' lines out of `docs/cards/data/lanes_places.txt` as they land, so the file is the list of what remains.

**Done when**
- **The check:** `godot --headless --path . -- --host --lanes --map=base:region` prints `LANES: PASS` over the whole region (a place may be listed only as "low over the lane" or "at the edge", which the check does not fail).
- **Shown to fail:** the same command with `--lanes-fault` still prints `LANES: FAIL`, naming the made box, after the last place.
- `python3 tools/check_section.py <section>` passes for each section changed. The load check passes: `LOAD fixed=311 roaming=N`, N 66 to 89, no `ERROR`, exit 0.
- **Guest:** a guest builds the same square (the squares are built the same on every machine); say that this was not walked if it was not.

**If a choice comes up:** a thing that is a block's own design (a stair, a station mouth, a door that must stand there) is not moved by this card: write it in the DEVLOG with its place and tell Emmett. Whether a thing is moved, shrunk or removed is the maker's choice by the cheap way: move it off the lane by the smallest step (E).
**Then:** ask Emmett.
