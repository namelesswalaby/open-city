# lines/: a kind of railway line

A file here is a **kind** of line: every number of its form (the metro, DEVLOG Iteration 228). The
lines themselves, where they run and where they stop, are in a map's `lines` list, each naming its
kind by `kind`. A modder's tram or mine railway is another file, `mods/<mod>/lines/<kind>.json`; a
file whose `id` is a base kind's replaces it whole. Distances are metres, times seconds, speeds
metres a second.

| file | read by |
|---|---|
| `metro.json` | `core/lines.gd` (the form, the box under the land, stations), `core/trains.gd` (the trains, what they meet, riders), `core/ways.gd` (open and deck stretches drawn), `core/map_view.gd` (the big map), `tools/check_lines.py` (the design rules) |
| a map's `lines` | `core/lines.gd` |

The cars a train is made of are `trains/`.

## Every key

"Base" is the value in `metro.json`. The default is what the game uses when a kind's file leaves
the key out; "required" means `tools/check_lines.py` refuses a kind without it.
`tools/mod_docs.py` fails if a key the game reads is missing here, or a row names a key nothing reads.

The form:

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `title` | text | "Metro" | - | the kind's name |
| `map_color` | colour | "#2f6fd0" | - | its lines on the big map, unless a line gives its own `color` |
| `map_station` | pixels | 7.0 | 7.0 | half the width of a station's symbol on the big map |
| `track_gauge` | metres | 1.435 | 1.435 | between the rails |
| `tracks` | count | 2 | 2 | side by side |
| `track_apart` | metres | 3.6 | 3.6 | between the tracks' middles |
| `box` | record | below | {} | the box under the land, inside |
| `box.inside_width` | metres | 8.4 | required | across, inside |
| `box.clear` | metres | 4.5 | 4.5 | from the floor to the roof, inside |
| `box.wall` | metres | 0.5 | required | the walls' thickness |
| `box.roof` | metres | 0.5 | required | the roof's thickness |
| `cover` | metres | 0.8 | required | land over the box's roof everywhere under |
| `above_water` | metres | 0.5 | required | an open or deck stretch's floor above the water |
| `steepest` | rise a metre | 0.04 | required | no stretch steeper |
| `tightest_bend` | metres | 150 | required | no bend tighter (its radius) |
| `station_straight` | metres | 80 | required | a station's stretch is straight this long |
| `road_clear` | metres | 5.0 | required | room above a way a deck crosses |
| `deck_depth` | metres | 1.0 | 1.0 | a deck's slab |

