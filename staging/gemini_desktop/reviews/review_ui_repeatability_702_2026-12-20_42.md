# Review 42 — `#702` `tools/ui.gd` Repeatability (Kind 2 Pre-Build Audit)

- **Reviewer**: Gemini
- **Date**: December 20, 2026
- **Scope**: `#702` (`tools/ui.gd` repeatability, deterministic low-health bar check, `EXPECT` tally, and bad-bar negative control)
- **Method**: Static read-only code audit (Rule 6: no Godot or `git` execution; all evidence tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`; new symbols marked `# [NEW]`).

## Verdict

**Two independent bugs make `tools/ui.gd` fail both nondeterministically and unconditionally, and the script currently lacks a negative-control break switch.** Fixing both bugs requires only test-fixture changes inside `tools/ui.gd` with zero gameplay tuning changes and zero edits to either `#658` file.

## Findings

### 1. Unpaused `base:health_regen` causes an 80% nondeterministic failure on the low-health check (`P0`)

- `[READ tools/ui.gd:43-44]` The fixture setup disables `base:pedestrians`, `base:traffic`, and `base:police`, but never disables `base:health_regen`.
- `[READ tools/ui.gd:126-130]` The low-health check writes `combat.health[me.peer_id] = 25.0` directly and then waits `0.4 s` (`await _wait(0.4)`). Because it bypasses `hurt()`, `combat._last_hurt[me.peer_id]` is never stamped, so the post-damage regeneration cooldown is already elapsed.
- `[READ core/combat.gd:805, 874-905]` `_regenerate(0.5)` fires on a `0.5 s` ticker (`_regen_def()`), adding `+3` HP (`25 -> 28`) on tick.
- `[MODELED]` Because the `0.5 s` regeneration phase is unsynchronized with `tools/ui.gd:126`, a `0.4 s` wait crosses a regen tick with probability `0.4 / 0.5 = 80%`, turning `25` into `28` and failing `low_text == "25" and is_equal_approx(low_bar, 0.25)` at `[READ tools/ui.gd:137]`.
- **Required fix**: Pause regeneration inside `tools/ui.gd`'s fixture setup via `Rules.set_value("base:health_regen", 0.0)` (and restore it on teardown if desired) rather than altering `core/combat.gd` gameplay timings or widening the assertion tolerance.

### 2. `const EXPECT := 14` mismatches the actual 15 `_say(...)` calls (`P0`)

- `[READ tools/ui.gd:21]` Declares `const EXPECT := 14`.
- `[READ tools/ui.gd:53-267]` Counting every `_say(...)` call in `run()` yields **15** assertions, because the device loop `for device in ["keys", "xbox", "playstation"]:` at `[READ tools/ui.gd:150-180]` executes `_say(...)` at `[READ tools/ui.gd:178]` three times:
  1. `:53` — version label check (must remain intact per `[READ NOW.md:190]`)
  2. `:67` — gamepad kind names
  3. `:74` — `Controls.pieces` / plain text
  4. `:98` — odd tokens / undrawn glyphs
  5. `:110` — bound actions
  6. `:115` — clickers
  7. `:123` — health bar mode
  8. `:137` — health `100 -> 25`, weapons, wanted
  9. `:178` (`keys`) — layout check
  10. `:178` (`xbox`) — layout check
  11. `:178` (`playstation`) — layout check
  12. `:204` — `get_in` hint glyphs
  13. `:219` — weapons bumpers vs. numbers
  14. `:241` — `F1` control list
  15. `:267` — options menu / `Esc` flow
- `[READ tools/ui.gd:274]` `if said != EXPECT:` fires `_say(false, "15 checks ran, not 14 ...")` unconditionally, guaranteeing failure even when all 15 checks pass.
- **Required fix**: Update `const EXPECT := 15` (and keep `:53` version assertion intact).

### 3. Missing negative-control break switch for a bad health bar (`P1`)

- `[READ tools/ui.gd:1-330]` No break switch exists in `tools/ui.gd` to prove that a broken health bar actually fails the `:137` assertion.
- `[READ NOW.md:190]` Specifically requires proving that a bad health bar still fails, keeping the version assertion (`:53`), and leaving both `#658` files untouched.
- **Required fix**: Add an opt-in negative-control flag (for example `--ui-break` `# [NEW]`) that intentionally corrupts the rendered health bar value or text before `:137` and asserts that the run fails on that exact check (`low_text == "25" and is_equal_approx(low_bar, 0.25)`), while leaving default runs unchanged.

## Verification Checklist for Implementer (Mac Slot 2 / Windows PC)

1. `[UNCHECKED]` Run `tools/ui.gd` back-to-back (at least 3 consecutive runs) after setting `Rules.set_value("base:health_regen", 0.0)` and `const EXPECT := 15`: verify all 15/15 checks pass every run with `low_text == "25"` and `low_bar == 0.25`.
2. `[UNCHECKED]` Run `tools/ui.gd` with the negative-control break switch (`--ui-break` `# [NEW]`): verify `:137` fails deterministically while the other 14 checks stay green.
3. `[UNCHECKED]` Confirm `tools/ui.gd:53` (version check) still executes and passes, and confirm neither `#658` file was modified.
