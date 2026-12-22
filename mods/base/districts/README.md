# Districts

A district is a file here: `<name>.json`, its id `base:<name>` (in another mod, `<mod>:<name>`).
The map says which squares are in which district, in its `"districts"`, shaped like its `"grid"`:

    "districts": { "origin": [-12, -8],
                   "legend": { "a": "base:downtown", "b": "base:industry" },
                   "rows": [ "..aab..", ".aabb.." ] }

One letter a square; `.` is no district (open country). A town is a district too, with a file
like any other.

## What the game reads (from Iteration 185; `core/districts.gd`)

- `"year"`: when it was built. A way between two districts wears the older one's look (the lower
  year; a tie goes to the id first in the alphabet).
- `"ways"`: kind -> look. A way of kind `street` in this district is drawn with the look named
  here (a look is a name in `mods/*/ways/*.json`), or as `street` when the district names none,
  or names one that is not installed. `motorway`, `ramp` and `country` never take a district's look.
- For now a district's look changes how a way is drawn, not how wide it is: footpaths, people and
  traffic still measure a way by its kind's look. Keep a district's looks as wide as the kind's.

- `"blocks"`: block -> shares, the block scenes the district's fill may use (`"base:motel": 1`
  in `out_roads`, Windows 82). Written now so each new block names its district; the fill
  (Windows 57, Part 9 step 7) is what will read it.

- From Iteration 252 a district dresses the blocks in its squares (`dress()` in
  `core/districts.gd`): `"facades"` (those the block also offers; none shared, the block's own;
  the block offering none, these), `"colors"` (`walls` chosen the same way, `roofs` for a building
  that names none), `"floors"` ([least, most]: the height of a building a block generates, never
  one you walk into or a scene's model), `"wear"` (0 to 1: walls up to 15% darker; the block keeps
  the number for what is drawn of it later) and `"street_things"` (the kinds round the block's
  pavement). A building with its own `"facade"` or `"keep": true`, a scene's pieces, and a block
  with `"dress": false` keep their own. `python3 tools/dress.py` checks it.

- From Windows 692 `"crossing_pads"`: a colour. Where a crossing of the squares' own streets meets the pavement in
  this district, the kerb stone stops and a ribbed pad of that colour is painted (core/square.gd, GROUND_SHADER).

- From Iteration 563 (item 399) `"crowd"`: `{"walkers": w, "cars": c}`, how many walk and drive where the
  players are, times the Pedestrians and Traffic rules (1 each where the map names no district, or the
  file says nothing; with several players, the mean of theirs). Walkers may go over the rule in a busy
  district, never over the busiest installed district's share; cars never over the Traffic rule's most
  (40), and a district with `cars` over 1 packs them closer (80 m of road a car, over `cars`).
  `-- --host --map=base:region --alive=crowd` (tools/alive.gd) checks a downtown square and a Northcar
  street. The map names the city's districts and the towns' (`tools/make_region.py` `districts_record`, from
  Iteration 613: the city's from `tools/map_sections.json`'s sections, `CITY_DISTRICTS`); the check still gives
  the squares it stands on their district itself. `python3 tools/check_city_districts.py` checks the record.

The rest of the form (`era`, `lamp`, `trees`, `use`) is DEVLOG Windows 57, Part 4 (b); the game
reads it as Part 9's later steps land.

## In a mod

- A new file adds a district: `mods/mine/districts/old_harbour.json` is `mine:old_harbour`.
- A file that sets `"id": "base:industry"` replaces that district whole.
- Every machine in a game works the looks out from the same files and map; nothing is sent.

## The files here (Windows 69)

Ten districts (`downtown`, `capitol`, `industry`, `east_side`, `north_side`, `college`, `south_side`,
`race_oval`, `north_west`, `north_east`, and `out_roads` for the strips past the ring) and four towns
(`mill_town`, `lake_town`, `quarry_town`, `farm_town`), from DEVLOG Windows 57, Part 5. Their street
looks are in `mods/base/ways/ways_look.json` (`street_plat`, `street_setts`, ... and a `main_street_*`
for each), every one as wide as the `street` kind. The lamp models they name are not built yet;
nothing reads `lamp` until Part 9's later steps. `python3 tools/check_ways_look.py` checks every file
here against the looks (a look named is installed and as wide as its kind; facades, street things,
colours, floors and era are real); `-- --host --map=base:region --streetlooks` (windowed) lays each
look on one avenue and takes its picture.

The check: `python3 tools/districts.py` (host and guest name the same look for every piece of way).
