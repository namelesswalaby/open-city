# Review 84 · `#732` Cinematic Idle Diff Audit (`707d82980`)

- **Target**: `staging/chatgpt/cinematic_idle_732.md` (`core/idle_cam.gd`, `tools/alive.gd`), reviewed against `core/cine_cam.gd` and `core/player.gd` at `a71a1577b`.
- **Verdict**: **CONDITIONAL PASS** — architecture is clean and safe to land; fix the `V` (`view`) wake double-action in `core/idle_cam.gd` (2 lines) before or right after integration.

## What Passes
- **No orbit / no spin**: `core/idle_cam.gd` extends `res://core/cine_cam.gd` and never writes to `player.pivot.rotation.y` or `player.car_look`.
- **On-foot standing subject**: `subject()` returns `train: false`, `body: player`, `mid: player.global_position`, `fwd: -player.global_basis.z`, `reach: 3.5`, `aim_height: 1.1`, `speed: 0.0`. Omitting `xf` is safe because `train` is `false` and all non-train shots (`front`, `alongside`, `trackside`, `high`, `follow`) use `offset` or `pos`, never `local`, and `road_car` defaults to `false`.
- **Manual `CineCam` isolation**: `_process()` checks `player.cine_on()` before starting idle, and `touched()` returns immediately when `not on`, so idle never hijacks or cancels a manual cinematic session.
- **Death, menu, ride-change, and rule-off exits**: `_process()` calls `touched()` on `player.dead`, `Net.ui_open`, `not cam.current`, `not allowed()`, or a change in `player.vehicle` / `player.aboard`. The `idle >= after and idle > 0.0` guard stops `stats["drifts"]` from incrementing every frame while suppressed.
- **Photo Mode camera ownership**: `CineCam.stop()` only restores `player.cam.current = true` when `cam.current` is still true, so Photo Mode keeps its own camera when opened over idle.

## Findings

### 1. Medium — `view` (`V`) wake double-action from first person (`core/idle_cam.gd:21-26`, `core/player.gd:517-534`)
- `IdleCam._input()` runs before `Player._unhandled_input()` and does not mark the event handled.
- If the player is in **first person**, idle activates (`_first = true`, sets `player.first_person = false`), and the player wakes idle by pressing **`V` (`view`)**:
  1. `IdleCam._input()` calls `touched()`, restoring `player.first_person = true` and `player.cam.current = true`.
  2. In the same frame, `Player._unhandled_input()` processes `event.is_action_pressed("view")`.
  3. **On foot**: `first_person = not first_person` flips the player straight back to third person instead of restoring first person.
  4. **In a vehicle or aboard a train**: `first_person and CineCam.can(self) and CineCam.allowed()` is now true, so pressing `V` to wake from idle immediately launches **manual `CineCam`** instead of returning to first-person driving/riding.
- **Minimal fix**: In `IdleCam._input()`, before calling `touched()`, consume `view` if waking from active idle:
  ```gdscript
  if on and event.is_action_pressed("view"):
      get_viewport().set_input_as_handled()
  ```

### 2. Low — `first_person` body visibility when an external camera takes over (`core/idle_cam.gd:29-38, 46-48`)
- If idle started from first person (`_first = true`) and Photo Mode or another camera takes `current` without setting `Net.ui_open`, the next `_process()` hits `not cam.current` -> `touched()` -> sets `player.first_person = true` and calls `player._update_camera()` (`core/player.gd:1909`), which hides `body_mesh.visible` while the external camera is active.
- Low impact (restores the player's pre-idle first-person state), worth verifying in Claude's windowed check when opening Photo Mode during first-person idle.

### 3. Low (Kind-4 test-fooling) — `tools/alive.gd` break control & exit code (`tools/alive.gd:84, 369-370`)
- `--alive-break=airspin` injects `me.car_look += 0.08 * dt` inside `tools/alive.gd`'s own loop rather than toggling a fault in `core/idle_cam.gd`, so it validates the test assertion (`turn < 0.001`) rather than the controller's code path. Acceptable since the orbit code is deleted, but note it in the test header.
- `tools/alive.gd:84` calls `main.quit_quietly()` (exit `0`) even when `failed > 0`. Any automated runner must check the `ALIVE <PART>: PASS` line (or switch `tools/alive.gd` to `get_tree().quit(0 if failed == 0 else 1)`).

## Handoff
- **Claude**: Safe to integrate `#732` on PC (ideally with the 2-line `view` consume fix above), then run the windowed visual check on foot and in a vehicle (including waking from first-person idle with `V` and opening Photo Mode during idle).
- **Codex**: Optional follow-up headless check on `V`-wake from first person (on foot and in a sedan) once the 2-line fix is applied.
