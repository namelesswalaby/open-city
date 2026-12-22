# freight/: a kind of freight train

A file here is one kind of freight train on open ground (item 790, for Oxgate): its engine, its cars,
how fast it runs and how long it stands. Read by `core/freight.gd`. A map file places a line of it on a
track (below). Distances are metres, times seconds, speeds metres a second. The engine and cars are
plain boxes until models from `art/` take their place.

## Every key

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `title` | text | "Freight train" | "Freight train" | its name |
| `engine` | record | | | the engine, at the front each way (it runs round out of sight at the far end) |
| `car` | record | | | each car behind it |
| `length` | metres | 18, 15 | the same | end to end (this and the five below are each in `engine` and in `car`) |
| `width` | metres | 3.0, 2.9 | the same | side to side |
| `height` | metres | 4.3, 3.9 | the same | the hood's or the load's top over the rail |
| `floor` | metres | 1.2, 1.1 | the same | the deck's top over the rail (a player climbs to it: 0.55 to 2.4 m) |
| `hood` | metres | 2.2, 2.5 | the same | the hood's or the load's width on the deck; the rest of the deck is walked on |
| `cab` | metres | 4.0, 11.0 | the same | the hood's or the load's length (the engine's at its back end, a car's in its middle) |
| `color` | colour | "#2e4a66", "#7a3d2b" | the same | the boxes' colour |
| `cars` | count | 8 | 8 | cars behind the engine |
| `gap` | metres | 1.2 | 1.2 | between two cars |
| `speed` | m/s | 11 | 11 | its running speed |
| `accel` | m/s a second | 0.3 | 0.3 | speeding up from a stand |
| `brake` | m/s a second | 0.5 | 0.5 | slowing to a stand |
| `dwell` | seconds | 75 | 75 | standing at the red signal |
| `away` | seconds | 120 | 120 | out of sight past each end of the track before it comes back |
| `warn` | seconds | 20 | 20 | a crossing shuts this long before any part of the train is on it |
| `after` | seconds | 3 | 3 | and opens this long after the last of it has gone |
| `reach` | metres | 600 | 600 | the train is made when this machine's player comes this close |
| `sweep` | metres | 8 | 8 | the host looks this far ahead of the moving train for what it hits |
| `kills_at` | m/s | 6 | 8 | a person hit at this speed or more is killed; slower, knocked down |
| `kills_harm` | harm | 1000 | 1000 | the harm of a killing blow |
| `knock_harm` | harm a m/s | 5 | 5 | the harm of a knock, times the speed |
| `throw_cap` | m/s | 25 | 30 | what it hits is thrown no faster |
| `crash_harm` | harm a m/s | 6 | 6 | a car's harm, times the speed |

## Placing a line

A map file (Oxgate's, on the branch `oxgate/town`) places a line with `main.freight.place(line)` on
every machine alike, when its map is read; it returns "" or why not. Nothing is sent: the train is
worked out from the trains' shared clock, so every machine sees the same train. The line's keys:

| key | what it is |
|---|---|
| `name` | the line's own name (its bodies are `Freight_<name>_<k>`, k 0 the engine) |
| `kind` | this folder's file, "base:freight" |
| `track` | the rails as points `[x, y, z]` (y the rail's top), from where the train comes in to where it goes out; put both ends out of sight, the train comes in whole from beyond the first and leaves whole past the last |
| `stop` | metres along the track where the engine's nose stands at the red signal, coming up the line |
| `stop_back` | the same coming back; leave it out and it runs straight through |
| `offset` | seconds: when its round trip starts on the clock (two lines apart, or a train due soon after the start) |
| `crossings` | the roads it crosses: `{"name", "at" (metres along), "half" (the road's half width)}` |

A crossing's gates and lights listen for `main.freight.crossing_changed(name, shut)` or ask
`main.freight.crossing_shut(name)`.

## In a mod

    {"name": "oxgate_line", "kind": "base:freight", "offset": 0,
     "track": [[0, 2, -350], [0, 2, 0], [60, 2, 330]],
     "stop": 380, "stop_back": 250,
     "crossings": [{"name": "oxgate_main", "at": 320, "half": 5}]}

A slower, longer train is another file here, `mods/<mod>/freight/<name>.json`, with `"cars": 20` and
`"speed": 8`.
