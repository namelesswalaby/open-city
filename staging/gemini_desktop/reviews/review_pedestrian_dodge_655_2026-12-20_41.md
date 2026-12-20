# Kind 2 Pre-Build Review — `#655` (People Dodge Cars They Cannot See)

- **Date:** 2026-12-20
- **Review:** Round 41 (pre-build antagonistic audit)
- **Scope:** `core/vehicle.gd` (`warn_walkers`), `core/npc.gd` (`dodge`, `scared` movement, facing, phone state), `mods/base/rules/dodging.json`, `tools/dodge.gd`
- **Verification mode:** Read-only code inspection (Rule 6: no Godot, no `git`). All claims are tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`.

---

## Executive Verdict

Adding facing-gated sight, nerve-scaled flinch, committed dives, and audio cues (horn, siren, host wheel skid) to `warn_walkers` has four pre-build traps that will either invert the facing test, erase commitment on the next `0.1 s` tick, break `tools/dodge.gd`'s helicopter rotor-wash check, or make `tools/dodge.gd` flaky on random wrong-way dives.

---

## Findings

### R41-1 (P0): NPC forward vector is `+global_basis.z`, not `-global_basis.z` (inverting the facing check breaks `tools/dodge.gd` and `#655`)
- **Evidence:**
  - `core/npc.gd:1205,1214` turns every NPC with `angular_velocity.y = wrapf(atan2(dir.x, dir.z) - rotation.y, -PI, PI) * 6.0`, which aligns the NPC's **`+Z` axis (`global_basis.z`)** with its facing direction [READ `core/npc.gd:1205,1214`].
  - `tools/dodge.gd:119-125,133,153` spawns test pedestrians with `Transform3D(Basis(), at)` (so `global_basis.z == (0, 0, +1)`) at `z = -20` while the car approaches from `z = 0` along `-Z` (`vel = (0, 0, -12)`), meaning all existing `tools/dodge.gd` pedestrians face **toward** the car along `+Z` [READ `tools/dodge.gd:119-156`].
  - In `core/vehicle.gd:3589`, `r = n.global_position - global_position` points from the vehicle to the NPC, so the vector from the NPC to the vehicle is `-r` [READ `core/vehicle.gd:3589`].
- **Trap:** Using Godot's camera convention `-n.global_basis.z` for NPC facing inverts the entire check: walkers facing the car will be treated as facing away (failing `tools/dodge.gd:55-58` car/plane/boat checks), and walkers facing away will dodge.
- **Fix:** Compute horizontal facing alignment as `var face := Vector3(n.global_basis.z.x, 0.0, n.global_basis.z.z).normalized()` and `var to_car := Vector3(-r.x, 0.0, -r.z).normalized()`, checking `face.dot(to_car) >= cos(deg_to_rad(sight_half_deg))` (`sight_half_deg` `# [NEW]` in `mods/base/rules/dodging.json`).

### R41-2 (P0): `warn_walkers` fires every `0.1 s` and `core/npc.gd:dodge()` overwrites `_danger` and `scared` unconditionally, destroying flinch delay and dive commitment
- **Evidence:**
  - `core/vehicle.gd:2138-2139` invokes `warn_walkers(linear_velocity)` every 6 physics frames (`0.1 s`) [READ `core/vehicle.gd:2138-2139`].
  - `core/npc.gd:2150-2164` immediately sets `_danger = global_position - side.normalized() * 3.0` and `scared = maxf(scared, secs)` on every call, with no reaction-delay timer and no direction-commitment lock [READ `core/npc.gd:2150-2164`].
- **Trap:** If flinch delay or wrong-way dive selection is evaluated inside `warn_walkers` without per-NPC commitment state, the next `0.1 s` tick either resets the flinch countdown or overwrites the committed dive direction back to the optimal `side`, restoring the current "impossible to hit" laser-guided dodging.
- **Fix:** Hold per-NPC dodge state on the host (`_dodge_commit`, `_dodge_wait`, `_dodge_side` `# [NEW]` in `core/npc.gd`):
  1. When first warned of a vehicle, start `_dodge_wait` (scaled by `nerve` from `dodging.json` data) and lock `_dodge_side` (including any wrong-way roll) for `commit_secs` (`~1.0 s`, `# [NEW]` in `dodging.json`).
  2. While `_dodge_wait > 0.0` or `_dodge_commit > 0.0`, subsequent `warn_walkers` calls must NOT reset `_dodge_wait` or re-aim `_danger`.
  3. Only apply `_danger` and `scared` once `_dodge_wait` reaches `0.0`.

