
### What was not read
- `docs/towns/nw_spec.md` does not exist in this checkout (checked `docs/towns/` and searched all of `docs/`).
- Did not read all 1.08 MB of [region.json] line-by-line; queried all cells, ways, rivers, earthworks, districts, and terrain corner heights around Tolvermill (`x = -7000..-5600`, `z = -7500..-6100`).
- Did not run Godot or visually render `.png` textures (inspected `.glb` binaries and `art/*.py` generators directly).

---

### Findings (14, worst first)

#### 1. Entire `[-65, -67]` square (`nw_65_67`, Mill Overlook) is submerged 3.1–3.8 m underwater in the Wend River
- **File & line:** [nw_65_67.tscn], [make_nw_tolvermill.py], [region.json] (`rivers.main` & `heights`)
- **Quote:**
  > `M(s, "TollKiosk", STANDIN["toll_house"], -6478.0, -6728.0, 0.0)` ([make_nw_tolvermill.py])
- **What is wrong:** River `main` (width 60 m) runs directly through `[-6482.8, -6729.8]`. In `region.json`, corners `[-65,-67]`, `[-64,-67]`, and `[-64,-66]` are all `-4.0 m` (`water_level = 0`), and `mill_falls`'s `Banks` is also `-4.8 m` across the channel there (under `Pool`/`Inlet` at `y = 1.46..2.62 m`). None of `nw_65_67`'s nodes use `stand_at`, so `TollKiosk` (height `3.36 m`, terrain `-3.62 m`, 1.6 m from river centerline), `PullOff` (`-3.19 m`), `OverlookSign` (`-3.49 m`), `OverlookRail` (`-3.76 m`), and `Car1`/`Car2` (`-3.10 m`, `-3.28 m`) all stand directly on the submerged riverbed.
- **What a player would see:** The tourist kiosk, overlook rail, sign, gravel pull-off, and both parked cars completely underwater in the Wend River above the dam.
- **Sureness:** Seen in the file.

#### 2. Covered boat slips (`Slips`) in `nw_65_66` are buried inside `mill_falls`'s solid grassy `Banks` and cut off from the boardwalk by 5.1 m of open water
- **File & line:** [nw_65_66.tscn], [nw_65_66.tscn], [mill_falls.tscn]
- **Quote:**
  > `[node name="AtSlips" type="Node3D" parent="Buildings"]`
  > `transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 18, 0, 22)` ([nw_65_66.tscn])
- **What is wrong:** `nw_boat_basin` lowers the map terrain to `-5.0 m`, but `mill_falls.tscn`'s `Banks` is an independent solid trimesh (`reach = Vector2(-125, 125)`, `run = Vector2(-125, 45)`). Transformed into `MillFalls` local coords, `Slips` at `(-6482, -6578)` sits at `(-118.9, -24.8)` (corners `x = -120.2..-109.5`), inside `Banks`, whose solid ground stands at **+1.19 m to +2.30 m** above water—straight through the boat slips' `0.9 m` deck and water stalls. Separately, `Boardwalk` ends at `x = -6495.7, z = -6573.0` while `Slips` starts at `x = -6490.63`, leaving a **5.1 m open-water gap** (and 9.7 m to `Berth1` at `x = -6486`) with no connecting dock.
- **What a player would see:** A grassy hillside cutting through the covered boat slips above water level, and no dry way to walk from the Launch 2 boardwalk to the slips or moored boats.
- **Sureness:** Seen in the file (exact transform math against [banks.gd]).

#### 3. Wharf fishing pier (`Pier`) in `nw_64_66` has its landward entrance buried 2–3 m inside `mill_falls`'s `Banks` with no way down
- **File & line:** [nw_64_66.tscn], [kit_water_fishing_pier.py]
- **Quote:**
  > `[node name="AtPier" type="Node3D" parent="Buildings"]`
  > `transform = Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, 24, 0, 8)`
  > `script = ExtResource("stand_at")`
  > `height = 0` ([nw_64_66.tscn])
