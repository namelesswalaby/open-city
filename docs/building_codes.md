# Building codes by era, and the older buildings they let stand

*A design (queue item 221; Windows 157 in the DEVLOG). Nothing here is built yet. walaby reads it
before any builder starts. Written by Claude, on the PC.*

walaby, 2026-12-07 19:28: "the thing about building codes is that stuff would have been grandfathered
in. so we kind of need a mix of things that meet and other things that might be older fixtures of
neighborhoods that are exempt or allowed modifications. this is why I wanted to develop the local
history first because it would inform how people built houses and businesses."

The inputs: Port Accord's six eras (`mods/base/lore/city.json`, Windows 57), its 47 neighbourhoods street
by street (`mods/base/lore/streets.json`, Windows 156), the districts (`mods/base/districts/`), the
growth edges of 1905 and 1950 and the fringe sites (`art/map/layout.json`), and the blocks there are
today (`mods/base/blocks/`). The fill of the new city (Windows 57, Part 9, step 7) waits for this.

## The short version

1. **A code is what the rules of a time allowed and asked for; a plan is what a builder chose
   inside them.** There is one code per era (six), and each code holds the measures of the plans
   built in its years (rows, villa roads, car-line lots, loops...: the 21 plans of `streets.json`).
2. **A building keeps the code of the year it was built.** A later code binds only what is built
   after it, on that square. So every square has a year, and the year chooses the code.
3. **The map knows a square's year from its neighbourhood**: the fill gives each built square a
   district (from the layout), then one of that district's neighbourhoods (by its `side` and `by`),
   then a year inside the neighbourhood's `built` years, earlier near where it began.
4. **Older buildings survive under later codes for four reasons the lore already dates** (the Flood
   Rule of 1908, the Quarter Rule of 1921, the landowners' covenants, the list of 1962) and **one
   added here**, the City Zoning Code of 1951, which is the "houses-only rule" the lore's kept
   licences are older than. Every one of the 68 named survivals in `streets.json` is placed once;
   unnamed ones are scattered at the rates in section 5, never by a coin toss that ignores why.
5. **The codes are data**: `mods/base/codes/<era>.json`, one file each, with `survival.json` and
   `fill.json` beside them. The map's tools read them (`tools/make_region.py`'s fill and the lot and
   block generators); the game reads the map and blocks they write, as it does today.
6. **What walaby and a playtester asked for on the 2026-12-07 evening call** is section 6, each with
   the code field or fill rule that brings it, and the check that fails without it.
7. **Fourteen builder items**, in order, end it (section 9). Two are the Mac's: a street left out
   between two squares of one parcel, and a dead-end way.

## 1. Words

- **A square** is the map's 100 m cell. A block stands on it, about **74 m by 74 m inside its kerbs**
  (`park.json`'s ground is 74 m across; `houses.json`'s lots reach 37 m from the middle); the rest is
  the streets round it, which the game draws on every side of a built square today.
- **A lot** is one owner's piece of a block: its **frontage** (metres along the street) and its
  **depth** (metres back from it). A 74 m block side holds, say, twelve 6 m terrace lots or two 37 m
  villa lots.
- **Setback**: metres from the back of the pavement to the building's front. **Side gap**: metres
  between two buildings on neighbouring lots (0: they are joined).
- **A storey** is a floor's height, floor to floor. A building's height is its storeys times that,
  plus a plinth below and a roof above. The code says both.
- **A parcel** is two or more squares built as one, with no street between them: a park, a
  cemetery, a college's grounds, a tract of loops and closes, a car deck with its towers. New:
  today every square has its own four streets (section 6.2 says what the game needs for it).
- **The corner** of a block is the lot where its two streets meet; four to a square block.

## 2. One code per era

