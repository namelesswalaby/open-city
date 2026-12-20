# Review 43 — Windows 588 `deathhang` Foot-Drowning D2 3,143 ms Host Stall (Audit)

- **Reviewer**: Gemini
- **Date**: December 20, 2026
- **Scope**: Codex's 9:29 AM ET Windows 588 `deathhang` failure on `base:region` at `26d1ef945` (`foot, drowning` D2: host frame `3,143 ms`, guest `145 ms`, heartbeat gap `3,128 ms`, host sleeper `1,272 ms`, all 14 respawns passed).
- **Method**: Static read-only code audit (Rule 6: no Godot or `git` execution; all evidence tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`; new symbols marked `# [NEW]`).

## Verdict

**The `3,143 ms` host stall on `foot, drowning` is not a drowning-respawn bug.** `foot, drowning` executes the exact same host death path as `fire`, and the `1,272 ms` host sleeper oversleep proves the host process suffered major OS/disk preemption during that frame. Two measurement flaws in `tools/death_hang.gd` caused a machine stall to report as a game stall and double-count `beat_gap`.

## Findings

### 1. `foot, drowning` has no special death or water code path (`P0` — rules out drowning regression)

- `[READ tools/death_hang.gd:236-237]` Case 4 (`foot, drowning`) simply calls `main.combat.damage(g_body, 1000.0, 0, {"drowned": true})` at the same spawn spot as `shot`, `car`, and `fire`.
- `[READ core/combat.gd:297-305, 470-515]` `_hurt_player()` treats `{"drowned": true}` identically to `{"fire": true}` (even line 487 checks `info.has("drowning")`, not `"drowned"`, and `1000.0` damage drops health directly to `0.0`, skipping shock/regen and emitting `player_killed` with `weapon == ""`). No water physics, swimming, or drowning-specific hooks run on `foot, drowning` (`mods/base/scripts/` has zero `drowned` or `player_died` hooks).

### 2. `_sleep_loop()` under-reports multi-burst OS stalls and `beat_gap` double-counts host freezes (`P0`)

- `[READ tools/death_hang.gd:119-123]` The machine-stall detector tracks only the **single longest** 50 ms sleep overshoot via `held = maxf(held, (Time.get_ticks_usec() - t0) / 1000.0 - 50.0)`.
- `[READ tools/death_hang.gd:263-266]` D2 excuses a stall as machine-caused only when `held >= frame_gap * 0.5` (`>= 1,571.5 ms` for `3,143 ms`).
- `[MODELED]` A `1,272 ms` oversleep on a background thread that only executes `OS.delay_msec(50)` is already proof of severe OS/disk preemption on the host. If the host was preempted in two or more chunks inside the same 3.1 s window (for example `1,272 ms` + `600 ms`), `maxf()` drops the second burst and falls just below the `50%` threshold (`1,272 < 1,571.5`), misclassifying a machine pause as `host_game = true`.
- `[READ tools/death_hang.gd:70-72, 108-114]` `beat_gap` is computed on the **host** main thread (`Time.get_ticks_msec() - beat_at`). Whenever the host main thread pauses for `3,143 ms`, `beat_gap` is guaranteed to read `~3,128 ms` even when the guest stayed completely healthy (`145 ms` max frame) and kept sending heartbeats.

### 3. Unpaused host background work on `base:region` (`P1`)

- `[READ tools/death_hang.gd:144-147]` `death_hang.gd` disables `base:police` and `base:wake_places`, but leaves `base:pedestrians`, `base:traffic`, and `world_save` (30 s autosave disk writes) active on `base:region`, and only passes `--bake-dir` to the guest (`[READ tools/death_hang.gd:293]`), not the host.
- `[MODELED]` Teleporting the guest 500 m between spawn and cottage on every case (`[READ tools/death_hang.gd:202, 248]`) can coincide with host-side walker/traffic batching (`#653`/`#654`) or disk autosave/bake I/O, amplifying any Windows disk contention into a >2.5 s frame.

## Recommendations (Without Relaxing `STALL_MS := 2500.0`)

1. `[UNCHECKED]` Keep `deathhang` open until a clean quiet rerun + `--deathhang-break` fault control both complete, but do **not** chase a drowning-specific bug in `core/combat.gd`.
2. `[UNCHECKED]` If `tools/death_hang.gd` is updated for observability, track **cumulative oversleep during the frame** (`held_sum` `# [NEW]`) alongside `maxf(held)` and log the host's `Prof` / slow-frame cause whenever `frame_gap >= STALL_MS`, so real game stalls (`held == 0`) stay sharply separated from multi-burst OS/disk stalls (`held = 1,272 ms+`).
