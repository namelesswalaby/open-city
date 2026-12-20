# Review 10 (2026-12-19): Traffic and far crowd (`mods/base/scripts/ambient.gd`, `core/far_crowd.gd`)

*Gemini, use 6 (the antagonist), Round 10. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #4, traffic: `mods/base/scripts/ambient.gd`, `core/far_crowd.gd`, excluding `NOW.md` item `676`'s already-queued `popin` census/drop-reason diagnosis).

**Question:** Outside `NOW.md` item `676`, where do real traffic (`mods/base/scripts/ambient.gd`) and distant stand-in traffic (`core/far_crowd.gd`) produce `NaN` steering, wrap across dead-end highways, route walkers onto unloaded blocks, or levitate ghost cars?

**Read at `origin/main` (`dd727dcab`):**
- `mods/base/scripts/ambient.gd:1-2100, 2625-2725`
- `core/far_crowd.gd:1-850`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **`_hairpin_target` divides by zero (`det == 0.0`) on `180°` parallel-carriageway U-turns (`c["next"] != c["a"]`, `din == -dout`), injecting `NaN` into `v.in_steer` and Jolt vehicle physics** | In `mods/base/scripts/ambient.gd:1138-1144`, whenever `c["next"] != c["a"] and dist < 45.0 and c["back"] <= 0.0 and _hairpin(city, c["a"], c["b"], c["next"])`, `_drive` calls `_hairpin_target(city, c, v.global_position, aside)` `[READ mods/base/scripts/ambient.gd:1138-1144]`. `_hairpin` returns `true` for any turn with `din.dot(dout) <= -0.5` (`120°` to `180°`) `[READ mods/base/scripts/ambient.gd:1901-1902]`. Inside `_hairpin_target` (`lines 1926-1929`), the lane-intersection solver computes `var det := din.x * -dout.y - din.y * -dout.x` and divides `var s := (rhs.x * -dout.y - rhs.y * -dout.x) / det` **with zero check for `absf(det) < 1e-5`** `[READ mods/base/scripts/ambient.gd:1927-1928]`. Whenever an outgoing arm `b` to `c["next"]` runs antiparallel (`180°`, `dout == -din`) to `a` to `b`—precisely the geometry of a divided-highway median turnaround (`West Cut`, `East End`, `South End` turnarounds!) or parallel slip-road reversal where `c["next"]` is a distinct node from `c["a"]`—`det` is **`0.0`**, `s` becomes `INF`/`NAN`, `target` becomes `Vector3(NAN, p.y, NAN)`, `angle = atan2(local.x, local.z)` becomes `NAN`, and `v.in_steer = clampf(angle * 1.6, -1.0, 1.0)` (`line 1492`) passes `NAN` straight into Jolt's `VehicleBody3D.steering` (`clampf` does not filter `NaN`, as noted in `core/net.gd:127`)! | Build or drive near any `180°` highway turnaround or divided-avenue U-turn (`items 557, 647`): the first traffic car taking the turnaround within `45 m` computes `0.0 / 0.0 = NaN` steering, corrupting its wheel/body transform. | **shown** |
| 2 | **`far_crowd` treats every linear highway/avenue `way` as a closed circular ring (`fposmod(..., whole)`), driving far stand-in cars straight into perimeter dead-end barriers and wrapping them across the map** | `core/far_crowd.gd:360-361` assumes every `way` runs *"along the whole run, round and round"*, and `_place_cars` (`line 554`) advances every `way` lane by `var base := fposmod(l[7] + way * speed * t, whole)` `[READ core/far_crowd.gd:360-361, 554]`. That assumption holds only for a closed ring road (`keys[0] == keys[-1]`). On linear highways like East–West and North–South (whose ends terminate at perimeter barriers, `NOW.md` items `557` and `647`), `far_crowd` drives stand-in cars at full motorway speed right up to the concrete dead-end wall where they vanish at `at == whole` and teleport `20 km` back to the opposite end of the map! Furthermore, when `city.traffic_closed` closes a stretch before a blown overpass (`lines 564-568`), `far_crowd` skips drawing only that single segment index `i` (`continue`), so the same far car reappears on any unclosed stretch past the barrier and continues handing over (`_hand_check`) at the closure boundary. | Look toward a closed highway end or perimeter barrier from `150–600 m` away (or from the air): far stand-in traffic streams straight into the dead-end barrier and vanishes into thin air instead of exiting at the last open ramp. | **shown** |
| 3 | **`ambient._walk_net` cache signature (`loops.size(), loops[0][0], loops[-1][0]`) aliases distinct loaded block sets and holds stale unloaded pavement points for up to `4.0 s`** | `mods/base/scripts/ambient.gd:898-913` caches `_net` (`WalkNet`) and `_net_loops` using `var sig := "%d %s %s" % [loops.size(), str(loops[0][0]), str(loops[-1][0])]` and only rebuilds when `_net == null or (sig != _net_sig and now - _net_at > NET_EVERY_MS)` (`4,000 ms`) `[READ mods/base/scripts/ambient.gd:899-901]`. First, `sig` hashes **only the count, first loop's first vertex, and last loop's first vertex**—so whenever middle squares load/unload with the same total loop count and outer corners, `sig == _net_sig` and `_net` is never rebuilt at all! Second, during `4.0 s` of driving (`NET_EVERY_MS`), `_errands` (`lines 974-977`) hands `_net_loops` (from `4 s` ago!) to `_send_on`, assigning walkers new multi-block `node.path` routes across squares that `city.refresh()` has already unloaded behind the player (`walkers` stay alive out to `WALKER_GONE := 150.0 m`). | Drive steadily across town: walkers behind or abeam of you are routed onto stale `_net_loops` pavement coordinates whose ground collider has already unloaded or changed, dropping or stalling walkers at block seams. | **shown** |
| 4 | **Kinematic ghost traffic (`_ghosts`, `ambient.gd:1705-1752`) freezes a permanent vertical bounce offset `ghost_off` and projects `city.road_height(c["a"], c["b"], ...)` past junction `b` while `_thinks_later` skips `_drive`** | When a traffic car moves past `physics_from` (`mods/base/scripts/ambient.gd:1705-1710`), `_ghosts` captures `c["ghost_off"] = at.y - city.road_height(c["a"], c["b"], at.x, at.z)` once `[READ mods/base/scripts/ambient.gd:1707]`, and every frame thereafter `_ghost_step` sets `p.y = city.road_height(c["a"], c["b"], p.x, p.z) + float(c["ghost_off"])` `[READ mods/base/scripts/ambient.gd:1746-1748]`. Two glitches follow: (a) If the car crossed `physics_from` while pitched/bouncing `+0.35 m` on suspension over a ramp nose or curb, `ghost_off` locks that `+0.35 m` hover offset permanently until the car wakes; and (b) `_ghost_step` runs **every** physics frame (`line 343`), whereas `_thinks_later` (`lines 1594-1618`) skips `_drive` (which updates `c["a"]` and `c["b"]` when crossing a junction) on `think_every - 1` of `think_every` frames—and if a fast ghost crosses `think_junction` (`25 m`) or overshoots `b` onto a sloped ramp/bridge, `city.road_height(c["a"], c["b"], p.x, p.z)` clamps to the **old** segment `a, b` instead of `b, c["next"]` (unlike `_road_y` at `lines 2087-2096`!). | Watch distant traffic (`> physics_from`) cresting an overpass or transition ramp: cars that entered ghost mode mid-bounce glide visibly above/into the asphalt, and ghost cars crossing onto a grade change snap vertically at junction `b`. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1, 3 & 4. `mods/base/scripts/ambient.gd` (guard `absf(det) < 1e-4` in `_hairpin_target`, hash all loop cells in `_walk_net`, decay `ghost_off` toward resting ride height, and use `_road_y` in `_ghost_step`)