Each era's code is named for what made the rules then, so a sign, the radio or a story can name it.
The **measures by plan** in each are the defaults the lot generators build from; a neighbourhood
that says otherwise in `streets.json` (the Rise's "in their own grounds", the Fronts' "three to five
floors") wins over them, and the code file can carry a neighbourhood's own line (section 7).

Storeys are floor to floor. A person is 1.8 m; a door 2.1 m; a car 4.5 m long.

### 2.1 The Four Towns, 1795 to 1830: no code ("custom")

Nobody wrote rules: a house was put where its builder owned ground, facing the road or the green.

| | |
|---|---|
| Plans built | `village_core` (Pennow, Coldacre, Sallet, Tolvermill's green, Damhead's Upper Street, Stanehollow's cross), `market_street` (Oxgate) |
| Lots | frontage 7 to 20 m, depth 15 to 40 m, **not square to the road**: each building turned up to 12 degrees from it, set back 0 to 6 m, no two alike |
| Height | 1 to 2 storeys of 2.6 m, steep roofs; a chapel or church up to 9 m to its eaves, its tower to 18 |
| Mix | anything anywhere: a smithy beside a cottage, the pub on the green |
| Corner | whatever stood there first: often the inn |
| Parking | none (a yard behind the inn) |
| Trees | old and big, where they grew: one or two on a green, rows along the brook; none in the street |
| Market street | Oxgate's: fronts 30 m apart, continuous, 2 storeys of 3.0 m, a wide yard gate every third lot |

### 2.2 The Plat, 1831 to 1855: the Surveyors' Leases

The state owned every lot and leased it on its own drawing. The leases still run.

| | |
|---|---|
| Plans built | `compass_grid` (the Fronts, Bar Lanes, Statehouse Square), `terrace_rows` (the Clerks' Rows) |
| Lots | on the Circle and the avenues, **6 to 8 m frontage, "one front wide each"**, depth 20 to 30 m; Bar Lanes 6 m with a warehouse behind and a 4 m lane down every block |
| Setback | **0**: fronts on the pavement's edge. Round the Circle, an arcade 4 m deep under the first floor |
| Height | **3 to 5 storeys**: a shop's ground floor 4.2 m, rooms over at 3.4 m; **one cornice line a side** (no front more than 0.3 m off its neighbours'); Statehouse Square 3 to 4 storeys of 4.4 m, columns |
| Mix | **a dwelling over every shop, required** on the Circle and the avenues: the downtown flats of 2 to 4 storeys over shops are the Plat's own (section 6.5) |
| Corner | a bank, a public house or a chapel, its corner cut back 3 m (a chamfer) |
| Parking | none: the street |
| Trees | planes on the four avenues, every 12 m both sides; none in the side streets |
| Clerks' Rows | 3 storeys of 3.2 m and a basement, 6 m frontage, set back 2 m behind area railings, a yard to the canal; a shop only at each row's end |

### 2.3 The Railway Years, 1856 to 1905: the landowners' covenants

The city wrote nothing; each field's seller wrote his own covenant into every deed, so no two grids
meet and every field has its own rule. The company towns (the railway's, Garrow's, the Dock Board's,
the stone company's) built to their own pattern books.

| | |
|---|---|
| Plans built | `terrace_rows`, `tenements`, `field_grid`, `road_frontage`, `grounds`, `villas` |
| Rows (terraces) | frontage **4.5 to 6 m**, depth 18 to 24 m, set back 0 to 1.5 m (a bay window), joined, **2 storeys of 2.9 m**, a back yard and a **4 m back lane**; a row runs the block's whole 74 m |
| Tenements | 3 to 4 storeys of 3.0 m round a court 15 to 20 m across, one entry arch from the street |
| Field grid | the rows above, the grid turned to the field's hedge (the district's `grid_turn`, plus or minus up to 8 degrees from one field to the next), streets ending where the field did |
| Along a road | one lot deep, frontage 8 to 15 m, a yard and an arch behind (Carters' End) |
| Villas | frontage **25 to 40 m**, depth 40 to 60 m, set back 10 to 15 m, 2 storeys of 3.3 m and an attic; a drive and a carriage house; no shops, ever (the Rise's covenant) |
| Mills and works | up to 5 storeys of 4.0 m, a chimney 30 to 40 m |
| Mix | **a shop only on a corner** (the covenants): one corner of a block in four may be a shop or a pub, and a row's end the same |
| Parking | none |
| Trees | none in the streets of rows; villas' gardens 0.5 a lot, and street limes or planes every 15 m on villa roads |

### 2.4 The Works, 1906 to 1925: the first city by-laws, the Flood Rule (1908) and the Quarter Rule (1921)

After the High Water the city wrote rules for the first time, and they were about water and fire.

| | |
|---|---|
| Plans built | `boulevard` (Ditch Walk), `grounds` (the Rest), `camp_rows` (Damhead's camp), `leftover` (Oxgate's sale yard) |
| **The Flood Rule, 1908** | no house's ground floor below the mark of 1906 **outside a levee**: on low ground, a house stands on a plinth or piers up to 1.2 m, or is not built at all (the Wend meadows stay grass) |
| **The Quarter Rule, 1921** | in the Statehouse Quarter nothing may be pulled down or built higher than the Statehouse's cornice: alter inside, never outside |
| By-law streets | no new back-to-back rows: every row needs a back lane; a new street at least 12 m between fronts |
| Public buildings | **3 to 4 storeys**, stone ground floor 4.5 m, brick above 3.8 m, set back 6 m behind railings or steps, on the boulevard and at the edge (the library, the baths, the museum, the TV station's head office) |
| Mix | as before: the by-laws did not touch use |
| Parking | none |
| Trees | **the boulevard: two rows down a 6 m median, every 10 m**; the cemetery's avenues |
| Camp rows | no code (a works camp): board huts 6 by 12 m in ranks 4 m apart |

### 2.5 The Car Lines, 1926 to 1950: the car company's deeds, and the city's lot by-law

The car company sold narrow lots to pay for its lines. Its deed is the first **houses-only rule**:
shops only in the row at each stop.

| | |
|---|---|
| Plans built | `car_line_plots` (Northcar), `villas` (the Limes), `bungalow_plots` (the Plots), `grounds` (the college, the Oval), `road_frontage` (the Promenade, the first Roadsides), `leftover` (the allotments) |
| Car-line lots | frontage **9 m** (the lore's nine-metre lots), depth 30 m, set back **4.5 m** behind a hedge, side gap 2 m, **1 to 2 storeys of 2.8 m**, render or boards; a **1.5 m grass verge with one tree a lot** |
| Shop rows | **only at a stop, every 400 m** up the main road: a row of 6 to 10 brick shops, 2 storeys (ground 4.0 m, a flat over at 3.0 m), on the pavement, a shelter in front |
| Villa roads (the Limes) | frontage 18 to 25 m, set back 8 m, 2 storeys of 3.0 m and an attic, a **3 m verge of limes every 10 m**, roads that bend a little for the look |
| Bungalow plots | frontage 10 m, depth 25 m, set back 3 m, 1 storey of 2.7 m, tin roofs, roads unmade (no kerb, no verge); after **the Little Water of 1947** many raised on block piers 1 m (the Flood Rule enforced late) |
| Mix | houses only, but for the stop's row (the deed); an older corner shop stays (section 5) |
| Corner | a house, unless it is a stop |
| Parking | none required; a shed or a garage at the back of a villa's lot; a car on the street |
| Trees | **one a lot** on car-line verges; limes on villa roads; few in the Plots |

### 2.6 The Motorway Years, 1951 to 1985: the City Zoning Code of 1951 (added here)

**A new date, not in the lore before** (section 8 asks walaby). The city zoned all of its ground by
use: houses, shops, offices, works. A new building must match its zone, so **no new corner shop**, no
flat over a new shop outside the centre, and parking for everything. The lore's "every houses-only
rule since" is this and the car company's deed; the kept licences of Eastfield, the Yards and the
Fairways are older than it.

| | |
|---|---|
| Plans built | `council_estate`, `slab_blocks`, `towers`, `curved_lots`, `loops`, `office_park`, `strip`, `leftover` |
| Estate (1950s) | paired houses on 10 m lots, set back 6 m, 2 storeys of 2.7 m; three-storey walk-ups in short slabs; **round greens, with dead ends and service roads**; shops only in one parade on the main road |
| Slabs | 8 to 14 storeys of 2.8 m in grass, 40 to 60 m apart, a car park to each, a precinct of shops at their feet (or drawn and never built: Kiln Court) |
| Towers | **10 to 20 storeys of 3.8 m (38 to 76 m)** on whole blocks, a plaza in front; a **parking deck** beside (section 6.5) |
| Curved streets (1955 to 1968) | low houses of 1 storey of 2.8 m, frontage **18 to 22 m**, set back 9 m behind lawns to the kerb, a drive and a garage each; streets in long curves (radius 80 to 200 m), a pavement on one side or none |
| Loops and closes (1970s and 1980s) | 2 storeys of 2.7 m, frontage 15 to 18 m, set back 7 m, **a double garage**; one way in from the main road to a loop, **closes (cul-de-sacs) 60 to 120 m long off it, each ending in a turning circle 12 m across**; no shop inside, ever |
| Office park | glass offices of 6 to 12 storeys of 3.8 m, and **retail sheds, each alone in its own car park** along a feeder road |
| Strip | motels, dealers, filling stations and diners one lot deep along a highway, each behind its sign and forecourt |
| Mix | **one use a zone**: shops in parades and precincts only, offices in the centre and the park |
| Parking | a home: 1 space, from 1970 2 (a double garage); a shop: 1 space for 20 m² of floor; an office: 1 for 40 m², in a car park or a deck |
| Corner | nothing special; on a main road, a filling station may take one |
| Trees | young street trees every 20 m on estates and curves; shrubs in car-park islands; the old trees of what was there, kept where the plan could go round them |

## 3. A building keeps the code of the era it was built in

- **The rule.** A square's buildings are built to the code of their square's year (section 4). A
  later code changes nothing that stands; it binds only what is built after it on that square. So a
  street of 1880 rows keeps its corner shops and back lanes inside a city zoned in 1951.
- **What a later time does to an older square** is one of three things, and the neighbourhood's own
  record says which: it leaves it (the square keeps its year), it **rebuilds it** (the square is part
  of a later neighbourhood, as Kiln Court is of Eastfield, the Towers of the Circle), or it **alters
  it within an exemption** (section 5's forms: split into flats, turned to another use, the front
  only). A rebuilt square is a new year and a new code; it may still keep one named older building.
- **Rebuilding is said by the lore, never invented by the fill.** Every rebuilding in Port Accord is a
  neighbourhood of its own in `streets.json` (the Towers, Kiln Court, Under the Trestle, Fenceside,
  Bank Foot, the Fairways, Lakegate Cross). The fill does not tear down a square that no
  neighbourhood says was torn down.

## 4. How the map generator knows a square's era

In three steps, each written into the map so that every machine reads the same (the game chooses
nothing about it; Part 4's rule 6):

1. **District.** The fill builds the squares the growth story says were built: inside the 1905 edge
   in the rail years, out to the 1950 edge in the car lines, out to the ring after (the layout's
   `edges` and `eras`' `reach`). Each built square takes the district whose place in the layout's
   `districts` (with `grid_turn`) it lies nearest, among those of an era that had reached it; a
   village core and a fringe site take their own. It is written in the map's `"districts"`
   (Iteration 185's form), which today covers Stanehollow only.
2. **Neighbourhood.** Within a district, each square goes to one of its neighbourhoods by their
   `side` and `by`:
   - the bearing and the distance of the square from the district's place: `middle` takes the
     inner half of the district's squares, `n`, `ne` ... `nw` the outer squares within 45 degrees of
     that bearing, `all` (the Roadsides) every square that is left;
   - a neighbourhood with `by` ids (roads, waters, gates, landmarks) pulls its squares toward them:
     a square within 300 m of one of its `by` scores over one that is not;
   - ties go to the older neighbourhood (`streets.json` lists them in building order);
   - every neighbourhood gets **at least four squares** (a smaller one is too small to read as a
     place); one that cannot is said by the fill's check, and the side is changed in `streets.json`,
     not the map bent to it (Windows 156 said the same).
   This is written as `"neighbourhoods"` in the map, **the same shape as `"districts"`** (an origin,
   a legend of letters to ids, rows), so a tool or the game reads either the same way.
3. **Year.** Each square's year is inside its neighbourhood's `built` years: the earliest at the
   squares nearest what the neighbourhood began from (its `by`, else the district's place), the
   latest at its far edge, so a neighbourhood grows outward as Port Accord did. Written as `"built"` in
   the map, one year a square (a list of rows of numbers, as `"heights"` is). **The year chooses
   the code** by the eras' years.

Checks (in the fill's `--growth`, beside Windows 57's G7 to G16): **C1** every built square inside
the ring has a district, a neighbourhood and a year; **C2** each year is within its neighbourhood's
`built`, and each neighbourhood holds four squares or more; **C3** a square's year is never earlier
than its district's era began, nor than the growth edge it lies outside (a square past the 1950
edge is not of 1930); G10 (age steps down outwards) then reads the years, not only the districts.

## 5. Where older buildings survive, how often, and in what form

### 5.1 Why an old building stands under a newer rule: five reasons, each dated

| Reason | Since | What it keeps | Where |
|---|---|---|---|
| **The landowners' covenants** and the kept licence | 1856 | a corner shop or a row-end pub older than the houses-only rules, **while it never shuts for a year** | Eastfield, the Yards, the Circle (the Surveyor's Chain), the Fairways (the Nineteenth), the villages' pubs |
| **The Flood Rule** | 1908 | green ground below the 1906 mark outside a levee; old houses there raised or left | the Wend meadows, the Plots on piers, the Old Infirmary's steps |
| **The Quarter Rule** | 1921 | the Statehouse Quarter whole, altered only inside | the Quarter: the Clerks' Rows split into flats |
| **The car company's deed**, then **the City Zoning Code** | 1926, 1951 | (the rules that make the shops above exceptions) | everywhere built after them |
| **The list** | 1962 | a building by name, never pulled down, its outside unaltered | 10 named in `streets.json`: two quarters of the Fronts, the Glass Arcade, the Old Infirmary, Garrow House, Pennow Chapel, the brickworks' chimney... |
| **A deed, a will or a charter** | any | open ground nobody may build on | the Widow's Field ("for as long as a cow is kept on it"), the Loop, the greens |

### 5.2 The forms a survival takes (the ten `survivals` of `streets.json`, and what each looks like)

| Form | On the ground | Allowed modifications |
|---|---|---|
| `as_built` | the old building as it was, under its own code | paint, signs, a new door |
| `listed` | the same, a small plaque by the door | **none outside**; repairs in kind |
| `kept_licence` | a shop or a pub on a corner, or alone, among houses or slabs | its sign and shopfront may change; **its use may not** (if it shuts, it is a house: a third of Garrow's row-end shops are, and the fill shows them as houses with a blocked shop window) |
| `split_into_flats` | a big house or a terrace: several bells and letter boxes at the door, **a fire stair on the back**, bins in the front garden, a car where the lawn was | the fire stair, extra doors, a dormer, the garden paved |
| `converted` | the old shell with a new use: **a mill turned to apartments** (Garrow's No. 2: balconies cut into the brick, a car park where the yard was), the car barn as a market, a barn as a hall, the smithy as a house | new windows and doors in the old walls; the outside's shape kept |
| `front_only` | an old front standing at a new building's foot (the Corn Exchange's at a tower) | only the front stays; everything behind is the new code's |
| `left_green` | a park, a green, meadows | paths, benches, a shelter; no building |
| `built_over` | gone, but the new streets keep its shape: **the Fairways' loops follow the golf course's fairways**, the Trestle Market's aisles the Rents' streets | (the new neighbourhood is built to its own code on the old shape) |
| `boarded` | standing empty, windows boarded, a fence (Garrow's No. 1, the bonded warehouse) | none: it waits |
| `name_only` | a sign, a street name (the Lake Inn's sign on a pole in the mall's car park) | none |

### 5.3 How often

**Every named survival is placed, once.** `streets.json` names 68: each goes on a square of its own
neighbourhood (a whole square for a building of a square's size, else one lot of a square built to
the neighbourhood's code), on the side its `what` says ("at the end of the first row", "in the
middle of a car park", "between two towers"). These are the landmarks of the fixtures walaby asked
for, each with its reason in the lore.

**Unnamed survivals fill in round them**, at these rates (the defaults in `survival.json`; a mod
changes the numbers):

| Under a later code, in a neighbourhood of | What survives, unnamed | How often |
|---|---|---|
| rows and field grids (rail), now inside the 1951 zones | a corner shop or a row-end pub, kept licence | **one corner in four** (the covenants allowed one a block), of which a third are houses again |
| car-line lots, villas and estates built on farmland (their `tore_down` names farms or fields) | a farmhouse older than the street, turned to the old track's angle, with its big trees | **one square in twelve** |
| villa roads (the Limes, the Rise) | the villa split into flats | **six in ten** villas (the Limes: "the villas"; the Rise: nine of the big houses) |
| car-line lots filled late (Ground End's "bungalows of the 1950s in the gaps") | a lot built to the next era's code (a later house in an older street: the other way round) | **one lot in six** |
| loops, curves and office parks over older ground | the older thing's shape (`built_over`), and one building of it kept for a new use | **always** where the lore names what was torn down; one such building a neighbourhood |
| slabs over cleared rows (Kiln Court) | the cleared street's corner shop, alone on the grass; a chimney | the lore's named ones only (they are the point: rare) |
| the towns and villages swallowed (Pennow, Coldacre, Sallet) | the village whole: its green, its pub, its chapel, at its own angles | **all of it** (a village core is a district of its own squares: Part 4) |
| works and mills (rail) | boarded half, converted a quarter, working a quarter | the Yards' `wear` and these shares |

**Never**: a survival that breaks the Flood Rule without a reason (an old house below the mark
stands on piers or is boarded), a listed building rebuilt, a kept licence on a street built after
1951 with no older building there to have kept it.

## 6. What walaby and a playtester asked for on the 2026-12-07 evening call

| Asked | Where it comes from | The code field or fill rule | The check that fails without it |
|---|---|---|---|
| **Not nine big stores in a row** | big boxes are the office park's alone ("each alone in its own car park"); everywhere else shops are parades of small fronts | `fill.json` `"most_in_a_row"`: a block kind may not stand on more than N squares in a row along one street (big stores 1, a parade 2, offices 3, houses no limit), and `"least_apart"` (two retail sheds at least 200 m apart unless in one office park) | **C4**: no run of more than `most_in_a_row` squares of one kind along a street |
| **Four parks side by side made one, no road through it** | a park, a cemetery, playing fields, a college's grounds are one parcel | squares of a `"joins_as_one"` kind side by side join into a **parcel**: the map lists the edges between them as `"joins"`, the game draws no street along a joined edge, and the park is drawn across all its squares | **C5**: no street along an edge between two squares of one parcel; no park parcel of four squares split |
| **Paths that curve as people walk** | the desire line: a path goes where people walked, from gate to gate | in a park or a green, gates where a pavement or a crossing meets its edge; each path joins two gates on a gentle curve round the trees (bend 10 to 25 degrees over 50 m), with a worn earth shortcut across one corner in three; `fill.json` `"paths"` | **C6**: in a park parcel, no path is a straight line from edge to edge, and every gate has a path |
| **More trees** | every code's `trees` | street trees every 10 to 20 m where the code has them (above); a car-line lot one a lot; villas' gardens; a park one tree to 150 m² of grass; estates young trees. The city's mean: **a tree every 15 m of residential street** | **C7**: trees counted along the residential streets of each district against its code, within 20% |
| **Downtown flats of 2 to 4 storeys** | the Plat's leases: a dwelling over every shop | the Plat's code: 3 to 5 storey fronts, shop below and 2 to 4 floors of flats over, on the pavement; one block (`flats_over_shops`) of fronts one lot wide each | **C8**: in the Circle, a square of fronts has 2 to 4 floors of homes over its shops (the block's own numbers) |
| **Parking structures** | the slump of 1974 made one block of the Circle a car deck; the 1951 code's parking for towers | the 1951 code's `parking`; a **car deck** block: 4 to 6 levels, ramps a car can drive up (and off the top, a toybox's own), beside every tower block, two in the Circle | C8 counts the decks too: every towers square within 200 m of one |
| **Houses at a believable scale against the towers** | the codes' storeys | houses 2.6 to 3.0 m a storey, 1 to 2 storeys and a roof: **6 to 9 m to the ridge**; towers 38 to 76 m. Today's blocks measure: houses 5.5 to 8.5 m on 10 by 9 m footprints, towers 34 to 62 m. The towers are a touch low against the lore's ten to twenty floors; the houses are right by the numbers, so what looked wrong is asked (section 8) | **C9**: every building a generator writes is within its code's storeys times storey height, plus roof |
| **Curving 70s and 80s subdivisions, loops and cul-de-sacs** | Lakegate Park (1955 to 1968, curves) and the Fairways (1973 to 1979, loops over the golf course) | the 1951 code's `curved_lots` and `loops`: a tract is a parcel with its own streets written as ways (the map's "ways" may lie anywhere), one way in, closes ending in turning circles; houses stood along them | **C10**: a loops tract has one way in from a main road, at least three closes, and no square street inside it |
| **Houses out in the country** | the Roadsides (1930 to 1986) and their farmhouses down tracks | `road_frontage` past the ring: one lot deep along the old roads, a house every 60 to 150 m, a farmstead every 600 to 1,200 m set back down a track | G16 (80% of building past the ring within 250 m of a radial) and **C11**: along each radial past the ring, houses at least every 300 m for its first 1.5 km |
| **Civic buildings: a library, schools, a TV station** | `streets.json`'s 61 civic places, each with a year: 14 schools, 4 libraries, Moot Television on Ditch Walk, the baths, the museum, halls, markets | each civic place goes on its neighbourhood's squares, in its year's code (a school of 1879 is a board school of brick; of 1975, a low flat-roofed one); a school takes a whole square with its playground | **C12**: every civic place of `streets.json` stands once on its neighbourhood's squares |

## 7. The codes as data

```
mods/base/codes/
  README.md            the form, below
  towns.json           one file an era, named by the era's id in the lore
  plat.json
  rail.json
  works.json
  streetcar.json
  motorway.json
  survival.json        the survival forms' looks and the rates of section 5.3
  fill.json            city-wide rules for the fill: repetition, parcels, paths, trees
```

**An era's code**, e.g. `rail.json` (shortened):

```json
{
  "_about": "The Railway Years' code: the landowners' covenants (docs/building_codes.md, 2.3).",
  "era": "rail",
  "name": "the landowners' covenants",
  "rules": [ { "id": "covenant_corner_shop", "since": 1856, "what": "a shop only on a corner" } ],
  "storey": { "home": 2.9, "shop_ground": 4.0, "office": 3.6, "works": 4.0, "roof": [1.5, 3.0] },
  "mix": "corner",
  "corner": { "may": ["shop", "pub", "chapel"], "share": 0.25 },
  "parking": { "per_home": 0, "per_100m2_shop": 0, "per_100m2_office": 0, "how": "street" },
  "trees": { "street_every": 0, "per_lot": 0.0, "kinds": ["base:plane"] },
  "plans": {
    "terrace_rows": { "frontage": [4.5, 6.0], "depth": [18, 24], "setback": [0, 1.5], "side_gap": 0,
                      "storeys": [2, 2], "back_lane": 4.0, "row_end": ["shop", "pub"] },
    "tenements":    { "court": [15, 20], "storeys": [3, 4], "setback": [0, 0] },
    "villas":       { "frontage": [25, 40], "depth": [40, 60], "setback": [10, 15], "side_gap": [6, 12],
                      "storeys": [2, 2], "attic": true, "trees": { "street_every": 15, "per_lot": 0.5 } }
  },
  "neighbourhoods": { "lake_road_rise": { "villas": { "frontage": [40, 60] } } }
}
```

- `mix` is one of `free` (towns), `over_shop` (plat: a dwelling over every shop), `corner` (rail),
  `stops` (streetcar: shops only in rows at stops), `zoned` (motorway: one use a zone).
- A plan's numbers are ranges `[least, most]`; the generator draws inside them from the square's
  seed, so every machine draws the same. A plan's own `trees` or `parking` wins over the era's.
- `neighbourhoods` lets one neighbourhood differ from its era's plan (the Rise's bigger grounds)
  without a new plan.
- **`survival.json`**: for each of the ten forms, its look (`adds`: `fire_stair`, `bells`,
  `boarded_windows`, `plaque`, `blocked_shopfront`...) and what may change; and `rates`, the table of
  5.3 as rows `{ "under": "motorway", "plans": ["car_line_plots", ...], "keeps": "farmhouse",
  "share": 0.083, "per": "square" }`.
- **`fill.json`**: `most_in_a_row` (kind to number), `least_apart`, `joins_as_one` (the block kinds
  that join into one parcel: park, cemetery, playing fields, grounds, allotments, a tract), `paths`
  (bend, shortcut share), `trees` (the city's targets of C7).
- **Who reads them.** The map's tools, at the time they are run: `tools/make_region.py`'s fill (which
  code a square is built to, which block, the joins and the survivals), and the lot generators
  (section 9) that write the block files of each plan from its code. The game reads none of it at
  run time; it reads the map and the blocks they write, as it does today. A modder changes a number
  in a code and runs `python tools/make_map.py`, as for every block a generator writes now. Read by
  the game later, perhaps: a code's `name` and `rules` for a sign, a plaque or the radio.
- **In a mod**: a file `mods/mine/codes/rail.json` with `"id": "base:rail"` replaces the era's code
  whole; a file with `"adds": true` and `"era": "rail"` changes only the keys it has (the lore's form).
  A mod with a new era adds a code for it.

## 8. What is left for walaby to choose (each with the default taken if he says nothing)

1. **The City Zoning Code of 1951** is a new date in the lore: the "houses-only rule" that the
   kept licences are older than. *Default: it stands, and goes into `city.json`'s lore with the
   first builder item.*
2. **The rates of 5.3** (one corner in four a shop, one square in twelve an old farmhouse, six villas
   in ten split into flats). *Default: as written; they are numbers in `survival.json`.*
3. **What looked wrong in the houses' scale** against the towers on the call: by the numbers today's
   houses are a believable size and the towers a little low. Was it the houses' size, the lots'
   spacing (eight houses to a block), the towers looking short, or the streets too wide for small
   houses? *Default: towers raised to the lore's 10 to 20 floors (38 to 76 m), houses kept, and C9
   holds both; pictures of a house beside a tower before and after.*
4. **Car decks you can drive up and off the top.** *Default: yes, ramps a car can climb, open at
   the top; it is a toybox.*
5. **Codes read by the map's tools only, not by the game at run time.** *Default: yes, as the map
   is today; a mod changes a code and runs `python tools/make_map.py`.*

## 9. The builder items, in order (for Claudia to queue)

Each is one block or one generator change. The PC's unless marked; the fill's own three pushes
(Windows 57, step 7) take the codes in where marked.

1. **[bea] The codes as data.** `mods/base/codes/` (the six era files, `survival.json`, `fill.json`,
   `README.md`) from sections 2, 5 and 7, and `tools/check_codes.py`: every plan of `streets.json`
   has measures in its era's code; every range fits a 74 m block (a row of lots, setbacks and back
   lane inside it); every survival form and rate refers to a real plan and era; `CODES: PASS`, with
   `--break`, in `tools/sweep.json`. The 1951 date into the lore (`city.json`, `city.md`). Nothing
   reads the codes yet.
2. **[bea] Neighbourhoods and years in the map** (`tools/make_region.py`): section 4's three steps
   over the squares the fill will build, written as `"districts"` for every one of them,
   `"neighbourhoods"` and `"built"`; C1 to C3 in `--growth`, each shown to fail. No block moves.
3. **[Mac] A street left out between two squares of one parcel.** The map's `"joins"` (a list of
   `[i, j, "e" | "s"]`: the edge east or south of square `[i, j]`): no street, kerb or pavement
   drawn along it, traffic and people routed round, the ground and the two blocks' pieces meet
   across it. A check that a joined pair has no street between them and a person walks across, on
   host and guest. (`core/city.gd`, `core/ways.gd`, the route finder.)
4. **[Mac] A way that ends**: a close (cul-de-sac), a way whose last place joins nothing, ending in
   a turning circle 12 m across; traffic turns in it and leaves, people walk it. (Possibly already
   true: the item first finds out, and is done at once if so.)
5. **[bea] The lot generator, first plan: rows** (`tools/make_lots.py`): reads a code and writes
   block files of `terrace_rows` for the rail code (three variants: plain, with a corner shop, with
   a row-end pub; back lanes; grids turned by the block's turn), every number from the code; C9 for
   its buildings. The existing `terrace.json` stays until the fill uses the new ones.
6. **[bea] The lot generator: car-line lots and the stop's shop row** (streetcar code): 9 m lots,
   hedges, a tree a lot, a shop row block with flats over and a shelter.
7. **[bea] The lot generator: villas, and villas split into flats** (rail and streetcar codes): the
   split form with its fire stair, bells and paved garden (survival.json's look).
8. **[bea] Block: flats over shops, the Plat's fronts** (a scene, `mods/base/blocks/plat_fronts.tscn`):
   3 to 5 storeys, an arcade on the Circle side, one front wide each, shops you walk into below and
   2 to 4 floors of flats over; models from `art/`. C8.
9. **[bea] Block: the car deck** (`car_deck.tscn`): 5 levels, ramps a car climbs, open roof, solids,
   a stair a person climbs; beside the towers.
10. **[bea] Block: the corner shop that kept its licence**, two forms: on a row's corner (data, from
    item 5) and alone on grass (Dunmore's, a scene with its walls exposed where the row was), with a
    kept-licence sign and a shopkeeper's counter marker for item 234.
11. **[bea] Joined parks with paths that curve** (`tools/make_park.py`): a park parcel of any shape
    of squares drawn as one, gates where pavements meet it, desire-line paths and a worn shortcut,
    trees at the code's rate; the Widow's Field (four squares) first. C5, C6. After item 3.
12. **[bea] The tract generator: curves and loops** (`tools/make_tract.py`): a parcel's own streets
    written as ways (one in, a loop, closes), houses stood along them to the 1951 code's
    `curved_lots` or `loops`, written as block files one a square; the Fairways first, its loops on
    the old golf course's line and the Nineteenth clubhouse kept. C10. After items 3 and 4.
13. **[bea] Civic blocks, one item each**: the library of the Works years (Central Library, Ditch
    Walk); the TV station (Moot Television, the car company's head office with a mast on its roof);
    a school for each era's look (a board school of the rail years, a car-line school, a low 1950s
    to 70s school; `school.json` today is one look). Each with a way in, as the police station.
14. **[bea] The fill takes the codes in** (Windows 57 step 7, its three pushes as queued): the block
    for each square from its code and plan, the named survivals once each (C12 and section 5.3's
    rates), `most_in_a_row` (C4), the parcels' joins, the trees (C7), houses in the country past the
    ring (C11). Step 7 waits for items 1, 2 and 5 at least; the rest join as they land.

Already queued and unchanged by this: the blocks of Windows 57's Part 9 step 8 (cemetery, allotments,
sidings, gasworks, sewage works, landfill, barracks, market under the trestle, mall, car dealer,
motel, slab block, mill with chimney, college hall). The mill turned to apartments (Garrow's No. 2)
is a converted form of the "mill with chimney" block: a second variant of that item, not a new one.

## Against the bar

The bar's cities read as lived in because their districts differ at a glance. None of them shows
why an old building stands among new ones; their corner shops and odd old houses are set dressing.
This gives each such building a dated reason that a player can find (a plaque, a sign, a story) and
keeps the variety from being a dice roll. On paper only: nothing here is on the map until items 1,
2, 5 and 14 have landed, and until then Port Accord's blocks are today's handful, repeated.
