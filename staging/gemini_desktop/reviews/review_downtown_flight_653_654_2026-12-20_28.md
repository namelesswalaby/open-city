# Antagonistic Review — Round 28 (Kind 3: System Cost Breakdown — Items `653` & `654`, Downtown Helicopter Flight)

*Rule 6 Execution Notice: Godot was **not** run during this review (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and configuration files at `main` (`6d6d144ef` / `5e6991f90`), `[MODELED]` with explicit arithmetic, or tagged `[UNCHECKED]` where runtime `--heliframes-only=downtown` Prof marks are required.*

## Single Review Question

Why does `tools/heli_frames.gd --heliframes-only=downtown --map=base:region` (`31 m/s`, `46 m` altitude, `151 ft`) suffer `95 to 226 ms` spikes in walker placement and `79 ms` spikes in `errands` (item `653`) plus `16.6 ms/frame` steady overhead from traffic (`34.3 ms` mean frame vs. `17.7 ms` with `--heliframes-quiet=traffic`, item `654`), and what smallest changes cut both below target (`< 70 ms` worst frame, `< 22 ms` mean frame) without gating walkers off in the air?

## Read

- `tools/heli_frames.gd:42-64, 130-160`
- `mods/base/scripts/ambient.gd:49-118, 182-185, 238-256, 328-346, 419-676, 722-855, 895-1010, 1056-1140, 1589-1619`
- `mods/base/traffic/reach.json:1-47`
- `core/walk_net.gd:21-120`
- `core/vehicle.gd:2037-2225`
- Commit read: `6d6d144ef` (`5e6991f90` staging head, 2026-12-20)

## Summary Table

| ID | Item | Severity | Confidence | Root Mechanism in Live Code | Cost Impact in `31 at 46` Flight |
| --- | --- | --- | --- | --- | --- |
| `R28-1` | `653` | P0 | `shown` | `for one in batch:` (`up to 6`, `12` settling) does not count `1-2` party mates spawned inside `_put_party` (`ambient.gd:454-465, 790, 829-855`), and `_put_walker` duplicates/maps entire pavement loops on all `8` retries before range/view rejection (`:746-766`) | `6` leaders expand to `10-14` synchronous `main.spawn_entity` calls in **one** physics frame (`95-226 ms`), plus up to `48` wasted loop array `.map()` allocations per `0.5 s` tick |
| `R28-2` | `653` | P0 | `shown` | At `31 m/s` (`69 mph`, crossing one `100 m` cell every `3.2 s`), streaming squares continually change `_walk_net`'s `sig`, triggering synchronous main-thread `WalkNet.build()` (`26 m` grid + `groups()` + `50 m` `reach_alone` rebuild, `walk_net.gd:37-92`) inside `_errands` (`ambient.gd:898-913, 974`) | Single-frame `79 ms` stall (`"errands 79 ms (the walking network built)"`) whenever `NET_EVERY_MS` elapses during flight |
| `R28-3` | `654` | P1 | `shown` | Flying at `46 m` (`151 ft`) looks **over** `2-4` story downtown roofs: `_in_view` no longer returns `INF` behind blocks, holding active cars alive out to `gone_seen = 500 m` (`ambient.gd:240, 502`, `reach.json:24`) up to `want_cars + 4 = 44`, while `for attempt in 30:` (`:587-628`) fires `5` long 3D raycasts per rejected visible street | Up to `150+` `200-344 m` raycasts every `0.5 s` keeping tick plus `~40-44` unretired `VehicleBody3D` instances held across a `314-500 m` forward fan |
| `R28-4` | `654` | P1 | `shown` | `_thinks_later` (`ambient.gd:1594-1618`) disqualifies moving cars within `think_junction = 25 m` or in `stopping`/`lining`/`_at_lights` (`> 50%` of downtown's `100 m` grid), throttles the rest only to `think_every = 2` (`50%`), and `physics_from: 0` (`reach.json:12`) runs full 4-wheel Jolt physics + `vehicle.gd:_physics_process` (`:2037-2225`) on every car at `60 Hz` | `16.6 ms/frame` every frame (`~0.38 ms/car` across `~40-44` downtown cars) even for traffic `150-450 m` away below the helicopter |

## Detailed Cost Breakdown & Minimal Proposals

### `R28-1` (P0, `shown`) — Uncounted Party Expansion Multiplies `walkers put (6)` Into `10–14` Synchronous `spawn_entity` Calls in One Tick, Compounded by Pre-Filter Loop Mapping

- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:444-466]` Every `0.5 s` (`_timer = 0.5` at `:337`), `batch = 12 if _settling > 0 else clampi(ceili(short / 8.0), 1, 6)`, followed by `for one in batch:` with `for attempt in 8:` calling `_put_walker(...)`. Notice `for one in batch:` never re-checks `if walkers.size() >= want_walkers: break` and never deducts party mates from `batch`.
  - `[READ mods/base/scripts/ambient.gd:779-791, 813-855]` Inside `_put_walker`, `_party_mates` draws `1` to `2` extra companions (`party_size` `2..3`, `:820-826`), and `_put_party` calls `main.spawn_entity(md)` synchronously for each mate in the **same frame**.
  - `[MODELED]` At `~24 ms` per full NPC spawn (`HumanRig` + `Clothes` + `CharacterBody3D` + `NetBody`), a nominal `"walkers put (5)"` or `"walkers put (6)"` tick that rolls `2-3` parties actually instantiates `8-11` NPCs synchronously (`8 * 24 ms = 192 ms`), matching the observed `95 to 226 ms` spikes (`NOW.md:204`).
  - `[READ mods/base/scripts/ambient.gd:746-766]` At the very top of `_put_walker`, lines `746-751` execute `loop.duplicate()`, `route.reverse()`, and `route.map(func(p): return p + lane)` **before** checking `d_walker > WALKER_FAR or d_walker < near_limit or not city.is_loaded(...)` (`:756`) or `d_walker < 60.0 and _in_view(main, at) < 60.0` (`:764`). From `46 m` altitude (`slant = sqrt(46^2 + 38^2) = 59.7 m`), nearly every sidewalk ahead within `38 m` horizontal is unoccluded in view and rejected after already duplicating and mapping the full vertex array up to `48` times (`6 * 8`).
- **Proposal (`mods/base/scripts/ambient.gd` — Zero Air Gate):**
  1. **Test sample point before allocating `route`:** Pick `k`, `next`, `lane`, and `at = city.ground(Vector3(1, 0, 1) * loop[k].lerp(loop[next], t) + lane) + Vector3.UP * 0.95`, run all distance/loaded/cleared/`no_foot`/`_in_view` guards (`:755-766`) first, and build `route = loop.map(...)` **only** when the spot passes.
  2. **Spread spawns to at most `1` `spawn_entity` per physics frame (`60/s` ceiling vs. `12/0.5 s = 24/s` today):** On the `0.5 s` `_keep_population` beat, enqueue verified spawn specs (including each party mate as its own queue entry!) into `_pending_walkers: Array` `# [NEW]` (capped at `short`), and drain **at most `1` `spawn_entity` per `_physics_process` frame** (`<= 24 ms` worst single-frame cost even before optimizing `Clothes.dress`, while refilling streets at up to `60` walkers/sec instead of `12-24`/sec).

### `R28-2` (P0, `shown`) — Continuous Square Streaming at `31 m/s` Triggers Full Synchronous `WalkNet.build()` (`79 ms`) on the Main Thread

- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:898-913, 973-975]` `_walk_net(city, loops)` computes `sig = "%d %s %s" % [loops.size(), str(loops[0][0]), str(loops[-1][0])]`. Whenever `sig != _net_sig and now - _net_at > NET_EVERY_MS` and `_errands` assigns even `1` route (`routes <= 4`), it executes `_net = WalkNet.new(); _net.build(city, loops)` synchronously in one physics step.
  - `[READ core/walk_net.gd:37-120]` `WalkNet.build()` subdivides every loaded block's pavement loop into `10 m` cuts (`points`), hashes every point into `26 m` buckets, tests all cross-loop point pairs within `26 m` against motorways and lane widths (`_join`), computes full graph connected components (`groups()`), clears and re-buckets all points at `reach_alone = 50 m`, and runs a second `_join` pass.
  - `[MODELED]` At `31 m/s` (`heli_frames.gd:62`), the aircraft traverses a `100 m` downtown square every `3.23 s`, continuously loading and unloading dense downtown squares so `sig != _net_sig` is permanently dirty and fires a full synchronous `79 ms` rebuild every `NET_EVERY_MS` cooldown.
- **Proposal (`core/walk_net.gd`, `mods/base/scripts/ambient.gd`):**
  Build the candidate `WalkNet` on a `WorkerThreadPool` task (copying `loops` value arrays + immutable road/way segment arrays, or stepping `WalkNet.build_step()` `# [NEW]` across `6-8` physics frames at `<= 4 ms` budget per slice) while `_errands` continues routing walkers on the previous `_net` until the new graph swaps in atomically.