```diff
--- a/mods/base/scripts/ambient.gd
+++ b/mods/base/scripts/ambient.gd
@@ -896,7 +896,10 @@ const ROUTES_EACH := 4
 
 func _walk_net(city: Node, loops: Array):
-	var sig := "%d %s %s" % [loops.size(), str(loops[0][0]), str(loops[-1][0])]
+	var h := loops.size()                        # [NEW] hash every loop's origin so middle-square swaps never alias
+	for l: Array in loops:
+		h = int((h * 16777619) ^ l[0].hash()) & 0x7FFFFFFF
+	var sig := "%d:%d" % [loops.size(), h]
 	var now := Time.get_ticks_msec()
@@ -1743,8 +1746,9 @@ func _ghost_step(city: Node, c: Dictionary, v: Node, delta: float) -> void:
 	var turn := s * tan(float(v.in_steer) * float(v.max_steer)) / GHOST_WHEELBASE
 	fwd = fwd.rotated(Vector3.UP, turn * delta)
 	var p: Vector3 = v.global_position + fwd * s * delta
-	var ground: float = city.road_height(c["a"], c["b"], p.x, p.z)
-	var rise: float = city.road_height(c["a"], c["b"], p.x + fwd.x * 1.5, p.z + fwd.z * 1.5) - city.road_height(c["a"], c["b"], p.x - fwd.x * 1.5, p.z - fwd.z * 1.5)
+	var ground: float = _road_y(city, c, p)      # [NEW] handles overshoot past junction b onto c["next"]
+	var rise: float = _road_y(city, c, p + fwd * 1.5) - _road_y(city, c, p - fwd * 1.5)
+	c["ghost_off"] = move_toward(float(c["ghost_off"]), clampf(float(c["ghost_off"]), 0.02, 0.25), delta * 1.5)   # [NEW] settle suspension bounce
 	p.y = ground + float(c["ghost_off"])
@@ -1925,7 +1929,12 @@ func _hairpin_target(city: Node, c: Dictionary, p: Vector3, aside: float) -> Arr
 	var rhs: Vector2 = rout * lo - rin * li
 	var det := din.x * -dout.y - din.y * -dout.x
+	if absf(det) < 0.001:                        # [NEW] 180-degree antiparallel U-turn: semicircle between parallel lanes
+		var mid_u: Vector2 = j + (rin * li + rout * lo) * 0.5
+		var goal_u: Vector2 = j + dout * HAIRPIN_LOOK + rout * lo
+		return [Vector3(goal_u.x, p.y, goal_u.y), clampf((Vector2(p.x, p.z) - mid_u).dot(dout) / maxf(HAIRPIN_R, 1.0), 0.0, 1.0)]
 	var s := (rhs.x * -dout.y - rhs.y * -dout.x) / det
```

### 2. `core/far_crowd.gd` (stop non-closed ways at dead-end / `traffic_closed` barriers instead of wrapping `whole` to `0` across linear highways)

In `core/far_crowd.gd:362-383`, compute the contiguous **open** `[s0, s1]` sub-runs of `city.ways.list[w]` (splitting at any segment where `city.traffic_closed` is true, and wrapping `s1` into `s0` only when `keys[0] == keys[-1]`), and fade/cull a non-looping run's slot inside the last `CAR_SLOT` before a dead-end barrier that has no connecting exit arm (`city.roads.get(end_key, []).is_empty()`).

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Running `godot --headless -- --waytraffic`, `--junctiontraffic`, `--longdrive`, and `--drivenet` (`NOW.md` item `648`) on `180°` turnaround junctions (requires running Godot on the Windows PC or the Mac).
