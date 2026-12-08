# Make a mod

The base game is itself a mod (`mods/base/`), loaded the same way yours is. Every folder in `mods/`
with a `mod.json` is a mod. A later mod can replace a thing from an earlier one.

- **A whole small mod**: copy `mods/example/` and read its README. It is a car, a block, a rule, a
  sound and a script, all data.
- **Just a car**: `mods/base/vehicles/README.md`; the result is `mods/example_car/`.
- **Just a weapon**: `mods/base/weapons/README.md`; the result is `mods/example_weapon/`.
- **Just people on foot**: `mods/base/npcs/README.md`, with their nerve and temper in data; the
  result is `mods/example_people/`.
- **Sounds**: every sound is a file you can swap for your own recording.
- **Check it loads**: start a host and look in the log for `Mods: N loaded, ..., R refused`. A line
  starting `Mods: refused` says what was wrong. A broken mod does not break the game.
- Everything else: `CONTRIBUTING.md`, "Where things are".

Rule 3 applies: only your own work, or work you may share, with credit.

Post yours in #mods. If it will not load, go to #modding-help with the log line.
