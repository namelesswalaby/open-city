# `stanehollow_old_hole_halt` — Old Hole Halt (Converted Quarry Loading Siding)

**Town**: Stanehollow (The Old Hole, pit-level siding)  
**Round**: Standing List Round 20 (3/4)  
**Canonical lore**: `mods/base/lore/city.md:665-671` — *"The first pit was worked out by 1950. A motor club took a lease on the floor of it for almost nothing and graded a track... Survives (turned to another use): the loading siding, as Old Hole Halt. A halt for the men who still work the quarry."*

## Already there

Checked `art/data/` (`stanehollow_` and `stone_`), `mods/base/lore/city.md` (Stanehollow), and `docs/towns/` (no `stanehollow.md` yet):

- **Existing Stanehollow / stone models (32)**: `stanehollow_bakehouse`, `stanehollow_borg_forge`, `stanehollow_crusher_house`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_institute`, `stanehollow_lime_kiln`, `stanehollow_mason_shed`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_race_pit`, `stanehollow_schoolhouse`, `stanehollow_stone_sawmill`, `stanehollow_store` (held), `stanehollow_tea_hut`, `stanehollow_village_hall`, `stanehollow_weighbridge`, `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
- **Distinct from `stanehollow_depot`**: `stanehollow_depot` (`21.0 × 11.77 × 7.67 m`) is the 1868 full passenger station at the top of Station Street with a ticket office, slate canopy, and jib crane. `stanehollow_old_hole_halt` is the separate, unstaffed pit-level quarrymen's halt converted from the old stone-loading siding down by the Old Hole.

## Why it exists

Gives the Old Hole workings and the branch siding its named canonical landmark: a tough, unadorned limestone-and-corrugated-tin single-platform halt where quarrymen board work trains and race-day spectators arrive from the siding.

## Size & siting

- **Overall footprint**: ~`20.0 × 5.4 × 4.75 m` (`x = -10.20 .. +9.80 m`, `z = -2.85 .. +2.48 m`, `y = 0.00 .. 4.75 m`).
- **Orientation**: `+Z` is the trackside boarding face (overhanging dressed-limestone coping and `0.55 m` safety-yellow tactile edge band); `-Z` is the quarry-road / Old Hole approach side.
- **Platform deck**: `16.80 × 3.60 m` (`x = -8.40 .. +8.40 m`, `z = -1.20 .. +2.40 m`) at `y = 0.96 m` boarding height, leaving `1.40 m` unobstructed boarding walkway in front of the waiting shelter.

## Access, doors & stairs

- **Rear accessible ramp (`-Z`, `1:12`)**: `1.50 m` clear width running parallel along the `-Z` rear retaining wall from an east ground apron (`x = +8.40 .. +9.80 m`, `y = 0.00 m`) up `11.52 m` (`x = +8.40` to `-3.12 m`) to the `y = 0.96 m` upper landing (`x = -5.20 .. -3.12 m`), turning directly onto the platform next to the shelter. Flanked by a stone parapet wall and continuous dark-iron handrails (`0.90 m` above ramp/landing).
- **West quarry-stone stair (`-X`)**: `2.20 m` wide (`z = -1.00 .. +1.20 m`, well clear of track edge), 6 stone steps (`0.16 m` rise × `0.30 m` tread, `x = -10.20 .. -8.40 m`) with stone cheek walls and bilateral dark-iron handrails (`0.90 m` above nosings).
- **Waiting shelter (`x = -2.80 .. +3.60 m`)**: Three-sided timber-and-corrugated-tin shelter completely open along its `+Z` trackside front (`6.04 m` wide × `2.55 m` clear height) with glazed end sidelights to spot approaching trains, slatted oak bench (`y = 1.42 m`), ceiling bulkhead lamp, and timber notice case.
- **Tool/lamp lockup (`x = +4.60 .. +7.00 m`)**: Closed plank-door corrugated-tin lamp & quarry-tool crib beside two leftover dressed-limestone loading blocks on oak skids (a physical trace of the former stone-loading siding).

## Signs (blank `sign_panel`)

- **Free-standing railway halt running-in board**: `2.40 × 0.66 m` blank `sign_panel` in a dark-iron & cream frame on twin iron posts (`x = -7.88 .. -5.32 m`, `y = 2.35 .. 3.01 m`, double-sided `+Z`/`-Z` faces, clear of the ramp landing).
- **Shelter fascia nameboard**: `3.60 × 0.42 m` blank `sign_panel` on the overhanging `+Z` shelter roof fascia (`x = -1.40 .. +2.20 m`, `y = 3.68 .. 4.10 m`).
- **Interior timetable / shift notice board**: `1.20 × 0.85 m` blank `sign_panel` inside the shelter back wall.

## Parts & materials

- **Two parts**: `stanehollow_old_hole_halt` (visible mesh) + `solid-colonly` (platform deck, sloped ramp collision steps/slab, west stair steps, shelter walls/posts, lockup, fences).
- **Role palette**: `stone` (coursed quarry limestone platform & ramp wall), `stone_dressed` (overhanging coping slabs & stacked quarry blocks), `flags` (worn limestone platform paving), `tactile_yellow` (PROWAG safety-yellow track edge strip), `tin` / `tin_rib` (corrugated galvanized-tin shelter & lockup), `timber` / `timber_dark` (heavy posts, rafters, oak bench, plank door, skids), `iron` (fence, handrails, lamp standards, sign posts, knee brackets), `cream` (sign frame trim), `glass` (shelter end lookout windows), `lamp` (three gooseneck platform lamps & shelter ceiling lamp), `sign_panel` (blank nameboards & timetable case).
