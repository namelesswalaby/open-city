# Review 82 — `#680` Pre-Build Trap Audit: Frozen Prop Aboard Moving Houseboat (`core/prop.gd`, `core/home_hull.gd`, `core/aboard.gd`)

**Question:** Why does a prop frozen aboard the houseboat stay behind when the hull sails or returns to berth, and how should `#680` carry it without breaking multiplayer `NetBody` paths or hull respawn?  
**Method:** Static cross-file source audit of `core/prop.gd:408-470`, `core/home_hull.gd:88-100`, and `core/aboard.gd:48-115` at baseline `adb988b1a`. **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac fix in `core/prop.gd` and the houseboat-sail check; Codex owns independent verification (including `put_back()` berth return and guest sync).

---

## Verdict

**2 P0 traps confirmed (`FREEZE_MODE_STATIC` in world space leaves frozen props behind on sail and `put_back()`, and naive `reparent(hull)` would break `main.entities` / `NetBody` / hull respawn).**

---

## Findings

### P0-1 — Frozen props stay in world space (`FREEZE_MODE_STATIC`) when the houseboat sails or runs `put_back()` (`core/prop.gd:415-417`, `core/home_hull.gd:88-99`)
- **[READ `core/prop.gd:408-418` & `core/home_hull.gd:88-99`]**:
  - `grab_end(true)` sets `freeze_mode = RigidBody3D.FREEZE_MODE_STATIC` and `freeze = true` while the prop remains a child of `main.entities` in world space.
  - Moving the houseboat via throttle OR teleporting it back via `HomeHull.put_back()` (`hull.global_transform = t` + `PhysicsServer3D.body_set_state(...)`) moves the hull and `Aboard` players, leaving frozen props hovering in midair over the river.

### P0-2 — Do NOT fix `#680` by reparenting the `Prop` under `hull`
- Reparenting a `Prop` out of `main.entities` breaks `NetBody` path stability, `Z` undo/entity tracking, and causes `stand_hull()` / hull cleanup to `queue_free()` player props if the hull is replaced.
- **Clean Fix Design (`# [NEW]`, mirroring `core/aboard.gd` and `core/prop.gd:440-470`):**
  1. When `grab_end(true)` freezes a prop on the host, check every `"walkable"` body (`get_tree().get_nodes_in_group("walkable")`) using `Aboard.reach(hull, global_position) <= 0.5` (or a short downward ray hitting a `"walkable"` collider).
  2. If aboard a walkable hull, store `aboard_hull = String(hull.name)` and `aboard_local = hull.global_transform.affine_inverse() * global_transform`, and set `freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC` (instead of `FREEZE_MODE_STATIC`) so moving the frozen body each step does not fight Godot/Jolt static-body caching.
  3. Each `_physics_process` on the host (and optionally on guests if `aboard_hull`/`aboard_local` are synced, preventing network lag drift just like ridden boards at `prop.gd:436-470`), if `freeze and aboard_hull != ""`, resolve `var h := Aboard.find(get_tree(), aboard_hull)`: if valid, set `global_transform = h.global_transform * aboard_local`; if invalid (hull freed), clear `aboard_hull = ""` and switch back to `FREEZE_MODE_STATIC`.
  4. Clear `aboard_hull = ""` whenever the prop is grabbed again (`grab_start` / `freeze = false`).
  5. **Test coverage:** Freeze a crate on the houseboat deck, sail `>= 20 m`, assert crate stays within `0.3 m` of its hull-local pose; also call `HomeHull.put_back()` and assert the crate returns with the hull rather than staying `20 m` out on the water.
