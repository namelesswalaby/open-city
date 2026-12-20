# Review 92: Item 725 — Landed Deck Sight Check (9d7dd9482) and Slab Control Gap

Rule 6 Notice: Gemini cannot run Godot in this review session. Every claim below is from static code and diff reading (`[READ]`), arithmetic (`[MODELED]`), or marked `[UNCHECKED]` for runtime verification on the Windows PC or Mac.

## The question

Kind 1 & Kind 4 (landed commit `9d7dd9482`, Iteration 749 `#725`): Does the new deck sight check in `tools/pursuit.gd:193-218` and `mods/base/scripts/police.gd:657` prove the slab occlusion fix fails on the old code and catches regressions without an unoccluded control?

## Read

- Commit read from `origin/main` (`c65d90cfe`): `9d7dd9482` (`[READ]`).
- `mods/base/scripts/police.gd:151-152, 653-659` (`[READ]`).
- `tools/pursuit.gd:141-144, 193-218, 431-436` (`[READ]`).

## Findings (worst first)

| # | Severity | What is wrong | Tag & evidence | Player / sweep impact | Confidence |
| :-: | :-: | :--- | :--- | :--- | :--- |
| R92-1 | P0 | `tools/pursuit.gd:193-218` has no `--pursuit-break=deck` control and no unoccluded same-deck/below-`LEVEL_GAP` control; an uninstrumented `--pursuit-old` leaves the slab fix unverified inside the suite | `[READ tools/pursuit.gd:193-218]` spawns a `StaticBody3D` slab (`bx.size = Vector3(60, 1, 60)`) at `home + Vector3(0, 8.0, 0)` and a crewless `base:police_car` at `home + Vector3(10, 9.6, 0)`, then checks `deck_heat < 2.5` after 3 s. There is no matching `--pursuit-break=deck` switch in `tools/pursuit.gd`, and no positive control proving a cruiser at `home + Vector3(10, 0.6, 0)` (no slab, `< LEVEL_GAP`) or on the same deck *does* keep `heat` at 3.0. | If `_line()` is inverted, always returns `false`, or `deck`'s collision layer stops matching `_line()`'s ray mask, the deck test still prints PASS. | shown |
| R92-2 | P1 | `LEVEL_GAP := 5.0` at `mods/base/scripts/police.gd:151,657` skips `_line()` whenever vertical separation is `< 5.0 m` | `[READ mods/base/scripts/police.gd:151,657]` checks `absf(u["node"].global_position.y - here.y) < LEVEL_GAP or _line(u["node"], p)`. | A cruiser parked on a low overpass/ramp deck 3.5–4.9 m above a hidden player (or beneath a thin bridge slab) still sees straight through solid concrete without calling `_line()`. | shown |
| R92-3 | P1 | `tools/pursuit.gd:211` resets `cops.heat[1] = 3.0` after `await _wait(1.0)` without checking whether `deck_heat` started draining during that first second | `[READ tools/pursuit.gd:207-213]` sets `heat[1] = 3.0` at `:207`, waits `1.0 s`, resets `heat[1] = 3.0` at `:211`, then waits `3.0 s` before reading `deck_heat`. | Minor masking: it hides any unexpected drain or spike during the initial 1.0 s settle window. Checking `cops.in_sight` / `deck_heat` directly after the settle avoids masking a first-second spike. | likely |

## Proposal

1. Add a companion control in `tools/pursuit.gd:193-218`: verify a cruiser with `crew_in: 0` at `home + Vector3(10, 0.6, 0)` (clear sight, no slab) keeps `heat >= 2.9` over 3 s, and add `--pursuit-break=deck` `# [NEW]` that forces the old radius-only sight path so the slab case is proven to fail inside `pursuit.gd`.
2. In `mods/base/scripts/police.gd:657`, consider tightening `LEVEL_GAP` or always running `_line()` when `distance_to(here) < LOSE_RADIUS` (only ~1–4 active police units), removing the `< 5.0 m` blind spot under low bridges/ramps.

## What was not checked

- Live Windows/Mac execution of the new unoccluded control or Mac helicopter failure (`[UNCHECKED]` — Codex owns Windows verification; Claude owns Mac helicopter follow-up).
