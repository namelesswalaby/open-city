# The new map's files

`layout.json` (and the two pictures) is the layout walaby agreed: where the ring, the
motorways, the rivers, the towns and the districts are, in metres, x east and z south.
`python tools/make_layout.py` writes it.

`mods/base/maps/region.json` is the map made from it, written by `tools/make_region.py`
(`python tools/make_map.py` writes `city.json` as before and then this file) and checked by
`python tools/check_ways.py`, which ends `WAYS: PASS` or `WAYS: FAIL`. The game does not
load it yet: `city.json` is still the game's map. This is its first stage: the ground, the
rivers and the reservoir, and the roads. No blocks.

## Forest arcology — future site hold

Keep the 16 cells **x 43–46, z −29 to −26** open for a future vertical
neighborhood with a forest and pond on its roof. The dashed green square on
[the planning map](layout.svg) covers **x 4250–4650, z −2950 to −2550 m**,
centered at **(4450, −2750)**. Leave the countryside as it is for now.

The site sits south of Lake Road on the approach to Damhead. The country
road to the north leaves room for access, and the proposed Lake Line passes
northwest of the parcel. Recheck sightlines from the road and the roof toward
downtown before settling on a height. This is a planning hold only. Revisit
with walaby before developing or reassigning the site.

### The Branches (walaby, 2026-12-14: the design; built at the Damhead dam, approved 2026-12-18)

Built at the Damhead dam, cells 61 to 69 by −53 to −48 (`tools/make_region.py`), not on the hold above. walaby,
2026-12-18: "I aprroved the plans and construction". Whether the hold above is freed for something else is his to say.

The arcology is called **The Branches**: "oh, we live at the branches. we just came down for the festival".

- **The ground round it**: a ring road with five roundabouts on it, one road leaving each, like branches from
  a trunk (his picture: a ring of mini roundabouts). To the US roundabout guidance the five would be compact
  single-lane roundabouts, about 30 to 40 m across, since an arcology's traffic is neither slow nor light.
  The ring road is for commuters. Each road has to lead somewhere: Lake Road, a freight yard, the
  country roads.
