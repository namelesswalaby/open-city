# Mods

Every folder here with a `mod.json` is a mod, loaded when the game starts: `base/` first (the base game
is itself a mod), then the others in the order of their names. A later mod can replace a thing of an
earlier one.

- **To make one**: copy `example/` and read its `README.md`. It is a car, a block on a map of its own,
  a rule, a sound and a script, all data, and says how to change the base game's sounds and lore
  without touching `base/`.
- **Just a car**: `base/vehicles/README.md` walks through it, and `example_car/` is the result (one
  car file, using the base game's model, sounds and driver).
- **Just a weapon**: `base/weapons/README.md`, "A new weapon in your own mod", and `example_weapon/`
  is the result (one weapon file, the base game's SMG model, a stand-in sound of its own).
- **Just people on foot**: `base/npcs/README.md` has every key of a kind of person (their looks, their
  nerve and temper, how much of the street they are), and `example_people/` is the result: a bold,
  short-tempered Dockhand and a timid Jogger, one file each, in the street as soon as the mod loads.
- **What each folder in a mod holds**: `CONTRIBUTING.md`, "Where things are", has the table and the
  script whose comment documents each file's form.
- **To check yours loads**: start a host and look in the log for `Mods: N loaded, ..., R refused` and
  any `Mods: refused` line, which says what was refused and why (a missing model, a repeated id, the
  wrong shape, a car with no wheels: `CONTRIBUTING.md`, "A broken mod does not break the game"). A mod
  that needs another says `"needs": ["its_id"]` in its `mod.json`, and loads after it. `python3 tools/mod.py` is the check for the example mod.
- **Scripts**: `SCRIPTING.md` lists every event a script can listen for and every call the base game's own scripts make (written from the code by `python3 tools/script_docs.py --write`; never edited by hand). `python3 tools/mod_scripts.py mods/yours` says which of your scripts the game refused and why.
