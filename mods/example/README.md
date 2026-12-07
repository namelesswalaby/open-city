# The example mod

A small mod made from data files only, to copy from. Nothing in `core/` names it: the game finds
it because it is a folder in `mods/` with a `mod.json`. `python3 tools/mod.py` checks that every
part of it is in the game (it ends `MOD: PASS`).

## Make your own in five minutes

1. Copy this folder to `mods/<your mod>/` and change `"id"` and `"name"` in `mod.json`. The id is
   how your things are named: `vehicles/runabout.json` in a mod with id `example` is
   `example:runabout`. Keep it short, lower case, no spaces.
2. Delete what you do not want. Every folder is optional.
3. Start the game. Your car and your ball are in the spawn menu (Q). A file that does not read
   is named in the log ("Mods: could not read ...") and left out; the game still starts.

A finished game looks for mods in a `mods/` folder beside the program, and in `user://mods`
(Godot's folder for the game's own files on the player's machine).
Everybody in a game needs the same mods: a guest whose mods differ from the host's is told which.

## What is in it

| File | What it does | Format documented in |
|---|---|---|
| `mod.json` | the mod's id, name and version | `core/mod_loader.gd` |
| `vehicles/runabout.json` | a small car, the Runabout, in the spawn menu. Copied from `mods/base/vehicles/sedan.json` and changed: no `"figure"` line, so it is drawn as plain boxes (`body`, `cabin`) in its `color` | `core/vehicle.gd` |
| `car_sounds/runabout.json` | the Runabout's sounds: its own horn (`sounds/runabout_horn.wav`); the engine, skid and crash files it names are not in this mod, so the base game's files of the same name are used | `core/car_sound.gd` |
| `sounds/runabout_horn.wav` | the horn: a synthesised two-note stand-in. Replace it with your own recording, same name (.wav, .ogg or .mp3) | `mods/base/sounds/README.txt` |
| `blocks/kiosk_yard.json` | one 100 m block: a paved yard, a red kiosk you can walk into, a bin, the beach ball and a parked Runabout. A block can also be a Godot scene (`<name>.tscn`): `CONTRIBUTING.md`, "Change or add a block" | `core/city.gd`, `core/map_builder.gd` |
| `maps/yard.json` | a map of two squares, the base game's park and the kiosk yard, to see the block in: start a host with `-- --host --map=example:yard` | `core/city.gd` |
| `rules/greeting.json` | a rule, "Example: greet players", in the host's rules menu. A rule is only a setting: something must read it, here the mod's script | `core/rules.gd` |
| `scripts/greeter.gd` | a script: prints when a player joins (if the rule is on) and when something breaks | `core/hooks.gd` (its events) |
| `props/beach_ball.json` | a loose physics thing | `core/prop.gd` |
| `radio/open_frequency/` | a radio station of its own on 88.1 | `core/radio.gd` |

## Changing the base game without touching it

Two things a mod often wants to change in `mods/base/` itself. Neither is done by this mod, because it
is loaded in everybody's game; `tools/mod.py` checks both in a scratch mod it makes and takes away.

- **Replace a base sound.** Put a file at the same place in your mod: `mods/<your mod>/sounds/horn.wav`
  is played wherever the base game plays `mods/base/sounds/horn.wav` (every car's horn). The last mod
  loaded wins. Keep the name and the format (.wav stays .wav).
- **Add one line of lore.** A lore file with `"adds": true` changes only what it names and keeps the
  rest of the map's lore. `mods/<your mod>/lore/college.json`:

      { "map": "base:region", "adds": true,
        "districts": [{ "id": "college", "story": "One to three sentences, written to be read out." }] }

  Without `"adds"` a lore file for a map replaces that map's whole lore. `mods/base/lore/README.md` has the form.

To replace a whole car, prop or person of the base game, give your file `"id": "base:sedan"`: it replaces
that one. Weapons cannot be replaced this way yet (the DEVLOG's entry for P14, "a modder's first hour").

## Not possible yet from data alone

- **Putting your block into the base game's city.** A block stands where a map's `"grid"` or `"cells"`
  names it, and the base maps (`city.json`, `region.json`) are written by `tools/make_map.py`: a mod
  cannot add one square to them without replacing the whole map. Use a map of your own, as here.