- **What is wrong:** `kit_water_fishing_pier` has its walk deck at `y = +0.90 m` and land steps at `z = +3.0..+4.2 m` (`y = +0.10..+0.90 m`). Rotated `-90°` at `(-6376, -6592)`, the landward end (`x = -6380.2, z = -6595.1..-6585.3`) lies inside `mill_falls`'s west bank (`mill (-50.1.. -42.4, 44.5..50.6)`), where `Banks` rises to **`y = 2.76..4.0 m`**—burying the pier entrance 1.9–3.1 m inside solid rock/earth, while the wharf buildings sit at `height = 4` with no stairs or ramp down to the pier.
- **What a player would see:** A fishing pier jutting out of the side of a 4 m stone embankment with its entry steps swallowed by the bank and no walkable path from the wharf.
- **Sureness:** Seen in the file.

#### 4. Mill Porch `FlourCounter` and `FlourSack1..3` block the mill's east front door and intersect the existing porch bench
- **File & line:** [mill_falls.tscn], [make_nw_tolvermill.py], [mill.py] & [mill.py]
- **Quote:**
  > `boxes = [{"size": [0.7, 1.0, 2.2], "at": [62.0, 5.1, 3.1], "color": "#8a6a48", "name": "FlourCounter"}, ... {"size": [0.45, 0.55, 0.34], "at": [62.0, 4.875, 1.6], "color": "#d8c9a0", "name": "FlourSack1"}, {"size": [0.45, 0.7, 0.34], "at": [62.0, 4.949999999999999, 1.1500000000000001], "color": "#d8c9a0", "name": "FlourSack2"}, {"size": [0.45, 0.4, 0.34], "at": [62.25, 4.8, 1.4000000000000001], "color": "#d8c9a0", "name": "FlourSack3"}]` ([mill_falls.tscn])
- **What is wrong:** In `mill.glb`'s frame (`x_set = 56 + z_m`, `z_set = 4.5 - x_m`), the mill's south wall is at `z_m = 5.5` with its second doorway at `x_m = 2.8` (width 1.2 m: `x_m = 2.2..3.4`) and a solid porch bench at `x_m = -0.8..+0.8, z_m = 5.75..6.15`. `FlourCounter` spans `x_m = 0.3..2.5, z_m = 5.65..6.35`—clipping 0.5 m into the solid bench and blocking the west side of the doorway 15 cm outside the wall—while the solid `FlourSack1..3` (`x_m = 2.9, 3.35, 3.1`, `z_m = 6.0..6.25`) block the rest of the doorway.
- **What a player would see:** A wooden counter fused into a porch bench and solid flour sacks barricading the mill's east front entrance.
- **Sureness:** Seen in the file.

#### 5. Covered bridge bollards float 15–17 cm above the sloped approaches and leave >2 m gaps on both sides for a sedan to drive around
- **File & line:** [mill_falls.tscn] & [mill_falls.tscn], [make_nw_tolvermill.py]
- **Quote:**
  > `models.append({"model": "res://mods/base/models/kit_lot_bollard.glb", "at": [x, 6.5 if apron == "East" else 6.5, z], "yaw": 0,` ([make_nw_tolvermill.py])
- **What is wrong:** `covered_bridge.glb` ends at `x_set = -40.0` and `+48.0`. Placing bollards at `x = 50.0` and `-41.8` puts them ~2 m down `Banks`'s sloped approaches (`6.5` down to `4.3` over 26 m), where ground height is `6.33 m` (east) and `6.35 m` (west), while `kit_lot_bollard.glb` starts at `y = 0.00` (no buried footing)—leaving all 6 bollards floating **15–17 cm off the ground**. Worse, the 3 bollards only span `z = -11.38..-7.62` (3.76 m) across a 7.0 m bridge portal (`z = -13.0..-6.0`) and 8.5–9.0 m embankment (`z = -14.0..-5.0`), leaving **2.1–2.6 m wide gaps** past the outer posts.
- **What a player would see:** Six bollards hovering visibly off the sloped bridge ramps, and any 1.8 m car able to steer around the outside bollards onto the covered bridge.
- **Sureness:** Seen in the file.