### R41-3 (P1): Host-side audio/distraction cues — wheel skid is not exposed on host yet, and phone state must be host-authoritative
- **Evidence:**
  - `core/vehicle.gd:206,3631` already maintains host-authoritative `horn` and `siren` booleans, and `:3480` maintains handbrake `drifting`, but there is no host-side wheel-skid flag for ordinary hard braking or cornering slip (only per-wheel `VehicleWheel3D.get_skidinfo()` on `wheels`) [READ `core/vehicle.gd:206,3475-3486,3631`]. Per `NOW.md:251`, the skid cue MUST come from host wheel slip and never from `core/car_sound.gd` `voice_of`.
  - `core/npc.gd:1089,3486` tracks `_call_in >= 0.0` and `pose in ["phone", "film"]` on the host [READ `core/npc.gd:1089,3486-3502`]. Casual seated/leaning phone glances driven only in client visual animation (`core/person_motion.gd`, `[UNCHECKED]` for host flag) are invisible to host `warn_walkers` unless backed by a host-side boolean.
- **Fix:** Add a small host helper on `Vehicle` (e.g., `is_skidding()` `# [NEW]`) checking `drifting` or any grounded wheel with `w.get_skidinfo() < skid_warn` (`skid_warn` `# [NEW]` in `dodging.json`, e.g., `0.55`), and treat `horn or siren or is_skidding()` as an omnidirectional audio cue that bypasses the facing cone. Gate phone distraction strictly on host-authoritative state (`pose == "phone" or pose == "film" or _call_in >= 0.0`).

### R41-4 (P1): Protecting existing `tools/dodge.gd` invariants (rotor wash omnidirectionality and deterministic car test)
- **Evidence:**
  - `tools/dodge.gd:92-109` places `under` at `(63, 0, -60)` facing `+Z` (90 degrees perpendicular to the hovering helicopter at `(60, 4, -60)`) and asserts `under.dodges > 0 and heli.washed >= 1` [READ `tools/dodge.gd:92-100`].
  - `tools/dodge.gd:54-60` drives a sedan at `12 m/s` (`26.8 mph`) at two facing walkers (`in` and `edge`) and asserts `in_hit == 0.0` and `edge_hit == 0.0` with `in_side > 1.5` [READ `tools/dodge.gd:54-60`].
- **Trap:**
  1. Applying the facing cone to rotor wash (`core/vehicle.gd:3605-3612`) breaks `tools/dodge.gd:97` (`under` is perpendicular to the helicopter). Rotor wash is omnidirectional wind/noise and must bypass the facing check.
  2. Applying an unseeded random "wrong-way dive" chance to `car_run["in"]` or `car_run["edge"]` in `tools/dodge.gd` will introduce intermittent failures whenever RNG rolls a wrong-way dive.
- **Fix:** Keep rotor wash omnidirectional (`core/vehicle.gd:3605-3612`), tune flinch + wrong-way chance in `mods/base/rules/dodging.json` so a facing walker at `12 m/s` (`nerve = 0.5`) still clears safely (or test wrong-way dives across a multi-walker sample / dedicated `#655` trial rather than breaking `tools/dodge.gd`'s single-walker `12 m/s` check), and verify `#655`'s new check at `45 mph` (`20.12 m/s`): facing away without horn/siren/skid -> hit; facing away WITH horn/siren/skid -> dodges; facing toward -> mostly avoids; plus a `--dodge-break` negative control that restores omnidirectional early warning and fails the facing-away hit assertion.

---

## Summary Table

| ID | Severity | Area | Root Cause / Trap | Required Verification |
|---|---|---|---|---|
| R41-1 | P0 | Facing math | NPC forward is `+global_basis.z`, not `-global_basis.z` | Facing vs. facing-away `45 mph` (`20.12 m/s`) check + `tools/dodge.gd` |
| R41-2 | P0 | Commitment & flinch | `0.1 s` `warn_walkers` overwrites `_danger` / `scared` every tick | Assert committed dive direction holds for `~1 s` and flinch delay is not reset |
| R41-3 | P1 | Audio & phone cues | No host wheel-skid helper yet; phone distraction must use host state | Horn, siren, and wheel-skid override facing-away blindness on host |
| R41-4 | P1 | Existing check safety | Rotor wash must stay omnidirectional; wrong-way RNG can flake `tools/dodge.gd` | `tools/dodge.gd` passes cleanly + new `#655` cases & negative control |
