# `remap`

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `7ea71e3ff`.*

## The question

Why does `remap` (`--host --remap`) fail R2 (`no script in core/ reads a key by its code ["photo_mode.gd:430", "photo_mode.gd:436"]`)?

## Still red?

**Yes — red at `7ea71e3ff`** (`21s` on Apple Silicon Mac, headless Godot 4.7.2):
```text
REMAP ok: R1 every action has a row on the Keys tab (84 rows; missing [])
REMAP FAIL: R2 no script in core/ reads a key by its code ["photo_mode.gd:430", "photo_mode.gd:436"]
... (all other R3..R9 verdicts PASS)
REMAP: FAIL (1)
```

## Expected and actual

- **Expected**: `REMAP: PASS` (every keyboard binding in `core/` is read through an `InputMap` action so players can remap it).
- **Actual** (at `7ea71e3ff`):
  ```text
  REMAP FAIL: R2 no script in core/ reads a key by its code ["photo_mode.gd:430", "photo_mode.gd:436"]
  REMAP: FAIL (1)
  ```

## Where it broke

Exact commit: **`cbc314b16`** (Main chat, 2026-12-16 12:40 — *"Quick weather and time switches for filming"*, matching `STATUS.md`'s 46 h red age).

`git log -n 2 --oneline -- core/photo_mode.gd`:
- `cbc314b16` Main chat (2026-12-16 12:40): added `_film_key()` to `core/photo_mode.gd` with hardcoded `key.keycode == KEY_F4` and `key.keycode == KEY_F2`, and listed `"filming"` under `direct` in `mods/base/controls/default.json:99` instead of adding remappable actions.

## The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --remap
```
Takes ~21 s on Apple Silicon Mac.

## The cause (**shown**)

In `core/photo_mode.gd:425-454`, `_film_key()` already reads `"photo_earlier"` and `"photo_later"` via `key.is_action_pressed(...)` (lines `447-448`), but reads the clean-frame and weather-cycle shortcuts directly by hardcoded keycodes at lines `430` and `436`:
```gdscript
if key.keycode == KEY_F4:
...
elif key.keycode == KEY_F2:
```
That violates `tools/remap.gd:48-58` (R2: no script in `core/` outside `controls.gd`/`remap.gd` may read a key by its code, so every keyboard shortcut can be rebound on the Keys tab).

## A fix (diff, not applied)

Bind `photo_clean` (`F4`) and `photo_weather` (`F2`) as proper actions in `mods/base/controls/default.json` (neither `F2` nor `F4` is bound by any shipped action, and `84 + 2 = 86` fits `tools/remap.gd:187`'s 86-key pool), list them in `remap.photo.actions`, remove the `"filming"` direct-key entry, and read them via `key.is_action_pressed(...)` in `core/photo_mode.gd:430, 436`.

```diff
--- a/core/photo_mode.gd
+++ b/core/photo_mode.gd
@@ -427,13 +427,13 @@ func _film_key(key: InputEventKey) -> bool:
 		return false
 	if not Net.solo or not multiplayer.is_server() or (Net.ui_open and not active):
 		return false
-	if key.keycode == KEY_F4:
+	if key.is_action_pressed("photo_clean", true):
 		if key.echo:
 			return true
 		clean_frame = not clean_frame
 		main.hud.visible = not active and not clean_frame
 		_panel.visible = active and not clean_frame
-	elif key.keycode == KEY_F2:
+	elif key.is_action_pressed("photo_weather", true):
 		if key.echo:
 			return true
 		var count := (Weather.files()["states"].get("states", {}) as Dictionary).size()
--- a/mods/base/controls/default.json
+++ b/mods/base/controls/default.json
@@ -51,6 +51,8 @@
     "photo_earlier":  { "keys": ["BracketLeft"], "pad_gap": "photo mode is keyboard and mouse only for now (core/photo_mode.gd)" },
     "photo_later":    { "keys": ["BracketRight"], "pad_gap": "photo mode is keyboard and mouse only for now (core/photo_mode.gd)" },
     "photo_filter":   { "keys": ["Tab"], "pad_gap": "photo mode is keyboard and mouse only for now (core/photo_mode.gd)" },
+    "photo_weather":  { "keys": ["F2"], "pad_gap": "keyboard only in --visit and --trailer (core/photo_mode.gd)" },
+    "photo_clean":    { "keys": ["F4"], "pad_gap": "keyboard only in --visit and --trailer (core/photo_mode.gd)" },
     "map":         { "keys": ["M"], "buttons": ["back"] },
     "menu":        { "keys": ["Q"], "buttons": ["up"] },
     "weld":        { "keys": ["F"], "buttons": ["right"] },
@@ -96,7 +98,6 @@
     "radio_wheel":  { "file": "core/radio.gd", "inputs": ["MOUSE_BUTTON_WHEEL_UP", "MOUSE_BUTTON_WHEEL_DOWN"], "what": "the radio dial", "pad_route": "LB and RB in a car (radio_next, radio_prev)" },
     "map_mouse":    { "file": "core/map_view.gd", "inputs": ["MOUSE_BUTTON_LEFT", "MOUSE_BUTTON_RIGHT", "MOUSE_BUTTON_MIDDLE", "MOUSE_BUTTON_WHEEL_UP", "MOUSE_BUTTON_WHEEL_DOWN"], "what": "the map: a waypoint, clear it, a waypoint (teleport with the cheat on), zoom, drag", "pad_route": "the left stick moves it, RT closer, LT further, A the waypoint under the cross (core/map_view.gd)" },
     "photo_wheel":  { "file": "core/photo_mode.gd", "inputs": ["MOUSE_BUTTON_WHEEL_UP", "MOUSE_BUTTON_WHEEL_DOWN"], "what": "photo mode: the field of view", "pad_gap": "photo mode is keyboard and mouse only for now; - and = do the same on keys" },
-    "filming":      { "file": "core/photo_mode.gd", "inputs": ["KEY_F2", "KEY_F4"], "what": "solo filming weather and clean frame", "pad_gap": "keyboard only in --visit and --trailer" },
     "click_into":   { "file": "core/net.gd", "inputs": ["MOUSE_BUTTON_LEFT", "MOUSE_BUTTON_RIGHT"], "what": "the click that takes the mouse into the window is only that, not a shot (click_passes)", "pad_route": "a pad has no such click: its buttons always reach the game" },
     "howto_wheel":  { "file": "core/howto.gd", "inputs": ["MOUSE_BUTTON_WHEEL_UP", "MOUSE_BUTTON_WHEEL_DOWN"], "what": "the how-to-play card: scroll its rows when they do not fit", "pad_route": "up and down on the d-pad (ui_up, ui_down)" },
     "update_cancel": { "file": "core/updater.gd", "inputs": ["MOUSE_BUTTON_LEFT"], "what": "cancel an update while it downloads", "pad_gap": "a click only (the updater is the PC's: asked for, not changed here)" }
@@ -145,7 +146,8 @@
     "photo": { "order": 60, "title": "Photo mode", "with": ["*"], "actions": [
       ["photo", "Photo mode; again: take the picture"], ["photo_zoom_in", "Photo: narrower view (as well as the wheel)"],
       ["photo_zoom_out", "Photo: wider view (as well as the wheel)"], ["photo_earlier", "Photo: earlier hour (host)"],
-      ["photo_later", "Photo: later hour (host)"], ["photo_filter", "Photo: next filter"]
+      ["photo_later", "Photo: later hour (host)"], ["photo_filter", "Photo: next filter"],
+      ["photo_weather", "Filming: next weather (solo)"], ["photo_clean", "Filming: clean frame (solo)"]
     ] }
   },  "pads": {
     "xbox": {
```

## What you did not check

- Did not check whether `tools/photo.gd` or `tools/controls.gd` (or `tools/pad.gd` / `tools/howto.gd`) also checks `mods/base/controls/default.json`'s `help` rows for every action or tests `F2`/`F4` directly (verify with `remap`, `photo`, and `controls`/`pad` when landing).
- Note that `tools/remap.gd:187` has `86` keys in `pool` and `84 + 2 = 86` actions will fill `pool` to capacity (`86/86`).
