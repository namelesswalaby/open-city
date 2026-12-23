# Q52: the sheriff's car has its county's name on the door

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one small part of `core/vehicle.gd`, `mods/base/vehicles/county_cruiser.json`, `mods/base/vehicles/README.md`, a new `tools/door_lettering.gd`.
**Must not touch:** `art/borg220.py`, the Borg 220 and the SPI car. No second sheriff's vehicle and no made-up county name. Which county a car belongs to by place is a later job.

**What is true today** (each fact with where it was read)
- One sheriff's car serves the whole map. Only the county's name on the door is to change (from the manager's notes).
- The car is tan with a brown roof, on the Borg 220's body, with bare doors and no `county` value (`mods/base/vehicles/county_cruiser.json`). The body is shared, so the letters cannot be in the model.
- `core/shopfront.gd` draws text as mesh strokes while the game runs: `letters()`, `text_width()`.
- `_wear_livery()` in `core/vehicle.gd` hangs a mark from the vehicle. When a door came off, a mark hung so would stay in the air (from the manager's notes).
- The counties' names: NOT KNOWN; none is decided. The card does not need them.

**Do**
1. Give a vehicle file a `lettering` list: text, the part it hangs from, place, facing, height, colour. `{county}` is filled from the vehicle's `county`, or from the spawn's own data. Write the keys into the README.
2. Draw it as one mesh a door, a child of that door. It stops being drawn at 60 m. An empty text draws nothing.
3. In `county_cruiser.json` add `"county": ""` and the lettering for both front doors: SHERIFF above, `{county}` below, in the roof's brown.
4. Write the check: a spawn with the county TEST COUNTY shows it on both doors; an empty one leaves SHERIFF alone; the words go with the door; no other vehicle has any.

**Done when**
- The words read from 15 m and leave with the door. Give the triangles and draws for one car and for four in view.
- **Check:** `-- --host --doorlettering` prints `DOORLETTERING: PASS`, having failed on today's code. `--cardamage` and `--farcar` PASS.
- **Shown to fail:** `--doorlettering-break=loose` (hung from the vehicle, not the door) prints FAIL.
- **Guest:** a guest reads the same words on the same doors.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the bare door beside the lettered one, in daylight and rain; the whole car from 15 m.

**If a choice comes up:** the county stays empty, and the pictures use TEST COUNTY. If Q48's new body lands first, set the places again from the new model (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