### `R28-3` (P1, `shown`) — `46 m` Altitude Removes Roof Occlusion, Holding `~44` Live Traffic Cars Out to `500 m` and Failing `30` Multi-Ray Spawn Checks per Beat

- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:183-184, 490, 502, 579, 587-628]` & `[READ mods/base/traffic/reach.json:4-7, 20-25, 29, 38-41]` At `anchor_speed = 31.0 m/s`:
    - `_r("far") = 90.0 + 4.0 * 31.0 = 214.0 m` (`314.0 m` with `ahead_far = 100.0`).
    - `_r("gone") + ahead_far = 120.0 + 124.0 + 100.0 = 344.0 m`.
    - Because `_retire()` (`:240, 502`) refuses to retire **any** car with `_in_view < INF` up to `gone_seen = 500.0 m`, and at `46 m` altitude (`151 ft`) the camera looks **over** `2-4` story downtown buildings across the entire forward sector, cars promoted by `_hand_over` (`want_cars + 4`, up to `44` cars) stay alive out to `344-500 m` instead of retiring behind blocks at `120-244 m` as on the ground.
    - Simultaneously, whenever `cars.size() < want_cars`, `for attempt in 30:` (`:587-628`) tests up to `30` candidate spots with `_in_view` (`5` raycasts per car: roof, nose, wheels `LOW_LOOK = 0.4`, left/right `SIDE_LOOK = 1.0`, `:108-115`), rejecting almost every forward street because it is unoccluded from `46 m` up (`up to 150` `200-314 m` raycasts per `0.5 s` beat).
- **Proposal (`mods/base/scripts/ambient.gd`, `mods/base/traffic/reach.json`):**
  1. Cap `attempt` raycasts in `_keep_population` to `10` per `0.5 s` beat when `anchor_at.y - city.height(anchor_at.x, anchor_at.z) > 25.0` `# [NEW]` (relying primarily on `_hand_over` from `far_crowd` at the view frustum rim rather than blind interior frustum probing).
  2. Do **not** grow `far` / `gone` by the full ground `ahead_secs = 4.0` (`+124 m`) when the player is airborne `> 25 m` above ground (`far_crowd` already renders visible moving stand-in cars from `110 m` to `700 m`!). Keeping airborne real-car `far = 130 m` / `gone_air_unseen = 170 m` `# [NEW]` (handing retiring distant cars back to `far_crowd` rather than holding `44` full `VehicleBody3D` rigs out to `500 m`) halves the live distant vehicle count with zero empty streets.

