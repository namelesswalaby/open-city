# trains/: one car of a train

A file here is one car (the metro, DEVLOG Iteration 228, step L5). A kind of line (`lines/`) names
it by `car`, and a train is `cars` of them. A modder's tram car is another file,
`mods/<mod>/trains/<name>.json`. Distances are metres, times seconds, speeds metres a second.

| file | read by |
|---|---|
| `metro_car.json` | `core/trains.gd` (the car, its doors, how it speeds up and stops), `core/metro_sound.gd` (`sounds`), `art/metro_car.py` and `tools/check_metro_car.py` (the model) |

## Every key

"Base" is the value in `metro_car.json`; "required" means the game reads the key with no fallback,
so a car's file must give it. `tools/mod_docs.py` fails if a key the game reads is missing here, or
a row names a key nothing reads.

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `title` | text | "Metro car" | - | the car's name |
| `length` | metres | 19.5 | required | end to end |
| `width` | metres | 2.9 | required | side to side |
| `height` | metres | 3.4 | required | floor to roof, outside |
| `floor` | metres | 1.0 | required | the floor's top above the rail |
| `gap` | metres | 1.0 | required | between two cars |
| `wall` | metres | 0.12 | required | the body's thickness |
| `doors` | count | 3 | required | doorways each side |
| `door_width` | metres | 1.3 | required | a doorway, across |
| `door_height` | metres | 2.0 | required | a doorway, high |
| `door_move` | seconds | 1.0 | required | the doors take this to open or shut |
| `accel` | m/s a second | 1.0 | required | speeding up |
| `brake` | m/s a second | 1.1 | required | slowing down |
| `reach` | metres | 450 | required | a train is made (cars, riders, sounds) when this machine's player comes this close, freed past it |
| `tunnel_reach` | metres | 150 | `reach` | the same for a train in its tunnel while the player is above the land |
| `color` | colour | "#8c8f94" | required | the body, while there is no model |
| `door_color` | colour | "#b8a24a" | required | the doors |
| `window_color` | colour | "#30353b" | required | the windows |
| `window_sill` | metres | 0.85 | 0.85 | the side windows' bottom over the floor: the car's solids are open from here ... |
| `window_head` | metres | 1.75 | 1.75 | ... to here, so a look, a ray and a shot go through and a body does not (item 174) |
| `gangway_width` | metres | 1.1 | 1.1 | the opening at each end: between two cars of a train an open gangway (half the gap's floor, bellows and roof on each car) walked through to the next car; at the train's two ends a shut door |
| `glass_color` | colour | "#86a9bb40" | "#86a9bb40" | the model's glass; alpha under 1 is see-through |
| `model` | file | "models/metro_car.glb" | "" (the boxes) | the car's model, built by `art/metro_car.py` from these numbers |
| `palette` | material -> colour | (none) | {} | the model's colours by material name, read by `art/metro_car.py` when it builds the model (`megacorp_car.json`, item 332) |
| `palette.paint` | colour | (none) | the metro car's | the body's sides and ends |
| `palette.stripe` | colour | (none) | the metro car's | the stripe under the windows |
| `palette.door` | colour | (none) | the metro car's | the door leaves |
| `palette.roof` | colour | (none) | the metro car's | the roof |
| `palette.floor` | colour | (none) | the metro car's | the floor |
| `palette.lining` | colour | (none) | the metro car's | the inside walls |
| `palette.ceiling` | colour | (none) | the metro car's | the ceiling's ribs and lamp trough |
| `palette.seat` | colour | (none) | the metro car's | the seats' cushions |
| `palette.seat_frame` | colour | (none) | the metro car's | the seats' frames |
| `palette.pole` | colour | (none) | the metro car's | the grab poles and rails |
| `palette.sign` | colour | (none) | the metro car's | the destination signs' panels |
| `model_body` | part name | "body" | - | the model's body |
| `model_bogies` | part names | bogie_a, bogie_b | - | the two trucks, origin at their pivot |
| `model_leaves` | list of records | twelve leaves | - | each door leaf |
| `model_leaves.part` | part name | "leaf_0_l_a" | - | the leaf's part in the model |
| `model_leaves.door` | doorway number | 0 | - | counted along +z |
| `model_leaves.side` | +1 or -1 | 1 | - | +1 is the +x side |
| `model_leaves.sign` | +1 or -1 | -1 | - | -1 the leaf on its doorway's -z side |
| `model_glass` | part names | thirty panes | - | every pane, role "glass" |
| `seats` | record | below | none: nobody sits in the car | the benches' seats (item 205; `core/trains.gd`, `car_seats`; each seat named t:<car>:<i> in `core/seats.gd`); people made with a car sit first and stand only when its seats are full |
| `seats.x` | metres | 1.1 | 1.1 | a seat's middle off the aisle, one bench each side at +x and -x; a seat on +x looks across to -x |
| `seats.height` | metres | 0.48 | 0.48 | the seat's top over the floor |
| `seats.width` | metres | 0.575 | 0.575 (at least 0.3) | one seat; a bench holds as many as fit, centred |
| `seats.benches` | list of [from, to] | four benches | [] | each bench along the car's z, metres, 0 its middle |
| `stands` | list of [x, z] | twelve spots, in the door bays | four in each door bay | where the line's people aboard stand, in the car's space (x across, 0 the aisle; z along, 0 its middle); each at least 0.7 m from the others, listed a bay in turn; car k takes them from the (3k)th on, and takes no more people than it has spots (items 204 and 210; checked by `tools/metro_riders.gd`) |
| `inside_lights` | record | below | none: lit only by the sky | the light inside (pool P84; `core/ride_lights.gd`) |
| `inside_lights.roles` | role -> colour | lamp "#fff4e0" | {} | the model's roles that glow, and in what colour, always (a train's lamps are never off) |
| `inside_lights.glow_power` | energy | 1.0 | 2.0 | how bright they glow |
| `inside_lights.light` | record | below | none | lights standing down the car's middle |
| `inside_lights.light.count` | count | 3 | 2 | how many |
| `inside_lights.light.height` | metres | 1.7 | 2.0 | over the car's floor |
| `inside_lights.light.color` | colour | "#fff1d8" | "#fff1d8" | |
| `inside_lights.light.energy` | energy | 0.7 | 1.0 | |
| `inside_lights.light.range` | metres | 6.0 | 6.0 | |
| `inside_lights.light.attenuation` | curve | (none) | 1.0 | how the light falls away over its range |
| `inside_lights.light.fade_from` | metres | (none) | 80 | the lights fade out past this distance from the camera |
| `inside_lights.night` | record | below | none: lit in full at night | at night, out in the open, the car dims to this (item 217); under the land and by day it is lit in full, and `core/ride_lights.gd` eases between them |
| `inside_lights.night.energy` | energy | 0.1 | the light's | |
| `inside_lights.night.glow_power` | energy | 0.14 | the day's | |
| `inside_lights.night.color` | colour | "#ffc68a" | the light's | the lights' colour |
| `inside_lights.night.glow_color` | colour | "#ffcf98" | the roles' | the lamp strips' colour |
| `inside_lights.night.station` | record | energy 0.5, glow_power 0.7 | the day's | while the car stands at a station at night it comes up to these (`energy`, `glow_power`) |
| `model_gangways` | part names | gangway_door_a/b, gangway_a/b | - | the shut gangway door and the open gangway at each end (a the -z end); the game shows the door at a train's end and the gangway between cars, by these names |
| `sounds` | record | below | {} (silent) | played from the middle car |
| `sounds.roar` | file | sounds/train_roar.wav | - | the running roar |
| `sounds.squeal` | file | sounds/train_squeal.wav | - | wheels in a tight bend |
| `sounds.brake` | file | sounds/train_brake.wav | - | braking |
| `sounds.chime` | file | sounds/train_chime.wav | - | the doors' chime |
| `sounds.bus` | bus name | "Engines" | - | where they play |
| `sounds.roar_gain_db` | dB | 0.0 | - | the roar's level at `roar_speed` |
| `sounds.roar_speed` | m/s | 18 | - | the speed the roar was recorded at (its own pitch and level there) |
| `sounds.squeal_gain_db` | dB | -6.0 | - | |
| `sounds.squeal_radius` | metres | 300 | - | bends tighter than this squeal ... |
| `sounds.squeal_speed` | m/s | 4.0 | - | ... above this speed |
| `sounds.brake_gain_db` | dB | -2.0 | - | |
| `sounds.chime_gain_db` | dB | -4.0 | - | |
| `sounds.unit_size` | metres | 12 | - | at its own level this near; 6 dB down each doubling past it |
| `sounds.max_distance` | metres | 500 | - | heard no further |

Each sound file is a stand-in made by `tools/make_train_sounds.py`; a mod's file of the same name
wins, so a recording replaces it without touching this file.

## In a mod

A short tram car of your own, as `mods/<your mod>/trains/tram_car.json` (no model, so it is drawn
as boxes in its colours; no `sounds`, so it runs silent):

    { "title": "Tram car", "length": 14.0, "width": 2.4, "height": 3.2, "floor": 0.35, "gap": 0.6,
      "wall": 0.1, "doors": 2, "door_width": 1.3, "door_height": 2.0, "door_move": 1.5,
      "accel": 1.2, "brake": 1.3, "reach": 350.0, "color": "#c8a040",
      "door_color": "#6a4a20", "window_color": "#30353b" }

Then a kind of line names it with `"car": "<your mod>:tram_car"`.
