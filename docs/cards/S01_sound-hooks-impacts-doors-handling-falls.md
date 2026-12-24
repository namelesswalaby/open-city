# S01: a round, a door, a drawn weapon and a falling body each make a sound

**Who:** a helper of Wren's on the Windows PC. **Model:** Opus. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now. It runs beside Oxgate's pieces and never ahead of a red.
**Lands on:** main, one group a landing, as soon as it loads and its own checks pass.

**Why:** walaby will record the game's foley himself. A recording can replace a stand-in only where the game already plays one. These four groups play nothing today, so there is nothing for his file to replace.

**Touches:** one new script (name (E): `core/foley.gd`), one new data file (name (E): `mods/base/sounds/foley.json`), new stand-in files under `mods/base/sounds/`, one new maker (name (E): `tools/make_foley_sounds.py`), one new check tool, and one call each from the scripts where the event happens. `docs/sounds.md` by running `tools/sounds.py --write`.
**Must not touch:** who is hit and what a hit does. What is sent between host and guest. The mix (bus levels, the stand-ins that exist). `core/footsteps.gd`, except to call what it already has for finding a surface.
**Shared file:** `core/combat.gd` is being changed on Sherry (a guest's shot at a limb, and a player's lost leg). Keep your change there to one call into `core/foley.gd` at each place. Tell Spare on Sherry before each landing that touches it. On a clash in that file, stop and ask Emmett.

**What is true today**
- Every sound the game plays is in `docs/sounds.md`, written by `tools/sounds.py`. Its check fails a stand-in more than 10 dB off its kind.
- Footsteps find the surface under a body and pick one of any number of takes from data (`core/footsteps.gd`, `mods/base/movement/steps.json`). The surfaces: asphalt, pavement, grass, gravel, wood, metal, stone, water, tiles. A block scene marks a floor with a meta `step`.
- A search of `core/` and `mods/base/scripts/` at cb8c9d19d found no line that plays a sound for: a round meeting a surface, a ricochet, a shell casing, a car door, an engine starting, a body or limb hitting the ground. Not confirmed by playing. Confirm each before you build it; if one already sounds, say so and leave it.
- Whether the game has a reload, a holster, or a building door that moves: NOT KNOWN. Read the code first.
- No sound is made with no screen; steps are counted all the same for the check (`core/footsteps.gd`).

**Do, one group a landing, in this order**
1. **A round meets a surface.** Where a round lands, play one take for what it met, at that point, on the Foley bus. The surface comes from the same finder the footsteps use, plus three it lacks: `glass`, `car` (a vehicle's body) and `body` (a person). A glancing hit on a hard surface plays a ricochet instead, by an angle in the data (E: under 20 degrees from the surface). Every machine plays it from what it already knows about the shot. Nothing new is sent.
2. **A car door and an engine.** Getting in plays the door opening then closing; getting out the same. A car the player starts plays the engine start before its loop; leaving it running plays nothing new. A door torn off plays the crash that exists.
3. **A building's door.** If a door leaf moves, it sounds as it opens and as it closes. A locked door a player tries plays a rattle: the refusal is heard as an attempt that fails. If no building door moves, build nothing here and say so in one line.
4. **A weapon in the hand.** Drawing and putting away. A swing that meets nothing. One casing sound after a shot, from the data's delay, with no new object in the world. A reload only if the game has one.
5. **A body meets the ground.** A person or a ragdoll that lands faster than a speed in the data plays one take for the surface: hard, soft or metal. No more than one a body in a time from the data, so a tumbling ragdoll does not rattle.

**The stand-ins, and their names** (walaby records to these names; do not change one without telling Emmett)
- `impacts/impact_<surface>_1.wav` to `_3.wav` for asphalt, pavement, stone, tiles, wood, metal, gravel, grass, water, glass, car, body. `impacts/ricochet_1.wav` to `_3.wav`.
- `car_door_open.wav`, `car_door_close.wav`, `engine_start.wav`.
- `door_open.wav`, `door_close.wav`, `door_locked.wav`.
- `weapons/draw.wav`, `weapons/holster.wav`, `weapons/swing.wav`, `weapons/casing_1.wav` to `_3.wav`, `weapons/reload.wav` if there is a reload.
- `bodyfall/bodyfall_hard_1.wav` to `_3.wav`, `bodyfall_soft_1..3`, `bodyfall_metal_1..3`.
- Mono WAV, 44.1 kHz, 16-bit, made by the maker, each near its kind's level in `docs/sounds.md`. Any number of takes: the data lists them, one is picked at random.

**Defaults (E)**
- All numbers (gains, reach, the ricochet angle, the fall speed, the gaps) live in `foley.json`, never in the script.
- At most 12 of these sounds at once; the oldest is dropped. An automatic weapon must not stack past that.
- A mod's `sounds/foley.json` is laid over the base's key by key, as `steps.json` is.

**Done when**
- A check for each group (`FOLEY_IMPACT`, `FOLEY_CAR`, `FOLEY_DOOR`, `FOLEY_WEAPON`, `FOLEY_FALL`: `PASS` or `FAIL`) counts the events with no screen, as the footsteps check does, and each is shown failing once with its hook taken out.
- A guest's check: the guest's machine counts the same impacts for the host's shots, within one.
- `SOUNDS: PASS`, the load check, and the combat checks that exist.
- In a window on the Windows PC: 100 rounds from the automatic rifle into a wall, the worst frame against the same run before the change.
- The DEVLOG says plainly what was heard by ear and what was only counted.

**Leave alone, and report in one line:** any other silent action you find on the way. Swimming, gore, tyre roll by surface and the street beds are later cards.
