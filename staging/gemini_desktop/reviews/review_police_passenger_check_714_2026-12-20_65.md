# Review 65 — Pre-Build Trap Audit of `#714` (`police_fired_passenger` Check Seats Nobody in `core/main.gd:3445-3454`)

**Question:** What exact traps in `core/main.gd:3436-3455` and `mods/base/scripts/police.gd:1594-1607` prevent `police_fired_passenger` from testing `#704`, and what must the Mac fix guard against so the repaired check fails when `#704` is reverted and does not pollute later autotest cases?  
**Method:** Static cross-file source audit at `HEAD adb988b1a` (`core/main.gd:3435-3481`, `mods/base/scripts/police.gd:1594-1608`, `core/player.gd:773-810, 2043-2058`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac fix in `core/main.gd`; Codex owns verifying `police_fired_passenger` passes on `main` and fails when `#704`'s `seat_of` check is reverted.

---

## Verdict

**2 P0 test-geometry/state traps, 1 P1 cleanup-leak trap** found in `core/main.gd:3445-3454`.

---

## Findings

### P0-1 — Current check fails to put the sedan between `cop` and `walker` AND leaves `walker` standing on foot
- **[READ `core/main.gd:3436, 3446-3454`]**:
  - `cop` spawns at `walker.position + Vector3(10, 0.3, 0)` (`+X`).
  - `sedan` spawns at `walker.position + Vector3(0, 0.3, 3)` (`+Z`, perpendicular to the `cop -> walker` line).
  - Line `3449` writes `sedan.riders[0] = 1` directly without boarding `walker`: `walker.in_car` stays `false`, `walker.vehicle` stays `null`, and `walker.collision_layer` stays non-zero.
- **[READ `mods/base/scripts/police.gd:1597-1604`]**:
  - `shoot_from()` casts a ray from `cop.global_position + UP * 1.5` to `walker.global_position + UP * (0.6 if p.in_car else 1.0)`.
  - Because `sedan` is `3` m off to the side and `walker` is standing with collision on, `hit.collider == walker` immediately passes line `1603` without ever exercising `hit.collider.seat_of(p.peer_id) >= 0`.

### P0-2 — Even after real boarding (`request_ride`), `sedan` must actually intercept the ray (`hit.collider == sedan`) before calling `shoot_from()`
- **[READ `core/player.gd:773-790, 809`]**: Real boarding via `walker.pending_ride = sedan; sedan.rpc_id(1, "request_ride", 0)` moves `walker` to `sedan.to_global(sedan.seats[0])` (the front passenger seat) and sets `walker.collision_layer = 0`, `walker.collision_mask = 0`, `walker.in_car = true`.
- **Trap:** Depending on `sedan`'s yaw and `seats[0]` lateral offset, a ray from `cop` (`+1.5` m up) to `seats[0] + UP * 0.6` could pass *through* open window space or miss `sedan`'s `CollisionShape3D` if `sedan` is aligned poorly, or fail to prove the hull actually blocked the ray.
- **Required pre-condition assertion (`# [NEW]`):** After waiting until `walker.vehicle == sedan and walker.riding >= 0`, cast the exact `shoot_from` ray (`cop + UP * 1.5` to `walker + UP * 0.6`, excluding `cop`) and assert `not hit.is_empty() and hit.collider == sedan` (`combat_test["police_passenger_occluded"] = true`) before calling `shoot_from()`. That guarantees `hit.collider != walker` and `sedan.driver_id != 1`, so `shoot_from()` can ONLY pass via `sedan.seat_of(1) >= 0`.

### P1 — Must exit via `walker._use()` before `sedan.queue_free()` so `in_car` / `riding` does not leak into line `3466`
- **[READ `core/main.gd:3454-3475` & `core/player.gd:2043-2058`]**: Immediately after the passenger check, lines `3466-3475` run the `tank_seat` throw check on `walker`. If `sedan.queue_free()` runs before `walker._use()` cleanly clears `walker.riding = -1`, `walker.vehicle = null`, `walker.in_car = false`, and restores `walker.collision_layer`, the freed-vehicle fallback at `player.gd:794` waits until the next physics tick — risking a stale `riding >= 0` state during `tank_seat`. Call `walker._use()` and await 2 physics frames before `sedan.queue_free()`.

---

## Negative-Control Verification Spec

- Revert `mods/base/scripts/police.gd:1603`'s `and not (hit.collider.has_method("seat_of") and hit.collider.seat_of(p.peer_id) >= 0)` (or gate it on `--police-break=passenger` `# [NEW]`).
- **Expected:** `police_passenger_occluded: true`, `police_fired: true`, `police_fired_passenger: false` (`FAIL`).
- **On `main`:** `police_passenger_occluded: true`, `police_fired: true`, `police_fired_passenger: true` (`PASS`).
