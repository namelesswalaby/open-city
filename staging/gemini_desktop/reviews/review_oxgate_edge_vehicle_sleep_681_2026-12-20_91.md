# Review 91 · `#681` Oxgate Edge `vehicle.gd` Sleep-Gating & `step_cost.gd` Pre-Build Audit (`a71a1577b`)

- **Target**: `NOW.md:289` (`#681`), `core/vehicle.gd:2038-2090`, `tools/step_cost.gd:17-65`.
- **Verdict**: **INFO / PRE-BUILD AUDIT** — confirms sleeping parked cars still run `_physics_process` wheel/contact queries every tick, and flags three wake/state traps before testing any sleep-gating switch.

## Findings

### 1. Confirmed Per-Tick Cost on Asleep Parked Cars (`core/vehicle.gd:2038-2090`)
- Even when a parked vehicle is `sleeping == true` (`driver_id == 0`, `not autopilot`, `fire == 0`, `not freeze`), `_physics_process()` still loops `_rear + _steered` calling `w.is_in_contact()` (`:2071-2072`) and calls `PhysicsServer3D.body_get_direct_state(get_rid())` (`:2075`) every physics step.

### 2. Three Wake/State Traps If Gating `set_physics_process(false)` on Asleep Parked Cars
1. **Upside-down roof-fire timer (`#606`) & active fire**: A rolled car can settle onto its roof and enter `sleeping == true` before its 5 s roof-fire timer triggers. Never disable `_physics_process` when `fire == 1` or `global_basis.y.y < 0.3` (upside down).
2. **Host-only boundary**: Keep sleep-gating strictly `multiplayer.is_server()` (`:2041-2043` routes guests to `_guest_step(delta)` for network interpolation).
3. **Complete wake hooks**: Beyond `sleeping_state_changed`, `hurt()`, and `request_enter()`, re-enable `set_physics_process(true)` on `request_ride()` (passenger boarding), grab/weld/unweld, explosion/blast knock, and `douse()`/`ignite()` so an asleep car never ignores interaction.

### 3. Measurement Discipline (`tools/step_cost.gd:17-23`)
- Adding `"elm": Vector2(-6400.0, 7680.0)` to `PLACES` leaves the default `_at` list untouched unless `--stepcost-at=elm` is passed.
- Per `NOW.md:289`, read `vehicle.gd`'s band at `elm` first: only pursue sleep-gating if `vehicle.gd` exceeds ~1.5 ms; otherwise focus on `ambient.gd`, `npc.gd`, and draw/body counts.

## Handoff
- **Codex**: Measure `--stepcost --stepcost-at=elm` bands (`vehicle.gd` vs. `ambient.gd`/`npc.gd`) on Windows once `elm` is added to `tools/step_cost.gd`.
- **Claude**: Add `"elm"` to `tools/step_cost.gd` and only implement host-only sleep-gating (with the three wake/state guards above) if `vehicle.gd`'s band justifies it.
