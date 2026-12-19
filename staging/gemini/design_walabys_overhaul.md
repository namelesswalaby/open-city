# Walaby's Road Stop (Exit 204) — Overhaul Design Sheet

## Already there
Checked `art/walabys_*.py`, `mods/base/models/walabys_*.glb`, `mods/base/blocks/walabys_*.tscn`, `mods/base/sets/walabys_booths.gd`, `staging/gemini/sheet_walabys_store.md`, and `tools/make_region.py:323-336`:
- **Existing models:** `walabys_store.glb` (`96.5 × 76.1 × 16.45 m`, 13 Dec 1.0 box shell, `3,888` tris), `walabys_detail.glb` (13 Dec overlay mesh of strokes, awnings & stock), `walabys_canopy.glb` (`24.0 × 14.0 × 6.3 m`, 4 tight islands at `5.6 m` centers / `4.1 m` clear lanes), `walabys_pump.glb` (`2.23 m` tall breakable double-sided dispenser).
- **Existing map squares (`tools/make_region.py:323-336`):**
  - Store at square `(8, 55)` (`walabys_store.tscn`, rotated `180°` around `+Y` so local `+Z` faces north toward the forecourt).
  - Crossing at `(8, 54)` (`walabys_crossing`), flanked by `walabys_apron` at `(7, 54)` and `(9, 54)`.
  - **Six separate fuel squares** at `(7, 52)`, `(8, 52)`, `(9, 52)`, `(7, 53)`, `(8, 53)`, `(9, 53)` (`walabys_fuel` + `walabys_fuel_pair`), scattering 10 disconnected `24 × 14 m` canopies `36–76 m` apart across a `300 × 200 m` asphalt sea.
  - Flanking parking at `x = 6, 10` (`z = 52..55`) and rear service apron across `z = 56`.
- **Root cause of the overlapping marquee letters (`mods/base/blocks/walabys_store.tscn`):**
  - Node **`Store/Name`** (`Label3D` at `(0, 5.5, 36.4)`, `text = "WALABY'S"`, `font_size = 128`, `pixel_size = 0.018`) sits directly in front of node **`Store/Fittings`** (`walabys_detail.glb`, which ALSO draws geometric stroke letters `"WALABY'S"` at `(0, 6.152, 36.47)`). The two `"WALABY'S"` signs collide vertically and in Z.
  - **For Claude on the PC when placing the redesigned `walabys_store.glb`:** remove **`Store/Name`** (`Label3D`) AND remove **`Store/Fittings`** (`walabys_detail.glb`) from `mods/base/blocks/walabys_store.tscn` — all marquee lettering, storefront awnings, till numbers, menu boards, stock cartons, and booth lamps are now built cleanly and with zero overlap directly inside `walabys_store.glb`.

---

## 1. One Forecourt, Not Six Islands (`walabys_forecourt`)

- **Model:** `art/walabys_forecourt.py` → `mods/base/models/walabys_forecourt.glb` (new model so existing `walabys_canopy.glb` remains unbroken until Claude swaps the map squares).
- **Overall size:** **`156.2 m` wide (`x ∈ [-78.1, +78.1]`) × `44.6 m` deep (`z ∈ [-22.3, +22.3]`) × `10.93 m` high** (`+Z` south toward store, `-Z` north toward highway entry; symmetric front and back, central transverse gable monitor peaking at `10.93 m`).
- **Where it stands on the Exit 204 site (for Claude to place):**
  - Anchor the single unified forecourt block at **square `(8, 53)`** (world center **`(800, 5300)`**, zero rotation), spanning world **`x = 722..878`** and **`z = 5278..5322`**.
  - Convert the other five old fuel squares — `(7, 52)`, `(8, 52)`, `(9, 52)`, `(7, 53)`, `(9, 53)` — to **`base:walabys_apron`** (leaving `(8, 54)` crossing and `x = 6, 10` parking intact).
  - **Clear site circulation:**
    - North approach & semi turning apron (`z = 5150..5278`): **`128 m`** clear depth from `walabys_entry` (`x = 765, z = 5170`) straight into every fuel lane.
    - South forecourt plaza & crossing (`z = 5322..5462`): **`140 m`** clear depth between the pumps and the store's front veranda (`z = 5462`), framing a full unobstructed view of the store's marquee and cupola.
    - West (`x = 650..722`, `72 m`) and East (`x = 878..950`, `72 m`) bypass lanes let delivery semis circle smoothly to the rear docks at `(8, 55)`.
