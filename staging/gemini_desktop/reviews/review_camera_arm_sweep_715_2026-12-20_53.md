# Review 53 — #715 Pre-Build Audit: Third-Person `SpringArm3D` Sphere & Shoulder Sweep

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 2 — Design Before Build):** What cross-path overwrites and collision traps in `core/player.gd` will break item `#715` (`SpringArm3D` sphere shape and pivot-to-shoulder wall sweep)?  
**Read:** `core/player.gd` (`:150, 359-383, 783-785, 1050-1058, 1501-1520, 1873-1915, 2048-2053`) at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | Two per-frame methods (`_sight_step` and `_update_camera`) independently overwrite `arm.position.x` to `0.5` (or `sd["shoulder"][0]`), stomping any shoulder sweep applied in only one place. | `[READ core/player.gd:371]` sets `arm.position.x = 0.5` in `make_view()`; `[READ core/player.gd:1510-1513]` sets `arm.position.x = lerpf(0.5, float(at[0]), s)` every frame in `_sight_step(delta)`; `[READ core/player.gd:1888]` sets `arm.position.x = 0.0 if first_person else 0.5` in `_update_camera()`. | Sweeping `arm.position.x` only in `_update_camera()` gets overwritten on the very same frame by `_sight_step()`, pushing the `SpringArm3D` origin right back through a wall within `0.5 m` of the player's right shoulder (especially while aiming down sights). | **shown** |
| 2 | **P0** | Carrying a prop (`held`) or brushing past ragdolls/vehicles without excluding `held.get_rid()` will collide with the new `SphereShape3D` (`~0.22 m` radius) and snap the camera into the back of the player's head. | `[READ core/player.gd:372, 784, 2051]` excludes only `get_rid()` (the player) and `vehicle.get_rid()` (while mounted). `[READ core/player.gd:1054, 1897, 1910]` carries `held` props in front of `cam` using `arm.get_hit_length()`. With `shape == null` today, a thin center ray rarely hits a carried or overhead prop; a `0.22 m` sphere has a `0.44 m` diameter cross-section and feedback-couples with `hold_dist + arm.get_hit_length()` at `:1054`. | Picking up a crate or barrel can oscillate `arm.get_hit_length()` every physics frame as the sphere clips the carried body and pulls `held` backward with the camera. | **likely** |
| 3 | **P1** | First-person modes (`arm.spring_length = 0.0` on foot or in a car cabin at `:1877, 1887`) still read `arm.get_hit_length()` in `_aim()` (`:1897, 1910`). | `[READ core/player.gd:1877-1888, 1897, 1910]` keeps `SpringArm3D` active with `spring_length = 0.0` and `arm.position.x = 0.0` in first-person and seat views. | If the shoulder sweep or `SphereShape3D` margin displaces `arm.position` when `first_person` is true or `vehicle != null`, the first-person eye point shifts off-center inside car roofs/pillars. | **shown** |

---

## Proposals

1. **Centralize all `arm` placement into one `_place_arm(want_x: float, want_len: float)` `# [NEW]` helper (`core/player.gd:369-373, 1510-1513, 1873-1889`):**
   - Assign a shared `SphereShape3D` (`radius := 0.22`, bypassed under `--camera-arm-break` `# [NEW]`) to `arm.shape` in `make_view()`.
   - Have `_update_camera()` only handle `vehicle != null` and `first_person` (`want_x = 0.0`, skipping the shoulder cast completely when `want_x == 0.0` or `want_len == 0.0`), while on-foot third-person delegates `want_x` and `want_len` from `_sight_step()` into `_place_arm(want_x, want_len)` `# [NEW]`.
   - Inside `_place_arm(want_x, want_len)` `# [NEW]`, cast a sphere/ray from `pivot.global_position` along `pivot.global_basis.x * want_x` (excluding `get_rid()`, `vehicle.get_rid()` if valid, and `held.get_rid()` if carrying a prop) with a `0.24 m` wall margin (`clampf(hit_dist - 0.24, 0.0, absf(want_x)) * signf(want_x)`) `[MODELED]` so the `SpringArm3D` backward sweep never originates inside a wall.

2. **Exclude `held` from `arm` on pickup and remove exclusion on drop (`core/player.gd:1054, 1910`):**
   - Call `arm.add_excluded_object(held.get_rid())` when grabbing a prop and `arm.remove_excluded_object(...)` when releasing it so carried physics bodies never collapse `arm.get_hit_length()`.

3. **Failing check first:**
   - Stand the player `0.30 m` left of a vertical solid wall (so `pivot + right * 0.50` lies `0.20 m` inside/behind the wall face) and assert `space.intersect_ray(pivot.global_position, cam.global_position)` hits nothing (camera stays on the player's side of the wall); verify `--camera-arm-break` `# [NEW]` (`arm.shape = null`, no shoulder sweep) puts `cam.global_position` behind the wall face and fails `[UNCHECKED]`.

---

## What Was Not Checked
- Windowed feel of `0.22 m` vs. `0.18 m` sphere radius inside narrow shop doorways and stairwells (Rule 6: no Godot run).
