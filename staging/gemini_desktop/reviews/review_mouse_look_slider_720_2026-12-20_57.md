# Review 57 — #720 Pre-Build Audit: Mouse-Look Speed Slider (`core/options.gd`, `core/player.gd`)

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 2 — Design Before Build):** What save-validation and camera-path traps in `core/options.gd`, `core/player.gd`, `core/photo_mode.gd`, and `tools/files.py` will break item `#720` (`mouse_look` speed slider)?  
**Read:** `core/options.gd` (`:113-256`), `core/player.gd` (`:81, 456-468`), `core/photo_mode.gd` (`:486-490`), `tools/files.py` (`:53-99`) at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | Saving `mouse_look` under a new `[mouse]` section in `options.cfg` without updating `core/options.gd:251`'s hardcoded section whitelist will silently break **`tools/files.py` `options_cut` (`F4`)**! | `[READ core/options.gd:251]` detects a newline-aligned truncated `options.cfg` via `not file.has_section_key("debug", "play_log") and Array(file.get_sections()).all(func(s): return s in ["volume", "hints", "howto", "pad", "controls", "hud", "look"])`. Any new section name (such as `"mouse"`) written before `[debug]` makes `.all(...)` false, suppressing `"FILES dropped: options.cfg"` and failing `[READ tools/files.py:54, 239-240]`. | `files` goes red on `options_cut` as soon as `#720` lands (note the inline warning at `:251`: *"item 216's two settings moved tools/files.py's cut onto one"*). | **shown** |
| 2 | **P1** | `core/photo_mode.gd:488-489` has its own hardcoded `LOOK` multiplier on `InputEventMouseMotion`, separate from `core/player.gd:462-466`. | `[READ core/player.gd:81, 462-466]` multiplies `event.screen_relative` by `LOOK` (`0.0025`) for both vehicle `car_look` (`:462`), on-foot yaw (`:465`), and `pitch` (`:466`). `[READ core/photo_mode.gd:488-489]` separately computes `_yaw -= event.screen_relative.x * LOOK` and `_pitch = clampf(_pitch - event.screen_relative.y * LOOK, -1.4, 1.4)`. | A player with high-DPI mouse settings who lowers `mouse_look` to `0.4` in Options still gets jarring `2.5x` faster mouse Whip whenever opening Photo Mode unless `photo_mode.gd` also multiplies by `Options.mouse_look`. | **shown** |
| 3 | **P1** | `Options.start()` must reset `mouse_look = 1.0` at `:175` and read it via `_num()` with the exact same `clampf(..., 0.25, 2.5)` pattern as `pad_look` (`:223`) so malformed types in `options.cfg` append to `_wrong` (`:253-254`). | `[READ core/options.gd:170-190, 223, 253-254]` resets every static field in `start()` before loading and relies on `_num()` recording type mismatches in `_wrong` for `tools/files.py` (`options_future`). | Forgetting to reset `mouse_look = 1.0` in `Options.start(use_file)` leaks a prior test case's slider value across in-process reloads; bypassing `_num()` misses bad-type detection. | **shown** |

---

## Proposals

1. **Store `mouse_look` under the existing `[controls]` section (`core/options.gd:131, 183, 231`):**
   - Add `static var mouse_look := 1.0` `# [NEW]` (clamped `0.25..2.5`, matching `pad_look` at `:119, 223`), reset `mouse_look = 1.0` in `Options.start()`, and read/write `("controls", "mouse_look")` right beside `("controls", "run_toggle")` at `:231` so `core/options.gd:251`'s `["volume", "hints", "howto", "pad", "controls", "hud", "look"]` whitelist and `[debug]`-last ordering stay 100% intact for `tools/files.py`!
   - Also check `tools/ui.gd` (`EXPECT := 15` `[READ staging/gemini_desktop/reviews/review_landed_701_702_2026-12-20_47.md]`) to verify adding the Game-tab slider row does not clip or alter any existing `tools/ui.gd` assertion.

2. **Apply `Options.mouse_look` (with `--mouselook-break` `# [NEW]` negative control) across all three `player.gd` mouse axes and `photo_mode.gd`:**
   - Define `var step := LOOK * (1.0 if _mouse_look_old else Options.mouse_look)` `# [NEW]` in `core/player.gd:461-466` (covering `car_look`, `rotate_y`, and `pitch`) and `LOOK * Options.mouse_look` in `core/photo_mode.gd:488-489`.
   - Automated check: feed a synthetic `InputEventMouseMotion` (`screen_relative = Vector2(200, 100)`) to a local player with `make_view()` at `Options.mouse_look = 0.5` vs. `2.0`, assert yaw and pitch deltas scale `4.0x` (`0.25 rad` vs. `1.00 rad` yaw `[MODELED]`), verify persistence across `Options.save()` -> `Options.start(true)`, and confirm `--mouselook-break` `# [NEW]` fails `[UNCHECKED]`.

---

## What Was Not Checked
- Windowed Game-tab scroll/height fit at `1280x720` with `text_size = "large"` after adding the Mouse-look speed slider row (Rule 6: no Godot run; Claude to check on the Windows PC alongside `--ui`).
