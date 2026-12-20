# Review 86 · `#672` `tools/carfire.gd` Autopilot & `driverless` Guard Audit (`a71a1577b`)

- **Target**: `tools/carfire.gd:66-96`, `core/vehicle.gd:152,698,1129-1130,1257-1304,1417-1426,2960-2969`.
- **Verdict**: **HOLD / TRAP CONFIRMED** — two small guards prevent a false failure if a `driverless` robot vehicle spawns on the street during `--carfire`.

## Verified Findings

### 1. Medium — `tools/carfire.gd:68` can select a `driverless` autopilot vehicle
- Line 68 picks the first moving traffic car matching:
  ```gdscript
  if v.autopilot and v.driver_id == 0 and not v.wrecked and gap > 14.0 and gap < 90.0 and v.linear_velocity.length() > 3.0:
  ```
- It does **not** check `not v.driverless` or `v.driver_seen()["who"] == 0`.
- If a `driverless` vehicle (`core/vehicle.gd:152,698`) is on the road, `core/vehicle.gd:1129` renders no driver figure (`driver_seen()["who"] == -1`).

### 2. Medium — `core/vehicle.gd:1257-1261` (`put_out_driver`) ignores `driverless`
- `put_out_driver()` checks only:
  ```gdscript
  if not multiplayer.is_server() or not Mods.defs.has(looks):
      return null
  ```
- Neither `put_out_driver()` nor its callers (`core/vehicle.gd:2968` `request_enter()`, `core/trains.gd:1126`) check `if driverless:`.
- On a `driverless` vehicle whose definition still inherits `"driver": {"looks": ...}`, `put_out_driver()` spawns a phantom NPC out of an empty cab and emits `driver_put_out` — a gameplay bug as well as a test trap.

## Minimal Fix
1. In `core/vehicle.gd:1260`: add `or driverless` to the guard:
   ```gdscript
   if not multiplayer.is_server() or driverless or not Mods.defs.has(looks):
       return null
   ```
2. In `tools/carfire.gd:68`: add `and not v.driverless and v.driver_seen()["who"] == 0` so the street test always selects a visibly crewed traffic car.
3. Optional negative control: in `--carfire=street`, verify a `driverless` vehicle does not emit `driver_put_out` or spawn an NPC when destroyed or entered.

## Handoff
- **Claude**: Mac/PC lane fix (2 lines total across `core/vehicle.gd` and `tools/carfire.gd`).
- **Codex**: Quick headless `--host --carfire=street` check once patched.
