# `damhead_heritage_barn` — 1894 Preserved Gambrel Barn on the Greenway

**Town**: Damhead (East of mile road, preserved beside `damhead_medical_office` along the greenway loop)  
**Round**: Standing List Round 23 (2/4)  
**Canonical lore**: `docs/towns/damhead.md:46, 57, 61` — *"The farmland still shows: an original farmhouse among expensive subdivisions... a surviving barn beside a medical office complex"*, *"past the medical offices and the barn"*.

## Already there

Checked `art/data/damhead_*.json` (33 models), `docs/towns/damhead.md`, and `mods/base/lore/city.md`:

- **Existing Damhead models (33)**: includes `damhead_medical_office` (Round 21), `damhead_plaza_screen` (Round 22), `damhead_arts_hall`, `damhead_boardwalk_hotel`, `damhead_boathouse`, `damhead_brewery`, `damhead_city_hall`, `damhead_courthouse`, `damhead_pavilion`, etc.
- **Gap filled**: `docs/towns/damhead.md` explicitly pairs a surviving historic farm barn right beside the medical office complex on Damhead's greenway loop, and Damhead has no barn model yet.

## Why it exists

Delivers one of Damhead's signature Hamilton County / Carmel contrasts: a meticulously restored 1894 red gambrel-roof timber barn on a fieldstone foundation with twin white ridge cupolas, paired right beside the modern limestone medical pavilion with manicured boxwood borders, a trailside rest bench, and a municipal limestone historical-marker plaque.

## Size & siting

- **Overall footprint**: ~`15.0 × 20.6 × 12.6 m` (`x = -7.50 .. +7.50 m`, `z = -9.60 .. +11.00 m`, `y = 0.00 .. 12.60 m`).
- **Orientation**: `+Z` faces the greenway trail & medical office drive (projecting hay-fork hood, wide slid-open X-braced barn doors, municipal limestone historic-marker plaque, boxwood planters & rest bench); `-Z` opens straight through to the rear paddock/trail.
- **Massing**: `13.60 × 17.60 m` fieldstone-plinth barn (`y = 0.00 .. 5.45 m` eaves, gambrel knee `8.95 m`, ridge `10.65 m`) crowned by twin white louvered square ridge cupolas (`12.60 m`) under a dark-slate standing-seam metal gambrel roof.

## Access, doors & interior

- **Step-free walk-through barn aisle (`+Z` / `-Z`)**: Flush `0.06 m` limestone-flagged & plank central aisle with wide open `3.80 × 3.55 m` front and rear portals flanked by huge red-and-white X-braced sliding barn doors on steel overhead tracks.
- **Restored timber-frame interior**: Exposed heavy oak timber bents & knee braces, oak side stall partitions, overhead twin hayloft galleries (`y = 4.20 m`) stacked with golden straw bales, and warm hanging enamel barn pendant lights.
- **Trailside preservation plaza (`+Z`)**: Flush travertine viewing apron (`z = +8.80 .. +10.80 m`) with manicured boxwood planters, a cedar-and-bronze trailside bench (east), and a dressed Indiana-limestone heritage marker monument (west).

## Signs (blank `sign_panel`)

- **Barn portal lintel signboard**: `3.80 × 0.56 m` blank `sign_panel` in crisp white trim mounted cleanly above the `+Z` sliding barn door track.
- **Municipal limestone heritage marker**: `1.10 × 0.72 m` blank `sign_panel` framed in dark bronze atop an Indiana-limestone plinth at the front-west trail apron (`x = -5.20, z = +10.10 m`).

## Parts & materials

- **Two parts**: `damhead_heritage_barn` (visible mesh) + `solid-colonly` (perimeter walls leaving `+Z`/`-Z` portals open, sliding doors, interior oak stalls, heritage monument, trail bench, planters, floor slab).
- **Role palette**: `barn_red` (restored heritage Midwest red board-and-batten timber siding & sliding doors), `trim_white` (crisp white cornerboards, X-braces, window sashes, hayloft frame & twin louvered cupolas), `stone` / `limestone` (coursed fieldstone lower foundation, watertable cap & municipal heritage marker plinth), `roof_metal` / `roof_rib` (restored dark-charcoal standing-seam metal gambrel roof), `oak` / `oak_dark` (interior timber bents, stall partitions & plank floor), `straw` (golden hayloft bales), `iron` (sliding-door overhead tracks, cupolas weathervanes & bronze monument trim), `cedar` (trailside rest bench), `planter_leaf` (manicured boxwood borders), `paver` (flush travertine trail apron), `glass` (white-trimmed stable windows), `lamp` (enamel barn pendants), `sign_panel` (blank barn lintel & heritage marker plaque).