The trains:

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `car` | train car id | "base:metro_car" | required | the car a train is made of (a file in `trains/`) |
| `cars` | count | 3 | 3 | cars a train |
| `headway` | seconds | 40 | 40 | between trains (a line's own `headway` wins) |
| `speed` | m/s | 22 | 22 | top speed (a line's own `speed` wins) |
| `dwell` | seconds | 10 | 10 | stood at a station |
| `tail` | metres | 60 | 60 | past the last station before turning back; the crossover from one track to the other at each end, at most this long |
| `cross_clear` | metres | 2 | 2 | each end's crossover ends this far short of where a train stopped at that end's last station has its cars, so that it stands square to the platform (item 223) |
| `cross_least` | metres | 30 | 30 | ... and is never shorter than this: where the station is near the end it reaches back under the train that has turned there (at no platform) |
| `keep_apart` | metres | 80 | 80 | trains on one track keep this far apart: a train nearer the cars of one ahead of it on the track it is on or crossing onto is held (item 206) |
| `let_go_apart` | metres | 100 | `keep_apart` | ... and let go once the gap has opened to this (more than `keep_apart`: it waits for room, not creeps a step at a time) |
| `apart_near` | metres | 450 | 450 | within this of any player a train tests the room ahead of it every physics step; farther, on a beat (trains ahead, 2026-12-23) |
| `apart_beat` | seconds | 0.25 | 0.25 | ... the beat, on the trains' clock: a far train is held up to this much travel late (5.5 m at 22 m/s), well inside `keep_apart` |
| `door_hold` | seconds | 4.0 | 4.0 | doors held open for somebody in the doorway |
| `plough_over` | kg | 8000 | 8000 | lighter than this, a train ploughs through it; heavier, it stops short |
| `patience` | seconds | 8.0 | 8.0 | how long it waits at something heavy before crawling |
| `crawl` | m/s | 3.0 | 3.0 | ... and how fast it then creeps on |
| `clear_after` | seconds | 20 | 20 | a stopped train's way is cleared of what blocks it after this |

What a train meets (`core/trains.gd`):

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `sweep` | metres | 10 | 10 | how far ahead of its front it looks |
| `strike_lead` | seconds | 0.1 | 0.1 | of its speed ahead (plus 0.8 m) it strikes a light thing |
| `kills_at` | m/s | 8 | 8 | a person struck this fast is killed ... |
| `kills_harm` | harm | 1000 | 1000 | ... with this harm |
| `knock_harm` | harm a m/s | 5 | 5 | slower, knocked down with this |
| `throw_cap` | m/s | 30 | 30 | the fastest it throws anything |
| `crash_harm` | harm a m/s | 6 | 6 | a car's harm |
| `stop_short` | metres | 6 | 6 | how far short of something heavy it stops |
| `cleared_harm` | harm | 30 | 30 | to anyone inside what it clears |
| `roof_harm` | harm | 60 | 60 | to a rider knocked off its roof at a portal |

Who rides (`core/trains.gd`):

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `aboard` | record | below | {} (nobody) | people standing in the cars |
| `aboard.each_car` | count | 3 | 0 | in each car of a train made near the host's player |
| `aboard.kind` | npc id | "base:pedestrian" | - | who they are |
| `police` | record | below | {} (none) | officers who come for a wanted rider |
| `police.level` | wanted level | 1 | 1 | a rider wanted this much or more is met |
| `police.officers` | count | 3 | 3 | at most, one a car, on the next station's platform |
| `police.kind` | npc id | "base:officer" | - | who they are |
| `police.chase` | seconds | 60 | 60 | how long they are set on the rider ... |
| `security.near` | metres | 3.0 | 3.0 | how far behind a player past a staff line the guards are stood when sent (`core/staff_line.gd`; in `megacorp.json`) |
| `police.set_on` | metres | 12 | 12 | ... once within this |

How it looks (`look`, `core/ways.gd` and `core/lines.gd`):

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `look` | record | below | {} | |
| `look.bed_color` | colour | "#2b2926" | "#57524a" | the bed between the walls, and the box's floor |
| `look.rail_color` | colour | "#6f6e6a" | "#6f6e6a" | the rails |
| `look.deck_color` | colour | "#4a4a4c" | "#4a4a4c" | a deck's slab |
| `look.wall_color` | colour | "#3b3934" | "#8a877f" | a cut's walls and the box's lining |
| `look.cut_parapet` | metres | 1.0 | 1.0 | the parapet on a cut's walls, over the line (core/ways.gd, item 269); 0: none. A way kind's look (mods/*/ways/) can say it too |
| `look.station_clear` | metres | 40 | 40 | no parapet on a cut's walls this near one of the line's stations, where its platforms' ramps meet the cut's edge (core/ways.gd, item 204) |
| `look.bay` | record | below | {} (none) | a model laid along the box |
| `look.bay.model` | model | "base:models/tunnel_bay.glb" | "" | the model |
| `look.bay.every` | metres | 6.0 | 0 | laid this often |
| `look.bay.glow` | role -> colour | lamp "#ffd9a0" | {} | the model's roles that glow, and in what colour |
| `look.bay.glow_power` | energy | 2.5 | 3.0 | how bright |
| `look.fill` | 0 to 1 | 0.35 | 1.0 | how much of the sky's fill light reaches into the box |
| `look.piers` | record | below | none: a bare slab | a deck stretch stands on piers (item 364; `core/ways.gd`, `_rail_piers`), the same record a way's look has; leave it out for a bare slab |
| `look.piers.every` | metres | 24.0 | 24.0 (at least 4) | a bent this often along the line, counted from the line's start |
| `look.piers.size` | [across, along] metres | [1.5, 1.8] | [1.4, 1.4] | each column |
| `look.piers.across` | list of fractions | [-0.5, 0.5] | [0.0] | the bent's columns, each at this times the deck's half width |
| `look.piers.cap` | metres | 0.8 | 0.0 (none) | a cap beam this deep under the slab |
| `look.piers.color` | colour | "#8f8c84" | "#8f8c84" | |
| `look.piers.min_height` | metres | 2.5 | 2.5 | no bent where the deck is lower than this over the land |
| `look.piers.clear` | metres | 1.0 | 1.0 | a bent keeps this clear of a road below ... |
| `look.piers.shift` | fraction of `every` | 0.4 | 0.4 | ... moved along up to this to do it, and left out where none fits |
| `look.piers.sink` | metres | 1.5 | 1.5 | each column sunk this far into the land or the river's bed |
| `look.deck_parapet` | record | below | none | a parapet each side of a deck (item 364; `core/ways.gd`, `_rail_parapets`) |
| `look.deck_parapet.height` | metres | 1.0 | 1.0 | over the bed |
| `look.deck_parapet.thick` | metres | 0.35 | 0.35 | its outer face carried down over the slab's side, so the edge reads as a girder |
| `look.deck_parapet.color` | colour | "#7f7c75" | "#6d6a63" | |

Where an under stretch meets an open one (`portal`, `core/lines.gd`):

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `portal` | record | below | {} | |
| `portal.reach` | metres | 12 | 12 | the hole over the box opens from this far in |
| `portal.past` | metres | 1.5 | 1.5 | the headwall's solids reach this far past the hole |
| `portal.color` | colour | "#8f8d88" | `map_color` | the solids, drawn as boxes when there is no model |
| `portal.model` | model | "base:models/tunnel_portal.glb" | "" | drawn over the solids (built for reach 12 and past 1.5) |
| `portal.glow` | role -> colour | lamp "#ffd9a0" | {} | as a bay's |
| `portal.glow_power` | energy | 2.5 | 3.0 | as a bay's |

The platform's voice (`voice`, `core/metro_voice.gd`, pool P56): no spoken voice, words on the
station's boards and a rider's screen, each with a chime from the platform, at three moments of a
train's stop (`arrive`, `doors`, `closing`). A sound path is read under `mods/base/`; the chimes are
made by `tools/make_metro_voice_sounds.py`, and a recording of the same name replaces one.

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `voice` | record | below | the defaults below | |
| `voice.arrive_s` | seconds | 12.0 | 12.0 | the arrival chime and words this long before a train stops |
| `voice.warn_s` | seconds | 2.5 | 2.5 | the closing warning this long before its doors begin to shut |
| `voice.arrive_under` | sound path | "sounds/metro_arrive_under.wav" | the same | the arrival chime at a station under the land |
| `voice.arrive_open` | sound path | "sounds/metro_arrive_open.wav" | the same | ... at one in the open |
| `voice.doors_under` | sound path | "sounds/metro_doors_under.wav" | the same | the doors chime, under |
| `voice.doors_open` | sound path | "sounds/metro_doors_open.wav" | the same | ... open |
| `voice.closing_under` | sound path | "sounds/metro_closing_under.wav" | the same | the closing warning, under |
| `voice.closing_open` | sound path | "sounds/metro_closing_open.wav" | the same | ... open |
| `voice.bus` | audio bus | "Effects" | "Effects" | where the chimes play (under the land the Tunnel bus rings them) |
| `voice.gain_db` | dB | -6.0 | -6.0 | the chimes' level |
| `voice.unit_size` | metres | 10.0 | 10.0 | the chime's player's `unit_size` (how fast it falls away) |
| `voice.max_distance` | metres | 90.0 | 90.0 | not heard further than this |
| `voice.words` | record | below | below | the board's top row at each moment (a key not given keeps its default) |
| `voice.words.arrive` | text | "Train due: stand back" | the same | |
| `voice.words.doors` | text | "Doors open" | the same | |
| `voice.words.closing` | text | "Doors closing" | the same | |
| `voice.screen` | record | below | below | the longer words on the screen of a rider in the hall; `{to}` is the train's last station |
| `voice.screen.arrive` | text | "Stand back: the train to {to} is coming in" | the same | |
| `voice.screen.doors` | text | "The train to {to}: doors open" | the same | |
| `voice.screen.closing` | text | "Doors closing: stand clear" | the same | |
| `voice.spoken` | record | below | below | the announcements said aloud (item 323): `tools/make_announcements.py` speaks these words from the lines' data into `folder`/<line>/<key>.wav; any file may be replaced by a recording, and a missing one leaves the chime and the words. `{to}` is the way's last station, `{name}` the station's title |
| `voice.spoken.folder` | folder | "sounds/announce" | the same | where the spoken files are, under `mods/base/` |
| `voice.spoken.after_s` | seconds | 1.6 | 1.6 | the voice starts this long after the platform's chime |
| `voice.spoken.gain_db` | dB | -4.0 | -4.0 | the voice's level |
| `voice.spoken.next_after_s` | seconds | 4.0 | 4.0 | inside the car, the next station is said this long after the train leaves a stop |
| `voice.spoken.arriving` | text | "The train to {to} is now arriving." | the same | on the platform |
| `voice.spoken.stand_clear` | text | "Please stand clear of the doors." | the same | as the doors close |
| `voice.spoken.next` | text | "The next station is {name}." | the same | inside the car, after a stop |
| `voice.spoken.this` | text | "This is {name}." | the same | inside the car, at a stop |
| `voice.spoken.terminates` | text | "This train terminates here." | the same | at the last station |

A station with no scene yet (`stand_in`, plain grey boxes, `core/lines.gd`; in the station's own
space, +z along the line, +x to its right):

| key | unit | base | default | what it does |
|---|---|---|---|---|
| `stand_in` | record | below | {} | |
| `stand_in.hall` | [width, clear, length] metres | [14.4, 5.0, 80.0] | the same | the hall |
| `stand_in.platform` | record | below | {} | the two platforms |
| `stand_in.platform.edge` | metres | 4.2 | 4.2 | from the middle to a platform's edge |
| `stand_in.platform.width` | metres | 3.0 | 3.0 | |
| `stand_in.platform.height` | metres | 1.0 | 1.0 | above the rail's floor |
| `stand_in.platform.end_ramp` | metres | 4.0 | 4.0 | the ramp down at each end |
| `stand_in.platform.end_clear` | metres | 2.0 | 2.0 | floor left clear past its foot |
| `stand_in.stair` | record | below | {} | the stair on the +x platform |
| `stand_in.stair.width` | metres | 3.0 | 3.0 | |
| `stand_in.stair.slope` | rise a metre | 0.5 | 0.5 | |
| `stand_in.stair.from` | metres | 8.0 | 8.0 | where along the hall its foot is |
| `stand_in.margin` | metres | 1.2 | 1.2 | the hole's margin round the stair |
| `stand_in.surround` | metres | 1.5 | 1.5 | how far the surround reaches past the hole |
| `stand_in.color` | colour | "#6c6962" | `map_color` | the boxes |
| `stand_in.board_color` | colour | "#202326" | "#202326" | the station's name board |

A line, in a map's `lines` list:

| key | unit | default | what it does |
|---|---|---|---|
| `line.name` | text | required | the line's id, unique on the map |
| `line.title` | text | "" | its name, on the map and boards |
| `line.kind` | kind id | required | a file of `lines/` (`metro`) |
| `line.run` | list of [x, z, y] metres | required | every place, with the height of the rail's floor |
| `line.lie` | list of [how, from, to] | required | by place numbers, how each stretch lies: "open", "under" or "deck" |
| `line.stations` | list of records | required | where it stops |
| `line.stations.at` | place number | required | the station's place on `run` |
| `line.stations.block` | block id | required | the station's block (`base:station_under`) |
| `line.headway` | seconds | the kind's | between trains on this line |
| `line.speed` | m/s | the kind's | its top speed |
| `line.color` | colour | the kind's `map_color` | on the big map |

A station's `name` and `title` are as a line's. In `metro.json`, `meets` and `people` are notes for
people, as `_about` is; nothing reads them.

## In a mod

A slower, shorter tram of your own, as `mods/<your mod>/lines/tram.json`: a kind's file gives every
required key (copy `metro.json` and change what differs), for example

    { "title": "Tram", "map_color": "#d08a2f", "car": "<your mod>:tram_car", "cars": 1,
      "speed": 12.0, "headway": 90.0, "dwell": 6.0, ... the rest as metro.json ... }

and a line of that kind in your map's `lines` list names it with `"kind": "tram"`. Check the line
against the kind's rules with `python3 tools/check_lines.py`.
