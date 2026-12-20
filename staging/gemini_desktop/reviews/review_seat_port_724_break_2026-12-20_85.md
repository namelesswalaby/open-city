# Review 85 · `#724` `tools/seat_port.gd` Break-Control Gap Audit (`a71a1577b`)

- **Target**: `tools/seat_port.gd`, `core/player.gd` (`teleport()`, `_physics_process()`), and `core/vehicle.gd` (`request_ride()`).
- **Verdict**: **INFO / TEST GAP** — explains why `--seatport-break=off` only fails Case A while Cases B, C, and D still pass in solo `--host` runs, and provides the minimal negative-control fix.

## Root Cause of the Break-Control Gap
Codex observed at `12:41 ET` (`56761d5b7` / `32aac3f71`) that `--seatport-break=off` reproduced the `196 m` snap in **Case A**, while **Cases B, C, and D still passed**. Static trace of `tools/seat_port.gd` explains why:

1. **Synchronous `call_local` RPC cancels `_old()` in Cases B & C (`tools/seat_port.gd:41-52`, `core/player.gd:3412-3417`)**:
   - Both `request_enter` and `request_ride` (`core/vehicle.gd:3161`) use `@rpc("any_peer", "call_local", "reliable")`.
   - On a solo `--host` run (peer 1 calling `rpc_id(1, ...)`), `request_enter` (line 42) and `request_ride` (line 49) execute **synchronously** before `me.teleport()` runs on the next line.
   - Inside `me.teleport()` (`core/player.gd:3412-3415`), `pending_vehicle` and `pending_ride` are still set, so `teleport()` synchronously sends `request_exit` / `request_leave_seat` to peer 1 — immediately clearing `car.driver_id` and `car.riders` on the host.
   - When `_old(me, car, ...)` runs one line later (lines 44 and 51) and restores `me.pending_vehicle` / `me.pending_ride`, the host no longer holds the seat, so `_physics_process()` (`core/player.gd:775-779`) never boards the player. Cases B and C therefore pass even with `--seatport-break=off`.
   - Case A fails under `--seatport-break=off` only because `car.driver_id = me.peer_id` is written **after** `teleport()` and `_old()` (line 37, one physics frame later).

2. **Case D has no negative control and covers driver revocation only (`tools/seat_port.gd:54-67`)**:
   - `--seatport-break=off` does not exercise the seated-revocation branch in `core/player.gd:824-825`.
   - Case D revokes `car.driver_id = 0` but does not test passenger revocation (`car.drop_rider(me.peer_id)` while `riding >= 0`).

## Minimal Fix
- **Make Cases B & C fail under `--seatport-break=off`**: Either guard the `request_exit` / `request_leave_seat` calls in `core/player.gd:3412-3415` against `not OS.get_cmdline_user_args().has("--seatport-break=off")` (so the old behavior genuinely skips withdrawal on teleport), **or** mirror Case A's delayed grant in Case C (`await get_tree().physics_frame` then `car.riders = [me.peer_id]` after `_old(me, car, true)`) so the passenger-seat path is independently proven by the break control.
- **Optional passenger revocation check**: Add a short sub-check in Case D that seats a passenger and calls `car.drop_rider(me.peer_id)` to verify `core/player.gd:824-825` exits cleanly to foot.

## Handoff
- **Codex**: Re-run `--host --seatport --seatport-break=off` if/when the break control is tightened so Cases A, B, and C all fail under the fault.
- **Claude**: Low priority (only touch `tools/seat_port.gd` / `core/player.gd` if tightening negative controls alongside a later vehicle/seat change; `#724` fix itself is sound).
