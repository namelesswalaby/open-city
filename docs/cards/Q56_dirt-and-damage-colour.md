# Q56: a car gets dirty off the road, and a damaged panel goes grey

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q49 is on main (the car is the painted sedan).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/look.gd` and `core/vehicle.gd` (`_show_marks`, one shared value), `mods/base/vehicles/sedan.json`, a new `mods/base/looks/car_wear.json`, a new `tools/car_wear.gd`.
**Must not touch:** dents, health and what breaks; any second car; no new textures.

**What is true today** (each fact with where it was read)
- No vehicle shows dirt today (from the manager's notes).
- Damage is kept by part and already shared with every machine: stage 1 from a third of what a part can take, stage 2 from two thirds (`_mark_damage()` and `_show_marks()` in `core/vehicle.gd`). So the grey sends nothing new.
- The painted body is one material on many parts, so a value for one part must be set on that part's mesh, as `Look.wall_tint()` does for a wall (`core/look.gd`).
- `_road_trails()` knows what ground a wheel is on, but only for cars near the camera, so it cannot be the host's count.

**Do**
1. Give the painted car's shader two values: `dirt`, brown by how far a face looks up, and `grey` for each part. Glass, lamps and tyres take neither.
2. Set a part's grey with its dent: 0.45 at stage 1, 0.85 at stage 2.
3. Let the host count dirt once a second: up on grass or gravel, down in rain. The rates and the brown go in `car_wear.json`.
4. Switch it on with `"wears": true` in `sedan.json` only. The far shape takes the dirt too.

**Done when**
- Full dirt after 3 minutes off the road, clean after 2 minutes of rain. A hit door greys and the others do not. Sixteen dirty, damaged sedans cost no more than sixteen clean ones with the change off, twice each. No triangle is added.
- **Check:** `-- --host --carwear` prints `CARWEAR: PASS`, having failed on today's code. `--paintedcar`, `--cardamage` and `--farcar` PASS.
- **Shown to fail:** `--carwear-break=all` (the grey put on every panel) prints FAIL.
- **Guest:** a guest sees the same dirt and the same grey door, and so does one who joins later.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: clean, dirty, damaged and both, in a row from one camera; the same in rain; both colours at half strength and at full.

**If a choice comes up:** the numbers above, on the painted sedan alone. Two numbers in a shader the car already has is the cheap way; add nothing dearer (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
