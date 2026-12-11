# Street Reference Notes — Three Midwest Drive Captures (`1,019` Stills / `86` Contact Sheets)

**Source:** `.test/research/streets/` (`manifest.json`, generated locally by `tools/pc_relay.py` at 1 still per 5 s, `3x4` contact sheets = 60 s per sheet).
**Verification note:** Video manifest counts and `video_1/sheet_001.jpg` signage/lane OCR are verified directly; remaining sheet-by-sheet visual specifics should be sampled on local disk at the sheet indices mapped below before authoring new block `.tscn` art.

---

## 1. Capture Inventory
* **`video_1` (Downtown State-Capital Arterial — `312` stills, `26` contact sheets, ~26 min):**
  * Multi-lane divided downtown avenue leading toward a civic/capitol axis, mid-rise brick and stone commercial blocks (`3–6` storeys), ground-floor independent retail (`"FOR LEASE"`, beauty supply, takeout storefronts) under older upper-floor masonry, mast-arm traffic signals over 4–5 lane urban cross-sections, parallel kerbside parking bays, and campus-edge retail strips.
* **`video_2` (Mid-Size Post-Industrial Grid — `403` stills, `34` contact sheets, ~33.5 min):**
  * Older 2–3 storey brick downtown core transitioning rapidly into wide arterial strips, surface parking lots breaking up the street wall, railway grade crossings, utility poles with overhead wire spans (`core/square.gd` `WIRE_PIECES`), weathered painted ghost signs (`core/shopfront.gd` `"ghosts"`), and single-storey detached commercial pads before residential bungalows.
* **`video_3` (Urban Interstate Trench & Viaduct Corridor — `304` stills, `26` contact sheets, ~25.3 min):**
  * Multi-lane urban motorway (`6–8` lanes + paved shoulders + concrete Jersey median), depressed retaining-wall cuts (`core/ways.gd` `"cut": true`, `CUT_BANK`, `WALL_THICK`) alternating with elevated bridge decks over city grid streets, overhead green truss exit gantries, high-mast luminaire poles, and tall roadside billboards (`core/ads.gd` `"over_road": 4.5`, angled `aim: 200` + `toe: 8` degrees).

---

## 2. Direct Takeaways for `Open City` (`make_region.py`, `ways`, `shopfront.gd`, `ads.gd`)

1. **Break the Continuous Downtown Street Wall With Surface Lots (`video_1` & `video_2`):**
   * Real Midwest downtown blocks rarely hold 100% perimeter masonry outside the 4–6 prime blocks; 15–25% of corner or mid-block parcels are low asphalt parking pads, narrow service alleys, or single-storey infill with `"FOR LEASE"` / whitened glass (`shopfront.gd` `"empty"` share `0.08–0.12` in outer commercial rings).
2. **Ground-Floor Tenant vs Upper-Floor Masonry Contrast (`video_1/sheet_001`):**
   * Even where one landlord owns the upper brick block, ground-floor bays split into distinct 6–9 m narrow storefronts with contrasting lit box fascias and window posters (`Shopfront.who` tenant under corporate landlord).
3. **Mast-Arm Signals & Channelised Turn Lanes on Wide Avenues (`video_1`):**
   * `city.gd` already supports `"masts": [{"kinds": ["avenue"], "min_width": 12, "model": "base:models/traffic_light_mast.glb"}]`—ensure every 4+ lane arterial in the main city grid uses `"avenue"` width (`>= 14 m`) so mast arms replace kerbside posts automatically.
4. **Motorway Cut-to-Deck Transitions & Gantry Rhythm (`video_3`):**
   * Urban interstate approaches read immediately as Midwest freeway when retaining-wall cuts (`ways.gd` `"cut"`) carry cross-street girder bridges every `200–300 m`, flanked by setback billboards (`back: 9–12 m`, `over_road: 4.5 m`) and exit truss signs `250 m` before each `ramp` split.
