# `debughelp`

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `5274ee5d6`.*

## The question

Why does `debughelp` fail H5 (`2 of 3 vehicles (base:airliner, base:motorboat, base:van) made in front of the player`)?

## Still red?

**Yes — red at `5274ee5d6`** (`35s` host, `25s` guest on Apple Silicon Mac, headless Godot 4.7.2):
```text
DEBUGHELP   spawned base:airliner (?) 4.3 m off, 4.0 m ahead
DEBUGHELP   spawned base:motorboat (?) 123.0 m off, -113.1 m ahead
DEBUGHELP   spawned base:van (?) 4.3 m off, 4.0 m ahead
DEBUGHELP FAIL H5 2 of 3 vehicles (base:airliner, base:motorboat, base:van) made in front of the player, of 25 in data
... (H0, G0, G1, H1, H2, H3, H4, H6, H7, H8 and guest all PASS)
DEBUGHELP: FAIL (1)
```

## Expected and actual

- **Expected**: `DEBUGHELP: PASS` on host and `DEBUGHELP guest: done` on guest, with all 3 vehicles in H5 spawned ahead of the player within `25.0 m`.
- **Actual** (at `5274ee5d6`):
  ```text
  DEBUGHELP   spawned base:motorboat (?) 123.0 m off, -113.1 m ahead
  DEBUGHELP FAIL H5 2 of 3 vehicles (base:airliner, base:motorboat, base:van) made in front of the player, of 25 in data
  DEBUGHELP: FAIL (1)
  ```

## Where it broke

- Exact trigger: **`9bd5edb0b`** (Windows 428, 2026-12-17 11:30 — *"Oxgate Motors Ridgeback and Ridgeback Trail"*), which added 2 vehicle definitions (`base:ridgeback`, `base:ridgeback_trail`), growing the sorted `Helpers.vehicles()` list to **25** entries and shifting the midpoint index `list.size() / 2` (`12`) onto `base:motorboat` (matching `STATUS.md`'s 27 h red age).
- Neither `core/debug_menu.gd` nor `tools/debug_helpers.gd` broke `"spawn"`.

## The smallest way to see it

```sh
timeout 240 godot --headless --path . -- --host --debughelp --port=24841
timeout 240 godot --headless --path . -- --join=127.0.0.1 --debughelp --at=40,40 --port=24841
```
Takes ~35 s on Apple Silicon Mac.

## The cause (**shown**)

This is a **test selection bug in `tools/debug_helpers.gd:218-219`**:
1. `tools/debug_helpers.gd:218-219` picks 3 vehicles by index from the sorted list of all vehicles:
   ```gdscript
   var list := Helpers.vehicles()
   var picks: Array = [list[0][0], list[list.size() / 2][0], list[list.size() - 1][0]] if list.size() >= 3 else []
   ```
   With 25 vehicles, `list[12]` is **`base:motorboat`**.
2. The player stands on dry land on Shop Row (`(-1.7, 5.7)`). When `menu.ask("spawn", ["base:motorboat", me.spawn_transform()])` calls `main.request_spawn()`, **`core/main.gd:2398-2402` intentionally relocates boats to the nearest deep water**:
   ```gdscript
   if def.get("boat") is Dictionary:      # a boat goes in the water: here, or the nearest water deep enough (core/buoyancy.gd)
       var wet: Vector3 = Buoyancy.find_water(city, xform.origin, float(def["boat"].get("spawn_depth", 1.2)))
       if wet == Vector3.INF:
           return
       xform.origin = wet
   ```
3. `base:motorboat` therefore spawns in the water `123.0 m` away (`-113.1 m` ahead), failing `ahead > 0.0 and to.length() < 25.0` at `tools/debug_helpers.gd:232`.

## A fix (diff, not applied)

Filter out boat definitions (`def.get("boat") is Dictionary`) when choosing the 3 land-spawn picks in H5 (and match `def_id == id` in `_new_vehicle` so a newly spawned ambient car cannot shadow the spawned vehicle). Every verdict threshold and both `--debughelp-break=gate` and `--debughelp-break=slow` remain unchanged.

```diff
--- a/tools/debug_helpers.gd
+++ b/tools/debug_helpers.gd
@@ -216,15 +216,16 @@ func _host() -> void:
 
 	# H5
 	var list := Helpers.vehicles()
-	var picks: Array = [list[0][0], list[list.size() / 2][0], list[list.size() - 1][0]] if list.size() >= 3 else []
+	var land := list.filter(func(r): return not (Mods.defs.get(r[0], {}).get("boat") is Dictionary))
+	var picks: Array = [land[0][0], land[land.size() / 2][0], land[land.size() - 1][0]] if land.size() >= 3 else []
 	var made := 0
 	for id in picks:
 		var had := {}
 		for v in get_tree().get_nodes_in_group("vehicles"):
 			had[v] = true
 		menu.ask("spawn", [id, me.spawn_transform()])
-		await _wait(func(): return _new_vehicle(had) != null, 3.0)
-		var found: Node3D = _new_vehicle(had)
+		await _wait(func(): return _new_vehicle(had, id) != null, 3.0)
+		var found: Node3D = _new_vehicle(had, id)
 		if found:
 			var to := found.global_position - me.global_position
 			var ahead := to.dot(-me.global_basis.z)
@@ -282,9 +283,9 @@ func _host() -> void:
 	print("DEBUGHELP: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
 
 
-func _new_vehicle(had: Dictionary) -> Node3D:
+func _new_vehicle(had: Dictionary, id: String) -> Node3D:
 	for v in get_tree().get_nodes_in_group("vehicles"):
-		if not had.has(v) and not v.is_queued_for_deletion():
+		if not had.has(v) and not v.is_queued_for_deletion() and str(v.get("def_id")) == id:
 			return v
 	return null
```

## What you did not check

- Did not apply the diff or run `--debughelp-break=gate` and `--debughelp-break=slow`.
