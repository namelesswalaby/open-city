# Q49: the painted sedan is in play, with seats at the right height

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `art/sedan_painted.py` and its data, a new figure file `sedan_painted.json`, `mods/base/vehicles/sedan.json`, `core/far_car.gd` (one function).
**Must not touch:** `police_car.json` and `figures/sedan.json` (the Patrol Car keeps its body until Q51), any other car's seats, the sedan's handling, size and colours, the driver's seat point.

**What is true today** (each fact with where it was read)
- The sedan's seats were judged far too high on 2026-12-22 (from the manager's notes).
- The mend is on `origin/oxgate/car-sedan`, 9b39eb10f: cushion from 0.91 to 0.57 m, front backs from 1.33 to 1.12 m. That branch is far behind main, so files are copied from it, never merged (from the manager's notes).
- Main has the painted sedan with the HIGH seats, and no car wears it: `sedan.json` still names the old model (`mods/base/vehicles/sedan.json`).
- The driver's seat point stays at 0.95 m: the person hangs 0.315 m under it, which agrees with the 0.57 m cushion (from the manager's notes).
- Past 60 m `core/far_car.gd` flattens each surface to one colour. The Borg branch has the mend, `_model()`, which shows a figure's `far` model (Q48).

**Do**
1. Copy the maker and its data. Build, import, and check the cushion is at 0.57 m.
2. Add the new figure with its far model, and point `sedan.json` at it.
3. Bring only `_model()` and its call from the Borg branch, if main does not have it.
4. Look through the side window with a driver seated, high seats first, then low. Mend what shows of the legs.

**Done when**
- A seated driver looks seated. The far shape is in the car's own colour. Sixteen in one view cost no more than sixteen of the old one, twice each.
- **Check:** `--paintedcar` prints `PAINTEDCAR: PASS`. `--farcar`, `--cardamage` and `--carnight` PASS.
- **Shown to fail:** `--paintmask-break` prints `PAINTEDCAR: FAIL`.
- **Guest:** a guest sees the painted sedan near, and its far shape past 60 m.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the side window, high seats and low; the old and the painted sedan side by side, in daylight and in rain.

**If a choice comes up:** the painted sedan replaces the old one for the family sedan alone (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q53, the Borg Guy, then Q51, the police cruiser, if nobody has them.