#### 6. Ten raw 14–23 flat-material `.glb` buildings (no `_far.glb`) remain active in `mill_falls.tscn`'s `Village`, violating the 1-material gate and duplicating town landmarks
- **File & line:** [mill_falls.tscn], [nw_tolvermill_blocks.md] & [nw_tolvermill_blocks.md]
- **Quote:**
  > `buildings = [{"id": "house_1", ..., "model": "res://mods/base/models/mill_frame_house.glb", ...}, {"id": "house_2", ..., "model": "res://mods/base/models/mill_boarded_house.glb", ...}, ..., {"id": "store", ..., "model": "res://mods/base/models/mill_store.glb", ...}, {"id": "church", ..., "model": "res://mods/base/models/mill_church.glb", ...}, ..., {"id": "pharmacy", ..., "model": "res://mods/base/models/mill_pharmacy.glb", ...}]` ([mill_falls.tscn])
- **What is wrong:** The spec's hard rule states `"zero raw 13–24-mat .glb models may be placed"`, and `make_nw_tolvermill.py`'s `check()` ignores `mill_falls.tscn` entirely. `mill_falls.tscn`'s `Village` still instantiates 10 unbaked flat-material models with no `_far.glb`: `mill_pharmacy` (23 mats), `mill_laundromat` (20), `mill_store` (19), `mill_boarded_house` (19), `mill_church` (18), `mill_garage` (18), `mill_glebe_duplex` (17), `mill_cafe` (16), `mill_frame_house` (15), `mill_works_shelter` (14)—spilling across `[-64,-67]`, `[-63,-67]`, and `[-64,-68]`.
- **What a player would see:** High draw-call flat-shaded legacy buildings right beside Tolvermill, including a second general store, second church, second cafe, and second bus shelter ~100 m away from the newly built ones.
- **Sureness:** Seen in the file.

#### 7. Half-built construction sites (`kit_house_frame_painted` — open studs, no roof, porta-potty, `"MUM + DAD"` chalk) are placed as 4 "lived-in" homes and the 1834 parsonage
- **File & line:** [nw_61_69.tscn], [nw_62_67.tscn], [nw_62_69.tscn], [kit_house_frame_painted.py] & [kit_house_frame_painted.py]
- **Quote:**
  > `"""The painted house being built: today's kit_house_frame (a 9 x 14 m slab, open stud walls, bare trusses half decked, a banded stack of lumber and a portable toilet) drawn the painted way.` ([kit_house_frame_painted.py])
  > `r.letters("MUM + DAD", 6.7, 11.0, 0.5, "#4a7ad0", **chalk)` ([kit_house_frame_painted.py])
- **What is wrong:** Both the spec and generator mistook `kit_house_frame_painted` (a house *framing* construction site) for a finished wood-frame house (`mill_frame_house`). It is placed as the 1834 church's `Parsonage` (`nw_62_69`), the "lived-in" `Home` with a porch rocker beside it (`nw_61_69`), and both "lived-in" south green houses (`nw_62_67`). Its slab texture also contains British `"MUM + DAD"`, violating the American English rule ([nw_tolvermill_blocks.md]).
- **What a player would see:** Four half-built timber skeletons with portable toilets, `"OUR HOUSE SOON!"` banners, and `"MUM + DAD"` chalked on concrete slabs where finished lived-in houses and an 1834 parsonage belong—and a porch rocker sitting on bare grass with no porch.
- **Sureness:** Seen in the file.

#### 8. Multiple checks in `tools/nw_tolvermill_blocks.gd` cannot fail on real faults they claim to guard
- **File & line:** [nw_tolvermill_blocks.gd], [nw_tolvermill_blocks.gd], [nw_tolvermill_blocks.gd], [nw_tolvermill_blocks.gd], [nw_tolvermill_blocks.gd]
- **Quote:**
  > `for deep: float in [front - box.get_center().z, 4.5, 3.0]:      # (porches differ: the deepest first)` ([nw_tolvermill_blocks.gd])
  > `if roundi((p.x + q.x) * 0.005) != k.x or roundi((p.y + q.y) * 0.005) != k.y:` ([nw_tolvermill_blocks.gd])
  > `for i in 11:                                  # every 30 cm a sedan's middle could take between the outer posts` ([nw_tolvermill_blocks.gd])
