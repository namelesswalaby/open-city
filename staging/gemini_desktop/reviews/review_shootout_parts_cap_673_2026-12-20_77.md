# Review 77 — `#673` Pre-Build Trap Audit: `shootout` Loose-Parts Cap (`<= 24` Between Ticks) (`mods/base/scripts/police.gd`, `core/vehicle.gd`)

**Question:** If `#673` adds `_clear_parts()` calls to the `explosion` and `vehicle_exploded` hooks in `mods/base/scripts/police.gd`, what ordering, same-frame `queue_free()`, and non-blast debris traps can still let `shootout` exceed `24` loose parts?  
**Method:** Static cross-file source audit of `mods/base/scripts/police.gd:1794-1800, 1889-1913` and `core/vehicle.gd:1536-1567` at baseline `adb988b1a`. **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac fix in `mods/base/scripts/police.gd`; Codex owns independent quiet-machine `--host --shootout --shootout-steps=10` and `--police-break=parts` verification.

---

## Verdict

**2 P0 traps in the planned `#673` hook-only approach (`queue_free()` leaves freed pieces in group `"debris"` until end of frame, and gunfire/crash debris bypasses `explosion`/`vehicle_exploded`), plus 1 P1 hook-order note (`vehicle_exploded` fires before `combat.explode()`).**

---

## Findings

### P0-1 — `queue_free()` does NOT remove nodes from group `"debris"` until end of frame (`mods/base/scripts/police.gd:1910`)
- **[READ `mods/base/scripts/police.gd:1895-1912`]**:
  - `_clear_parts()` iterates `get_tree().get_nodes_in_group("debris")` (filtering `piece.is_queued_for_deletion()`), then calls `(e[1] as Node).queue_free()`.
  - Because `queue_free()` defers tree removal to the end of the current frame, any same-frame observer (`tools/shootout.gd` or a subsequent physics step before idle flush) calling `get_tree().get_nodes_in_group("debris").size()` still counts the freed nodes and reports `> 24`!
- **Required Fix (`# [NEW]`):** Call `(e[1] as Node).remove_from_group("debris")` immediately before `(e[1] as Node).queue_free()` inside `_clear_parts()` (and erase its key from `_parts_at`), so `get_nodes_in_group("debris").size()` drops to `<= 24` synchronously in the exact same frame.

### P0-2 — `explosion` + `vehicle_exploded` hooks miss non-blast debris (gunfire & crashes) during the `0.5 s` tick gap
- **[READ `mods/base/scripts/police.gd:1796-1799` & `core/vehicle.gd:1547-1567`]**:
  - `vehicle.gd:1565-1566` emits `vehicle_exploded` **before** calling `combat.explode()`, so `vehicle_exploded` runs *before* the blast strips panels off neighboring cars (though `explosion` runs during `combat.explode()`).
  - More importantly, bullets and vehicle collisions strip panels/glass into group `"debris"` *without* emitting `explosion` or `vehicle_exploded`, leaving a full `0.5 s` window (`_parts_tick = 0.5`) where rapid fire or multi-car pileups can exceed `24`.
- **Required Fix (`# [NEW]`):** Instead of relying only on `explosion` + `vehicle_exploded`, connect `get_tree().node_added` (or check `if node.is_in_group("debris"): _clear_parts()` — or run `_clear_parts()` on `explosion` + `vehicle_exploded` AND trigger an immediate trim when `get_tree().get_node_count_in_group("debris") > int(_pileup("parts_most", 24.0))` in `_process`, honoring `break_parts`). Note: `get_tree().get_node_count_in_group("debris")` is an O(1) integer check in Godot 4! Checking `if fight_on and not break_parts and get_tree().get_node_count_in_group("debris") > int(_pileup("parts_most", 24.0)): _clear_parts()` every frame plus `remove_from_group("debris")` costs virtually zero CPU while guaranteeing the `<= 24` cap across blasts, gunfire, and crashes alike, and still fails cleanly under `--police-break=parts`!
