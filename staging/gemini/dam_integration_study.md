# Damhead Dam & The Branches — Architectural Connection Study

- **Status:** **Review draft — held for walaby's review before any modeling or placement.**
- **Checked against `main`:** `af2a6653a` (2026-12-19)
- **Scaled drawing:** ![Scaled plan and cross-section of the dam public-walk connection](dam_integration_plan.svg)

## 1. Existing Studies Checked First (`PACK.md` Design Holds)

1. **Dam integration study:** `staging/chatgpt/branches_dam_review.md` (siting review 544) studied placing The Branches towers directly atop the dam; it is not the post-686 pedestrian/architectural connection study between the built West 1 upper walk (`branches_reservoir.glb`), the 1913 dam (`damhead_outlet.glb`), and the east rowing landing (`damhead_boathouse.tscn`). `docs/damhead_reservoir.md` (§"Bring the dam into the public walk", lines 7, 43–48, 104) and `NOW.md:160` explicitly leave that architectural connection open for Gemini's study.
2. **Riverwalk commercial concepts (item 626):** Already covered by `staging/gemini_desktop/reply_33_riverwalk_shops.md` and `reply_33_riverwalk_shops_checked.md` (awaiting walaby's review and PC arch-bay survey). **Not redrawn; held at review.**
3. **Damhead replacement town & beach:** Held at review per `docs/damhead_reservoir.md:20` and `PACK.md:23`.

## 2. Current Measured Map Dimensions (from `main` `af2a6653a`)

All coordinates are world metres (`+X` east, `+Z` south/downstream, `+Y` elevation):

| Feature | Source file | Measured world placement & dimensions |
|---|---|---|
| Protected south zone | `docs/damhead_reservoir.md:72` | `x = 6100..6880`, `z = -5640..-5425`; reservoir surface `y = 30.00 m`. Frozen terrain & water footprint. |
| West 1 upper walk (`branches_reservoir.glb`) | `art/branches_shore.py:12-76`, `mods/base/blocks/branches_w1.tscn:225-227` | Starts `(6205, -5464, y = 35.04 m)`, `4.0 m` deck (+2 bump-outs), green kerb, brass rail (`+1.08 m`), warm cap lights (`+1.17 m`); **ends at `(6296.0, -5461.0, y = 34.035 m)`**. |
| Dam west turnaround pad | `art/damhead_outlet.py:37-40` | Flared octagon `x = 6286..6312`, `z = -5461..-5439`, top `y = 34.035 m`; 3 concrete bollards at `x = 6286.7` (`z = -5456, -5450, -5444`). |
| Dam transition feathers | `art/damhead_outlet.py:31-33` | West `x = 6312..6320`, east `x = 6480..6488`; `9.0 m` wide (`z = -5454.5..-5445.5`), sloping `34.00 m` ↔ `34.35 m` (4.4% grade). |
| 1913 Dam crest (`damhead_outlet.glb`) | `art/damhead_outlet.py:20-35`, `mods/base/sets/damhead_outlet.tscn` | Model zero `(6400, 0, -5450)`; `160 m` span (`x = 6320..6480`), `9.0 m` asphalt (`z = -5454.5..-5445.5`, `y = 34.35 m`), `0.62 m` concrete parapets at `z = -5455.0` & `-5445.0` (top `35.31 m`, `0.96 m` high). |
| Upstream Gauge House & apron | `art/damhead_outlet.py:41-49` | Platform `x = 6358..6376, z = -5467.5..-5454.5` (`y = 34.35 m`), Gauge House `x = 6361..6371, z = -5465.5..-5458.5`; existing `3.0 m` parapet gap at `x = 6373..6376, z = -5455.0`. |
| Bell-mouth overflow spillway | `art/damhead_outlet.py:50-70` | Centered at `(6400, -5520)` (`70 m` north on dam axis), `16.0 m` outer radius (`y = 30.65 m`), recessed trash rack at `y = 25.4 m`. |
| Downstream battered face & works | `art/damhead_outlet.py:20-22, 71-90` | Falls `92 m` south (`z = -5444..-5358`, `y = 34.15 → 1.0 m`) with buttresses every `16 m` (`x = 6320, 6336, ..., 6480`). Outlet `x = 6410..6430`, east turbine hall `x = 6432.5..6457.5`. |
| East service road (`damhead_service`) | `mods/base/maps/region.json:107` | Starts at `(6488.0, -5450.0)` (`y = 34.00 m`), running east toward East 1 / P1 parking ramp (`x ≈ 6758, z ≈ -5417`). |
| Rowing landing & switchback | `mods/base/maps/region.json:19`, `mods/base/blocks/damhead_boathouse.tscn` | Existing `3.0 m` switchback leaves `damhead_service` at `(6519.75, -5455.0, y = 34.00 m)`, zigzags via `x = 6496.0` (`32.275 m`) to boathouse bench `(6519.75, -5474.0, 30.55 m)`; boathouse at `(6522, 30.65, -5481)`. |

## 3. Proposed Architectural Connection ("1913 Crest Walk & Spillway Overlook")

The proposal carries The Branches' waterfront material language (`stone`, `green`, `brass`, warm `lamp` from `art/branches_shore.py`) cleanly across the 1913 concrete dam without altering the battered downstream face, buttresses, turbine hall, bell-mouth intake, or service drivability:

1. **Zone A — West Apron Threshold (`x = 6296..6320`, `z = -5461..-5446.8`, `y = 34.035 → 34.35 m`):**
   - Extend `branches_reservoir`'s cream-stone walk (`2.8 m` wide) along the north perimeter of the west turnaround (`z = -5461..-5457.5`), edged with flush brass inlay and low green-and-brass wheel-guard bollards so the full `26 × 18 m` turnaround circle remains unobstructed for service trucks.
   - Pair of low stone-and-brass lantern plinths (`1.25 m` tall) at `x = 6314` marks the entrance onto the 1913 dam.
   - Flush-ramped `3.0 m` stone crosswalk at the west feather (`x = 6316`) transitions pedestrians cleanly to the south crest promenade where vehicles are already slowing into/out of the turnaround.
2. **Zone B — South Crest Promenade & Central Spillway Overlook (`x = 6320..6480`):**
   - **South Promenade (`2.80 m` wide, `z = -5448.3..-5445.5`, `y = 34.50 m`, `+0.15 m` raised stone curb):** Runs unbroken along the entire `160 m` downstream side, leaving a **`6.20 m` clear maintenance carriageway** (`z = -5454.5..-5448.3`, `y = 34.35 m`) on the north side directly aligned with the Gauge House access gap and `damhead_service`.
   - **Lighting & handrail:** Low warm cap lights (`y = 35.67 m`) and a continuous `1.08 m` brass rail cap (`art/branches_shore.py:52-63`) mounted cleanly atop the south parapet every `16 m` on the buttress rhythm, unifying West 1 and the 1913 concrete after dark.
   - **Central Spillway Overlook (`x = 6392..6408`, centered on the `x = 6400` bell-mouth axis):** One restrained `16.0 × 2.8 m` cantilevered viewing balcony projecting south past the parapet to `z = -5442.2`, supported on two angled painted-iron brackets (`#34474b`, matching `damhead_outlet.py`'s `iron`) bearing directly onto the existing `x = 6392` and `x = 6408` buttresses. Gives visitors clear dual sightlines: south down the `92 m` battered face toward the river arch and The Branches towers, and north across the low upstream parapet straight onto the `16 m` bell-mouth overflow (`(6400, -5520)`) and six-arm reservoir.
   - **Single interpretive panel:** One slanted stone-and-brass lectern (`1.40 × 0.85 m`, blank `sign_panel` for future approved text on the 1913 dam and drowned Lower Street) set inside the east wing of the overlook (`x = 6404.5, z = -5443.2`). **No storefront, kiosk, or vendor stall on the crest.**
3. **Zone C — East Bank Link to Rowing Landing (`x = 6480..6520`, `y = 34.35 → 34.00 m`):**
   - Flush-ramped `3.0 m` stone crosswalk at the east feather (`x = 6484`) moves walkers to the north shoulder of `damhead_service`.
   - A `2.6 m` cream-stone footpath with low warm bollards runs `35 m` along `z = -5455.5..-5452.9` straight into the existing `damhead_rowing_bank` switchback head at `(6519.75, -5455.0, y = 34.00 m)`, connecting seamlessly down to the boathouse terrace (`30.55 m`) and onward east along `damhead_service` toward East 1's P1 public parking & reservoir path.
4. **Zone D — Reserved Gauge House Service Access (`x = 6358..6376`):**
   - Install a closed waist-high painted-iron service gate (`1.05 m` tall, matching `damhead_outlet.py`'s `iron`) across the existing `3.0 m` north parapet opening (`x = 6373..6376, z = -5455.0`). Keeps the Gauge House and upstream working platform clearly operational and separated from foot traffic while allowing maintenance entry.

## 4. Access Paths Summary (Step-Free Continuity)

- **Pedestrian loop:** West 1 station ramp (`35.04 m`) → existing `branches_reservoir` upper walk (`4.0 m` wide, down to `34.035 m` at `(6296, -5461)`) → Zone A rim walk & west crosswalk (`2.8 m`, max grade `4.4%`) → Zone B South Crest Promenade (`2.8 m`, level `34.50 m`) + Central Spillway Overlook (`16 × 2.8 m`) → east crosswalk & Zone C north-shoulder link (`2.6 m`, `4.4%` grade to `34.00 m`) → existing `damhead_rowing_bank` switchback (`3.0 m`, `~8.3%` grade to `30.55 m` boathouse terrace) and onward east to East 1 / P1.
- **Maintenance vehicles:** Enter from `damhead_service` (`x = 6488`), drive unbroken along the `6.2 m` north crest lane (`z = -5454.5..-5448.3`), access the Gauge House gate at `x = 6373..6376`, and turn cleanly on the unobstructed `26 × 18 m` west turnaround pad (`x = 6286..6312`) without reversing.

## 5. Stated Assumptions & Review Gates

1. **`damhead_outlet.glb` stays standalone:** Per `docs/damhead_reservoir.md:47`, the dam and its permanent water cutout remain independent of streamed towers. If approved, the proposed walk/overlook/gate should be built as a lightweight companion dressing model/scene aligned to `(6400, 0, -5450)` — never merging into tower blocks or modifying the permanent water mesh.
2. **Protected south terrain untouched:** Zero earthwork edits inside `x = 6100..6880, z = -5640..-5425`. All new decks sit flush atop existing graded slabs (`34.035 m`, `34.35 m`, `34.00 m`) or cantilever over air from the `x = 6392` and `x = 6408` buttresses.
3. **Crosswalk safety assumption:** Two flush crosswalks at the east/west crest feathers (`x = 6316` and `x = 6484`) assume `damhead_service` carries low-speed maintenance/local traffic only (`speed: 9 m/s` in `region.json:107`, zero through-traffic). If through-traffic is ever routed across the dam, north-side sidewalk continuation with a separated crossing would be required instead.
4. **Proposed in-game review views (after approval, before any placement ships):**
   - *West threshold*: `(6288, 36.2, -5464)` looking east toward `(6335, 34.8, -5450)` (checks join with `branches_reservoir` and turnaround clearance).
   - *Spillway overlook*: `(6384, 36.2, -5446)` looking southeast toward `(6404, 34.5, -5442)` (checks balcony bracket bearing, brass handrail, interpretive lectern, and sightline toward the Branches arch).
   - *Downstream silhouette from below*: `(6400, 12.0, -5330)` looking north toward `(6400, 32.0, -5445)` (verifies the 1913 concrete face, buttresses, and turbine hall stay visually dominant).
5. **Walaby decisions needed before modeling:**
   - Approve South Promenade + `16 × 2.8 m` cantilevered Spillway Overlook vs. keeping the walkway flush within the existing `9.0 m` crest with no overhang?
   - Confirm single blank interpretive lectern at the overlook (no commercial kiosk on crest) and closed iron service gate at the Gauge House opening?