- **What is wrong:**
  1. **N1 (`_doors`) on `Church`:** `kit_country_church_painted` projects a 3.8 m bell tower out to `z = 12.03` while the 10 m nave wall sits at `z = 8.0`. When `deep = 3.0`, `_way_in` walks from `z = 13.23` to `z = 9.03` across empty front lawn at `x = -5.0..-2.0` beside the tower—so blocking the actual church doorway still passes N1. (`--break=shut` only fails because line 191 spawns a wall `box.size.x + 2.0` wide across the entire yard.)
  2. **N3 (`mill_town_bridge`):** `mill_town_bridge` runs through squares `[-64..-67, -68]` and `[-68, -67]`, none of which are in Tolvermill's 23 squares—so line 122 skips **100% of `mill_town_bridge`** (0 m checked).
  3. **N2 (bollards):** Sweeps only `z = -11.0..-8.0` between the outer posts, never testing the >2 m gaps outside `z = -11.3` and `-7.7`.
  4. **N6 (`OverlookBench`):** If `bench.glb` fails to load or benches are deleted, `ours.find_children("OverlookBench?", ...)` is empty and the `for` loop executes 0 times with no `FAIL`.
  5. **N4 (Launch 2 depth):** All 6 sample points (`line 329`) map to `mill x = -159.9..-131.4`, just outside `Banks`'s `-125` boundary, completely missing the solid `Banks` mound burying `Slips` (`x = -118.9`).
- **What a player would see:** Automated check reports `NW_TOLVERMILL_BLOCKS: PASS` even with a blocked church door, blocked `mill_town_bridge`, bypassable bridge bollards, missing overlook benches, and buried boat slips.
- **Sureness:** Seen in the file.

#### 9. Painted gravel lanes and footpaths fail to meet the next square, dead-ending into grass, trees, or the back of a house
- **File & line:** [nw_61_68.tscn], [nw_61_70.tscn], [nw_62_70.tscn] & [nw_62_70.tscn], [nw_63_68.tscn], [nw_63_67.tscn], [nw_66_66.tscn]
- **Quote:**
  > `P(s, "Lane", -6150, -7010, -6062, -7004, GRAVEL)` ([make_nw_tolvermill.py])
  > `P(s, "Footpath", -6349, -6781, -6310, -6779, DIRT)` ([make_nw_tolvermill.py])
- **What is wrong:**
  - `nw_61_70.Lane` (continuing from `nw_60_70.Lane`) hits the west border `x = -6150` at `z = -7010..-7004`, directly into `nw_62_70`'s scattered oak trees (`x = -6164..-6152`) and the rear of `Ranch` (`-6174, -7000`), 42 m short of `nw_62_70.Bulb` (`x = -6192`).
  - `nw_61_68.Lane` hits `x = -6150` at `z = -6810..-6802`, where `nw_62_68` has only grass (46 m south of `mill_town_street_ew` at `z = -6850`).
  - `nw_63_68.ShopLane` stops 5 m short of `mill_town_street_ns` (`x = -6255` vs `-6250`) and dead-ends at `-6348` into empty `[-64,-68]`.
  - `nw_63_68.Footpath` (spec: "footpath west to `[-64,-67]`") runs due west at `z = -6780` into `[-64,-68]` instead of `[-64,-67]`; `nw_63_67.PathToGreen` stops at `z = -6750` into empty grass in `nw_63_68`; `nw_66_66.GateRoad` stops at `z = -6550`, 18 m short of `nw_66_65.Midway` (`z = -6532`).
- **What a player would see:** Gravel lanes and dirt paths terminating abruptly at square seams against grass, trees, or the backs of buildings.
- **Sureness:** Seen in the file.

