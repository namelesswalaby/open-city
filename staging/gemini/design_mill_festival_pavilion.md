# `mill_festival_pavilion` — 1898 Tolvermill Green Harvest-Festival Pavilion

**Town**: Tolvermill (The Green — autumn harvest festival & village market shelter)  
**Round**: Standing List Round 22 (1/4)  
**Canonical lore**: `mods/base/lore/city.md:592-598` — *"The Green (1815 to 1860; the farms that brought the miller their grain; a village). The village that grew beside the mill: houses round a green, a store, a church. In autumn, when the corn is in, the festival's tents go up on the street."*

## Already there

Checked `art/data/mill_*.json` (38 models) and `mods/base/lore/city.md`:

- **Existing Tolvermill green/civic models**: `mill_bandstand`, `mill_church`, `mill_parsonage`, `mill_schoolroom`, `mill_store`, `mill_township_hall`, `mill_union_hall`, `mill_works_shelter`.
- **Gap filled**: Tolvermill has an octagonal music bandstand (`mill_bandstand`) and bus shelter (`mill_works_shelter`), but no open timber market & harvest-festival shelter pavilion for autumn corn-festival tables, cider serving, and village gatherings on the green.

## Why it exists

Anchors Tolvermill's autumn harvest festival and weekend farmers' market with a broad, open-sided timber-truss pavilion beneath a barn-red standing-seam gable roof and louvered ridge cupola — inviting players to walk straight through from any side past oak picnic tables and a propped-open timber cider/flour serving booth.

## Size & siting

- **Overall footprint**: ~`17.4 × 10.2 × 6.5 m` (`x = -8.70 .. +8.70 m`, `z = -5.10 .. +5.10 m`, `y = 0.00 .. 6.50 m`).
- **Orientation**: `+Z` faces the village green & street (prominent blank fascia signboard, wide open bays, front booth serving window); `-Z` opens toward the back lawn.
- **Structure**: `16.40 × 8.80 m` flagstone-paved timber pavilion (`12.80 m` open 4-bay picnic hall on west + `3.60 m` enclosed timber cider/vendor serving booth tucked cleanly under the east end of the gable roof).

## Access, doors & interior

- **Step-free open perimeter**: Flush `0.06 m` flagstone pavilion floor with wide `2.90 m` clear openings between heavy creek-limestone piers on `+Z`, `-Z`, and `-X` sides (`3.10 m` clear headroom beneath eave beams).
- **Picnic hall (`x = -8.00 .. +4.60 m`)**: Four heavy oak communal picnic tables arranged in two rows around a `2.60 m` unobstructed central walkway, lit by twin rows of warm festoon globe lights hung from exposed king-post oak trusses.
- **East cider & harvest serving booth (`x = +4.60 .. +8.20 m`)**: Cream board-and-batten timber booth with propped-open forest-green shutter awnings over oak serving counters facing both west (into the pavilion) and `+Z` (onto the green), wooden cider barrels & harvest baskets on the shelf, and an open rear attendant doorway (`-Z`).

## Signs (blank `sign_panel`)

- **Front eave festival signboard**: `4.80 × 0.62 m` blank `sign_panel` in a forest-green & cream frame centered on the `+Z` front eave beam (`y = 3.28 .. 3.90 m`).
- **Serving-booth menu board**: `1.80 × 0.66 m` blank `sign_panel` mounted above the booth's west serving counter.

## Parts & materials

- **Two parts**: `mill_festival_pavilion` (visible mesh) + `solid-colonly` (limestone pier posts, picnic tables, east serving booth walls leaving rear doorway open, floor slab).
- **Role palette**: `stone` / `stone_cap` (coursed creek-limestone pier footings & caps), `flags` (worn flagstone pavilion paving), `oak` / `oak_dark` (heavy timber posts, knee braces, king-post trusses, picnic tables, counters & cider barrels), `clapboard` (cream board-and-batten serving booth & cupola louvers), `green` (heritage forest-green booth shutters, gable trim & sign frames), `roof_red` / `roof_rib` (barn-red standing-seam gable roof & seam ribs), `wicker` (harvest bushel baskets on serving shelf), `iron` (truss tie-plates & cupola weathervane finial), `lamp` (festoon festival globe lights & booth lantern), `sign_panel` (blank front festival fascia & booth menu board).
