# Review 66 — Pre-Build Trap Audit of `#632` (Bullet Impact Marks on Walls, Cars, and Ground)

**Question:** What cross-system traps exist when implementing capped, guest-shared bullet impact marks (`#632`) modeled on `core/bolt_look.gd`'s scorch decals (`NOW.md:248`), and what negative control should guard it?  
**Method:** Static cross-file source audit at `HEAD adb988b1a` (`core/bolt_look.gd:225-309`, `core/combat.gd:1135-1215`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac build (post-Dec 23 / when `#632` is pulled) and PC windowed visual verification; Codex owns headless cap/FIFO/guest-sync verification + `--combat-break=marks` negative control.

---

## Verdict

**2 P0 rendering/parenting traps, 1 P1 multiplayer-data trap** found before building. Do **not** copy `core/bolt_look.gd:275-284` verbatim for bullet holes.

---

## Findings

### P0-1 — `core/bolt_look.gd:275-284` assumes horizontal ground (`-Y` projection); vertical walls and flat floors require a pole-safe basis
- **[READ `core/bolt_look.gd:275-284`]**: Lightning scorches only rotate around `Y` (`d.rotation.y = ...`) because Godot `Decal` projects along its local `-Y` axis onto flat ground (`d.size = Vector3(7.0, 3.0, 7.0)`).
- **Trap:** Bullet hits land on vertical walls (`normal.y ~= 0`), sloped roofs, and horizontal floors/ceilings (`absf(normal.y) > 0.99`).
  - Leaving `Decal` unrotated smears decals vertically across walls or misses them completely.
  - Calling `Basis.looking_at(normal)` without a pole guard throws a Godot C++ error (`Up vector and direction between node origin and target are aligned`) on every floor or ceiling hit!
- **Fix (`# [NEW]`):** Construct an orthonormal `Basis` with local `+Y = hit.normal`, using `Vector3.RIGHT` as reference when `absf(normal.y) > 0.99` and `Vector3.UP` otherwise, and use a shallow projection depth (`d.size = Vector3(0.14, 0.12, 0.14)`, not `3.0` m) so decals on thin walls or car doors never bleed through to the opposite side!

### P0-2 — World-space `top_level = true` decals float in mid-air when a shot car drives away; vehicle-parented decals need safe cleanup
- **[READ `core/bolt_look.gd:272-284`]**: `bolt_look.gd` uses `d.top_level = true` under `BoltLook` and assumes every entry in `scorches` stays valid until `queue_free()`.
- **Trap:**
  1. If a bullet hits a `Vehicle` (`hit.collider.is_in_group("vehicles")`) and the `Decal` is `top_level = true` in world space, the bullet hole stays hovering in the street when the car drives off.
  2. If the `Decal` is parented to the `Vehicle` (correct for moving cars), despawning or freeing that `Vehicle` frees the `Decal` early — so the FIFO ring buffer **must** check `is_instance_valid(d)` before calling `d.queue_free()` or adjusting `d.modulate.a`, and must skip `npcs` / `players` (never stamp a wall decal onto a person's capsule!).
  3. Set `d.cull_mask` to exclude dynamic player/NPC visual layers (or keep `size.y <= 0.12` m) so car-door bullet holes do not project onto passengers inside.

### P1 — `_show_shot()` (`core/combat.gd:1153`) broadcasts `ends` without `hit.normal` or `collider`
- **[READ `core/combat.gd:1146-1154`]**: Local prediction and guest shot visuals receive `(weapon_id, from, ends, peer, move)` — only `PackedVector3Array` hit positions, not normals or colliders.
- **Clean zero-bandwidth solution:** On each machine inside `_show_shot()`, for each `end` shorter than `reach - 0.1`, run a tiny local `0.25` m probe ray from `end - dir * 0.12` to `end + dir * 0.13` to recover `hit.normal` and `hit.collider` (skipping `players`/`npcs` and melee/flame weapons). That keeps network traffic identical to today while ensuring host and guests place identical marks on walls, cars, and ground.

---

## Negative-Control (`--break`) Spec

- Put cap (`max_marks`, e.g. `64`), lifetime (`fade_after`), and size/color in a data file (`mods/base/combat/marks.json` `# [NEW]`).
- Add `--combat-break=marks` (`# [NEW]`) that disables mark creation.
- **Pass:** Firing `max_marks + 10` pistol shots at a wall and a parked car produces `<= max_marks` live decals (oldest evicted first), car mark moves with the car, guest sees the mark, and zero marks appear on a shot NPC.
- **Fail (`--combat-break=marks`):** Live mark count stays `0` -> `FAIL`.
