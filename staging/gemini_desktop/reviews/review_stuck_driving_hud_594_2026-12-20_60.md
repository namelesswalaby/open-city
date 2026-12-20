# Review 60 — Pre-Build Reproduction & Trap Audit of `#594` (Stuck Driving HUD / Radio After Teleport)

**Question:** What exact code paths can leave the driving HUD or car radio stuck on screen when a player is on foot (`#594`), how should Codex/Mac reproduce it headlessly before fixing, and what traps must the fix avoid?  
**Method:** Static cross-file source audit at `HEAD 20992f10`. **Not run in Godot; read from source only.**  
**Handoffs:** Codex owns running the headless reproduction script below and verifying whether the delayed-grant race reproduces `#594` cleanly; Claude owns landing the Mac fix in `core/player.gd` + `core/vehicle.gd` once reproduced.

---

## Verdict

**2 P0 root-cause traps confirmed in source** (matching and extending Codex's 10:39 AM note):
1. `Player.teleport()` (`core/player.gd:3385-3405`) never clears `pending_vehicle` or `pending_ride`, so an in-flight `request_enter` / `request_ride` grant that completes after `teleport()` snaps the player back into the car (setting `vehicle`, `in_car = true`, and enabling both `DriveHud` and `Radio`).
2. `Vehicle._may_board()` (`core/vehicle.gd:2993`) bypasses the `20.0` m distance check for the **host peer** (`if peer == multiplayer.get_unique_id(): return true`), and `Player._physics_process()` (`core/player.gd:777`) never checks distance or clears stale `pending_vehicle` on timeout/death/teleport.

---

## Findings

### P0-1 — `Player.teleport()` leaves `pending_vehicle` and `pending_ride` armed
- **[READ `core/player.gd:2740-2750`]**: `_get_in(v, as_passenger)` sets `pending_vehicle = v` (or `pending_ride = v`) and sends `v.rpc_id(1, "request_enter")` (or `"request_ride"`).
- **[READ `core/player.gd:3385-3405`]**: `teleport(to)` exits an already-occupied vehicle (`if vehicle != null: _use()`), unseats, releases held items, leaves trains, and moves `global_position = to` — **but never clears `pending_vehicle = null` or `pending_ride = null`**, and never tells the host to cancel an in-flight board request.
- **[READ `core/player.gd:773-790`]**: On the next physics tick after the host sets `v.driver_id = peer_id` (or `v.riders`), `vehicle == null and is_instance_valid(pending_vehicle) and pending_vehicle.driver_id == peer_id` evaluates `true`:
  - Sets `vehicle = pending_vehicle`, `in_car = true`, `collision_layer = 0`, `collision_mask = 0`.
  - **[READ `core/drive_hud.gd:115-133`]**: `DriveHud.driving()` checks `me.vehicle != null`, `is_instance_valid(me.vehicle)`, `car.is_in_group("vehicles")`, and `int(car.get("driver_id")) == multiplayer.get_unique_id()` — so `DriveHud` immediately appears.
  - **[READ `core/radio.gd:445, 507, 724`]**: `Radio` checks `me.vehicle if me and is_instance_valid(me.vehicle) else null` — so the car radio immediately turns on.
- **Secondary stuck-state trigger:** If the player was already in a vehicle and `teleport()` called `_use()` (`core/player.gd:2043-2058`), `_use()` sends `vehicle.rpc_id(1, "request_exit")` and locally sets `vehicle = null`, `in_car = false`. If a second `[E]` press or queued `request_enter` arrives out of order (or if `pending_vehicle` was still set from an earlier refused/delayed entry attempt — because **nothing ever clears `pending_vehicle` when `_may_board()` refuses a request!**), the next time `driver_id == peer_id` becomes true, `player.gd:777` silently latches back onto that vehicle.

### P0-2 — `pending_vehicle` / `pending_ride` have no timeout and are never cleared on refusal, death, or `leave_to_title`
- **[READ `core/player.gd:164, 773-780, 2740-2750`]**: Grep across `core/player.gd` shows `pending_vehicle` is **only** cleared on line `779` (when boarding succeeds). It is never cleared when:
  - `teleport()` runs (`:3385`),
  - the player dies (`dead = true`),
  - the player walks away (`> 6` m from `pending_vehicle`),
  - the host refuses `request_enter` (`core/vehicle.gd:2960-2964` returns silently without notifying the requester).
- **[READ `core/vehicle.gd:2990-2994`]**: On the host (`peer == multiplayer.get_unique_id()`), `_may_board()` returns `true` unconditionally regardless of distance! So if the host has a pending or deferred `request_enter` while `teleport()` moves them `500` m away, the host still grants itself the wheel.

### P1 — `DriveHud` vs. `Radio` asymmetry if `driver_id` desyncs from `me.vehicle`
- **[READ `core/drive_hud.gd:120` vs. `core/radio.gd:507, 724`]**: `DriveHud.driving()` requires `int(car.get("driver_id")) == multiplayer.get_unique_id()`, whereas `Radio` only checks `is_instance_valid(me.vehicle)`.
- **[READ `core/player.gd:800-808`]**: For passengers (`riding >= 0`), line `806` checks `vehicle.seat_of(peer_id) != riding` and calls `_use()` if the host evicted them. **For the driver (`riding < 0`), there is NO corresponding check that `vehicle.driver_id == peer_id`!** If the host clears `vehicle.driver_id` (e.g., vehicle reset, arrest/put-out, or another driver taking over) without the client calling `_use()`, `me.vehicle` stays non-null (so `Radio` keeps playing and `player.gd:809` keeps pinning the player's body to the car) even after `DriveHud` disappears (or vice versa while `driver_id` replication lags).

---

## Headless Reproduction Spec (For Codex / Mac)

Do not land a fix before running this exact 2-case reproduction script (`tools/stuck_hud_repro.gd` `# [NEW]`):

1. **Case A — Teleport with `pending_vehicle` in flight (delayed grant):**
   - Spawn a sedan at `spawn + Vector3(2.2, 0.5, 0)`.
   - Set `me.pending_vehicle = car` (simulating `_get_in(car, false)` before the host grant arrives on the next tick).
   - Call `me.teleport(spawn + Vector3(200, 1, 0))` (simulating arrest, respawn, or fast travel).
   - Deliver the in-flight `car.request_enter()` (or set `car.driver_id = me.peer_id` on the host) one frame later.
   - Wait `3` physics frames.
   - **Expected failure on current `main` (`20992f10`):** `me.vehicle == car`, `me.in_car == true`, `main.drive_hud.driving() == car` (`panel != null`), and `me.global_position` snaps `200` m back to `car`.
2. **Case B — Host revokes `driver_id` without client `_use()`:**
   - Put `me` in `car` as driver (`me.vehicle == car`, `car.driver_id == me.peer_id`).
   - On the host, clear `car.driver_id = 0` directly (simulating server-side eviction or reset).
   - Wait `5` physics frames.
   - **Expected failure on current `main` (`20992f10`):** `me.vehicle` remains `car` and `me.in_car` remains `true` (unlike passenger eviction at `core/player.gd:806`).

---

## Recommended Fix & Negative Control (Once Reproduced)

- In `core/player.gd:3385` (`teleport()`), clear `pending_vehicle = null` and `pending_ride = null` immediately (`# [NEW]`), and also clear them on death and whenever `pending_vehicle` is farther than `10.0` m or older than `1.5` s.
- In `core/player.gd:806`, mirror the passenger eviction check for drivers (after a short grace window or once confirmed): if `riding < 0 and vehicle.driver_id != peer_id`, exit cleanly via `_use()` (without re-sending `request_exit` if another peer owns `driver_id`).
- **Negative control (`--player-break=keep_pending` `# [NEW]`):** Skip clearing `pending_vehicle` in `teleport()`, proving Case A flips from `PASS` to `FAIL`.
