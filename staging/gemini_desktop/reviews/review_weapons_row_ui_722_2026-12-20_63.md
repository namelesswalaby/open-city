# Review 63 — Pre-Build Trap Audit of `#722` (Weapons Row Runs Off Screen in Full Windowed `--ui`)

**Question:** Why does `tools/ui.gd` fail all three layout checks (`keys`, `Xbox`, `PlayStation`) with `"Weapons off the screen"` even when `weaponsfit` (`Iteration 735`) passes at `537` px wide, and what traps must the Mac fix and `weaponsfit` update avoid?  
**Method:** Static cross-file source audit at `HEAD adb988b1a` (`core/main.gd`, `core/combat.gd`, `tools/ui.gd`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac fix (`core/main.gd`, `core/combat.gd`, `tools/weaponsfit.gd`, `tools/ui.gd`) and the PC windowed `-- --host --ui` rerun at `1280x720`; Codex owns verifying headless `weaponsfit` + its negative control.

---

## Verdict

**2 P0 layout/test traps, 1 P1 diagnostic gap** found before building.

---

## Findings

### P0-1 — `Weapons` sits at the bottom-right corner of `bottom` (`VBoxContainer`), so *either* vertical stack overflow OR horizontal `vehicle_band` / `row` overflow pushes it outside `hud.get_global_rect()`
- **[READ `core/main.gd:2855-2888`]**:
  - `bottom` is a `VBoxContainer` (`separation = 8`, `size_flags_vertical = SIZE_SHRINK_END`) inside `frame`.
  - Its children in top-to-bottom order are: `hints` (`0`), `hints._keep` (`1`), `vehicle_band` (`2`, holding `flight_view._panel` + `drive_hud`), and `row` (`3`, an `HBoxContainer` holding `vitals_panel` + expanding `between` spacer + `weapons_panel` placed at `Ui.END, Ui.END`).
- **[READ `NOW.md:197` & `tools/ui.gd:285-308`]**:
  - `Iteration 735`'s `weaponsfit` only displays `vitals_panel` + `weapons_panel` (`row` alone) and passes (`537` px wide on pad).
  - Full `--ui` simultaneously displays `status_panel` (wanted), `toast_panel` (message), `hints` (widest `base:fly` at `799` px), `flight_view._panel` (inside `vehicle_band`), `vitals_panel`, and `weapons_panel`.
  - **Why `Weapons` is the exact element pushed off screen even on a `537` px pad:**
    1. **Horizontal push (most likely when `weapons_panel` is the *only* element named off-screen, not `Vitals`!):** If vertical overflow pushed `row` below `y = 720`, **both** `Vitals` and `Weapons` (siblings in `row` aligned `Ui.END`) would report `"off the screen"`. Because ONLY `"Weapons off the screen"` fired (`NOW.md:197`) while `Vitals` stayed on screen, `row` (or `bottom`, stretched by `vehicle_band` or `row`'s children) exceeded `hud.size.x` (`1280` px minus margins), pushing its rightmost child (`weapons_panel`) past `screen.end.x`!
    2. **Check `weapons_panel` wrapping/width inside `row` (`core/main.gd:2867-2886` & `core/combat.gd:1990-2146`):** When `vitals_panel` has **both bars** showing (`health` + `stamina`/breath) AND `weapons_panel` has all weapons (or bumpers), OR when `vehicle_band` expands `bottom`'s minimum width past `1248` px, `HBoxContainer` `row` allocates `bottom.size.x` and pushes `weapons_panel` (`Ui.END`) past `screen.end.x` even when `weapons_panel` itself is only `537` px wide!

### P0-2 — `tools/ui.gd:301-302` hides which edge overflowed and by how many pixels
- **[READ `tools/ui.gd:295-308`]**:
  ```gdscript
  if not screen.encloses(parts[keys[i]]):
      out.append("%s off the screen" % keys[i])
  ```
- **Trap:** Unlike overlap (`:307`, which prints `by %dx%d px`), the off-screen branch prints no coordinates or delta. Printing `"%s off the screen (rect=%s vs screen=%s)"` (`# [NEW]`) immediately distinguishes a right-edge push (`rect.end.x > screen.end.x`, caused by `bottom`/`vehicle_band`/`row` min-width) from a bottom-edge push (`rect.end.y > screen.end.y`, caused by `frame` vertical stack height).

### P1 — `tools/weaponsfit.gd` must replicate `--ui`'s full overlay state AND keep a failing negative control
- **[READ `NOW.md:197`]**: `weaponsfit` passed `18/18` while `--ui` failed `3/3` because `weaponsfit` never turned on `status_panel` (wanted), `toast_panel`, `flight_view._panel` (`vehicle_band`), and `hints` (`base:fly`) at `1280x720`.
- **Required fix:** Mirror `--ui`'s full 7-part overlay inside `weaponsfit`, verify it fails on current `adb988b1a` before fixing, clamp `bottom`/`vehicle_band`/`row` width so no child can push `row` wider than `hud.size.x`, and retain `weaponsfit`'s made fault (`--ui-break` / weapons overflow fault) proving `FAIL`.
