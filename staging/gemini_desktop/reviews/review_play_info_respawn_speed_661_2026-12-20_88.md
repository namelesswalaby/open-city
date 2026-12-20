# Review 88 · `#661` F3 Respawn/Teleport Speed & Place Spike Pre-Build Audit (`a71a1577b`)

- **Target**: `core/play_info.gd:176-260`, `core/player.gd:3405-3434` (`teleport()`), `core/combat.gd:818-821`.
- **Verdict**: **INFO / PRE-BUILD AUDIT** — identifies three cross-file traps (especially the `play_log` `writing == true` slow-sample delay) and a Kind-4 check design for `#661`.

## Three Traps Before Building `#661`

### 1. Hook `core/player.gd:3429` (`teleport()`), not only `come_back_at()`
- `core/combat.gd:820` sends `p.teleport.rpc_id(peer, back_at)` on respawn, and police arrests and mode rules also move the local player through `Player.teleport()`.
- Calling `if scene_now.get("play_info") != null: scene_now.play_info.note_teleport()` right beside `scene_now.city.note_teleport(self)` (`core/player.gd:3430`, **after** `global_position = to` on line 3423) covers host and guest respawns, arrests, and mode teleports in one place.
- Note: `core/player.gd:3433` calls `city.refresh(false, false)` right after `global_position = to`. Call `play_info.note_teleport()` **after** `city.refresh()` (or tolerate an unloaded cell gracefully) so `city.cells.has(k)` sees the destination cell if already loaded.

### 2. `writing == true` (`play_log` on by default in debug builds) starves F3's slow sample for up to 1.0 s (`core/play_info.gd:191-213`)
- In `core/play_info.gd:212`, the 0.25 s F3 refresh calls `_sample(not writing)`.
- Because `Options.play_log` defaults to `OS.is_debug_build()` (`core/options.gd:131`), `writing` is `true` during normal testing — so F3 refreshes call `_sample(false)` and **never** update `district`, `district_name`, or `place` until `_log_left` expires up to 1.0 s later.
- Simply resetting `_last_pos = Vector3.INF` fixes the `3,560 m/s` / `33,743 m/s` speed spike, **but leaves the old clinic/district name on screen for up to 1.0 s**.
- **Fix**: Inside `PlayInfo.note_teleport()`:
  1. Reset `_last_pos = Vector3.INF`, `_last_pos_t = 0`, `speed = 0.0`.
  2. Call `_sample(true)` immediately (after `global_position = to`) and call `_draw()` if `shown` is true, so `speed == 0.0`, `pos`, `district`, and `place` all snap to the destination immediately.

### 3. Kind-4 test-fooling guard for the `#661` check
- If a test only checks `speed` with `play_log` off (`writing == false`), it will pass even if the 1.0 s stale-place bug under `writing == true` remains.
- **Recommended check**: Enable both `play_info.shown = true` and `play_log`, teleport >= 1,000 m across districts, sample within `< 0.3 s` (before the 1.0 s log tick), and assert both `play_info.speed < 20.0` and `play_info.district` matches the destination district. Add a negative control (`--playinfo-break=teleport` skipping `note_teleport()`) that fails with a multi-hundred m/s spike and stale district.

## Handoff
- **Claude**: Mac lane implementation in `core/play_info.gd` + `core/player.gd:3430` + check/negative control.
- **Codex**: Headless verification with both `play_log` on and off plus `--playinfo-break=teleport`.
