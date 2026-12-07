# hours/: what the town does by the hour

The schedules of the people's day (DEVLOG, Iteration 266). One file for each subject, each with an
`about` that says what its keys mean. `core/hours.gd` is the one reader.

| file | keys | read by |
|---|---|---|
| `people.json` | `on_foot`: share of the Pedestrians rule out on foot; `draw`: block kind -> a curve, `else` for any other kind, how strongly a block's pavements draw the walkers put out at that hour; `out_of_doors`: a list of `{name, trade, for, share, near}` or `{name, kinds, hours, share, near}` | `on_foot`: `mods/base/scripts/ambient.gd` (people on foot) and `core/far_crowd.gd` (the far crowd), T2; `draw`: `core/people.gd` (`draw`), `mods/base/scripts/ambient.gd` (step T4); `out_of_doors`: moments (a trade's shutting, or block kinds and hours) when a share of the walkers put out come out of a building's door and walk to the pavement, `mods/base/scripts/ambient.gd` (step T8a) |
| `traffic.json` | `cars`: share of the Traffic rule's cars | `mods/base/scripts/ambient.gd`: how many traffic cars drive near the players (step T3); when the rush ends, those over the number are taken off only out of every player's sight |
| `shops.json` | `trades` (opening spans, each trade's `sign` colour), `places` (block kind and building -> trade), `shutter`, `near`, `far` | `core/hours_keeper.gd` (step T5): a shut place's door is a solid shutter on every machine; inside one is trespass when seen |
| `police.json` | `cruisers`, `beat`, `beat_at`, `shift` | nothing yet (step T7) |

## The two shapes

- **A curve**: `[[hour, value], ...]`, hours rising from 0 to under 24. It is read round the clock,
  with straight lines between the points; after the last point the line runs on to the first one,
  at 24 plus its hour. `[[0, 0.3], [8, 1.4]]` reads 0.85 at 04:00 and 0.85 again at 16:00.
- **A span**: `[from, until]`, as in `people/jobs.json`. Open from `from` up to (not at) `until`. A
  pair that runs past midnight, `[22, 6]`, is a night span. `[0, 24]` is always open.

Nothing by the hour uses a third shape.

## Rules the numbers keep

- **A rule's number is its number at 13:00.** `on_foot` and `cars` read exactly 1.0 at 13:00, so
  every test, which stands its clock at 13:00, sees what it saw before. `on_foot` never goes above
  1.0. `tools/hours.gd` (`-- --host --hours`) fails if either is broken.
- **The rule "The town keeps hours"** (`base:town_hours`, on) turns it all off: every share reads 1
  and every span is open.
- Opening hours are looked up here by the block's kind and the building's id; they are never
  written into a block file.
- Nothing here goes into a kept square's stamp, so changing an hour never bakes the map again.

## In a mod

A mod's `hours/<subject>.json` replaces only the keys it names, whole, in the order the mods load
(base first). To make the night busier, a mod needs only:

    { "on_foot": [[0, 0.6], [6, 0.4], [13, 1.0], [20, 0.9]] }

saved as `mods/<your mod>/hours/people.json`. The other keys of `people.json` stay the base game's.
