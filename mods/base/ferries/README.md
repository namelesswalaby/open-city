# ferries/: a ferry's route on the water

A file here is one ferry route: where it stops, where it lies at each stop, and the water between
(the PC's item 242, DEVLOG Windows 155). `wend_ferry.json` is the base map's, written by
`python tools/make_ferry.py` (do not edit it by hand: change the script and run it). The ferry
itself, its boat and timetable, is the Mac's item 243, which reads this file; nothing in the game
reads it yet. Metres, the map's own x and z (x east, z south), heights over the water's level.

`tools/ferry.gd` (`-- --host --map=base:region --ferry`, the sweep's `ferry`) holds a route to its
promises on the ground the game really builds: the water as deep as `least_depth` along the run and
`half_width` each side, every bridge over it as high as `least_clear`, the moorings kept clear, each
landing standing at `deck_y`, and a way on foot from Yards' platform to the stage.

## Every key

| key | unit | base | what it is |
|---|---|---|---|
| `name` | text | "wend_ferry" | the route's id |
| `title` | text | "The Wend Ferry" | its name, on boards and the map |
| `kind` | text | "ferry" | what runs it |
| `map` | map id | "base:region" | the map it is on |
| `water_level` | metres | 0.0 | the water's height (the map's `water_level`) |
| `least_depth` | metres | 1.5 | the water is at least this deep everywhere on the run: a hull drawing up to 1 m keeps 0.5 m under its keel |
| `half_width` | metres | 6.0 | ... this far each side of the run's middle line (a hull up to 5 m in the beam, with room) |
| `least_clear` | metres | 4.2 | the lowest bridge's underside over the run: the ferry's highest point, with its mast or lamp, must be under it |
| `keep_clear` | list | the houseboat | places the run keeps away from: `what`, `home` (its id in the map's `homes`), `at` [x, z], `reach` (metres) |
| `stops` | list | 3 | in the order the run passes them; the ferry turns back at the first and last |
| `run` | list of [x, z] | 39 places | the way the ferry goes, from the first stop's berth to the last's, through every stop's berth; straight between places |
| `bridges` | list | 3 | every way over the run: `way` (its name in the map), `at` [x, z], `under` (its underside there, metres over the water) |

A stop:

| key | unit | what it is |
|---|---|---|
| `name` | text | its id |
| `title` | text | its name, on boards |
| `block` | block id | its landing's block (`mods/base/blocks/ferry_<name>.tscn`) |
| `cell` | [x, z] squares | where the map lists that block (`cells`) |
| `at` | place number | its berth's place on `run` |
| `berth` | [x, z] | where the ferry's middle lies when it is in: 3 m out from the stage's edge |
| `heading` | degrees | which way the ferry points while it is in, as a compass (0 north, -z; 90 east, +x) |
| `along` | [x, z] | the same as a direction: the stage's edge runs this way |
| `out` | [x, z] | from the stage's edge out to the water |
| `edge` | [x, z] | the middle of the stage's berth edge (its bollards and rubbing strake) |
| `deck_y` | metres | the stage's deck over the water: where a gangway lands |
| `stage` | [across, along] metres | the stage: 8 m out from the edge, 24 m along it, with a 3 m gap in its back rail for the walk |
| `land` | [x, z] | where the walk from the stage meets the bank |
| `story` | text | one line for a board or the radio |

## In a mod

A route of your own is another file, `mods/<your mod>/ferries/<name>.json`, with the same keys. Its
landings are blocks like the base ones; `tools/make_ferry.py` shows how one is built from
`art/ferry_landing.py`'s models (stage, walk, shelter, board, sign).
