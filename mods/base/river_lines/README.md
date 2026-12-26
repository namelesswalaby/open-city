# river_lines/: boats that keep a timetable

A file here is one line on the water. Read by `mods/base/scripts/river_lines.gd`; checked by
`tools/nw_festival.gd`. The line's boats are on their round by the game's clock all the time; one is put on
the water when a player is near where it is. Anybody can take a seat in it (B). Whoever takes the wheel has
a boat of their own, and that boat's place on the round stays empty till it comes again.

| key | what it is |
|---|---|
| `map` | the map it runs on (`base:region`) |
| `vehicle`, `color` | the boat |
| `event` | an `events/` file: it runs only while that is on. Left out: always |
| `every` | hours of the game's clock between boats |
| `speed` | its best, in meters a second. It slows for its stops and its bends by itself |
| `run` | the round, [x, z] places in order; the last leads back to the first |
| `stops` | `point` (a place of `run`, counted from 0), `name`, `stands` (hours it lies there). The first stop's boat leaves on the hour |

The round takes the hours it needs, made up to a whole share of a day; the timetable goes that much slower
than the boat's best. So a longer run puts more boats on the water, not faster ones.
