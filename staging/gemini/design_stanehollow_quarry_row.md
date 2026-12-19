# `stanehollow_quarry_row` — 1862 Station Street Quarrymen's Stone Row

**Town**: Stanehollow (Station Street, north street up to the depot)  
**Round**: Standing List Round 21 (3/4)  
**Canonical lore**: `mods/base/lore/city.md:656-660` — *"Station Street (1856 to 1880; the Stanehollow Stone Company, the Merrocks'; rows). When the branch came Ancel Merrock's company built rows for the men it brought in, on the street up to the station. They are the only houses in Stanehollow that match... Survives (as it was built): the rows. Sold to their tenants in 1934 when the company cut its men by half."*

## Already there

Checked `art/data/stanehollow_*.json` (20 models) and `art/data/stone_*.json` (13 models), plus `mods/base/lore/city.md`:

- **Existing Stanehollow / stone models (33)**: `stanehollow_bakehouse`, `stanehollow_borg_forge`, `stanehollow_crusher_house`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_institute`, `stanehollow_lime_kiln`, `stanehollow_mason_shed`, `stanehollow_merrock_house`, `stanehollow_old_hole_halt`, `stanehollow_post_office`, `stanehollow_race_pit`, `stanehollow_schoolhouse`, `stanehollow_stone_sawmill`, `stanehollow_store` (held), `stanehollow_tea_hut`, `stanehollow_village_hall`, `stanehollow_weighbridge`, `stone_barn`, `stone_chapel`, `stone_coop`, `stone_cottage`, `stone_cottage_open`, `stone_farmhouse`, `stone_hall`, `stone_manse`, `stone_office`, `stone_post_office`, `stone_privy`, `stone_pub`, `stone_wagon`.
- **Gap filled**: Stanehollow has standalone vernacular stone cottages (`stone_cottage`, `stone_cottage_open`), but no matched 1860s company-built terrace row for Station Street — explicitly called out in `city.md:656` as *"the only houses in Stanehollow that match"*.

## Why it exists

Gives Station Street its defining built rhythm: three strictly matched coursed-limestone company terrace cottages with identical dressed-stone lintels, quoins, rear scullery outshots, and four paired ridge chimneys, softened only by individual post-1934 painted tenant doors.

## Size & siting

- **Overall footprint**: ~`18.4 × 10.6 × 8.8 m` (`x = -9.20 .. +9.20 m`, `z = -5.65 .. +4.95 m`, `y = 0.00 .. 8.80 m`).
- **Orientation**: `+Z` is the Station Street front (low quarry-stone forecourt walls, gate piers, 2-step thresholds, matched 2-storey bays, blank company row tablet); `-Z` is the rear yard with three matched lean-to slate scullery outshots, coal bunkers, and stone yard walls.
- **Three matched 6.00 m bays**: West (`-9.00 .. -3.00 m`), Center (`-3.00 .. +3.00 m`, walk-through open), East (`+3.00 .. +9.00 m`), eaves at `y = 5.65 m`, Welsh-slate ridge at `y = 7.75 m`, four stone ridge chimneys with terracotta flue pots at `y = 8.80 m`.

## Access, doors & interior

- **Street front (`+Z`)**: Three open `1.10 m` forecourt gate gaps between dressed-limestone piers leading to 2-step dressed-stone thresholds (`2 × 0.16 m` risers up to `y = 0.32 m`). Units 1 & 3 show closed painted plank doors (pine-green & slate-blue); Unit 2 (center) has its oxblood-red front & rear doors swung open (`1.04 × 2.12 m` clear portals).
- **Rear yard & sculleries (`-Z`)**: Matched stone lean-to scullery outshots with slate shed roofs, wooden coal boxes, and stone party yard walls. Center Unit 2's rear doorway opens onto a compact `1:12` stone apron (`3.84 m` gentle slope / flush threshold) so players walk smoothly front-to-back.
- **Walkable Center Cottage (Unit 2)**: Worn limestone flagstone floor (`y = 0.32 m`), cast-iron hearth range & dressed stone mantle against the west party wall, scrub-oak kitchen table & benches, woven hearth rug, and warm ceiling lamp.

## Signs (blank `sign_panel`)

- **Carved limestone company row tablet**: `1.80 × 0.44 m` blank `sign_panel` recessed in a dressed-limestone surround above the center cottage's 2nd-floor windows (`x = 0.00, y = 5.18 m, z = +3.65 m`, `+Z` face).

## Parts & materials

- **Two parts**: `stanehollow_quarry_row` (visible mesh) + `solid-colonly` (outer/party walls leaving center cottage `+Z`/`-Z` doors open, forecourt walls leaving gate openings clear, rear sculleries & yard dividers, center cottage table & hearth).
- **Role palette**: `stone` / `stone_dark` (coursed grey quarry limestone walls & chimneys), `stone_dressed` (pale dressed-limestone corner quoins, lintels, sills, gate caps & tablet frame), `flags` (worn flagstone ground floor & thresholds), `slate` (heavy Welsh-slate gable & scullery roofs), `terracotta` (chimney flue pots), `sash_cream` (cream-painted 4-over-4 timber window frames), `door_green` / `door_red` / `door_blue` (post-1934 individual tenant painted doors), `timber` (scrub-oak table, benches & coal-bunker lids), `iron` (cast-iron range, boot scrapers & gutters), `glass` (matched 4-over-4 windows), `lamp` (interior parlor lamp & street lantern), `sign_panel` (blank company row tablet).
