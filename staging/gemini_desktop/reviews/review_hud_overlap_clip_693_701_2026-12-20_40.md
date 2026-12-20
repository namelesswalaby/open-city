# Kind 2 Pre-Build Review — `#693` (Flight/Driving HUD Overlap) & `#701` (Weapons Row Right Clip)

- **Date:** 2026-12-20
- **Review:** Round 40 (pre-build antagonistic audit; Mac slot 2 currently in hand on `#693`, with `#701` queued next)
- **Scope:** `project.godot`, `core/main.gd`, `core/flight_view.gd`, `core/drive_hud.gd`, `core/hud_focus.gd`, `core/combat.gd`, `core/ui.gd`, `tools/hudfocus.gd`, `tools/heli_still.gd`, `tools/ui.gd`
- **Verification mode:** Read-only code inspection (Rule 6: no Godot, no `git`). All claims are tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`.

---

## Executive Verdict

Both `#693` (H3 `flight/driving` overlap at `1280x720` and `1920x1080`, clear at `2560x1080`) and `#701` (`Weapons off the screen` at `1280x720` on `keys`, `xbox`, and `playstation`) stem from the same `1152x648` logical HUD width produced by `project.godot:31-32` (`canvas_items` + `expand`) on every 16:9 viewport. Fixing `#693` by vertical stacking or an unconstrained `HBoxContainer` will trip two existing checks (`tools/hudfocus.gd` H3 `EDGE <= 40 px` and `tools/heli_still.gd` S1 `<= 0.5 px`).

---

## Findings

