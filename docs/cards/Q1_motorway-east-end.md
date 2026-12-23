# Q1: East-West's motorway ends in a closure that makes sense, with the way round open (old item 647, piece 2)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `tools/make_region.py` (East-West's last places), a new `mods/base/ways/east_cut.gd`, `mods/base/rules/perimeter.json`, a few lines of `mods/base/scripts/perimeter.gd`, `tools/east_end.gd`.
**Must not touch:** the two ramps, the roundabouts, the bridge and `col_6_2`; the west end; the road's width and paint.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-18 a turn-round sign with nowhere to turn round, and everyone driving into the wall. The exit, the entrance and two roundabouts were built after that and are on main (DEVLOG, Windows 530 and 596).
- Past the exit the motorway still runs on to (9882, -392.6). The barrier there is a plain one, built when a player is within 120 m of the edge (`mods/base/scripts/perimeter.gd`; from the manager's notes).
- The drawing puts a seal at x 9532, a blown edge at x 9572 and rubble to x 9617. Its ramps are out of date; those numbers are not (`art/map/plan_east_end.svg`).
- The models exist and are placed nowhere: `kit_jersey_barrier`, `kit_type3_barricade`, `kit_blast_edge` (`mods/base/models/`; from the manager's notes).
- The west end is closed by `mods/base/ways/west_cut.gd`. Which end is worse today: NOT KNOWN; it does not hold the start.

**Do**
1. In `tools/east_end.gd`, add trip E4: a car driven straight on past the exit at 20 m/s is stopped at the seal, never past x 9540. It fails today.
2. End the road at the blown edge: drop the places at x 9646, 9764 and 9882, and set one last place at x 9572 on the same line. No other place may move.
3. Build the closure beside `west_cut.gd`'s: barriers across both carriageways at x 9532, barricades with ROAD CLOSED 8 m before them, the blown edge at x 9572, rubble and young trees to x 9617.
4. Close the road to everyday traffic from the exit to the seal, as the west end does.

**Done when**
- A driver sees the closure in time, takes the exit, goes round and drives back west. In five minutes of traffic no car goes past the exit.
- **Check:** `godot --headless --path . tools/east_end.tscn -- --solo --map=base:region --no-capture --weather=clear --rule=base:traffic=0` prints `EASTEND: PASS`. `tools/check.sh perimeter` passes.
- **Shown to fail:** `--eastend-break=seal` (no barriers) prints FAIL, and so do `=exit` and `=grade`.
- **Guest:** a guest at (9500, -370) sees the seal and the blown edge.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: (9870, -392) before; the driver's seat 150 m before the seal; the seal from the bridge; the whole end from above; the west end from its turn-round sign.

**If a choice comes up:** the east end first. If ending the road moves any other place, leave its length alone and build the closure on top of it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the west end to match (`staging/chatgpt/west_cut.md`), then North-South's south end at (396, 10283), one commit each. Then Q2.
