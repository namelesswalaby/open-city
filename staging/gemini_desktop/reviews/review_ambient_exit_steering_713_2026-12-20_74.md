# Review 74 — `#713` Exit-Steering Trap Audit at the Motorway Join (`2.96 m` vs. `2.2 m` Limit at `58c3c6288`)

**Question:** Why did `#713` ambient exit steering fail on Windows at `58c3c6288` (`2.96 m` lateral error against a `2.2 m` limit), and what exact fixes in `mods/base/scripts/ambient.gd` are needed before another Mac build?  
**Method:** Static cross-file geometric and control-loop audit of `mods/base/scripts/ambient.gd:1095-1160, 2029-2032`, `core/ways.gd:346-365`, `core/self_drive.gd:176-184, 241-310`, and `tools/ramp_join.gd:42-63, 117-133` (local baseline `adb988b1a` paired with Codex's `12:27 ET` runtime telemetry at `58c3c6288`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the `mods/base/scripts/ambient.gd` Mac fix and integration; Codex owns independent Windows verification of `#713` exit/entrance lateral deviation (`<= 2.2 m`) and negative-control checks.

---

## Verdict

**3 compounding exit-steering traps in `mods/base/scripts/ambient.gd` (2 P0, 1 P1)** explain a `~2.5–3.0 m` lateral overshoot on a motorway-to-ramp exit join even after `join_lane()` is wired in.

---

## Findings

### P0-1 — Unbraked motorway entry speed (`31 m/s` into a `16 m/s` exit join) causes high-speed corner overshoot (`ambient.gd:1126-1160` vs. `self_drive.gd:300-304`)
- **[READ `mods/base/scripts/ambient.gd:1126-1160` & `core/self_drive.gd:300-304`]**:
  - `core/self_drive.gd:300-304` previews upcoming edges along `path`, sees the exit ramp's lower speed limit (`16 m/s` vs. motorway `31 m/s`) and heading change, and applies a braking envelope `sqrt(cap * cap + 6.0 * maxf(0, distance - 9.0))` **before** reaching `OFF_PLACE`.
  - `ambient.gd` has no speed preview into `c["next"]`: an ambient car cruises at full motorway speed (`~31 m/s`) right up to `dist < turn_at` (`9.0 m`, `:1154-1160`) before switching onto the exit join (`road_speed = 16 m/s`, `core/ways.gd:333`).
  - At `31 m/s`, `look = maxf(look_on, speed * 0.7) = 21.7 m` (`:1129`). Entering the `~10°–13.4°` exit-join transition at nearly **2x design speed** with a `21.7 m` pure-pursuit chord produces both geometric chord-cutting and tire understeer right across the `2.2 m` lateral envelope.
- **Required Fix (`# [NEW]`):** When `c["next"]` is a named join (`city.ways.is_join(c["b"], c["next"])`) or has a lower `city.road_speed(c["b"], c["next"])`, cap target speed on the final `60–80 m` of the motorway stretch using the same braking curve `sqrt(next_speed^2 + 6.0 * maxf(0.0, dist - 9.0))` (and cap `look` on named joins to `clampf(speed * 0.45, 8.0, 14.0)` so pure-pursuit does not cut the join chord).

### P0-2 — Look-ahead `t` evaluation and `c["lane"] != 0` mismatch on motorway-to-join handoff (`ambient.gd:1123-1135`, `core/ways.gd:346-365`)
- **[READ `mods/base/scripts/ambient.gd:1123, 1130-1135` & `core/ways.gd:359-364`]**:
  - When the car is still on the motorway (`on_way == true`) and `done + look > span.length()`, `:1133` aims at `there + onward_dir * overshoot + _right(onward_dir) * (_lane_off(city, c["b"], c["next"], c["lane"]) + aside)`.
  - Two traps trigger here if not handled explicitly:
    1. **Progress `t` on `c["next"]`:** `join_lane(c["b"], c["next"], next_t)` MUST receive `next_t = clampf((done + look - span.length()) / maxf(0.1, onward_span.length()), 0.0, 1.0)` — passing `t = 0.0` (or `0.5`) shifts the aim point laterally across the entire `10.46 m -> 0.0 m` taper.
    2. **Inner-lane exiters (`c["lane"] != 0`):** On a 6-lane motorway (`lanes_each_way == 3`), `lane 1` (`7.25 m`) and `lane 2` (`3.75 m`) sit `3.5 m` and `7.0 m` inward from the outer exit lane (`lane 0`, `10.75 m`). If an ambient car in `lane 1` or `lane 2` selects an exit join without moving to `lane 0` first (or being filtered to `lane == 0` when picking an exit join), it cuts `3.5–7.0 m` diagonally across the motorway mouth right at `OFF_PLACE` (`> 2.2 m` immediately).
- **Required Fix (`# [NEW]`):** Restrict ambient exit-join choice to outer-lane cars (`c["lane"] == 0`) or shift `c["lane"] = 0` at least one full motorway stretch before `OFF_PLACE`, and always pass the exact look-ahead `t` into `join_lane()` at both `:1123` (current join) and `:1133` (upcoming join).

### P1 — Join-frame projection offset at `OFF_PLACE` (`ambient.gd:1102, 1154-1160`)
- **[READ `mods/base/scripts/ambient.gd:1102` & `tools/ramp_join.gd:47-49`]**:
  - On `tools/ramp_join.gd`, the join vector from `OFF_PLACE (-500, 1500)` to `ramp_off[0] (-440, 1514.25)` is `(60.0, 14.25)` (`13.36°`). At `OFF_PLACE` in the outer lane `(-500, 1510.75)`, `done = (pos - from).dot(dir) = +2.48 m` even though the car is at `x = -500`, and `turn_at = 9.0 m` switches edges `9 m` early.
  - Because `core/self_drive.gd:252-254` computes its join direction from the *lane endpoints* (`end - (corner_pos(u) + side * join_lane(u, v, 0.0))`), matching `self_drive.gd`'s lane-endpoint chord (from `a_lane` to `b_lane`) in `ambient.gd` eliminates the `13.36°` vs. `3.73°` frame skew completely!
