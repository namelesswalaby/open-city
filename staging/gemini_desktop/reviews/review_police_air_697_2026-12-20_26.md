# Antagonistic Review — Round 26 (Kind 2: Design Before Build — Item `697`, `docs/police_air.md`)

*Rule 6 Execution Notice: Godot was **not** run during this review (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data files at `main` (`6d6d144ef` / `5e6991f90`), `[MODELED]` with explicit trigonometric and kinematic arithmetic, or tagged `[UNCHECKED]` where runtime execution is required.*

## Single Review Question

Does the item `697` design proposal in `docs/police_air.md` (police helicopter camera cone, searchlight tracking, cover filtering, weather reach, car-swap re-acquisition, and `--pursuit` checks) hold against the live pursuit, vehicle searchlight, weather, and tree-collision code in `mods/base/scripts/police.gd`, `core/vehicle.gd`, `mods/base/vehicles/helicopter.json`, `mods/base/weather/states.json`, and `core/city.gd`?

## Read

- `docs/police_air.md:1-40`
- `mods/base/scripts/police.gd:74-75, 150, 173-183, 355-368, 504-561, 632-782`
- `mods/base/police/response.json:3-4, 23-24`
- `core/vehicle.gd:211-212, 871, 2182, 3080-3125`
- `mods/base/vehicles/helicopter.json:5`
- `mods/base/weather/states.json:8-15`
- `core/baked.gd:93-94`, `core/main.gd:4507, 5315-5349`
- Commit read: `6d6d144ef` (`5e6991f90` staging head, 2026-12-20)

## Summary Table

| ID | Severity | Confidence | Defect in `docs/police_air.md` vs. Live Code | Player / Check Impact |
| --- | --- | --- | --- | --- |
| `R26-1` | P0 | `shown` | `90 m` altitude + `50 m` orbit (`102.96 m` slant, `338 ft`) exceeds weather-scaled `reach` (`70 m` fog, `84 m` storm today; `35 m` fog, `73.5 m` rain if double-scaled) | Helicopter is 100% blind directly over an open field in fog, storm, or rain |
| `R26-2` | P0 | `shown` | Tree crowns are collisionless `MultiMeshInstance3D` batches while parked/traffic cars hit `0xFFFFFFFF` | Exact opposite of spec: tree crowns hide nobody, parked cars block air sight |
| `R26-3` | P0 | `shown` | `vehicle.gd:2182` clobbers `searchlight_at` from `searchlight_follow`; `searchlight_dir()` is `Vector3.ZERO` by day; `range: 110` cuts off during outward sweep | Visual night beam diverges from host sight cone and vanishes past `63 m` horizontal offset |
| `R26-4` | P1 | `shown` | Godot `SpotLight3D.spot_angle` (`11 deg`) is a **half-angle** (`22 deg` full cone); `"10 m outside the beam"` from center is only `5.55 deg` off-axis | Lit players stand unseen inside the outer light pool; `--pursuit` beam test passes/fails on the wrong geometry |
| `R26-5` | P1 | `shown` | Ground `LOSE_RADIUS` (`35 m`, no LOS) blocks level drain under a bridge; `25 deg/s` at `103 m` sweeps at `44.9 m/s` (`100.5 mph`) | `--pursuit` bridge-drain check fails when a cruiser stops on the deck overhead; sharp turns (`22-45 mph`) and sprints (`15 mph`) never slip the cone |
| `R26-6` | P1 | `shown` | Re-acquisition rule checks only `same_car or dist <= 40 m` | Exiting Car A inside a `60 m` deck and walking out on foot in plain daylight grants permanent immunity from the helicopter |

## Detailed Findings & Minimal Proposals

### `R26-1` (P0, `shown`) — `90 m` Flight Altitude + `50 m` Orbit Exceeds Weather-Scaled Sight Reach, Blinding the Helicopter in Open Country

- **Evidence:**
  - `[READ docs/police_air.md:25, 27]` Proposes `"height": 90` and circling `50 m` out, plus shrinking reach in weather (`"weather": fog 0.5, heavy rain 0.7`).
  - `[MODELED]` At `90 m` height and `50 m` horizontal orbit radius, slant range from aircraft to target on flat ground is `sqrt(90^2 + 50^2) = 102.96 m` (`337.8 ft`). Even hovering directly overhead (`0 m` horizontal offset), vertical distance is `89.0 m` (`police.gd:779` starts at `v.global_position + Vector3.DOWN * 1.5` to `p.global_position + Vector3.UP` at `:529`, net `87.5 m`).
  - `[READ mods/base/police/response.json:4, 23]` & `[READ mods/base/scripts/police.gd:360-367, 526, 777]` `sees()` already computes `reach = 70.0 * _seen_share()`, where `_seen_share()` reads `Weather.now().get("seen", 1.0)`. `_air_sees()` then tests `v.global_position.distance_to(at) > reach * air.sight` (`2.0`, giving `140.0 * _seen_share()`).
  - `[READ mods/base/weather/states.json:10, 13, 15]` Live weather `"seen"` multipliers are `0.75` (rain), `0.6` (storm), and `0.5` (fog).
  - `[MODELED]`
    - **Without** adding `air.weather`: max air reach is already `140 * 0.5 = 70.0 m` in fog and `140 * 0.6 = 84.0 m` in storm — **both shorter than `102.96 m` orbit slant and shorter than `87.5 m` vertical altitude**.
    - **With** `docs/police_air.md:25`'s `"weather"` multiplied on top of `reach`: max air reach drops to `35.0 m` in fog (`140 * 0.5 * 0.5`), `73.5 m` in rain (`140 * 0.75 * 0.7`), and `58.8 m` in storm (`140 * 0.6 * 0.7`). In every wet or foggy state, the helicopter cannot see the ground directly beneath its own skids.
- **Proposal (`mods/base/police/response.json`, `mods/base/scripts/police.gd`):**
  Compute air sight distance from an explicit `"air.range": 180.0` `# [NEW]` (unscaled by ground `reach`), multiplied **once** by `air.weather` (or `_seen_share()` floored above `hypot(height, orbit)` unless fog explicitly grounds/blinds orbit beyond a lower fog-orbit altitude):
  ```gdscript
  # mods/base/scripts/police.gd (_air_sees)
  var base_range := float(conf.get("range", 180.0)) # [NEW]
  var w_id := str(Weather.now().get("id", "clear")) # [NEW]
  var w_mult := float((conf.get("weather", {}) as Dictionary).get(w_id, 1.0)) # [NEW]
  if v.global_position.distance_to(at) > base_range * w_mult:
      return false
  ```
  With `base_range = 180.0`, rain (`0.75` -> `135 m`) keeps orbit contact (`103 m`) while trimming outer search sweep, and fog (`0.5` -> `90 m`) forces the player to escape once outside a tight `0-12 m` horizontal sub-satellite footprint (or sets `"fog_height": 60.0` `# [NEW]` so fog shrinks the search margin without making `0 m` horizontal distance unreachable).

### `R26-2` (P0, `shown`) — Tree Crowns Have Zero Physics Colliders While Parked and Traffic Vehicles Block `0xFFFFFFFF`

- **Evidence:**
  - `[READ docs/police_air.md:25]` `"Cover hides you from above, and only cover does: a roof, a bridge, a tunnel, an overpass, a parking deck, the inside of a building, and tree crowns (a tree counts, a parked car doesn't)."`
  - `[READ core/baked.gd:93]` & `[READ core/main.gd:4507, 5315-5345]` Each square's `"Trees"` `StaticBody3D` contains only trunk `CollisionShape3D` solids (`out["trunks"]`) while foliage crowns are rendered via `MultiMeshInstance3D` batches with no physics shapes. A Jolt `intersect_ray` passes through every tree crown unimpeded.
  - `[READ mods/base/scripts/police.gd:530-533, 779-781]` `skip` excludes only `[p, p.get("vehicle")]`, and `_air_sees` casts with mask `0xFFFFFFFF`, accepting a hit only when `_is_police(hit.collider)` is true. Every civilian traffic car, parked car (`RigidBody3D`), pedestrian (`CharacterBody3D`), and street prop blocks the ray if it intersects the `60 deg` slant line to `p.global_position + Vector3.UP`.
- **Proposal (`mods/base/scripts/police.gd`):**
  1. Loop/step past non-cover dynamic hits (`Vehicle`, `CharacterBody3D`, `Prop`) by appending their `RID` to `exclude` (up to `6` hops) unless the hit is static world/building/bridge geometry (`StaticBody3D` / `CSGShape3D` not in `"Trees"` trunk-only bodies, or a closed roof above `at.y + 0.8`).
  2. Test tree-crown cover analytically against the loaded square's tree scatter transforms (`MultiMesh` instance origins + `"crown_radius"` `# [NEW]` ~`3.5-5.0 m` sphere centered at `trunk_top + crown_y` `# [NEW]`) along segment `(cam_origin, at)` rather than adding thousands of Jolt crown colliders to streaming squares.

### `R26-3` (P0, `shown`) — `vehicle.gd` Overwrites `searchlight_at`, Returns `Vector3.ZERO` All Day, and Cuts Off `SpotLight3D` at `110 m`

- **Evidence:**
  - `[READ mods/base/scripts/police.gd:719]` Sets `node.searchlight_follow = whom` on the host.
  - `[READ core/vehicle.gd:211-212, 871, 2182, 3084-3090]` `searchlight_at` is a replicated `NetBody` property, overwritten every host step at `:2182` (`searchlight_at = searchlight_aim_point()`), which returns `searchlight_follow.global_position` instantaneously (zero turn-rate limit), or `global_position + fwd * 22 + DOWN * 30` when `searchlight_follow == null`.
  - `[READ core/vehicle.gd:3093-3125]` `_spot` (`SpotLight3D`) is created and rotated **only** when `searchlight_lit()` (`Daylight.lamps == true`, `:3094, 3104, 3119`). During daytime (`Daylight.lamps == false`), `_spot` is `null` (or frozen at last night's basis), so `v.searchlight_dir()` (`:3099`) returns `Vector3.ZERO`. When lit, `_show_searchlight` damps `_spot` with `now.slerp(goal, clampf(delta * 2.5, 0.0, 1.0))` (`helicopter.json:5` `"turn": 2.5`), an exponential decay rate in `s^-1` that disagrees with a constant `25 deg/s` camera slew.
  - `[READ mods/base/vehicles/helicopter.json:5]` `"range": 110` (`core/vehicle.gd:3108` fallback `90.0`). `[MODELED]` From `height = 90 m` (`_spot.y = 88.9 m`), `spot_range = 110 m` reaches at most `sqrt(110^2 - 88.9^2) = 64.8 m` horizontally on level ground — only `14.8 m` past the `50 m` orbit radius, so the visible spotlight extinguishes before reaching the street during an outward search spiral or across uphill grades.
- **Proposal (`mods/base/scripts/police.gd`, `core/vehicle.gd`, `mods/base/vehicles/helicopter.json`):**
  - Keep `a["aim_dir"]` `# [NEW]` (unit `Vector3`, slewed by `move_toward` / `rotated` at `deg_to_rad(turn) * delta` rad/s) on the host in `police.gd` for both day (`cone_day`) and night (`cone_night`).
  - Leave `v.searchlight_follow = null`, add `var searchlight_locked := false` `# [NEW]` on `vehicle.gd` (skipping `:2182` when `true`), write `v.searchlight_at = cam_pos + a["aim_dir"] * 160.0` directly from `_fly_air` on the host so guests replicate the exact gameplay cone axis, and raise `helicopter.json` `searchlight.range` from `110` to `180` (or `air.spot_range` `# [NEW]`).

### `R26-4` (P1, `shown`) — Half-Angle vs. Full-Angle Mismatch (`SpotLight3D.spot_angle` vs. `"cone_night": 12`) Breaks Visual Parity and the `--pursuit` `10 m` Offset Check

- **Evidence:**
  - `[READ core/vehicle.gd:3109]` & `[READ mods/base/vehicles/helicopter.json:5]` `_spot.spot_angle = float(searchlight.get("angle", 12.0))` (`11` in `helicopter.json`). In Godot 4 (`scene/3d/light_3d.cpp`, `LIGHT_PARAM_SPOT_ANGLE`), `spot_angle` is the **half-angle** from the beam centerline to the outer rim (`11 deg` half-angle = `22 deg` full cone; `12 deg` half-angle = `24 deg` full cone).
  - `[READ docs/police_air.md:23, 36]` Proposes `"cone_day"` about `30 deg`, `"cone_night"` about `12 deg`, and a `--pursuit` check: `"at night, a player 10 m outside the beam is not seen."`
  - `[MODELED]` At `102.96 m` slant range (`60.95 deg` depression angle):
    - An `11 deg` half-angle `SpotLight3D` illuminates `102.96 * tan(11 deg) = 20.01 m` laterally from center, and stretches `24.2 m` past the ground aim point along the sight plane (`90 / tan(60.95 - 11) - 50 = 24.2 m`).
    - If `"cone_night": 12` is coded as a `12 deg` **full** angle (`6 deg` half-angle, `10.82 m` perpendicular radius), a player standing `11 m` to `20 m` from center is bathed in the searchlight on screen yet invisible to `_air_sees`.
    - Conversely, a `--pursuit` fixture placing a player `10 m` from the beam's **aim point** puts them only `atan(10 / 102.96) = 5.55 deg` off-axis — **inside** both `6 deg` and `11 deg` half-angles.
- **Proposal (`docs/police_air.md`, `mods/base/police/response.json`, `tools/pursuit.gd`):**
  Define `"cone_day_half": 15.0` `# [NEW]` and `"cone_night_half": 11.0` `# [NEW]` explicitly as **half-angles** matching `helicopter.json`'s `searchlight.angle` (`11.0`), sync `_spot.spot_angle` to `cone_night_half`, and define the `--pursuit` beam test as `10 m` outside the projected ground rim (`>= 31 m` lateral offset from aim center at `103 m` slant, or `17 deg` off-axis > `11 deg`).

### `R26-5` (P1, `shown`) — Ground `LOSE_RADIUS` (`35 m`, Zero Raycast) Defeats Under-Bridge Cooling, and `25 deg/s` at `103 m` Sweeps at `100.5 mph`

- **Evidence:**
  - `[READ mods/base/scripts/police.gd:150, 638-648, 664-671]` Every frame, any ground police vehicle or officer within `LOSE_RADIUS` (`35.0 m` 3D Euclidean distance, **no raycast**) or within `ON_THE_WAY` of dispatch forces `in_sight = true` (`lost[peer] = false`), halting `_drain_at(peer)` even when `sees(p, peer)` is `false`.
  - `[READ docs/police_air.md:33]` `"Under a bridge: a player stopped under a bridge for search seconds loses the helicopter, and the level starts to drain."` At level 4 (`4` county cruisers spawning every `3.5 s`, `response.json:10`), a cruiser stopped on the bridge deck `8-14 m` directly above the player (or within `35 m` of the abutment) keeps `in_sight == true` indefinitely, so heat never drains even after the helicopter's `40 s` search expires.
  - `[READ docs/police_air.md:24]` `"The camera turns at a set speed ('turn', about 25 deg a second). If you cross its view faster than that, by a sharp turn, a jump or a fast run under it, you slip out of the cone"`.
  - `[MODELED]` At `R = 102.96 m`, `25 deg/s` (`0.4363 rad/s`) sweeps across the ground at `0.4363 * 102.96 = 44.92 m/s` (`100.5 mph`) **relative to the moving airframe** (which itself tracks at up to `40 m/s`, `police.gd:759`). A sprinting player (`6-8 m/s` = `3.3-4.5 deg/s`), a jump, or a car making a `90 deg` city turn (`12-18 m/s` = `6.7-10.0 deg/s`) never approaches `25 deg/s`, and a player cannot "run under" an aircraft orbiting `50 m` horizontally away.
- **Proposal (`mods/base/police/response.json`, `tools/pursuit.gd`):**
  1. In `tools/pursuit.gd`'s air-evasion cases, either suppress ground units (testing the air state machine in isolation, then testing combined level-4 evasion where the player also clears `35 m` of ground units) or gate `LOSE_RADIUS` across vertical separations `absf(off.y) > 6.0` `# [NEW]` when `sees()` is false so a cruiser parked on an overpass deck `10 m` overhead cannot smell a hidden player underneath.
  2. Lower `"turn"` to `9.0` to `12.0` deg/s (`docs/police_air.md:16` notes real gimbals slew `9 to 18 deg/s`; `10 deg/s` at `103 m` = `18.0 m/s` / `40 mph` ground sweep) AND delay orbit-center velocity updates by `"react": 0.8` s `# [NEW]` so a high-speed alley turn at `45+ mph` genuinely outruns a `11 deg` night cone before the gimbal catches up.

### `R26-6` (P1, `shown`) — Car-Swap Re-Acquisition Rule Breaks When Exiting a Car on Foot or Starting on Foot

- **Evidence:**
  - `[READ docs/police_air.md:26, 35]` `"It finds you again only if you come into its cone in the same car you were in when it lost you, or within 'near' (about 40 m) of that last place."`
  - `[MODELED]`
    1. **Car -> On-Foot Exit Beyond `40 m`:** Player drives `car_A` into a `65 m` parking garage or underpass (`last_car = car_A`, `last_seen_at = entry`), parks `50 m` inside, and walks out the far pedestrian ramp **on foot** (`p.get("vehicle") == null != car_A`, distance `55 m > 40 m`) straight into the daytime `30 deg` cone. Both `p.vehicle == last_car` (`false`) and `dist <= 40.0` (`false`) fail — the helicopter permanently ignores a wanted fugitive walking across an open lot.
    2. **On-Foot -> On-Foot Beyond `40 m`:** Player enters a building or metro passage on foot (`last_car = null`) and emerges `50 m` away on foot (`p.vehicle = null`). If `p.vehicle == last_car` evaluates `null == null` (`true`), on-foot building traversal never sheds visual ID; if `null` never matches, any on-foot player beyond `40 m` is invisible in the open.
- **Proposal (`mods/base/scripts/police.gd`):**
  Track `last_vehicle_rid` (`RID` or instance ID, valid only when lost **inside an enclosed vehicle**). During `search`, a target inside the cone and unobstructed is re-acquired if:
  - `dist <= near` (`40 m`), **or**
  - `p.in_car and p.vehicle == last_vehicle` (still in the tracked car), **or**
  - `not p.in_car` and (`weapon_out(peer)` or sprinting `speed > 5.2` `# [NEW]`, or `last_vehicle == null` within `"foot_search_radius": 90.0` `# [NEW]`).
  Driving out in **another enclosed car** (`p.in_car and p.vehicle != last_vehicle`) beyond `near` (`40 m`) cleanly fools the air observer without making an armed fugitive on foot invisible.

## What Was Not Checked

- `[UNCHECKED]` Live Godot frame cost and visual spotlight attenuation at `height = 90 m` in `rain`, `storm`, and `fog` on the Windows PC or the Mac (Rule 6: Godot was not launched).
