# Q63: the 29 places elsewhere on the map where something stands in a street

**Who:** not yet given. **Model:** Sonnet (one place at a time; Opus only if a place turns out to be a block's own design). **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** a machine has room. The first step starts one game copy and nothing else does.
**Lands on:** main, one place at a time, as soon as that place's own check and the load check pass.

**Touches:** whatever the place's own maker writes: `tools/make_*.py` for a block or the map, `core/square.gd` for a rule of the squares' pieces, a block scene for a scene block. One place changes one thing. Never `mods/base/maps/*.json` by hand.
**Must not touch:** Oxgate's four corners (Windows 722 mended them: (-80, 90), (-80, 94), (-78, 94), (-80, 100)), a way, a bridge, a deck's rail, `core/ways.gd`, any place not on the list below, the whole map at once. Not a sweeping pass: "Small changes" in `CLAUDE.md`.

**What is true today** (each fact with where it was read; `origin/main`)
- The check is `lanes`: `godot --headless --path . -- --host --lanes --map=base:region` (`tools/lanes.gd`; the sweep's `lanes`, weight 2, 900 s, made fault `--lanes-fault`). It asks every road a car drives on, point by point, whether a fixed solid stands from 0.25 m to 2.2 m over it (a thing "in the lane"), or whether the road has a hole in it. `--lanes-all` lists every thing found, not only the first 40.
- Windows 722 (DEVLOG, 2026-12-23 01:00) mended four dry-wall corners in Oxgate's river flats and said what was left: "the 28 other things `lanes` finds, field gates first". The manager's count is 29 places elsewhere.
- Oxgate's own list came from this check; the other places' list is not written in the repository. **Which 29 places, and the count (28 or 29), is NOT KNOWN here: step 1 writes it.** (This card was written with no game copy.)
- The map is mended one section at a time: `tools/map_sections.json` (CLAUDE.md, "The map is changed one section at a time"), checked by `python3 tools/check_section.py <name>`.

**Do**
1. Run `lanes` once with `--lanes-all` (port 24xxx of your own range). Write each thing found into `docs/cards/data/lanes_places.txt`, one line each: the place (x, z), the section it falls in (`tools/map_sections.json`), what it is (the collider's name, its block) and the road. This is the list of the 29. If the count is not 29, say so in the DEVLOG and use the count found.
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
