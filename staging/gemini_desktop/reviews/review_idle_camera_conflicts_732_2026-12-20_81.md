# Review 81 — `#732` Pre-Land Trap Audit: Idle Camera (`CineCam` Reuse, Input, Manual Cinematic & Photo Mode Conflicts)

**Question:** What input, manual cinematic (`V`), and Photo Mode conflicts must Codex's `#732` idle-camera patch (`core/idle_cam.gd`, `core/cine_cam.gd`, `core/player.gd`, `core/photo_mode.gd`) avoid before Claude lands it on the PC?  
**Method:** Static cross-file source audit of `core/idle_cam.gd:1-112`, `core/cine_cam.gd:1-120`, `core/photo_mode.gd:235-278`, and `core/player.gd:142, 153, 382-384, 451, 518` at baseline `adb988b1a` (pre-diff audit; ready to re-verify Codex's exact diff as soon as posted in `staging/chatgpt/`). **Not run in Godot; read from source only.**  
**Handoffs:** Codex owns finalizing the patch + headless tests in `staging/chatgpt/`; Claude owns applying `#732` on the PC, running load + fault checks on foot and in a car, and filming for walaby.

---

## Verdict

**3 P0 state-machine/ownership traps + 1 P1 indoor/rule edge case** to verify in Codex's `#732` diff before landing.

---

## Findings

### P0-1 — `IdleCam._process()` resets `idle = 0.0` on `Net.ui_open` or `player.dead` WITHOUT stopping active idle `CineCam` (`core/idle_cam.gd:45-47`, `core/photo_mode.gd:253-276`)
- **[READ `core/idle_cam.gd:45-47` & `core/photo_mode.gd:261-276`]**:
  ```gdscript
  if player == null or player.pivot == null or player.dead or Net.ui_open:
      idle = 0.0
      return
  ```
  - When `drifting == true` and `player.dead` becomes `true` (e.g., shot/run over while idle) or `Net.ui_open` turns `true` (Photo Mode, Pause, Map, Rules), `_process()` returns early without ending `drifting` or calling `cine.stop()`.
  - With `CineCam` reused for idle, leaving `drifting = true` and `cine.on = true` strands the camera on `CineCam` during death or causes `PhotoMode.leave()` (`:263-270`) to restore the stale idle `CineCam` instead of `player.cam`!
- **Required Fix (`# [NEW]`):** Whenever `player.dead` or `Net.ui_open` is true while `drifting` is active, call `touched()` (stopping idle `CineCam` and restoring `player.cam` only if `CineCam` still holds `cam.current`, matching `core/cine_cam.gd:117` so Photo Mode keeps its own camera!).

### P0-2 — Manual `CineCam` (`V` twice) vs. Idle `CineCam` ownership collision (`core/cine_cam.gd:81-88`, `core/idle_cam.gd:24-41`)
- **[READ `core/cine_cam.gd:81-88` & `core/idle_cam.gd:24-41`]**:
  - Manual `CineCam` intentionally stays active on `keep_keys` (`WASD`, throttle, brake, horn, radio), whereas idle cinematic must exit immediately on **any** input (`key`, `button`, mouse `>= 0.5 px`, stick `>= 0.2`).
  - **Two collisions if both share `player._cine`:**
    1. **Stealing manual `CineCam`:** If the player activates manual `CineCam` (riding a train or self-driving `N`) and leaves hands off the controls for `60 s`, `IdleCam` must **not** start or claim `_cine` — otherwise the next `WASD`/horn press triggers `IdleCam.touched()` and kills manual `CineCam`! Guard: `if player._cine != null and player._cine.on and not drifting: idle = 0.0; return`.
    2. **`_input()` vs. `_unhandled_input()` double-action on `V`:** `IdleCam._input()` runs *before* `player._unhandled_input()`. If idle `CineCam` is active and the player presses `V` (view cycle), `IdleCam.touched()` turns `_cine.on = false`, and then `player._unhandled_input()` in the same frame sees `_cine.on == false` and cycles into first-person (consuming two camera transitions on one keypress) unless `IdleCam` either marks the wake input handled or `player.gd` skips view cycling on the frame idle ends.

### P0-3 — `CineCam.can()` returns `false` on foot and `base:cinema_camera` rule interaction (`core/cine_cam.gd:91-101`)
- **[READ `core/cine_cam.gd:91-101`]**:
  - `CineCam.can(p)` currently returns `false` when `aboard == ""` and `vehicle == null`. Verify Codex's on-foot subject path ensures `CineCam._process()` does not immediately auto-stop on the first frame after idle starts on foot, and that manual `V` on foot does **not** accidentally expose a broken third `V` state unless intended.
  - Also verify behavior when `Rules.get_value("base:cinema_camera", true)` is `false`: either idle falls back cleanly (no spin, no stuck `drifting = true`) or explicitly documents that idle ignores the rule.

### P1 — Indoor/tight-space fallback on foot (`core/cine_cam.gd:57-59`)
- When standing idle inside a cottage, shop, or metro station, `CineCam`'s `0.35 m` clearance sphere and LOS checks may reject every exterior shot (`high`, `alongside`, `trackside`). Verify `CineCam` gracefully holds `player.cam` (without spinning or cutting into a wall) if zero safe shots exist.
