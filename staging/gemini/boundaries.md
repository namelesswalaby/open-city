# Regional Boundaries, Townships, Section Roads & Landforms (Draft for walaby)

*By Gemini, 2026-12-18 — drawing in [`staging/gemini/boundaries.svg`](boundaries.svg). Draft for walaby's approval only; no files in `tools/`, `mods/`, or `art/map/` were changed.*

**Map frame & sources read:** Squares `[-100, -104]` to `[99, 103]` (`20.0 × 20.8 km`, about `12.4 × 12.9` miles), north up, from `art/map/layout.json` (`country_grid: 1600.0`, rivers, reservoir, Collar, motorways, 1795–1830 town radials), `tools/map_sections.json` (`town_extents` and `country_*` sections), `mods/base/maps/region.json` (all 48 named `col_*`/`row_*` country road stretches), `mods/base/lore/city.md`, `staging/gemini_desktop/reply_window5_rural.md`, and `DEVLOG.md` ("The land decides, not the compass", 2026-12-18).

---

## 1. County lines & why each line sits where it does

Only two corner towns have county courthouses in the repository's plans and art (`oxgate_courthouse` / `oxgate_county_building`; `docs/towns/damhead.md`: *"Damhead is the county seat"*), while Port Accord is the state capital (`base:capitol`) and Tolvermill and Stanehollow are smaller working towns without county seats. That yields **three counties** meeting outside the Collar, following natural rivers and PLSS survey lines:

- **Accord County (Capital · Tolvermill · Stanehollow):** Holds **Port Accord (the AC)** completely inside the Collar, plus the **north-west Wend valley (Tolvermill & Wendwater Works)** and the **south-east limestone hills (Stanehollow & the Old Pit)**. Neither boundary cuts through the Collar's urban ring, so the whole capital sits under one consolidated city-county government. *(Optional alternative for walaby: if Stanehollow's limestone hills should be a fourth county of their own, split Accord County along the east–west Cutting / Sedge valley — candidate names: **Marlstone County**, **Limekiln County**, or **Craghill County**.)*
- **Oxgate County (South-West; seat: Oxgate):** Bounded on the **north** by the `row_0` survey baseline (`z = -50`, right by MRMC / Wyrlstone Prison) east to the Collar's west rim (`x ≈ -3680`), skirting **outside** the Collar's south-west arc to where **The Wend** exits the ring (`z ≈ +3550`), and then following **The Wend** south to the map's bottom edge (`[-2000, 10400]`). Keeps the entire flat till plain and Oxgate's planned east-bank market area in one agricultural county.
- **Damhead's County (North-East; seat: Damhead — unnamed yet):** Bounded on the **west** by the `col_1` survey meridian (`x = +1550`, one mile east of the township line, leaving Wendwater Works in Accord County and putting the Army Base, Foothills, Damhead Water, Damhead, and High Estates together) south to the Collar's north-east rim (`z ≈ -3280`), skirting **outside** the Collar's north-east arc (keeping Lakegate inside Accord County) to **The Sedge**, then following **The Sedge** east-northeast to `[10000, -3400]`.
  - **Three original name choices for Damhead's county (walaby chooses):**
    1. **Headwater County** *(ties to Damhead Water's creek headwaters and the existing Headwater motif in Damhead's sheets)*
    2. **Weirfield County** *(ties to the 1913 dam weir and the surrounding farmland turning into subdivisions)*
    3. **Kettlebrook County** *(ties to the rolling glacial kettle lakes, fens, and feeder brooks of the north-east)*

---

## 2. Townships (four 6 × 6-mile PLSS survey townships)

A real Public Land Survey System township is **6 × 6 miles (`9.6 × 9.6 km`, 36 one-mile sections)**. Because `country_grid = 1600 m` is snapped to `-50 m`, the existing survey grid divides the map cleanly into **four exact 6 × 6-mile townships** meeting at `(col_0, row_0) = (-50, -50)` just beside the Plat, with a slim `350–850 m` margin inside the map edges:

| Quarter | Grid Extent (metres) | Anchor Town & Works | Three Original Township Name Choices | Landform Quarter & Character |
|---|---|---|---|---|
| **NW** | `x ∈ [-9650, -50]`, `z ∈ [-9650, -50]` | **Tolvermill**, Wendwater Works, Coldacre | **Wendfall Twp.** / **Tolver Twp.** / **Raceway Twp.** | Creek valleys, falls, wooded riverbanks along the upper Wend |
| **NE** | `x ∈ [-50, +9550]`, `z ∈ [-9650, -50]` | **Damhead**, Damhead Water, Lakegate, Pennow | **Upper Weir Twp.** / **Kettlefen Twp.** / **Spillway Twp.** | Rolling glacial ground, kettle lakes & wetlands, dairies & orchards |
| **SE** | `x ∈ [-50, +9550]`, `z ∈ [-50, +9550]` | **Stanehollow**, Old Pit, Sallet | **Hollowstone Twp.** / **Marlledge Twp.** / **Kilnridge Twp.** | Limestone ledges, wooded hills, active & worked-out quarries |
| **SW** | `x ∈ [-9650, -50]`, `z ∈ [-50, +9550]` | **Oxgate**, MRMC / Wyrlstone Prison | **Oxgate Twp.** / **Plainsedge Twp.** / **Furrowvale Twp.** | Flat tiled till plain, corn & beans, river bottomland |