### R40-1 (P0, `#693`): `1152x648` logical 16:9 canvas + `MarginContainer` overlay guarantees `flight/driving` overlap at both `1280x720` and `1920x1080`
- **Evidence:**
  - `project.godot:31-32` sets `window/stretch/mode="canvas_items"` and `window/stretch/aspect="expand"` with no custom base viewport size (Godot default `1152x648`) [READ `project.godot:29-33`]. Both `1280x720` and `1920x1080` are 16:9 and lay out the HUD at the exact same `1152x648` logical size (`1128 px` inside `frame`'s `Ui.MARGIN = 12` on left and right, `core/main.gd:2822-2823`, `core/ui.gd:31`), whereas `2560x1080` (21:9) expands to `1536x648` (`1512 px` inside `frame`) [MODELED].
  - `core/main.gd:2858` creates `vehicle_band = MarginContainer.new()`, which overlays all children inside the same `1128 px` rect [READ `core/main.gd:2858-2862`].
  - Inside `vehicle_band`, `core/flight_view.gd:58,71` places `_panel` (`Flight`) at `Ui.MID, Ui.END` (centered horizontally at `x = 576 px`), while `core/drive_hud.gd:157,245` places `panel` (`DrivingHud`) at `Ui.END` (right-aligned to `x = 1140 px`) [READ `core/flight_view.gd:58,71`, `core/drive_hud.gd:157,245`].
  - Item `601`'s US units (`knots`, `ft`, `ft/min` in `core/flight_view.gd:22`) widened `_measure()`'s five helicopter plates (`Airspeed 8888 knots`, `Height 88888 ft`, `Climb +8888 ft/min`, `Engine OFF`, `Rotor 888%`, `core/flight_view.gd:90-96`) to roughly `720–820 px` including `28 px` panel padding (`right edge ~936–986 px`) [READ, MODELED].
  - Meanwhile, `core/drive_hud.gd:236` sets `radio_rows.custom_minimum_size.x = maxf(float(ns[0]), 228.0)`, giving `DrivingHud` at least `228 + 24 = 252 px` (`left edge <= 888 px`) even in a helicopter where speed, gear, and needle are hidden (`core/drive_hud.gd:179-190`) [READ, MODELED].
  - On any 16:9 screen (`1152x648` logical), `936..986 px > 888 px`, causing a guaranteed `~48–98 px` overlap; on `2560x1080` (`1536x648` logical), `768 + 410 = 1178 px < 1524 - 252 = 1272 px`, so it clears [MODELED].
- **Builder guidance:** Replace the overlapping `MarginContainer` layout in `vehicle_band` with a non-overlapping horizontal arrangement (or compact `Flight` width / left-shifted `Flight` + right-aligned `DrivingHud` in an `HBoxContainer` with explicit gap), and verify exact panel rects at `1280x720`, `1920x1080`, and `2560x1080` for both helicopter and plane (including `STALL: let the nose down`, `_fields[5]`, `core/flight_view.gd:91,166`).

### R40-2 (P0, `#693`): Two fix traps will break `hudfocus` H3 (`EDGE <= 40 px`) or `heli_still` S1 (`<= 0.5 px`)
- **Evidence:**
  - **Trap A (vertical stacking):** `tools/hudfocus.gd:32,201-203` requires `_bottom_gap(main.flight_view._panel) <= 40.0` and `>= 0.0` at all three resolutions [READ `tools/hudfocus.gd:32,198-204`]. Stacking `Flight` above `DrivingHud` in a `VBoxContainer` lifts `Flight`'s bottom edge above the `~80–110 px` radio panel, failing H3 immediately [MODELED].
  - **Trap B (`HBoxContainer` shift vs. `heli_still` S1):** `tools/heli_still.gd:79,89` requires `flight_view.panel_rect()` to stay within `0.5 px` in both position and size over 5 seconds [READ `tools/heli_still.gd:78-89`]. If `vehicle_band` becomes an `HBoxContainer`, ensure `DrivingHud` cannot change width dynamically (keep `autowrap_mode` and fixed width on `radio_rows` and verify `_health_row` fade-in/out does not widen `DrivingHud`) and ensure `Flight`'s left edge does not jitter when `DrivingHud` updates song/artist text [MODELED].
  - **Trap C (missing vertical size flag on `DrivingHud`):** `core/drive_hud.gd:157` sets `panel.size_flags_horizontal` but never sets `panel.size_flags_vertical = Ui.END` (unlike `core/flight_view.gd:58` via `Ui.place(..., Ui.MID, Ui.END)`) [READ `core/drive_hud.gd:155-157`, `core/ui.gd:102-105`]. Set `panel.size_flags_vertical = Ui.END` so `DrivingHud` stays bottom-aligned if `vehicle_band` becomes an `HBoxContainer`.
- **Verification to run:** `hudfocus`, `hudfocus_guest`, `drivehud`, and `helistill` (plus `--hudfocus-break`, `--hudfocus-break=fight`, and `--helistill-break`).

### R40-3 (P1, `#701`): Same `1128 px` bottom-row budget clips `weapons_panel` off the right edge when all three vital bars show
- **Evidence:**
  - `core/main.gd:2863-2882` places `vitals_panel`, an `EXPAND_FILL` spacer `between`, and `weapons_panel` in a single `HBoxContainer` (`row`) spanning `1128 px` at both `1280x720` and `1920x1080` [READ `core/main.gd:2863-2882`].
  - During `tools/ui.gd:159-161,175`, all three vital bars (`HEALTH`, `STAMINA`, `BREATH`) are shown simultaneously in `vitals` (`separation = 16`, `core/main.gd:2872`), taking roughly `460–510 px` [READ, MODELED].
  - `core/combat.gd:2124-2153` builds `_weapon_row` with `"Hands"` plus all `order.size()` weapons (9 slots) as `Ui.panel(7, 2)` chips (`separation = 2`, `core/combat.gd:1995`), plus `{lb}`/`{rb}` pill glyphs on Xbox/PlayStation (`core/combat.gd:2146-2153`) — roughly `680–800 px` [READ, MODELED].
  - Combined width (`~1140–1310 px`) exceeds `1128 px`, pushing `weapons_panel` past `screen.end.x` (`tools/ui.gd:297` `"Weapons off the screen"`) on `keys`, `xbox`, and `playstation` [READ, MODELED].
- **Builder guidance:** Keep `#701` separate from `#693`. Either allow `_weapon_row` to wrap/compact cleanly (tighter chip padding/font/spacing, or a two-row grid / `HFlowContainer` / narrower vitals bar width when `vitals_panel` + `weapons_panel` exceed `1128 px`) while keeping all 9 slots readable and inside `main.hud.get_global_rect()` across `keys`, `xbox`, and `playstation`. Remember `tools/ui.gd:146-147` also displays `flight_view._panel` during the layout check, so verify `Weapons` never overlaps `Flight` or `Hints` if the weapons panel grows taller.

---

## Summary Table

| ID | Severity | Issue | Root Cause | Required Check |
|---|---|---|---|---|
| R40-1 | P0 | `#693` | `1152x648` logical 16:9 canvas + `MarginContainer` overlays centered `Flight` (`~720–820 px`) over right `DrivingHud` (`>=252 px`) | `hudfocus`, `hudfocus_guest`, `drivehud` |
| R40-2 | P0 | `#693` | Vertical stacking breaks H3 `g <= 40 px`; dynamic `HBoxContainer` width shift breaks `heli_still` S1 `<= 0.5 px`; `DrivingHud` missing `size_flags_vertical = Ui.END` | `hudfocus`, `helistill`, `--hudfocus-break`, `--helistill-break` |
| R40-3 | P1 | `#701` | `vitals_panel` (3 bars) + `weapons_panel` (9 chips + bumpers) exceed `1128 px` single-row `HBoxContainer` on `1280x720` and `1920x1080` | `ui` (or focused `#701` check + negative control across `keys`/`xbox`/`playstation`) |
