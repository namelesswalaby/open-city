# homes/: a player's home

A home is two files of one name: `<name>.json` (its numbers) and `<name>.tscn` (its rooms, a Godot
scene). The base game has three: the cottage (one room), the houseboat (a home that moves) and the family
house by the start (`house`: six bedrooms and a garage, item 316; its scene is written by
`tools/make_house.py` and its model by `art/house.py`, both from `art/lib/house_plan.py`, so change the plan
and run both rather than editing the scene by hand). A home with many rooms gives each its own inside box. `core/home.gd` reads them (the player homes, DEVLOG Iteration 216 for the design). A home is
stood where a map's `homes` list puts one; a home that moves (the houseboat) is carried by a vehicle.

| file | what | read by |
|---|---|---|
| `<name>.json` | the home's numbers (the table below) | `core/home.gd`, `core/home_chest.gd`, `core/home_bed.gd`, `core/home_berth.gd` |
| `<name>.tscn` | the rooms: solids under a node called `Solids`, and the markers below | `core/home.gd` |
| a map's `homes` | where each home stands | `core/home.gd` (`place`) |

## Every key

The default is what the game uses when the key is left out. `tools/mod_docs.py` fails if a key the
game reads is missing here, or a row names a key nothing reads.

`<name>.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `name` | text | "home" | what the prompts call it ("Your cottage") |
| `scene` | file, from the mod's root | none (required) | the home's scene |
| `door` | record | the two below | the front door |
| `door.reach` | metres | 3.0 | the owner locks or unlocks it from this near the door marker ... |
| `door.hold` | seconds | 0.8 | ... holding Use this long |
| `chest` | record | the two below | the chest (if the scene has a chest marker) |
| `chest.slots` | count | 12 | how many kinds of thing it holds |
| `chest.stack` | count | 20 | how many of one kind |
| `bed` | record | the two below | sleeping |
| `bed.wake` | hour of day | 7.0 | the hour everyone wakes to once all players are in bed |
| `bed.settle` | seconds | 1.5 | how long everyone must have lain first |
| `bed.lie` | record | on the marker, 0.55 m up | where a body lies, in the scene's own space: `"at": [x, y, z]`, the hips (the top of the mattress plus 0.1), `"head": [x, y, z]`, the way the head points |
| `bed.lie.at` | [x, y, z] metres | on the marker, 0.55 m up | the hips, in the scene's own space (the top of the mattress plus 0.1) |
| `bed.lie.head` | [x, y, z] | the marker's +x | the way the head points, in the scene's own space, laid flat |
| `berth` | record | the two below | the berth for a kept vehicle (if the scene has a berth marker) |
| `berth.reach` | metres | 4.0 | how near its marker counts as in it |
| `berth.every` | seconds | 60 | the host brings a kept vehicle back at most once in this |
| `truce` | true/false | true | no player hurts another while either is inside |

A map's `homes` list (in `maps/<map>.json`), one record a place:

| key | unit | default | what it does |
|---|---|---|---|
| `id` | text | none (required) | the place's name, unique on the map (up to 64 letters) |
| `home` | home id | the vehicle's `home` | which home stands here (`base:cottage`) |
| `at` | [x, z] metres | none (required) | where |
| `yaw` | degrees | 0 | its turn about the up axis |
| `height` | metres | the ground's | stood at this height instead (afloat: 0 is the sea) |
| `vehicle` | vehicle id | - | a home that moves: this vehicle stands here and carries the home |

## The scene's markers

Each marker is a `Node3D` with one script of `core/homes/`; `core/home.gd` finds them by script, at
any depth. The door, the wake point and at least one inside box are required.

| script | required | settings (in the inspector) | what it is |
|---|---|---|---|
| `door.gd` | yes | `size` (m, the doorway's box), `out` (m, where a body is put outside) | the doorway; locked, its box is solid |
| `wake.gd` | yes | - | where the owner comes back, facing its -Z |
| `inside.gd` | yes, one or more | `size` (m) | a box that counts as inside |
| `bed.gd` | no | - | the bed |
| `chest.gd` | no | - | the chest |
| `berth.gd` | no | `berth_name`, `takes` ("boat", "car", "air") | a place outside for one kept vehicle |
| `wardrobe.gd` | no | - | the wardrobe (nothing reads it yet) |
| `garage_door.gd` | no | `size` (m, the door's box), `reach` (m, a car opens it from this near), `foot` (m, a body on foot), `stay` (s, up after the last has gone), `roll` (s, to roll up or down), `color` | a garage's roller door: solid and drawn while down, rolled up as a car comes to it; while the home is locked, only for its owner |
| `front_door.gd` | no | `size` (m, the leaf: width, height, thickness; this node is its hinge, the leaf runs along its +x), `swing` (degrees it turns, in), `reach` (m, a body on foot opens it from this near the doorway's middle), `stay` (s, open after the last has gone), `turn` (s, to swing), `color` | the front door's leaf, drawn only (the lock is `door.gd`'s box, which a home with a leaf no longer draws); swings open for anybody while the home is free or open, only for its owner while it is locked |

## In a mod

A bigger chest and a later morning in a home of your own: copy `cottage.tscn` to
`mods/<your mod>/homes/bothy.tscn`, change its rooms in Godot, and write `mods/<your mod>/homes/bothy.json`:

    {
      "name": "Bothy",
      "scene": "homes/bothy.tscn",
      "door": { "reach": 3.0, "hold": 0.8 },
      "chest": { "slots": 24, "stack": 40 },
      "bed": { "wake": 9.0 },
      "truce": true
    }

Then stand it on your map, in the map's `homes` list:

    { "id": "bothy_hill", "home": "<your mod>:bothy", "at": [1200.0, -340.0], "yaw": 90 }