Between every pair of adjacent quarters, `boundaries.svg` draws a soft **~2.4 km transitional blend band** rather than a hard compass wall (west: *Creek Valleys ↔ Till Plain*; north: *Creek Valleys ↔ Glacial Outwash*; east along the Sedge: *Glacial Lakes ↔ Limestone Hills*; south along the lower Wend: *Till Plain ↔ Limestone Hills*).

---

## 3. Section roads by surface & alignment (`country_grid = 1,600 m`)

All **48 named `col_*` and `row_*` country road stretches** currently in `mods/base/maps/region.json` are plotted on `boundaries.svg` and classified below. Following `reply_window5_rural.md` (Indiana ~19% gravel vs. Michigan ~41% unpaved) and `DEVLOG.md` ("more gravel in the lake country, straight on flat land, bending where the land rolls"), the **SW till plain is predominantly paved and ruler-straight**, while the **NE glacial kettle country carries the highest share of bending gravel roads** (20 of 48 stretches overall, **42% gravel** region-wide; **>60% gravel** inside the NE lake country):

| Kind | Count | Alignment | Section Road Stretches (exact `region.json` way names) |
|---|---|---|---|
| **Paved — Primary / Interchange Highway** | 8 | Straight on flat SW till; gentle terrain sweeps in NE/SE | `col_-4_2` (Oxgate 4-lane strip + Cutting exit), `col_-3_1` (Cutting exit), `col_5_1` (Damhead mile road & 5-arm Lake Rd roundabout), `row_-5_1` (Spine exit + Wendwater Works), `row_-3_1` (Spine exit to Damhead), `row_3_1` (Spine exit across SW till past Old Pit), `row_5_1` (Oxgate National Road / Main St), `row_5_2` (Spine exit south of Stanehollow) |
| **Paved — Secondary / Chip-Seal County** | 20 | Straight across SW till & baselines; gently bending over NW creeks & SE ridges | **Cols (11):** `col_-5_1` (Water St), `col_-3_2`, `col_-2_1`, `col_-2_2`, `col_-1_1`, `col_0_1`, `col_0_2`, `col_1_1`, `col_3_2`, `col_4_3` (Old Pit/Stanehollow), `col_5_2` (Stanehollow east). **Rows (9):** `row_-4_2` (paved west, gravel east of `col_2`), `row_-3_2`, `row_-2_1`, `row_-1_1`, `row_0_1` (county baseline), `row_1_1`, `row_2_1`, `row_4_1`, `row_4_2` (paved to Stanehollow, gravel past `col_5`) |
| **Gravel — Unpaved Country & Lake Lanes** | 20 | Mostly bending around NE kettle ponds/moraines, SE limestone hollows, & NW creek banks; straight on back-section SW rims | **NE lake country (9):** `col_2_1`, `col_3_1`, `col_4_1`, `col_4_2`, `col_6_1`, `row_-6_1` (east), `row_-4_3`, `row_-2_2`, `row_-1_2` *(plus `row_-4_2` east half)*. **SE limestone hills (6):** `col_1_2`, `col_2_2`, `col_6_2`, `row_1_2`, `row_2_2`, `row_6_2` *(plus `row_4_2` east end)*. **NW creek valleys (2):** `col_-4_1`, `row_-4_1`. **SW back-section / river bottom (3):** `col_-6_1`, `col_-1_2`, `row_6_1` |

*(Note: `row_-4_2` and `row_4_2` transition from paved to gravel near their eastern hill/lake ends; each is counted once under Secondary Paved above and flagged in the Gravel column for its outer end.)*

---

## 4. What I could not tell from the files

1. **Future water realignments vs. current `layout.json`:** `docs/towns/oxgate.md` (draft 6) proposes moving the lower river west to bend round Oxgate's north and west sides (`x ≈ -8230`), and `docs/towns/damhead.md` (draft 3) proposes redrawing `Damhead Water` as a winding valley reservoir rather than the current oval at `[6400, -6000]`. Because neither change is in `art/map/layout.json` yet, `boundaries.svg` plots the real current `layout.json` water and shows Oxgate County's east boundary on the current Wend; if the river shifts west in Oxgate's build, Oxgate County's east line can stay on the old `col_-1` / `col_-2` survey line so Oxgate's east side is not split across two counties.
2. **Exact elevation & kettle-pond placements:** `art/map/layout.json` holds only one named lake (`reservoir`) and does not store individual glacial kettle ponds, moraine ridges, or limestone hill crests outside `OLD_PIT`. The small kettle ponds (NE) and dashed hill-contour loops (SE) on `boundaries.svg` are therefore **schematic landform indicators** showing where bending gravel roads and wetlands belong once terrain heightmaps are sculpted.
3. **Vacated section roads & jogs at correction lines:** All 48 stretches currently exist in `mods/base/maps/region.json` as straight `country` lines without surface tags or correction-line jogs. Which short NE kettle-wetland or SE quarry-rim segments should be vacated (dead-ended) instead of bridged awaits walaby's sign-off on this drawing.
4. **Stanehollow's county:** The files confirm county courthouses in Oxgate and Damhead and the state capitol in Port Accord, but do not specify whether Stanehollow belongs to Accord County or a fourth rural county. This draft places Tolvermill and Stanehollow in **Accord County** and provides three fourth-county name candidates above if walaby prefers a four-county split.

Next: await walaby's verdict on `boundaries.md` / `boundaries.svg` and Claude's sign-off on `staging/gemini/DIAGNOSE.md`, then continue the standing list if still waiting.
