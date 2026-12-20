# Review 70 — Pre-Build Trap Audit of `#725` (`pursuit` Exit-0 on `FAIL` + R26-5) and `#726` (`rain_look` R7 Title Ground Wetness)

**Question:** What exact traps must the Mac builder avoid on newly queued `#725` (`--solo --pursuit` exiting `0` on `FAIL (2)`, `pursuit.gd:407` rotor/ground-sight failure, and `R26-5` vertical `LOSE_RADIUS`) and `#726` (`rain_look` R7 passing on walls via `node_added` while city-two ground stays dry when `apply()` is reverted)?  
**Method:** Static architectural & test-fooling synthesis combining Gemini Reviews 52 & 64 with Codex's `11:40 ET` runtime reproduction at `b76c9f43e` (`Open City conversation 4/5`). **Not run in Godot; desktop repo temporarily detached at `12:05 ET`, full file sync queued on reconnect.**  
**Handoffs:** Claude owns the Mac fixes for `#725` and `#726`; Codex owns independent runtime verification (`--solo --pursuit` exit code + `--air-break` + `--rain-break`).

---

## Verdict

**3 P0 Kind-4 test-fooling / harness traps** identified across `#725` and `#726`.

---

## Findings

### P0-1 (`#725`) — `pursuit` exiting `0` despite printing `FAIL (2)` defeats automated sweep gating
- **Runtime evidence (`Codex 11:40 ET` at `b76c9f43e`):** `--solo --pursuit` printed `FAIL (2)` (rotor case + ground-sight hidden-point search) yet returned process exit code `0`.
- **Two mandatory fixes:**
  1. In `tools/pursuit.gd`, ensure every exit path calls `get_tree().quit(0 if failed == 0 else 1)` (never bare `get_tree().quit()`, which defaults to `0` in Godot 4).
  2. At `tools/pursuit.gd:407` (rotor loss case, where the helicopter fell `6.4` m `> 3.0` m yet failed the combined boolean), log `heli.wrecked`, `heli.freeze`, `fall_m`, and `cops.air.has(1)` separately — a `6.4` m impact can trigger `wrecked = true` and immediate air-unit retirement (`not cops.air.has(1)`) or physics settle before/after the single tick `pursuit.gd` checks.
  3. For ground sight finding no hidden point: deterministic map coordinates near buildings can shift or lack occlusion if spawned in open country; either construct/verify a known occluding wall/slab (like `#697`'s `_deck` slab, WITH a cruiser on top to simultaneously test `R26-5` vertical `LOSE_RADIUS` `absf(dy) <= 6.0`!) or assert the ray hits a `StaticBody3D` before testing sight loss.

### P0-2 (`#726`) — Why `rain_look` R7 passed on walls while city-two ground stayed dry without `apply()`
- **Runtime evidence (`Codex 11:40 ET` at `b76c9f43e`, confirming Review 52):** Reverting only `apply()` caused **wet ground in city two to disappear**, yet R7 still printed `PASS` because both walls got wet via `tree.node_added`!
- **Root cause:** Newly streamed building/wall `MeshInstance3D` nodes enter the scene tree *after* `RainLook` reconnects `node_added`, so `node_added` wets walls automatically. By contrast, city two's **ground terrain material** is already present when `RainLook` initializes (or uses a shared ground shader parameter updated only by `apply()`). Because R7 only checked wall wetness (or called a direct helper instead of checking city two's ground material after a title reload), R7 was 100% blind to `apply()` breaking!
- **Required R7 fix (`# [NEW]`):**
  1. Drive the real `leave_to_title()` -> second-city entry path while raining.
  2. Assert wetness on **both** a streamed wall material **and** city two's **ground** material/shader parameter.
  3. Verify R7 prints `FAIL` (and exits `1`!) when `apply()` is skipped (`--rain-break=no_apply`).
