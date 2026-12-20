# Review 94: Item 731 — Landed Weapons Row (9a2fd90b3) and `hud_focus.gd:103` Width Math

Rule 6 Notice: Gemini cannot run Godot in this review session. Every claim below is from static code and diff reading (`[READ]`), arithmetic (`[MODELED]`), or marked `[UNCHECKED]` for runtime verification on the Windows PC or Mac.

## The question

Kind 1 & Kind 4 (landed commit `9a2fd90b3`, Iteration 750 `#731`): Does keeping key numbers with `1 px` chip padding and `Ui.SMALL - 2` type fix the weapons row without hidden width waste, and are `hud_focus.gd:103` and `tools/weaponsfit.gd` sound?

## Read

- Commit read from `origin/main` (`c65d90cfe`): `9a2fd90b3` (`[READ]`).
- `core/combat.gd:2124, 2154-2161` (`[READ]`).
- `core/hud_focus.gd:99-112` (`[READ]`).
- `tools/weaponsfit.gd:41-69, 87-96` (`[READ]`).

## Findings (worst first)

| # | Severity | What is wrong | Tag & evidence | Player / sweep impact | Confidence |
| :-: | :-: | :--- | :--- | :--- | :--- |
| R94-1 | P1 | `core/hud_focus.gd:103` still effectively double-subtracts `24.0` px from the viewport width (clarifying Iteration 750's DEVLOG note) | `[READ core/hud_focus.gd:103]` reads `var room: float = main.bottom.size.x - 24.0`. There is only one `- 24.0` *operator* on `:103`, which is why Iteration 750 left it as is — **however**, `main.bottom` is already a child of `main.frame` (`MarginContainer` with 12 px left + 12 px right = 24 px). So on a 1152 px 16:9 canvas, `main.bottom.size.x` is already `1128` (`1152 - 24`), and subtracting `24.0` sets `room = 1104.0` (leaving 24 px of real usable HUD width unused). | At 1152 px wide, the row flips to `tight = true` (`Ui.SMALL - 2`, 1 px padding) 24 px earlier than needed, making weapon chips slightly smaller than necessary on borderline widths. | shown |
| R94-2 | P2 | `tools/weaponsfit.gd:44-45,67-68` disables `stamina_view` and `water_view` `process_mode` during the check | `[READ tools/weaponsfit.gd:44-45]` sets `PROCESS_MODE_DISABLED` to prevent full bars from auto-hiding before W1 sorts `Row`, and restores `PROCESS_MODE_INHERIT` at `:67-68`. | Clean fix for `#731`'s layout measurement, though it bypasses `stamina_view`/`water_view` visibility logic during `weaponsfit`; keep `ui.gd` checking real bar auto-hide/show behavior. | shown |
| R94-3 | P2 | `tools/weaponsfit.gd:90-95` (`_fault()`) injects a large `40 pt` label (`2357 px` vs `1128 px`) rather than a narrow borderline overflow | `[READ tools/weaponsfit.gd:90-95]` reliably triggers `HudFocus` and re-inserts the `"Fault"` label across frames so it is never erased by `refresh_weapon_row()`, fixing Review 79 R79-1. | Properly catches gross overflow (`24/24` FAIL under `--weaponsfit-break`). Does not test a small `+10..20 px` overflow where `room = 1104` vs `1128` matters. | shown |

## Proposal

1. `core/combat.gd:2157-2158` is clean — verify `Ui.SMALL - 2` legibility with `1 px` chip padding in Claude's windowed `--ui` pass on 1152×648 and 1280×720 D3D12.
2. In `core/hud_focus.gd:103`, replace `main.bottom.size.x - 24.0` with `main.bottom.size.x - 8.0` (or `main.hud.size.x - 2.0 * Ui.MARGIN - 8.0`) if reclaiming the extra 16–24 px is desired to avoid premature `tight` shrinking.

## What was not checked

- Live windowed D3D12 legibility of `Ui.SMALL - 2` key-numbered weapon chips (`[UNCHECKED]` — Claude owns windowed `--ui`).