- **The train goes through it** (walaby, 2026-12-14: "we need a train track goin thru and a station there as
  well"): the Lake Line runs through the tower with a station inside it, at the station level.
- **Ground level** (his words: "a lot of the ground level stuff is AI maintaining the mechanical systems of
  it all"): machines, not people. Plant, pumps, power and the systems that keep the tower alive, tended by
  machines.
- **The station level**: "there should be shops and like tourist stuff and an office where you can inquire
  about living there". The public part of the tower.
- **Above it**: "the rest of the tower is for residents only with each ring of the tower designated a
  purpose". The forest and pond on the roof stay from the hold above.
- **Nothing is further from some homes than others** (walaby: "the whole idea as I understand it of an
  arcology is that everything is not too far away ... we should not design it so the hospital is closer to
  some things than others"). Each ring is at least 50 ft (15 m) tall, an atrium on every level.
- **The festival is the mill village's** (Tolvermill's, when the corn is in): the residents come down from
  the Branches for it. It is not held at the tower.

Open, for walaby: what each ring is for; how tall; whether a player can become a resident through the
office (the homes system already gives a player one home at a time). Downtime,
the cabinet that plays "Idle Process" on the radio, was the first AI to help manage the Branches' construction
(walaby, 2026-12-14); it was retired when the builders moved to several smaller systems, because its compute
was far more than the job needed (`staging/gemini/design_downtime.md`).

The layout (Claude's suggestion; walaby, 2026-12-14: "yeah that makes logistical sense and appealing for me
to live there"): every ring carries the same everyday things (a clinic, a
grocer, a school room, somewhere to sit), so none of them is ever more than a ring away; what a ring is
"for" is its character, what it is known for. The things there is only one of (the hospital, the great
hall) sit at the middle of the tower's height, beside a core of fast lifts, so the furthest home is half
the tower away, not all of it.

## Walaby's Road Stop, Exit 204

The reserved parcel east of the motorway covers x 450–1450, z 5050–6250.
The first phase uses cells x 6–10, z 52–56. Keep the rest rural. The region
writer rejects unrelated block anchors and duplicate placements here.

Turn south from `row_3_1` at x 765 for the forecourt. The store at (800, 5500)
faces north. Enter at (818, 5464) and exit at (782, 5464). Deliveries use
the rear drive from `col_1_2` at z 5600. The ten canopies and 80 pumps are
scenery. The eight side lots have 68 spaces each with eight more out front.
The car wash, drainage and motorway pylon remain proposals.

## What is in region.json

What `city.json` also has means what it means there: `name`, `spawn` (`[x, y, z]` in
metres), `cell_size`, `water_level`, `seabed`, `verge_color`, `legend` (empty), `grid` (no
rows), `roads` and `main_roads` (empty), `heights`, `waters`.

- **`heights`**: `{ "origin": [-100, -104], "rows": [...] }`, 210 rows of 202: one number
  for every corner of the 100 m squares, rows north to south, each west to east. Corner
  `[i, j]` is at `((i - 0.5) * 100, (j - 0.5) * 100)`. They cover the extent and half a
  square beyond it. There is no sea: no corner is as low as `seabed`. A river is corners
  below `water_level` (the corners within 75 m of its middle are at -4, and the land comes
  back up over about a kilometre).
- **`waters`**: the reservoir, as in `city.json`: `{ "name", "level": 30, "cells": [[x, z], ...] }`.
  Cell `[x, z]` is the square whose middle is `(x * 100, z * 100)`. Its bed is at 18, the
  corners round it at 34 or more; the dam is that rim where the outflow leaves.
- **`extent`**: `[-100, -104, 99, 103]`: the map's edge in squares (west, north, east, south;
  both ends counted), the form `core/city.gd` reads. Square `k` spans `(k - 0.5) * 100` to
  `(k + 0.5) * 100` m, so this is -10,050 to 9,950 m east-west and -10,450 to 10,350 m
  north-south. Every place of a way is inside it: a run that would leave it stops at its last
  place inside (two did, the north-south motorway's south end and the east-west motorway's
  east end, by up to 117 m).
- **`country`**: what the ground is where there is no block, written out as
  `tools/country.gd` makes it: `{ "name": "Open country", "rough": 2.5, "ground_color":
  "#5f6e48", "verge_color": "#5f6e48", "scatter": [] }`. `rough` is how many metres the ground
  rolls from the `heights`. `scatter` stays `[]`: the city reads that key as a list of trees.
  **The form the rules are to take is designed** (DEVLOG, "Windows 28"): `country` gains
  `seed`, `patches` and a `scatter` list with the kinds `land` (what a square is: field,
  wood, meadow, moor, by height and by patch, with its colour), `hedge` (runs of a street
  thing on the lines between squares) and `tree` and `thing` entries that say `where`
  (bands of height, patch, metres from a way, height above water) and on which `lands`. The
  entry has the arithmetic and numbers to check a copy against. Until the game reads it,
  that list is written under `region_rules.scatter` and `country.scatter` stays `[]`: the
  game as it stands would plant a wood's 60 trees in every open square.
- **`region_rules`**: nothing reads it. What the PC wants on open ground, by rule and not by
  block: `{ "grid": 1600, "base_height": 8.0, "scatter": {...} }`. `grid` is how far apart the
  country roads are (they are in `ways`); `base_height` is the plain's height. `scatter` holds
  the designed rules (DEVLOG, "Windows 28", part 2) exactly as they will stand in `country`:
  `paint_reach`, `seed`, `patches` and the `scatter` list (`COUNTRY_RULES` in
  `tools/make_region.py`). When the Mac's reader is in, one line moves them:
  `country.update(COUNTRY_RULES)`, and `region_rules.scatter` goes. `python tools/check_scatter.py`
  holds the design's arithmetic, checks the form and the shares on this map, and ends
  `SCATTER: PASS`. One thing the design did not say and the check fixes: a square's height
  for its land is the mean of its four corners **with their sum rounded to the millimetre**
  (`floor(sum * 1000 + 0.5) / 4000`), because unrounded the order of the sum decides a square
  on a band's edge (square (42, -19): 6.000000000000001 one way, 6.0 another).
- **`rivers`**: `{ "name", "width", "run" }`: each river's middle line and its true width,
  for banks and bridges. In the ground a river is wider than that, because the corners are
  100 m apart.
- **`canals`**: `{ "name", "bed", "run" }`: a canal's corners in order (metres, on the corners
  of the squares), each lowered to `bed` in `heights`, open to a river at both ends. Nothing
  reads it but `tools/check_ways.py`; the water itself is in `heights`, as a river's is.
  The levees beside the main river are in `heights` too (corners raised to 5 m), with no key.
- **`ways`**: the roads, in the form of `NOW.md`, "For the PC's map".
  - A run mixes places of two numbers (on the land) and of three (a bridge). The first
    and last place of a stretch of three carry the land's own height.
  - Runs that join have the same place (to 0.1 m) in both. Runs that cross without one:
    the upper has heights there, 6.5 m above the lower.
  - Traffic keeps right: a ramp leaves to the right and joins from the right, one ramp in
    each quarter of a crossing, each a right turn. `x_to_y_n` goes from x to y.
  - The east-west motorway's cutting (x from -1200 to 1600, as the layout says) is in the
    land, 6 m down, not in the road.
  - The country roads (`row_*`, `col_*`) lie on the corners' lines, a place on every corner.
  - The circle's middle line is 62 m out, not 60, with 19 places going against the clock:
    at 60 m nothing is both 20 m apart and under 20 degrees a bend with room to spare.
  - The avenues end on corners: (250, -950), (250, 50), (-750, 50), (-750, -950).
