# crossings/: where a road crosses a railroad

Item 789 (for Oxgate, `docs/towns/oxgate_slice.md`, "The railroad"). A crossing has two half-barrier
gates, flashing red lamps on their posts and a bell. When it shuts the lamps flash and the bell rings,
then the gates come down over the lanes coming towards the track. Cars stop short of the line and
people on foot wait behind it; when the gates are up again they go on. A car or a person that hits a
lowered gate at speed snaps its arm off (a crack, the arm on the road); the lamps and bell carry on,
the traffic still stops, and the arm is put back the next time the crossing opens.

`mods/base/scripts/crossings.gd` runs it: the host decides when it shuts and whether an arm is broken,
and every guest is sent the same. Traffic (`mods/base/scripts/ambient.gd`) asks it where to stop,
and where a new car may be put on the road (`spawn_clear`: never on the track or between its lines,
and, while it is shut, never so near before a line that the car could not stop there); people on foot (`core/npc.gd`) ask it whether to wait.

## Placing one on a map

A map file (or a map made by a tool) lists its crossings under the key `"crossings"`:

```json
"crossings": [
  {"id": "main_street", "at": [-160.0, 1000.0], "track": 0.0, "width": 9.0, "kind": "base:gated", "timer": [31.0, 14.0]}
]
```

| key | unit | what it does |
|---|---|---|
| `id` | text | its name, unique on the map; a train (item 790) shuts and opens it by this name |
| `at` | [x, z] metres | where the track's middle line crosses the road's middle line |
| `track` | degrees | which way the track runs: 0 along x (east to west), 90 along z |
| `width` | metres | the road's width across both lanes; each gate covers half of it, its approaching lane |
| `kind` | kind id | one of the kinds below (default `base:gated`) |
| `timer` | [open, shut] seconds | optional: with no train, it shuts by itself; open this long, then shut this long (lamps, gates down and up again together) |
| `y` | metres | optional: the road's height there; found by looking down onto the road when left out |

With no `timer` it stays open until something calls `shut(id)` and `open(id)` on the script.

## A kind (`crossings.json`, "kinds")

| key | unit | what it does |
|---|---|---|
| `warn_secs` | s | lamps and bell before the gates start down |
| `gate_secs` | s | how long a gate takes to come down or go up |
| `zone_half` | m | half the width of the track's danger strip: nobody is held inside it, everybody outside it waits |
| `stop_back` | m | the stop line, this far from the danger strip; the gates stand on it |
| `arm_height`, `arm_thick` | m | the arm's height and thickness |
| `arm_colors` | [colour, colour] | the arm's stripes |
| `post_color`, `lamp_color`, `lamp_off` | colour | the post, and a lamp lit and unlit |
| `flash_hz` | per s | how often the two lamps change over |
| `bell_hz`, `bell_strikes`, `bell_db` | Hz, per s, dB | the bell's note (made in the script), how often it is struck and how loud |
| `break_speed` | m/s | a body hitting a lowered arm faster than this snaps it |
| `break_sound` | file in `sounds/` | the crack |
| `walk_wait` | m | people on foot nearer the line than this wait when it is shut; further back they walk up to it first |
