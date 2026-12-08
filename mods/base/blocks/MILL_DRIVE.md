# A mill's drive in a block scene

A water mill's drive turns its parts when the water is let on (item 154; the base game's is the
node `MillDrive` in `mods/base/blocks/mill.tscn`). It is a `Node3D` with the script
`core/blocks/mill_drive.gd`, put anywhere in a block scene; its settings are in Godot's inspector.
It follows the sluice of the same `id` (a node with `core/blocks/sluice.gd`, the lever): the gate
opens, the wheel comes up to speed, and the shaft, the belt and the stones go as the wheel goes. A
guest sees each part where the host does; nothing is sent while it turns.

## The parts, found by name

Any node in the block within `reach` of the drive whose name begins with one of these is turned. A
name may carry a copy's number (`mill_shaft_001`, `mill_shaft.001`). A part that is not there is
skipped: the drive works with any of them, or none. (`core/block_scene.gd` puts every node whose
name begins `mill_` in the group the drive searches.)

| name | what it does |
|---|---|
| `mill_gate` | lifted by `gate_lift` along `gate_axis` as the sluice opens |
| `mill_wheel` | turned at `wheel_rpm` about `wheel_axis` |
| `mill_shaft` | turned at `shaft_rpm` about `shaft_axis` |
| `mill_stone_runner` | turned at `stone_rpm` about `stone_axis`; the grinding sound is here |
| `mill_belt` | its surface scrolls (its materials' uv offset) at `belt_uv_speed`; the belt's sound is here |

## Every key

The drive's settings (each an `@export` of the script). The default is the script's.
`tools/mod_docs.py` fails if a setting is missing here, or a row is not a setting.

| key | unit | default | what it does |
|---|---|---|---|
| `id` | text | "mill" | the sluice this drive follows |
| `reach` | metres | 40 | a part this near the drive is taken as its own |
| `up_seconds` | seconds | 4.0 | the wheel comes up to speed once the water is on |
| `down_seconds` | seconds | 10.0 | ... and coasts to rest once it is off |
| `gate_seconds` | seconds | 1.5 | the gate opens or closes |
| `gate_lift` | metres | 0.6 | how far it lifts |
| `gate_axis` | direction | up (0, 1, 0) | along which |
| `wheel_rpm` | turns a minute | 6 | at full speed |
| `wheel_axis` | direction, the part's own space | right (1, 0, 0) | |
| `shaft_rpm` | turns a minute | 30 | |
| `shaft_axis` | direction | up | |
| `stone_rpm` | turns a minute | 120 | |
| `stone_axis` | direction | up | |
| `belt_uv_speed` | uv units a second | 1.5 | the texture's length round the pulleys is 1 |
| `grind_sound` | file | res://mods/base/sounds/mill_grind.wav | the stones grinding |
| `belt_sound` | file | res://mods/base/sounds/mill_belt.wav | the belt's slap |
| `grind_db` | dB | -8 | at full speed (lower and lower in pitch as it slows; silent at rest) |
| `belt_db` | dB | -10 | at full speed |
| `sound_unit_size` | metres | 3.0 | at full level this near |
| `grind_at` | metres, the drive's space | (-4.5, 1.0, 28.0) | where the grinding plays when there is no `mill_stone_runner` |
| `belt_at` | metres, the drive's space | (-6.5, -2.0, 25.5) | where the belt plays when there is no `mill_belt` |

Both sounds are on the Ambience bus. Swap either file for a recording of the same name, or point the
setting at your own.

## A worked example

A small mill of your own: in your block's scene (`mods/<your mod>/blocks/my_mill.tscn`) add a
sluice lever with `id` "my_mill", import your wheel model and name its nodes `mill_wheel` and
`mill_shaft`, then add a `Node3D` called `MillDrive` with `core/blocks/mill_drive.gd` and set:

    id = "my_mill"
    reach = 25.0
    wheel_rpm = 9.0
    shaft_rpm = 9.0
    wheel_axis = Vector3(0, 0, 1)

No stones and no belt: those settings are not used. `godot --headless --path . -- --host --milldrive`
is the base mill's check.