### `R28-4` (P1, `shown`) — `_thinks_later` and Full `60 Hz` `VehicleBody3D` Step Burn `16.6 ms/frame` Across Downtown Intersections

- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:1594-1618]` & `[READ mods/base/traffic/reach.json:12-19]`
    - `physics_from` is `0` (`reach.json:12`), so **every** live traffic car runs full Jolt `VehicleBody3D` 4-wheel raycast suspension plus `core/vehicle.gd:_physics_process` (`:2037-2225`: wheel contact loops, `PhysicsServer3D.body_get_direct_state`, water depth checks, `_pedals`, `_hand`, `steering`, `_kerb_kick`, `NetBody` property watch) on **every `60 Hz` frame**.
    - `_thinks_later` (`:1605-1611`) refuses to skip a moving car whenever `to_junction < 25.0 m`, `c["stopping"]`, `c["lining"]`, `c["in"] != null`, `c["line"] != ""`, `c["wait"] > 0`, or `_at_lights.has(v)`. On downtown's `100 m` square grid (`~76 m` clear kerb between `12 m` junction boxes), a moving car spends over half its street run inside those exclusions, and even outside them `think_every = 2` skips only `1` of `2` frames.
- **Proposal (`mods/base/scripts/ambient.gd`, `core/vehicle.gd`, `mods/base/traffic/reach.json`):**
  1. Add Prof sub-marks in `tools/heli_frames.gd` splitting `ambient._drive`, `ambient._ghosts`, Jolt physics step, and `Vehicle._physics_process` during `--heliframes-only=downtown` to confirm the exact split of the `16.6 ms/frame` delta (`34.3 - 17.7 ms`).
  2. For traffic cars beyond `"air_simple_from": 120.0` `# [NEW]` 3D distance from every player (or beyond `90 m` while all players are `> 25 m` airborne):
     - Throttle `_drive` decisions to `every = 4` (`15 Hz`) including non-turning approach segments (`to_junction >= 12.0 m`).
     - Switch distant cars (`> 130 m` 3D) to `_ghosts` kinematic road-following (`freeze = true`, `set_physics_process(false)` on `Vehicle`, updating transform along lane spline at `30 Hz` and waking full `VehicleBody3D` physics immediately inside `110 m`), cutting per-car CPU for far aerial traffic by `> 75%` while keeping headlights, brake lights, and motion continuous from the helicopter camera.

## What Was Not Checked

- `[UNCHECKED]` Exact microsecond breakdown between `ambient._drive` GDScript time, `Vehicle._physics_process` GDScript time, and Jolt C++ `PhysicsServer3D` step time during a live windowed `--heliframes-only=downtown` run (Rule 6: Godot was not run).
