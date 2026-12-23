# Q50: a drawing of the train that brings new arrivals into the city

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `tools/plan_arrivals_line.py` and `plan_arrivals_line.svg` in `art/map/`. No track is laid.
**Must not touch:** `mods/base/maps/region.json`, `tools/make_region.py`, `mods/base/scripts/north_arrivals.gd`, `core/trains.gd`. The free car stays until a train runs, so nobody is stranded.

**What is true today** (each fact with where it was read)
- New players arrive at (843, -10358), by the station at the map's north edge, and each is handed a car (`mods/base/scripts/north_arrivals.gd`; from the manager's notes). A train once a day into the city is to replace the car.
- No track reaches that station. The map has three lines: `ditch_line`, `quarry_line` and `megacorp_wendwater`, the last for staff only (`mods/base/maps/region.json`).
- The nearest public station is Yards at (-775, -220), 10.3 km in a straight line. South Ditch is 10.4 km off and College Hill 10.5 (from the manager's notes).
- A line's rules: no steeper than 4 in 100, no bend under 150 m, a station straight for 80 m (`mods/base/lines/metro.json`; checked by `tools/check_lines.py`).
- The pattern to copy is `tools/plan_oxgate_wend.py`: a drawing only, with the line in the map's own shape.

**Do**
1. Plan a run from a platform at the north station to Yards, with heights, and where it is open, on a deck or under the land.
2. Hold it to those rules, and to: 20 m clear of every building and home, 5 m over a road it crosses, 7 m under one that crosses it, nothing through a built square.
3. Draw two routes if two pass: the shortest, and the one that crosses fewest roads. Give each one's length, crossings and ride time at 40 m/s.
4. Write the run in the shape of the map's `lines` record. Do not add it to the map.
5. Write on the drawing what it leaves out: the platform, the timetable, what a player does if the train has gone.

**Done when**
- The drawing reads at 1920x1080 without zooming.
- **Check:** `python tools/plan_arrivals_line.py` prints `PLAN_ARRIVALS: PASS`, with the length, steepest stretch, tightest bend and every crossing.
- **Shown to fail:** `--break=steep`, `--break=home` and `--break=low_bridge` each print FAIL.
- No game file changes, so the load check is not needed and no version is taken. The DEVLOG entry says what was not verified.

**If a choice comes up:** the line ends at Yards with no stops on the way. If no route passes, draw the best one with the failing places in red, and loosen no rule (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** the track on the map. It needs a card; ask Emmett.
