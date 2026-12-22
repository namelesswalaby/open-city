# lifts/: the numbers of a lift that comes when called

A lift node (`core/blocks/lift.gd`) in a block scene sets its `kind` to the id of one of these files
(`base:bridge_park`), and takes the file's numbers in place of its own. The node stands at the bottom
landing's floor, in the shaft's middle; the top landing is `travel` metres over it, and both landing
doors face the node's -x. With `on_call` the car waits where it was last sent and comes when the button
at either landing is pressed (the use key); inside, the use key sends it to the other landing. A door
never shuts on anyone: while one is shutting, anyone or anything in the doorway opens it again and the
car waits (item 797). `tools/tall_lift.gd` is its check.

## Every key

| key | unit | default | what it does |
|---|---|---|---|
| `travel` | m | 6.4 | the top landing's floor over the bottom one's |
| `speed` | m/s | 1.0 | a run takes `travel / speed` seconds; 1.5 times this at the middle |
| `dwell` | s | 8.0 | the timetable's (not `on_call`): how long the car stands at each end |
| `door_seconds` | s | 1.0 | how long a door takes to slide open or shut |
| `alight` | s | 3.0 | item 836: every time the car arrives its door opens all the way and stands fully open this long before the car looks at any waiting call, so its riders can step out first (a press made sooner is kept, not lost); a press at the landing it stands at opens the door again for another `alight`, until a call has waited at the other landing for twice this; without `stays_open` the door then shuts |
| `car_size` | [x, y, z] m | [2.4, 2.5, 2.6] | the car's outside, open on its -x side |
| `door_x` | m | -1.58 | where the landing doors stand across from the shaft's middle |
| `door_width`, `door_height` | m | 1.2, 2.3 | the landing doors' opening |
| `button` | [x, y, z] m | [-0.3, 1.1, 0.95] | the call button from the foot of the middle of a landing's door |
| `on_call` | true/false | false | comes when called; false: the station's timetable (`dwell` at each end, round and round) |
| `stays_open` | true/false | false | the door at the car's landing stays open while the car stands there (`dwell` is not used): it shuts only when the car is sent away |
| `car_gate` | true/false | false | the car's open side is solid unless it stands at a landing with that door open: for a lift out in the open with no shaft round it |
| `back_door` | true/false | false | item 808: the car opens at its back (+x) at the top landing onto a second door there, so a rider walks in at the bottom and out on the far side at the top; off, the back is solid and no second door stands |

## A worked example

The bridge's lift, `base:bridge_park` here: 26 m from a park up to a bridge's pavement. In a block
scene, a `Node3D` with the script `core/blocks/lift.gd`, `kind` = `base:bridge_park`, stood at the
park's level at the foot of the shaft, turned so its -x faces where you walk up to it. The block
scene is named in the map file like any other block (`"scene"`, `core/block_scene.gd`); nothing in the
map file itself says "lift".