- **Semi-capable pump lanes & island geometry:**
  - **16 parallel raised concrete pump islands** (`1.60 m` wide × `32.0 m` long × `0.18 m` high, with yellow safety nose kerbs and tubular steel U-bollards at both ends), spaced **`9.20 m` center-to-center** (`x = ±4.6, ±13.8, ±23.0, ±32.2, ±41.4, ±50.6, ±59.8, ±69.0`).
  - **Clear lane width between every pair of islands:** **`7.60 m` curb-to-curb** (a `2.60 m` wide semi trailer has `2.50 m` clearance on both sides; two pickups can fuel opposite each other with a passing lane between them). Outer sheltered eaves lanes give `8.20 m` clear.
  - **Vertical underside clearance:** **`5.40 m`** clear from ground to white soffit ceiling (`1.30 m` clear above a `4.1 m` semi trailer).
  - **64 breakable dispenser markers (`pump_00`..`pump_63`):** 4 `walabys_pump` markers per island at `z = -11.4, -3.8, +3.8, +11.4`, `y = 0.18 m` (128 fuelling berths under ONE continuous roof; `7.6 m` longitudinal pitch lets full tractor-trailers align cleanly without hanging outside the canopy).
  - **Columns:** 2 steel columns per island (`z = -7.6, +7.6`, seated between pump pairs on sandstone-and-maroon crash plinths with diagonal roof gussets) — never blocking a dispenser or truck cab door.
  - **Canopy architecture & signage:** Continuous steel roof deck with bright white soffit ceiling, recessed warm `lamp` light troughs over all 17 drive lanes (compatible with `glow.gd`), bold maroon perimeter fascia (`y = 5.40..6.85 m`) with gold racing stripe & cream crown, and a centered raised highway pediment (`36 m` wide, rising to `9.60 m`) carrying crisp non-overlapping geometric **`WALABY'S`** and **`EXIT 204`** lettering (`art/lib/strokes.py`) on both the highway-facing (`-Z`) and store-facing (`+Z`) elevations.
- **Parts & budget:** 2 parts (`walabys_forecourt` + `solid-colonly` on islands, bollards, columns, and canopy roof), `<= 8,000` total tris, `MODEL_HOLES: PASS`.

---

## 2. The Flagship Store, Redesigned (`walabys_store`)

Evaluated against **`art/ART_DIRECTION.md`'s five points**:

1. **Preserve what already gives it character:** Keep the iconic `96.0 × 76.0 m` (`x ∈ [-48, +48]`, `z ∈ [-38, +38]`) Exit 204 footprint, local `+Z` front (rotated `180°` in `walabys_store.tscn`), signature `#5c161e` maroon / `#e5a428` gold / `#f2eadc` cream / `#d6c7ae` sandstone palette, and **every single walk-in doorway, interior route, marker, and east booth seat position** (`walabys_booths.gd` at `x = +42.5, z = 14, 7, 0, -7` stays exact!).
2. **Silhouette from the highway (400 m) and from the pumps (40 m):**
   - **Highway landmark feature:** Replace the boxy 1.0 maroon cube tower with a **soaring limestone-and-timber Highway Cupola & Lantern Tower (`x ∈ [-9, +9], z ∈ [+16, +32]`, rising to `17.4 m`)** featuring corner stone piers, continuous glowing amber clerestory windows on all four faces, deep bracketed eaves, a smooth tapered dark-slate pyramidal roof (`prism`), and a warm glowing brass beacon cupola at the apex — rising cleanly above the `72 m` raised timber-truss clerestory barn-gable spine (`14.0 m` gold-capped ridge).
   - **Forecourt elevation (40 m):** Full-width **rough-cut limestone wainscot (`y = 0..1.30 m`)**, continuous **covered front travel-center veranda / brow canopy (`z = +35.6..+38.2 m`)** tying both wings together, **twin heavy-timber & limestone gable Entrance (`x = -18`) and Exit (`x = +18`) porticoes** (`y = 0..11.2 m`) with exposed diagonal timber knee trusses, striped maroon-and-gold window awnings over the coffee (`-X`) and kangaroo-taco (`+X`) fronts, and a **grand centered front marquee parapet (`24.0 × 2.8 m`, `y = 7.4..10.2 m`)** holding proud 3D **`WALABY'S`** lettering completely unobstructed above the veranda.
3. **Up-close craft & lived-in travel-center details (at player eye height):**
   - **Front veranda (`z = +35.6..+38.2`, clear of both `5.6 m` doors):** 6 maroon-and-white bagged-ice merchandiser chests, 4 grounded timber-and-iron patio picnic tables, paired trash/recycling bins, safety bollards flanking the `5.6 × 3.4 m` automatic-door portals, framed multi-pane storefront glazing with real recess depth and dark mullions.
   - **Walkable interior (all clear aisles `>= 3.0 m` preserved):** Exposed steel-and-timber roof trusses overhead, glowing skylights & pendant lamps; 6 checkout lanes with glowing lane numbers (`1`–`6`), conveyor belts, POS monitors & paper-bag stacks; central Famous Jerky Counter (`x = -3, z = +3`) with glass case, stocked jerky trays & `JERKY BAR` overhead beam; terracotta Kangaroo Taco Counter (`x = +24, z = +4`) with `KANGAROO TACOS` header, 3 menu boards (`CLASSIC`, `HOT`, `EXTRA HOT`), stainless flat-top & exhaust hood, oak salsa island with sauce bottles; 4 stocked west aisles (`DRINKS`, `SNACKS`, `TRAVEL`, `GIFTS`) with colourful cartons & gold end-caps; spotless restroom wing (`x = -32, z = -14`) with `RESTROOMS` header, twin `8 m` stainless vanity counters, mirrors & stall dividers; rear back-of-house pallet racks & twin `4.4 × 4.2 m` dock bays with rubber dock bumpers and `32 m` steel rear canopy.
