# Q51: the police car has a body of its own

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Q49 is on main (it is built by the painted sedan's method).
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `art/police_cruiser.py` and figure, and `mods/base/vehicles/police_car.json`.
**Must not touch:** `mods/base/figures/sedan.json`, the sheriff's truck, the SPI car, the Police Van, the wanted levels, the police SUV (its own card later).

**What is true today** (each fact with where it was read)
- The Patrol Car is the family sedan in police paint with two light boxes: navy, white roof, figure `base:sedan` (`mods/base/vehicles/police_car.json`).
- Nothing in `art/` builds a police car. Raised white POLICE letters are cut in `art/police_helicopter.py`.
- Traffic and the lower wanted levels use the id `base:police_car` (`mods/base/scripts/ambient.gd`, `mods/base/police/response.json`), so the id stays.
- Today's body is 2,224 triangles in 49 surfaces (from the manager's notes).

**Do**
1. Write the maker by the painted sedan's method: one painted sheet, the shared fittings, a far shape. Keep the sedan's part names, so damage, doors and lamps work.
2. Shape: a full-size four-door of the 2010s, about 5.1 m long, long bonnet, low roof, push bar, roof light bar, steel wheels, POLICE on both sides. Navy with a white roof. No real maker's badge, grille or lettering.
3. Curve the roof, bonnet, wing tops, arches and bumper ends. Fit the seats round the seated person.
4. Build, import, add the figure with its far model. In `police_car.json` set the figure and the measures that follow from the model. Mass, engine, grip, brakes and sounds stay.

**Done when**
- It looks like a police car with its lights off. Sixteen in one view cost no more than sixteen of today's, twice each.
- **Check:** `--paintedcar`, `--cardamage`, `--carnight`, `--farcar`, `--takecar`, `--police` and `--cardrops --cardrops-only=police_car` give the verdicts main gives; run main first.
- **Shown to fail:** `--paintmask-break` prints `PAINTEDCAR: FAIL`.
- **Guest:** a guest sees the new body with its lights flashing.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: today's car and the new one side by side, front, three-quarters and side; one in rain; one at night with the lights on; both outlines.

**If a choice comes up:** the shape above. If the longer body catches on a kerb or a bay, shorten it to what passes and report the length (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q52, if nobody has it.
