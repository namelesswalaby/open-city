# Vehicles

Every `.json` file here is one thing you can drive, in the spawn menu (Q): cars, vans, bikes, a tank,
boats and aircraft. Its id is the mod's id and the file's name: `sedan.json` in the base game is
`base:sedan`. The game reads them in `core/vehicle.gd`, whose comment at the top documents the
sections this page does not (driver, passengers, fire, sound, boats, flight, the handbrake, wet roads).

## A new car in your own mod

You do not change this folder. `mods/example_car/` is a finished example: one file, a car called the
Kestrel, made by these steps.

1. Make a folder `mods/<your mod>/` with a `mod.json` in it:

       { "id": "example_car", "name": "Example Car", "version": "0.1", "author": "your name" }

   The id is short, lower case, no spaces. Every folder in `mods/` with a `mod.json` is loaded,
   `base` first, then the rest by folder name.
2. Make `mods/<your mod>/vehicles/` and copy a base car's file into it with a new name
   (`kestrel.json` from `sedan.json`). Your car is `<your mod>:kestrel`. (To replace a base car
   instead, keep any name and put `"id": "base:sedan"` in the file.)
3. Change its `"name"` (the spawn menu shows it) and the numbers under "The keys of a car" below.
4. Start the game, host, press Q: it is in the vehicles list. Walk up to it and press E to drive.
5. In the log (the terminal, or Godot's output) look for `Mods: N loaded, ... R refused`. A file
   that is refused says so on its own line, `Mods: refused vehicles/kestrel.json (mod example_car):
   <why>`, and the game goes on without it.

To see how it drives against the others without a window:

    godot --headless --fixed-fps 60 --path . -- --host --cartable=sedan,example_car:kestrel

prints a table (top speed, 0 to 20 m/s, braking, grip, a lap of the runway) and ends
`CARTABLE: PASS` if the car finished every run upright, reached 20 m/s inside 15 s and stopped from
20 m/s inside 40 m. The Kestrel against the sedan: 83.5 m/s top against 58.1, 0 to 20 in 2.8 s
against 4.3, a lap in 51.6 s against 60.4.

## What it looks like

- **With `"figure"`** the car is a modelled body in parts that dent and come off: `"figure":
  "base:sedan"` uses the base game's saloon (`mods/base/figures/sedan.json` and its model), painted
  in your `color` and `roof_color`. A mod can name any base figure (`base:van`, `base:pickup`, ...).
  **Keep `body`, `cabin`, `wheel_radius`, `wheel_base` and `track` as the figure's own car has them**
  (sedan.json's for `base:sedan`): the wheels that touch the road are placed from these numbers,
  the drawn wheels from the model, and if they differ the drawn wheels float or sink.
- **Without `"figure"`** it is drawn as two boxes, `body` and `cabin`, in its colour, and then
  those sizes are yours to choose (`mods/example/vehicles/runabout.json`).
- A new model of your own is made in Blender (`art/`, `CONTRIBUTING.md`) with a figure file that
  names it, in your mod.

## Who is seen at the wheel

`"driver": {"model": ..., "seat": ..., "looks": ...}`. The model is a file in your own mod, or the
base game's, written with its mod's id first: `"model": "base:models/driver.glb"` (the Kestrel does
this, so it needs no model of its own). `"seat"`: keep the copied car's for its figure. No `"driver"`
section: nobody is shown driving it.

## A company's livery

`"livery": {"brand": "megacorp", "traffic_share": 0.3, "paint": "#f2f1ec", "model":
"models/megacorp_mark.glb", "at": [{"pos": [1.0, 1.25, -0.6], "face": "left", "size": 1.0}]}` puts a
brand's mark (`brands/`) on the body where `at` says (+X is the vehicle's left; `face` is left, right,
front, back or up), in the brand's colours, and paints the body `paint`. `"texture":
"textures/x.png"` in place of `model` draws a picture of your own there, as a decal. `traffic_share`
is how many of traffic's vehicles of this kind wear it; a spawn of your own wears it with
`"livery": "megacorp"` in its data. The base game's van does (`van.json`; `core/vehicle.gd`,
"A livery").

## Its sounds

`"sounds": "base:car"` uses the base game's engine, tyres, horn and crashes; `"sound_pitch"` and
`"horn_pitch"` (1 = as recorded) make it its own. A set of your own is a file in your mod's
`car_sounds/` (`mods/example/car_sounds/runabout.json`, `core/car_sound.gd`).

## The keys of a car

The ones a new car changes first. Every one is optional: the default is used.

| Key | Unit | Default | What it does |
|---|---|---|---|
| `name` | text | the id | shown in the spawn menu |
| `color`, `roof_color` | `#rrggbb` | `#a02c2c` | the paint; the roof's (a figure's `roof` parts, or the cabin box) |
| `far_plain` | true/false | false (the sedan: true) | past 60 m, while it stands unlit, unhurt and nobody drives it, the car is drawn as one plain mesh in its own colours (core/far_car.gd) |
| `mass` | kg | 1100 | heavier: slower to speed up and to stop, harder to push |
| `center_of_mass` | m, [x, y, z] | [0, 0.15, 0] | where the weight sits from the body's zero; higher rolls over sooner |
| `engine_force` | N | 3000 | the push of the engine: speed up and top speed |
| `brake` | | 40 | how hard the brakes hold |
| `max_steer` | radians | 0.5 | the front wheels' turn at full lock |
| `steering` | object | the controls file's | how a player's steering feels in this vehicle: any of `rate`, `rate_max`, `follow`, `key_jump`, `slow`, `fast`, `fast_rate`, `fast_rate_max`, `fast_lock`, `centre` (`core/controls.gd`, "steering"; item 628). Below `slow` m/s the wheels turn at `rate` rad/s on a key (up to `rate_max` with a stick moved fast); by `fast` m/s at `fast_rate` (`fast_rate_max`) and no further than `fast_lock` of `max_steer`; back toward the middle `centre` times as fast. The game's own drivers steer as before |
| `grip` | | 2.6 | the tyres' friction slip: higher holds the road harder in a bend |
| `suspension_stiffness` | | 45 | the springs |
| `body`, `cabin` | m, [w, h, l] | | the body's and the cabin's size (the boxes, and what it collides with) |
| `wheel_radius`, `wheel_base`, `track` | m | 0.34, 2.6, 1.5 | the wheels' size, the front to back axles, side to side |
| `figure` | id | none | a modelled body ("What it looks like") |
| `sounds`, `sound_pitch`, `horn_pitch` | id, share | | its sound set ("Its sounds") |
| `health` | | 300 | harm it takes before it burns |
| `crash_from`, `crash_damage` | m/s, per m/s | 3.5, 12 | a crash harder than this hurts it, this much for each m/s over |
| `touches` | | 48 (`rules/vehicle_damage.json`) | how many places at once it can be told it touches. The ground under its belly takes some of them; when they run out it may not be told of the post it stands against. A big, flat-bellied vehicle needs more. See below the table |
| `crash_roll` | | none | how a hard side knock rolls it (`core/vehicle.gd`) |
| `hud` | | | `{"needle_top_kmh": 200}`: the speed dial's top |
| `doors` | | | how its doors swing open in a crash; copy the figure's car's |
| `hidden` | true/false | false | true: not in the spawn menu (a thing only a map places) |

**Is your vehicle's list of touches full?** From the game's folder, with your mod in it: `godot --headless --path . -- --host --knock
--knock-alone --knock-survey=worst --map=base:region` (about four minutes). If the line `K16` names your vehicle as one that fills its
list, run it again with `--touches=512` added, read the most it has there, and write about a third more in its file: `"touches": 64`.

What the base cars have and a new car may keep as copied: `sink` (how it floods in water), `land_from`,
`land_damage` (a hard landing), `wet_grip`, `handbrake`, `armour`, `burn`. `core/vehicle.gd` says each.
