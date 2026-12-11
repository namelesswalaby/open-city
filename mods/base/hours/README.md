# hours/: what the town does by the hour

The schedules of the people's day (DEVLOG, Iteration 266). One file for each subject, each with an
`about` that says what its keys mean. `core/hours.gd` is the one reader.

| file | keys | read by |
|---|---|---|
| `people.json` | `on_foot`: share of the Pedestrians rule out on foot; `draw`: block kind -> a curve, `else` for any other kind, how strongly a block's pavements draw the walkers put out at that hour; `out_of_doors`: a list of `{name, trade, for, share, near}` or `{name, kinds, hours, share, near}` | `on_foot`: `mods/base/scripts/ambient.gd` (people on foot) and `core/far_crowd.gd` (the far crowd), T2; `draw`: `core/people.gd` (`draw`), `mods/base/scripts/ambient.gd` (step T4); `out_of_doors`: moments (a trade's shutting, or block kinds and hours) when a share of the walkers put out come out of a building's door and walk to the pavement, `mods/base/scripts/ambient.gd` (step T8a) |
| `traffic.json` | `cars`: share of the Traffic rule's cars | `mods/base/scripts/ambient.gd`: how many traffic cars drive near the players (step T3); when the rush ends, those over the number are taken off only out of every player's sight |
| `shops.json` | `trades` (opening spans, each trade's `sign` colour), `places` (block kind and building -> trade), `shutter`, `near`, `far` | `core/hours_keeper.gd` (step T5): a shut place's door is a solid shutter on every machine; inside one is trespass when seen |
| `police.json` | `cruiser`, `cruisers`, `shift`; `beat`, `beat_at` | `mods/base/scripts/ambient.gd` (a patrol among the traffic, step T7; the shift change, T8c, also the police script); `beat` and `beat_at` are not read yet |
| `works.json` | `works` (a name -> its span: `quarry` [7, 17]) | `core/sluice.gd` (P55): a drive in a block scene whose `hours` names a span (the quarry's, `core/blocks/quarry_drive.gd`) runs only with its lever on and the hour inside it; the host writes the change, and every machine's parts coast to rest or start alike |

## Every key

The default is the base game's value: a mod's file replaces only the keys it names, whole, so a
key it leaves out keeps that value. Block kinds (`base:houses`), trade names (`shop`, `pub`) and
building ids (`shop_n3`) are names you choose, not keys. `tools/mod_docs.py` fails if a key the
game reads is missing here, or a row names a key nothing reads.

`people.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `on_foot` | curve of shares | 0.1 at 03:00 to 1.0 at 08, 12 to 14 and 17 | the share of the Pedestrians rule's number out on foot; exactly 1.0 at 13:00, never over 1.0 |
| `draw` | block kind -> curve | homes mornings and evenings, shops by day, ... | how strongly a block's pavements draw the walkers put out at that hour, against the other blocks loaded; only the ratio matters |
| `draw.else` | curve | [[0, 0.5]] | the curve of a kind `draw` does not name |
| `out_of_doors` | list of records | closing time, the shops shut, the morning | moments when a share of the walkers put out come out of a door instead of onto a pavement |
| `out_of_doors.name` | text | - | what logs call the moment |
| `out_of_doors.trade` | trade name | - | on from that trade's shutting (a trade of `shops.json`) ... |
| `out_of_doors.for` | hours | 0.5 | ... for this long |
| `out_of_doors.kinds` | block kinds | - | or: these kinds of block ... |
| `out_of_doors.hours` | span | - | ... within this span |
| `out_of_doors.share` | share | 0 | of the walkers put out in that moment who come out of a door |
| `out_of_doors.near` | metres | 10 | a door nearer a player than this is not used (nor one a player looks at from nearer than 60 m) |
| `together` | curve of shares | 0.1 at night, 0.25 by day, 0.5 at 20:00 | the share of the walkers put out who come out as a party (the household first, else people they know); 0 is nobody, 1 every one; a party is counted within the Pedestrians rule, never on top of it (`mods/base/scripts/ambient.gd`, Job 3) |
| `party_size` | [least, most] people | [2, 3] | how many walk in one party, the leader among them, picked between the two; never under 2, and never more than the rule has room for |

`traffic.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `cars` | curve of shares | 0.15 at 03:00, 1.4 at 08 and 17 | the share of the Traffic rule's cars wanted; exactly 1.0 at 13:00, never more than the rule's most |

`shops.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `trades` | trade -> record | shop, baker, pub, filling | every trade, by a name you choose |
| `trades.open` | span | shop [8, 18], baker [5, 13], pub [11, 23], filling [0, 24] | when it is open |
| `trades.sign` | colour | "#ffe6a0" | the board over the door, lit while open |
| `places` | block kind -> (building id -> trade) | five kinds | which trade each building of a kind is; `*` for any building with a way in not named |
| `keeper` | record | the two below | the person behind the counter of an open shop near a player |
| `keeper.npc` | npc id | "base:pedestrian" | who it is (a file in `npcs/`) |
| `keeper.back` | metres | 1.2 | off the wall across from the door |
| `lock` | record | the five below | breaking a shut shop in |
| `lock.least` | harm | 20 | a hit under this does nothing to the shutter (a pistol round does 25) |
| `lock.health` | harm | 50 | hits of `least` or more adding up to this break it |
| `lock.rammed` | m/s | 5 | a car this fast breaks it |
| `lock.bell` | seconds | 60 | how long the bell rings once it is broken |
| `lock.sound` | file | sounds/shop_bell.wav | the bell, over and over at the door (swap it for a recording) |
| `shutter` | colour | "#5a5d60" | a shut door's shutter |
| `near` | metres | 110 | doors are stood for buildings this near a player ... |
| `far` | metres | 160 | ... and taken away past this |

`trades.pub.last_orders` (22.5) is in the file but not acted on yet.

`police.json`:

| key | unit | default | what it does |
|---|---|---|---|
| `cruiser` | vehicle id | "base:police_car" | the vehicle a patrol is |
| `cruisers` | curve of counts | 1.0 at midnight, 0.3 by day | patrol cars wanted in the traffic's reach (a part of one is its odds) |
| `shift` | record | the four below | the shift change |
| `shift.at` | hours of day | [6, 14, 22] | when a shift changes |
| `shift.lasts` | game hours | 0.5 | how long the change lasts |
| `shift.units` | count | -1 | patrols wanted and a response's units change by this meanwhile (never below one) |
| `shift.reinforce` | times | 2.0 | a response's units come this much further apart meanwhile |

`beat` (officers on foot by the hour) and `beat_at` (the block kinds they walk) are in the file but
not read yet.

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