#### 10. All 8 new Tolvermill painted models (plus `oxgate_river_boat_shed` and `kit_bay_rows_6_painted`) are missing from `mods/base/painted.json`
- **File & line:** [block_scene.gd], [night_glass.gd], [painted.json]
- **Quote:**
  > `var mean := str(NightGlass.painted(node.scene_file_path.get_file().get_basename()).get("color", ""))` ([block_scene.gd])
- **What is wrong:** `mill_boarded_house_painted`, `mill_boathouse_painted`, `mill_cafe_painted`, `mill_festival_pavilion_painted`, `mill_post_office_painted`, `mill_store_painted`, `mill_works_shelter_painted`, `nw_covered_boat_slips_painted`, `oxgate_river_boat_shed`, and `kit_bay_rows_6_painted` have no entries in `mods/base/painted.json`. Without an entry, `BlockScene` falls back to the white base albedo of the painted material for far-view/map boxes, and `NightGlass.paint_windows` returns `0` immediately.
- **What a player would see:** All 7 Tolvermill landmarks appear as bright white boxes from far away and on the map, and stay completely dark at night (none of their painted windows light up after dusk).
- **Sureness:** Seen in the file.

#### 11. Models wrapped in `stand_at` (`Wharf_Bait`, `Wharf_Tap`, `Slips`, `Pier`) never get `_far.glb` attached or night windows lit
- **File & line:** [nw_64_66.tscn], [nw_65_66.tscn], [block_scene.gd] & [block_scene.gd]
- **Quote:**
  > `if node.scene_file_path != "":     # (item 810: a painted model's windows at night, and its far version)`
  > `    NightGlass.paint_windows(node, node.scene_file_path.get_file().get_basename())`
  > `    attach_far(node, node.scene_file_path)` ([block_scene.gd])
- **What is wrong:** Because `AtWharf_Bait`, `AtWharf_Tap`, `AtSlips`, and `AtPier` have a script (`stand_at.gd`), `BlockScene._gather` treats the wrapper `Node3D` as the piece rather than recursing to its instanced child `.glb`. On the wrapper, `node.scene_file_path` is `""`, so `NightGlass.paint_windows`, `attach_far`, and `_far_of` preloading are skipped completely (and `metadata/pad = false` omits them from `block["buildings"]`).
- **What a player would see:** Wharf buildings stay unlit at night, render at full near-LOD forever with no far-model switch, and have no far-view/map stand-in when the square is unloaded.
- **Sureness:** Seen in the file.

#### 12. Untextured multi-material props (4–8 flat materials) slip past `PROPS`, and `Clinic`'s Wendwater teal `wall_tint` is silently ignored
- **File & line:** [make_nw_tolvermill.py] & [make_nw_tolvermill.py], [nw_61_68.tscn], [look.gd]
- **Quote:**
  > `PROPS = {"kit_porch_rocker", "kit_fencerow_grown_a", "kit_mailbox_rural_4", ..., "ferry_shelter", "ferry_board", "kit_pond_weir", "kit_lot_bollard", ..., "kit_water_fishing_pier", ...}` ([make_nw_tolvermill.py])
  > `metadata/wall_tint = "#c4e0dc"` ([nw_61_68.tscn])
  > `const TINTED_ROLES := ["wall"]` ([look.gd])
- **What is wrong:** `check()` exempts everything in `PROPS` from the 1-material painted-sheet and `_far.glb` checks as long as `mats < 13`, admitting 8 untextured flat-material models: `kit_fencerow_grown_a` (8 flat mats), `kit_pond_weir` (7), `kit_lot_bollard` (7), `kit_mailbox_rural_4` (6), `kit_water_fishing_pier` (6 flat mats, `_far.glb` has 4 flat mats), `ferry_board` (5), `ferry_shelter` (4), and `kit_porch_rocker` (4). Separately, `Clinic` (`kit_ranch_house_painted.glb`) only has material role `"painted"`, not `"wall"`, so `Look.wall_tint` sets `take_tint = 0.0` and ignores `metadata/wall_tint = "#c4e0dc"`.
- **What a player would see:** Extra flat-shaded draw calls on untextured props (and no far LOD on most of them), and a Wend County Clinic indistinguishable from the plain residential ranch houses instead of having Wendwater teal walls.
- **Sureness:** Seen in the file.

