# Gemini's audit: every route a player or a person walks or drives

*Written by Claude on the Windows PC, 2026-12-19, for Gemini in Antigravity on Sherry. walaby starts it when your usage resets.* This comes before everything else in your packs.

## Why, in walaby's words

walaby, 2026-12-19, at the new ramps of the east end: "how many fuckin times have I said we need to fix the way the ramps connect cuz the angles and the terrain are all fucked up and we're still building them that way?" Then: "the lengths of these ramps is fucking incredible". And: "like what did we research mutcd for". And of this audit: **every single piece of pavement, asphalt, street, road, highway, sidewalk, bike path, bike lane, greenway, walking path, elephant path, dirt path, gravel path, chip road, or any other route used by the players or npcs**, to be **110% thorough**, using **the MUTCD**, **free satellite imagery or aerial photos** and **street views** for references.

You also told walaby that an interchange should be **built as one unit**. That is part of this job (deliverable 3).

What is already known, so you do not spend time finding it again (read these first):
- `NOW.md` item 660: every ramp the map tool makes (`tools/make_region.py`, `interchange()`) leaves or joins the motorway's middle line at `RAMP_LEAVES` 12 degrees, with no deceleration or acceleration lane. The two new east-end ramps (Windows 530) join at 25 degrees. Real exits diverge at 2 to 5 degrees. Diamond ramp tops are 240 m each side of the bridge (480 m apart); MoDOT uses 800 ft (244 m) between termini. The ground under ramps and roundabouts is not graded to them.
- `NOW.md` item 638 and Windows 518 to 522 in `DEVLOG.md`: ramps that end in the grass, dark junction wedges, mended one place at a time. `tools/ramp_ends.gd` still finds gaps on 58 ramps.
- `CONTRIBUTING.md`, "Plan construction before modeling": the references the project already requires. Nobody has turned them into checks.

## The rules (the same as your diagnosis pack, and three more)

1. **You write only inside `staging/gemini/audit_routes/`.** Never `core/`, `mods/`, `tools/`, `art/`, `NOW.md`, `CLAUDE.md` or the DEVLOG. A fix is described, or given as a diff in your file, never applied. Commit only your own files, pull with a rebase first.
2. **Run Godot only headless**, except for pictures (rule 7), in a clone or worktree of your own, each run with a time limit. Never stop a Godot you did not start. Import once after each pull that brings new models.
3. **Every finding is measured, or it says "not measured".** A number from the game comes with the command and the output line. A number from the real world comes with its source (rule 8). A number you could not get is written "not measured", never estimated and presented as found.
4. **Claim before you start**: a line in `staging/gemini/claims.md` (`audit_routes · <part> · started <time from the clock>`).
5. **Do not stop to ask.** Where something is not decided, write what you assumed and go on.
6. **Nothing is sampled.** Every route of every kind is listed and judged. "I checked a few and the rest are similar" is not allowed. A route you could not check is listed as **not checked**, with why.
7. **Pictures**: take them with `tools/shots.gd` (`-- --host --shots --map=base:region --views=<your json>`, one view a line: `from`, `at`, `hour`), windowed, only when no other Godot is running on the machine (check first), and save them in `staging/gemini/audit_routes/pictures/`. A picture shows the game alone. Your machine draws with Metal; say so on anything about how it looks.
8. **Real-world references are for measuring and comparing only.** Nothing from them goes into the game: no picture, no name, no logo, no traced shape. Cite each one: the source, its URL, the date of the imagery, the place (latitude and longitude, or the road and the nearest crossroad), and what you measured there. Do not save other people's pictures into the repository; link to them.

## The references

