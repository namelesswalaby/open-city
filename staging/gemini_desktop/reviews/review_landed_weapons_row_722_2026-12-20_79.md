# Review 79: Item 722 — Post-Landed Audit of Iteration 747 (`c7b033188`) Weapons Row Tight Mode and Broken `--weaponsfit-break`

Rule 6 Notice: Gemini did not run Godot or git; every claim below is `[READ]` from live `origin/main` objects (`3ea8a2457`, containing Iteration 747 `c7b033188`, built on Mac slot 2 while Godot imports were unavailable) or `[MODELED]` from Godot 4 container layout rules, with runtime confirmation marked `[UNCHECKED]`.

## The question

Kind 1 & Kind 4 (today's push `c7b033188`, Iteration 747 `#722`): Does `c7b033188` actually prevent `Weapons off the screen` across `keys`, `xbox`, and `playstation` in `tools/ui.gd`, and does `tools/weaponsfit.gd` still test all three bars and fail under `--weaponsfit-break`?

## Read

- Commit read from `origin/main`: `3ea8a2457` (containing `c7b033188`, `[READ]`).
- `core/hud_focus.gd:65-116` (`[READ]`).
- `core/combat.gd:1995-2050, 2090-2163` (`[READ]`).
- `core/main.gd:2822-2889, 6177-6189` and `core/ui.gd:28-54` (`[READ]`).
- `core/stamina_view.gd:39-48` and `core/water_view.gd:71-95` (`[READ]`).
- `tools/weaponsfit.gd:14-118` and `tools/ui.gd:120-186, 285-309` (`[READ]`).
- `project.godot:30-33`, `mods/base/weapons/*.json`, and `mods/example_weapon/weapons/rivet_gun.json` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & player impact | Certainty |
| --- | --- | --- | --- | --- |
| R79-1 | P0 | `HudFocus._process()` deletes the `--weaponsfit-break` injected fault label during `await process_frame`, defeating the negative control | `tools/weaponsfit.gd:55-60` (`[READ]`) calls `main.combat.refresh_weapon_row(me)`, appends the `40 pt` break label to `main.combat._weapon_row` (`:57`), and then awaits `get_tree().process_frame` (`:60`). During that `process_frame`, `HudFocus._process()` (`[READ core/hud_focus.gd:100-108]`, active in headless mode) sees `vit + wide > room` caused by the break label, flips `main.combat.tight = true`, and calls `main.combat.refresh_weapon_row(me)` — which loops over `_weapon_row.get_children()` and `queue_free()`s every child (`[READ core/combat.gd:2151-2153]`), **wiping out the `--weaponsfit-break` label before `_judge()` runs at `:63`** (`[MODELED]`). At `2560x1080` (`room >= vit + _full_weapons`), flipping `tight = false` at `:110-112` wipes the break label a second time (`[MODELED]`). | shown |
| R79-2 | P0 | `tools/weaponsfit.gd` leaves `me.stamina == 1.0`, `me.breath == 1.0`, and `fighting == false`, so `_process()` hides the bars before `W1` lays out `Row` | Unlike `tools/ui.gd:121, 163-164` (`[READ]`), `tools/weaponsfit.gd:29-63` (`[READ]`) never sets `me.stamina = 0.5`, `me.breath = 0.5`, `combat.show_health_bar(true)`, or fight mode. On every `await get_tree().process_frame` (`:60, :62`), `StaminaView._process()` (`bar.get_parent().visible = shown < 0.999`, `[READ core/stamina_view.gd:48]`) and `WaterView._process()` (`bar.get_parent().visible = breath < 0.999`, `[READ core/water_view.gd:95]`) hide `STAMINA` and `BREATH` before Godot sorts `Row` (`HBoxContainer`), and after `0.15 s` (`fade_out`, `[READ core/hud_focus.gd:32, 89-90]`) `HudFocus._process()` hides `weapons_panel` and `vitals_panel` as well. Consequently `W1` (`:108`) measures `wp` with bars hidden (before `:109` calls `_bars_up()` for `W2`), and `HudFocus._process()` sees a collapsed `vit` (`[MODELED]`). | shown |
| R79-3 | P0 | Xbox and PlayStation pads never drew weapon numbers, so `tight = true` saves only `40 px` across 10 chips and risks still failing `--ui` on `1152`-wide `16:9` canvases | Under `project.godot:31-32` (`window/stretch/mode="canvas_items"`, `window/stretch/aspect="expand"`, `[READ]`), every `16:9` window (`1152x648`, `1280x720`, `1920x1080`) lays out HUD controls in a `1152 px` wide canvas (`1128 px` inside `frame`'s `12 px` left/right margins). With all mods loaded (`Hands` + `8` `base` weapons + `example_weapon` `Flamethrower` = `10` chips, `[READ]`), `device != "keys"` (`xbox`, `playstation`) already omitted `"%d "` numbers (`[READ core/combat.gd:2158]`) while adding `{lb}` and `{rb}` bumper glyphs (`:2155, :2161`). Thus `tight = true` saves only `2 px * 2 * 10 = 40 px` on pads (`Ui.panel(2, ...)` vs `4`, `:2157`), whereas Claude's 11:10 AM ET `--ui` run failed `Weapons off the screen` on `keys`, `xbox`, and `playstation` alike (`[MODELED]`). | likely |
| R79-4 | P1 | `core/hud_focus.gd:103` double-subtracts `24.0` from `main.bottom.size.x`, omits `Row`'s `8 px` HBox separation, and shares one scalar `_full_weapons` across devices | `main.bottom` is a child of `main.frame` (`MarginContainer` with `margin_left = 12`, `margin_right = 12`, `[READ core/main.gd:2822-2828, 2860]`, `Ui.MARGIN = 12` `[READ core/ui.gd:31]`), so `main.bottom.size.x` is already `hud.size.x - 24.0` (`1128`) when fitted and expands to `child.get_combined_minimum_size().x` when overflowing (`MarginContainer` child sizing). Subtracting `24.0` from `main.bottom.size.x` sets `room = 1104` when fitted and masks overflow when `bottom` expands; use `main.hud.size.x - 2.0 * Ui.MARGIN - 8.0` (`1120.0`, accounting for `Row`'s two `4 px` separations across `Vitals`, `between`, and `Weapons`), and key `_full_weapons` by `device` (`_full_weapons_by` `# [NEW]`). | shown |

## Proposal

1. In `core/combat.gd:2124-2162` and `core/hud_focus.gd:65, 100-112`, add a second tier (`compact` `# [NEW]`, `0` = full, `1` = no numbers & `2 px` pad, `2` = `10 pt` font or compact non-held chips when tier `1` still exceeds `room`, shrinking `xbox` and `playstation` pads as well as `keys`), compute `var room: float = main.hud.size.x - 2.0 * Ui.MARGIN - 8.0`, and store `_wide_by: Dictionary = {}` `# [NEW]` keyed by `device` and tier.
2. In `tools/weaponsfit.gd`: set `main.combat.show_health_bar(true)`, `main.combat.hands_chosen[me.peer_id] = true`, `me.stamina = 0.5`, and `me.breath = 0.5` inside `_bars_up()` (restoring on exit); move `--weaponsfit-break` inside `refresh_weapon_row()` (skipping `tight`/`compact` compression) so `HudFocus._process()` never deletes the fault label; call `_widest_hint()` inside `for k in KINDS:`; and exit via `get_tree().quit(0 if fails == 0 else 1)`.

## What was not checked

- Exact rendered pixel width of `vitals_panel` and `weapons_panel` under `c7b033188` on Windows D3D12 in `tools/ui.gd` and headless `tools/weaponsfit.gd` (`[UNCHECKED]` — handoff to Claude for windowed `--ui` on the Windows PC and Codex for headless `weaponsfit` + `--weaponsfit-break`).