#### 13. Real-world government name (`"U.S. POST OFFICE"` / `"U.S. MAIL"`) and conflicting building signage (`"GREEN SIDE CAFE"` vs `"EARLY SHIFT CAFE"`; closed fire bay left wide open)
- **File & line:** [mill_post_office_painted.py] & [mill_post_office_painted.py], [mill_cafe_painted.py], [nw_62_68.tscn] & [nw_62_68.tscn]
- **Quote:**
  > `r.fill("#223b59", sg.write(r, "U.S. POST OFFICE", "roman", 3.80, 3.16, 0.20, track=0.06))` ([mill_post_office_painted.py])
  > `r.fill("#f5eedc", sg.write(r, "GREEN SIDE CAFE", "gothic", 3.5, 2.80, 0.16, track=0.06))` ([mill_cafe_painted.py])
  > `text = "EARLY SHIFT CAFE"` ([nw_62_68.tscn])
- **What is wrong:** `mill_post_office_painted.glb` paints `"U.S. POST OFFICE"` on its fascia and `"U.S. MAIL"` on its drop box (real country/government agency branding; `BAD_WORDS` does not inspect model textures). In `nw_62_68`, `mill_cafe_painted` displays `"GREEN SIDE CAFE"` on the building while the yard sign directly outside calls it `"EARLY SHIFT CAFE"`, and `FireHouse` (`kit_fire_house_painted`) has a wide-open 22.8 m walkable/drivable bay despite `FireSign` stating `"Bay closed Sun–Wed"`.
- **What a player would see:** Real-world `"U.S. POST OFFICE"` / `"U.S. MAIL"` signage on the post office, two contradictory names on the same cafe, and an open firehouse bay behind a "Bay closed" sign.
- **Sureness:** Seen in the file.

#### 14. Launch 2 `AtGangway` and `AtBoardwalk` spill outside `nw_65_66`'s 100 m bounds into `nw_65_65`, plus spec items still missing or stand-in
- **File & line:** [nw_65_66.tscn], [nw_65_65.tscn], [nw_tolvermill_blocks.md] & [nw_tolvermill_blocks.md]
- **Quote:**
  > `[node name="AtGangway" type="Node3D" parent="Bits"]`
  > `transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -11.6, 0, 51)` ([nw_65_66.tscn])
- **What is wrong:** `nw_65_66`'s `AtGangway` sits at local `z = 51` (1 m past the `±50 m` square edge, inside `nw_65_65`), and `AtBoardwalk` (`z = 40`, length 26 m) extends to `z = 53`; `make_nw_tolvermill.py`'s boundary check only checks `s["models"]`, never `s["bits"]`. Also, against `nw_tolvermill_blocks.md`: all 23 squares are built in `region.json`, but `nw_65_65` has no `kit_boardwalk`, `nw_65_66` spawns 3 `base:motorboat`s with no `aluminum_skiff` or boat-trailer props (and pours `Ramp`/`Boardwalk` as untextured `Bits` boxes), and the 6 landmarks (`mill_clinic`, `mill_cider_house`, `mill_toll_house`, `mill_cooperage`, `mill_township_hall`, `mill_miller_house`) remain missing `.glb`s using residential kit stand-ins (e.g., `TownshipHall` still carries `"IF ITS BROKE BRING IT IN"` from `kit_foursquare_painted`).
- **What a player would see:** Launch 2's gangway and south boardwalk end popping in/out with `nw_65_66` while standing inside `nw_65_65`, flat untextured box docks/ramp, and generic residential kit stand-ins (with mismatched painted signs) at 6 landmark lots.
- **Sureness:** Seen in the file.

Opened 23 of the 23 squares.
