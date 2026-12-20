# Review 54 — #716 Pre-Build Audit: `Vehicle.clear_spot()` for Aircraft, Long Vehicles & Refusal Toast

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 2 — Design Before Build):** Why does `Vehicle.clear_spot()` currently spawn trucks and helicopters overlapping the player and walls, and what traps in `helicopter.json` and `core/main.gd` will break item `#716` if only the `flight` early-return is removed?  
**Read:** `core/vehicle.gd` (`:1910-1966`), `core/main.gd` (`:2405-2432`), `mods/base/vehicles/helicopter.json` (`:21-94, 120-150`) at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | Removing `not def.get("flight", {}).is_empty()` at `core/vehicle.gd:1919` still sizes a helicopter as a `1.7 m x 3.6 m` box (`body` + `cabin`), ignoring its `9.05 m` `"solid"` tail boom/skids and main rotor span! | `[READ core/vehicle.gd:1921-1925]` builds `box.size` solely from `def["body"]` and `def["cabin"]`. `[READ mods/base/vehicles/helicopter.json:21-94]` has `"body": [1.5, 1.55, 3.4]`, while `"solid"` places the tail boom to `z = -6.3 m`, tail fin to `z = -6.5 m` (`pos.z = -6.2, size.z = 0.6`), nose to `z = +2.55 m` (`9.05 m` hull length), and skids at `x = ±1.05 m` (`2.1 m` width), plus the overhead rotor disc! | A helicopter spawned `4 m` from a building or lamppost passes the `1.7 x 3.6 m` body test while spawning its `6.5 m` tail boom and rotor straight inside the wall or pole, immediately violently flipping or wrecking on unfreeze. | **shown** |
| 2 | **P0** | Aiming at the ground close to the player (`room < half_len + player_radius`) causes every step toward `toward` (`room - 1.0`) to collide with the player's own collider and fall through to `return xform` (`:1965`), guaranteeing a spawn directly on top of the player! | `[READ core/vehicle.gd:1928-1937, 1965]` queries `collision_mask = 0xFFFFFFFF` (which includes the player at `toward`), steps **only backward toward `toward`** up to `maxf(room - 1.0, 0.0)`, and returns `xform` unchanged at `:1965` when all steps hit something. If a player aims `2.0 m` ahead and spawns a `5.4 m` Borg (`half_len = 2.8 m`), `step = 0` (`2.0 m`), `step = 1` (`1.5 m`), and `step = 2` (`1.0 m`) all intersect the player, so the loop fails and `:1965` spawns the truck at `2.0 m` — overlapping the player! | Looking slightly downward when spawning a pickup, fire engine, or helicopter drops the vehicle right onto the player instead of pushing it forward to safe clearance or refusing cleanly. | **shown** |
| 3 | **P0** | `clear_spot()` returns `Transform3D` with no failure sentinel, so `core/main.gd:2424-2430` unconditionally spawns the colliding vehicle and counts it against `base:prop_limit`. | `[READ core/vehicle.gd:1918, 1965]` returns `Transform3D` (`xform` on failure). `[READ core/main.gd:2424-2430]` passes the returned `xform` straight into `_server_spawn(...)` with no refusal check or `tell.rpc_id(Net.sender(), ...)` toast (unlike `:2414` object limit and `:2418` boat water check). | Inside an alley, garage, or wooded lot with no clear `9–12 m` pad, the vehicle still spawns wedged into walls/props with zero feedback. | **shown** |

---

## Proposals

1. **Compute the full asymmetric AABB across `body`, `cabin`, `solid[]`, and `flight` rotor clearance (`core/vehicle.gd:1921-1925`):**
   - Fold every entry in `def.get("solid", [])` (`pos ± size * 0.5`) into `(min_v, max_v)` `# [NEW]` alongside `body` and `cabin`, and when `not def.get("flight", {}).is_empty()`, enforce a minimum horizontal rotor-clearance box (e.g., `rotor_diameter` from data or `max_x - min_x >= 9.0, max_z - min_z >= 10.0` `# [NEW]`) centered at `(min_v + max_v) * 0.5` (noting the helicopter's asymmetric `-6.5 m` tail vs. `+2.55 m` nose offset from origin!) `[MODELED]`.

2. **Push close aims outward to `min_dist = max_extent_toward_asker + 1.2` before stepping, and return a nullable/dictionary verdict so `main.gd` refuses with a toast (`core/vehicle.gd:1918-1965`, `core/main.gd:2421-2425`):**
   - When `room < min_dist` (player aimed at the ground right in front of their feet), try pushing `at` **forward along `-back`** from `min_dist` out to `min_dist + 4.0 m` (as well as stepping back toward `toward` down to `min_dist` when `room > min_dist`), never allowing `at` closer than `min_dist` to `toward` `[MODELED]`.
   - Have `clear_spot` (or a new `find_clear_spot(...) -> Variant` `# [NEW]` returning `null` on failure when `not fault`) signal when zero candidates pass; in `core/main.gd:2424`, when `null` is returned, emit `tell.rpc_id(Net.sender(), "No clear room here for %s." % def.get("name", id))` and `return` without calling `_server_spawn()`.
   - Keep `--spawn-unclear` (`[READ core/main.gd:2424]`) as the negative-control break switch so the new `#716` check proves both (a) a helicopter and a Borg 220 aimed `1.5 m` in front of the player or against a wall spawn clear of both the wall and the player's body, (b) an enclosed alley refuses with a toast and `0` spawned entities, and (c) `--spawn-unclear` fails both `[UNCHECKED]`.

---

## What Was Not Checked
- Exact visual rotor blade mesh radius in `art/` vs. `helicopter.json` `"solid"` bounds (Rule 6: no Godot/Blender run).