4. **In-game verification views (for Claude on the PC once placed):**
   - Highway approach (day & wet night, ~250 m north on `walabys_entry`): unified forecourt roof & store cupola read as one iconic destination.
   - Forecourt-to-store walk (day & wet night, 40 m): marquee `WALABY'S`, `ENTRANCE`, `EXIT`, `COFFEE`, `KANGAROO TACOS` crisp with zero overlap; no double `Label3D`.
   - Semi drive-through test: `quarry_lorry` / heavy rig drives straight through any forecourt lane cleanly (`7.6 m` wide × `5.4 m` tall).
   - Interior walk-through: front entrance → tills → jerky bar → kangaroo taco counter → east booths (`[E] Sit`) → restroom wing → staff pass → rear loading docks.
5. **Cost & parts:** 2 parts (`walabys_store` + `solid-colonly`), `17,904` total / `16,056` visual tris (under 1 MB, replacing both the old `walabys_store.glb` and `walabys_detail.glb` + `Label3D`), zero new texture maps (shared role materials only, `lamp` role wired for `glow.gd`), `MODEL_HOLES: PASS`.

---

## 3. Marquee Lettering as Geometry (Zero Overlap)

All lettering is constructed directly in `art/walabys_store.py` (and canopy pediment lettering in `art/walabys_forecourt.py`) using `art/lib/strokes.py` (3D solid beams & corner blocks, minimum stroke depth `>= 0.04 m`, strictly proud of their backing panels with zero Z-fighting and generous letter spacing):

| Sign | Location (local game X, Y, Z) | Box / Backing | Text Size (`W × H`) | Notes |
|---|---|---|---|---|
| **Store Main Marquee** | `(0.0, 8.80, 36.45)` | Maroon parapet board `24.0 × 2.8 m` with gold double pinstripe | `WALABY'S` (`16.8 × 1.80 m`, glowing gold) | Replaces both `Store/Name` (`Label3D`) and `walabys_detail.glb` |
| **Cupola Sub-Sign** | `(0.0, 11.45, 31.18)` | Cream limestone frieze on lantern front | `EXIT 204` (`6.8 × 0.85 m`, deep maroon) | `2.65 m` above & `5.2 m` behind `WALABY'S` — zero overlap |
| **Portico Headers** | `(-18.0, 6.45, 38.34)` & `(+18.0, 6.45, 38.34)` | Maroon gable frieze on twin porticoes | `ENTRANCE` & `EXIT` (`6.2 × 0.78 m`, glowing lamp) | Clearly visible from pumps |
| **Wing Fascia Signs** | `(-36.0, 5.20, 36.22)` & `(+36.0, 5.20, 36.22)` | Maroon fascia over striped awnings | `COFFEE` & `KANGAROO TACOS` (`11.6 × 0.56 m`, glowing lamp) | Clear of porticoes (`±18`) |
| **Forecourt Pediments** | `(0.0, 8.20, ±22.14)` on `walabys_forecourt` | Raised central canopy pediment `36 × 2.7 m` | `WALABY'S` (`14.4 × 1.50 m`, glowing gold) | Readable from both highway (`-Z`) & store (`+Z`) |
| **Interior Headers** | Tills `1`–`6`, `JERKY BAR`, `KANGAROO TACOS`, `CLASSIC/HOT/EXTRA HOT`, `RESTROOMS`, `DRINKS/SNACKS/TRAVEL/GIFTS` | Integrated onto interior beams & aisles | Matched to existing concourse layout | Replaces `walabys_detail.glb` cleanly |

### Walk-in Doorways & Markers Preserved (Zero Coordinate Drift)
All 10 markers in `art/walabys_store.py` stay at their exact local coordinates:
- `entrance_door` `(-18.0, 0.04, 36.0)` — `5.6 × 3.4 m` clear
- `exit_door` `(+18.0, 0.04, 36.0)` — `5.6 × 3.4 m` clear
- `tills_bank` `(2.0, 0.04, 28.0)`
- `jerky_counter` `(-3.0, 0.04, 8.0)`
- `taco_counter` `(24.0, 0.04, 7.0)`
- `restroom_entry` `(-32.0, 0.04, -14.0)` — `4.4 × 3.2 m` clear
- `service_pass_door` `(+4.0, 0.04, -14.0)` — `3.2 × 3.2 m` clear
- `rear_dock_west` `(+16.0, 0.04, -36.0)` — `4.4 × 4.2 m` clear
- `rear_dock_east` `(+32.0, 0.04, -36.0)` — `4.4 × 4.2 m` clear
- `staff_east_door` `(+48.0, 0.04, -26.0)` — `2.4 × 2.8 m` clear
- East window dining booths stay centered at `x = +42.5, z = 14, 7, 0, -7` (`walabys_booths.gd` unchanged).