Standards (use the newest edition you can read for free, and say which):
- **MUTCD, 11th edition** (FHWA, https://mutcd.fhwa.dot.gov/): Part 2 (signs: guide signs for exits, regulatory, warning), Part 3 (markings: lane lines, edge lines, gores, crosswalks, roundabout markings), Part 4 (signals), Part 6 (work-zone and closure devices: barricades, tapers; the east end's closure), Part 8 (railroad and light-rail crossings), Part 9 (bicycle facilities). Cite section, table or figure.
- **Geometry, which the MUTCD does not cover**: the AASHTO Green Book is not free, so use the state manuals that carry its numbers: **the Indiana Design Manual (INDOT)** first, then TxDOT's Roadway Design Manual, MoDOT's Engineering Policy Guide, Caltrans' Highway Design Manual. Ramp terminals (divergence angle, taper and parallel types, deceleration and acceleration lengths), ramp lengths and grades, diamond termini spacing, curve radii, lane and shoulder widths, vertical clearance, sight distance.
- **Roundabouts**: the NCHRP *Guide for Roundabouts* (https://www.nationalacademies.org/publications/27069): inscribed circle, circulatory roadway width, entry and exit radii, splitter islands, the design vehicle's swept path, rear wheels included.
- **Sidewalks, crossings, curb ramps, paths**: the US Access Board's public right-of-way guidelines (PROWAG, https://www.access-board.gov/prowag/technical.html): clear width, cross slope, running slope, curb ramps, detectable warnings, crossings.
- **Bike lanes, shared-use paths, greenways**: MUTCD Part 9, and FHWA's free bicycle and shared-use path guidance; say which.

Imagery (free; check each one's current terms yourself and say what they are):
- **IndianaMap / Indiana's statewide orthoimagery** (https://www.in.gov/gis/geoinsights/imagery; downloads at the Indiana Spatial Data Portal, https://gis.iu.edu/s/isdp, and https://registry.opendata.aws/in-imagery/). Stated free to use; very high resolution.
- **USDA NAIP aerial imagery** (https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer; USGS National Map downloader). Public domain, attribution asked.
- **Mapillary** street-level pictures (https://www.mapillary.com): CC BY-SA 4.0; credit the photographer of any frame you cite.
- **Google Maps satellite and Street View**: to look and measure from in a browser only. Link to the place; save nothing.

Real places to compare against: the game is the American Midwest (Indiana and Michigan). walaby's own examples: **Carmel's Keystone Parkway** (roundabout interchanges, rebuilt 2009 to 2010), **US 31 through Hamilton County**, figure-8 interchanges "spread all over" **Terre Haute**, a conventional diamond on an Indiana interstate, Battle Creek and Terre Haute for town streets (`docs/towns/oxgate.md`). For each kind of route, measure **at least three real examples**, and give their numbers beside the standard's and the game's.

## What counts as a route (all of them)

Find every one from the repository, not from memory. Where each lives (check that these are all; if you find another, add it):
- **The map's ways**: `mods/base/maps/region.json` `ways` (today 155: 3 motorway, 60 ramp, 70 country, 14 avenue, 6 main_street, 2 dirt_track, and the two `roundabout_*`), written by `tools/make_region.py` from `art/map/layout.json`. Their looks: `mods/base/ways/ways_look.json`. How the game draws them: `core/ways.gd`.
- **Junctions**: every meeting of ways (their records: `tools/junction_shape.gd`; `tools/check_section.py` R2 judges about 1,100), slips, roundabouts, the Circle downtown, level crossings of the metro and the railroad lines (`lines` in `region.json`).
- **Bridges and decks**: every way on a deck, its piers, rails and clearances.
- **The streets inside the 100 m squares**: `core/square.gd` and the districts (`mods/base/districts/`), with their pavements, kerbs and crossings (`tools/check_streets.py`, `tools/kerbs.gd`, `tools/kerb_walk.gd`, `tools/pave_walk.gd`).
- **Towns built by generators**: Oxgate (`tools/make_oxgate_*.py`, `art/map/plan_oxgate*.svg`), Stanehollow, the mill village, Damhead, the Branches (`tools/branches_walks.py`), their streets, alleys, driveways, parking lots and aisles, walks from porches and garages.
- **Block scenes**: `mods/base/blocks/*.tscn` and the data blocks, every drivable or walkable surface in them: forecourts, drive-throughs, loading courts, ramps, stairs, decks of parking structures (Walaby's Road Stop, Gully's, the Branches' P1 and P2, the police station).
- **Paths for people**: the walking network the people use (`tools/foot_ways.gd`, `tools/home_walk.py`, `tools/bank_walk.gd`, `walknet` in `tools/sweep.json`), the Branches' trail and riverwalk, Damhead's promenade, the forest's cut paths, any desire line ("elephant path") people or players already wear.
- **Dirt, gravel and chip**: the dirt track at the Old Pit, Stanehollow's chip streets (`street_chips`), farm tracks, the quarry's haul roads.
- **Bike lanes and paths, greenways**: list any that exist; if none, say so, and say where the standards and the real places would have them.
- **Anything else a person or a car moves along**: ferry landings and their ramps, the metro's platforms and stairs, the jetties.

## How to work (in this order)

1. **Count everything first.** Write `staging/gemini/audit_routes/inventory.md`: every route by kind and by section of `tools/map_sections.json`, with its source file and its number in the data. The counts must add up to the data's own totals; say how you counted.
2. **Run what already exists**, at the newest commit, and record every line that fails: `python tools/check_ways.py`, `python tools/check_ways_look.py`, `python tools/check_streets.py`, `python tools/check_section.py <section>` for each section, `tools/ramp_ends.gd`, `tools/junction_shape.gd`, the walking and kerb checks above (their arguments are in `tools/sweep.json`). These say what the game already knows is wrong.
3. **Judge each route against the references**, kind by kind, in this order: motorways, ramps and interchanges; roundabouts; country roads and their junctions; avenues and main streets; the squares' streets; sidewalks, curbs and crossings; parking lots, aisles and driveways; paths, trails and greenways; dirt, gravel and chip; bridges and decks; railroad and metro crossings; everything else. For each, measure in the data and in the game (angle, length, width, radius, grade, cross slope, clearance, sight line, the land beside and under it), and put the number beside the standard's and beside the real examples'.
4. **Look at it**: pictures from a driver's and a walker's eye and from above, by day, of every interchange and roundabout, and of every finding marked "blocks" or "looks wrong", at least.

## What you hand back

1. `staging/gemini/audit_routes/README.md`: the totals, the coverage table (each kind: how many exist, how many judged, how many with findings, how many not checked and why), and the ten worst findings first.
2. **One file a section** of `tools/map_sections.json` (`<section>.md`), and `blocks.md` for the block scenes, `people_paths.md` for the walking network. Each finding:
   - an id (`<section>-NN`), the place (x, z), the route's name and kind, and its source file and line;
   - **what is wrong**, with the game's number and the required number;
   - **the reference**: document, edition, section, table or figure, URL;
   - **the real examples**: place, imagery source and date, the measured number;
   - **how bad**: `blocks` (a car or a person cannot use it, or is hurt), `wrong` (works, and anyone who drives would see it is wrong), `minor`;
   - **how sure**: `measured`, `likely` or `a guess`;
   - **the fix**, in words (or a diff), and whether it is one place or the generator (most will be the generator: say which function);
   - the picture, if one was taken.
3. **`units.md`: the units to build from**, as you proposed to walaby. For each, one drawing (SVG) and a table of every dimension with its reference, ready for a builder to turn into one generator function: a **standard diamond interchange**; a **roundabout ("figure-8" or "dogbone") interchange**, as Indiana builds them; a **single-lane roundabout**; an **exit ramp terminal** and an **entrance ramp terminal** (taper and parallel types); a **closed motorway end** (the east end's case: one exit and one entrance kept); a **signalized four-way** and a **stop-controlled country crossroads**; a **marked mid-block crossing with curb ramps**; a **driveway and parking-lot entrance**; a **shared-use path crossing a road**. Say for each which of the game's places should be rebuilt to it.
4. At the end of each file: **what you did not check**, and why.

Write "AUDIT DONE" at the top of `claims.md` when the README is pushed, then go back to your packs. If your usage runs out first, push what you have with "AUDIT PART n of m, stopped at <section>" at the top of the README, so the next session picks up there.
