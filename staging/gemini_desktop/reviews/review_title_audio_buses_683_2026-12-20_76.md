# Review 76 — `#683` Pre-Build Trap Audit: `leave_to_title()` Tunnel Reverb & Master Low-Pass Duplication (`core/metro_sound.gd`, `core/water_view.gd`)

**Question:** What audio-bus and effect-leak traps exist across `core/metro_sound.gd` and `core/water_view.gd` when `leave_to_title()` reloads the scene, and how should the Mac fix and check be structured?  
**Method:** Static cross-file source audit of `core/metro_sound.gd:41, 89-156` and `core/water_view.gd:58-95` at baseline `adb988b1a`. **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac fix in `core/metro_sound.gd` and `core/water_view.gd` plus the two-reload check; Codex owns independent verification and negative-control testing.

---

## Verdict

**3 P0 audio-bus/effect bugs (2 in `core/metro_sound.gd`, 1 in `core/water_view.gd`)** — including an unlisted `_exit_tree()` wet-bus leak when leaving to title from underground.

---

## Findings

### P0-1 — `_make_bus()` creates an orphan `"Tunnel 2"` bus and doubles effects on `"Tunnel"` after every `leave_to_title()` (`core/metro_sound.gd:89-115`)
- **[READ `core/metro_sound.gd:41, 89-115`]**:
  - `AudioServer` buses persist across `get_tree().reload_current_scene()`, whereas the new `MetroSound` node starts with `tunnel := -1` (`:41`).
  - `_make_bus()` calls `AudioServer.add_bus()` + `set_bus_name(i, "Tunnel")` (Godot auto-renames it `"Tunnel 2"`), moves `"Tunnel 2"` to index `1`, then looks up `AudioServer.get_bus_index("Tunnel")` (the *original* bus) and appends another `AudioEffectReverb` and `AudioEffectLowPassFilter` onto it.
- **Required Fix (`# [NEW]`):** At the top of `_make_bus()`, check `var existing := AudioServer.get_bus_index("Tunnel")`. If `existing != -1`, assign `tunnel = existing`, call `_route(false)`, and `return` without creating a bus or adding duplicate effects.

### P0-2 — `core/metro_sound.gd` has no `_exit_tree()`, leaving `"Cars"`/`"Effects"` stuck on `"Tunnel"` if the player exits while underground
- **[READ `core/metro_sound.gd:119-156`]**:
  - Unlike `core/water_view.gd:66-68` (which disables its Master low-pass in `_exit_tree()`), `MetroSound` has no `_exit_tree()`. Leaving to the title screen while underground leaves `"Cars"` and `"Effects"` routed through `"Tunnel"` with reverb/low-pass enabled until a new `MetroSound` initializes (or permanently if `--metro-sound-break=bus` is active).
- **Required Fix (`# [NEW]`):** Add `func _exit_tree() -> void:` calling `_route(false)` whenever `not break_bus`.

### P0-3 — `core/water_view.gd:58-63` leaks a new `AudioEffectLowPassFilter` onto bus `0` (`Master`) on every title reload
- **[READ `core/water_view.gd:58-63`]**:
  - Every `setup()` unconditionally calls `AudioServer.add_bus_effect(0, low)`.
- **Required Fix (`# [NEW]`):** Tag the created effect with `low.resource_name = "water_muffle"` (and scan `AudioServer.get_bus_effect_count(0)` for an existing `AudioEffectLowPassFilter` with `resource_name == "water_muffle"` first). If found, reuse its index, update `cutoff_hz`, and disable it instead of adding another effect.

### Verification Spec (`# [NEW]`)
- Drive two consecutive `leave_to_title()` round-trips (at least one starting underground), then assert:
  1. Zero buses named `"Tunnel 2"` (exactly one `"Tunnel"` bus).
  2. `AudioServer.get_bus_effect_count(tunnel) == 2` (1 reverb, 1 low-pass).
  3. Exactly one `"water_muffle"` low-pass effect on Master (`bus 0`), disabled on title.
  4. `"Cars"` and `"Effects"` both send to `"Master"` on the title screen.
