# Why does leaving to the title produce a route sign error?

**The old route listener can run after removal.** In the solo game at eee986f7b I called `leave_to_title()` on the first process frame after the scene change. The title appeared and the process exited 0, but the old listener read `current_scene` from a null tree. An in-memory guard prevented the error and preserved the replacement listener. This explains the separate error recorded in the item 688 report. It does not fix the world save.

## What failed

```text
ERROR: Parameter "data.tree" is null.
SCRIPT ERROR: Invalid access to property or key 'current_scene' on a base object of type 'null instance'.
```

The uninstrumented item 688 log points to `mods/base/scripts/branches_directions.gd:13`. The same read is at line 16 with the three trace lines in the probe. These lines appeared in **both** title runs. The detached ID matches the originally installed instance in each run.

```text
ROUTE602 entered=true listening=true
ROUTE602 retired old=true queued=true still listening=true
ROUTE602 detached id=126550541881 queued=true
ROUTE602 title=true replacement=true late=1
```

The expected result is the working title, a new connected listener and no engine or script errors. Keep stderr in the verdict. Checking exit status or looking for the title alone misses this.

## Cause and minimal change

Windows 571, cbd4015b9, introduced this script and both placement callbacks. I did not establish a last passing or first failing sweep. In `core/main.gd:3841–3846`, the title transition restarts hooks and reloads the scene. At `core/hooks.gd:75–81`, children are removed immediately and queued for deletion. During that interval the old sign node was still connected. Also, `_ready()` schedules `_place` directly. Removing a fresh node before this deferred call runs reproduced the same error without a scene change. Disconnecting only the signal would leave that path exposed.

Check membership before reading the tree. The existing null check on main is one expression too late. Leave the duplicate and region checks intact.

```diff
--- a/mods/base/scripts/branches_directions.gd
+++ b/mods/base/scripts/branches_directions.gd
@@ -12,1 +12,3 @@
 func _place() -> void:
+	if not is_inside_tree():
+		return
```

## Evidence on Windows

Godot 4.7.2 headless, separate temporary user and bake folders for every process. All five runs below exited 0. The proposed two lines ran in memory only. The first draft of the test harness failed to parse before game startup and was corrected before these runs.

| Test | Time | Outcome |
| --- | ---: | --- |
| Guarded load | 42.36 s | LOAD fixed=311 roaming=77, empty stderr |
| Deferred removal | 8.20 s | One late call, null tree error |
| Deferred removal with guard | 8.17 s | One late call, empty stderr |
| Immediate solo return | 43.53 s | Title shown, original listener errored |
| Immediate solo return with guard | 43.39 s | Title shown, empty stderr |

Both short fixtures also printed `ROUTE602 city empty=true one region group=true faces match=true`. These checks use a flat stand-in for the city and the existing `tools/branches_trail.gd` panel checker. Two calls in the region produced one group with the expected sign faces. The title checks use the actual solo scene and its leave method. They do not establish how often the timing occurs with manual menu use. Guest disconnect, live region driving and visual placement were not tested.

## Reproduce

Save the script below as `.test/diag602.gd` in an imported disposable clone. Set a fresh user directory for each process. Start each command with `godot --headless --path . -s .test/diag602.gd --` and use one line of arguments. Limit short fixtures to 75 s and other runs to 180 s. Compare both output streams. The fixture intentionally detaches one extra instance in both variants.

```text
--host --port=24982 --dump=8 --guard602 --bake-dir=isolated-probe
--fixture602 --bake-dir=isolated-probe
--fixture602 --guard602 --bake-dir=isolated-probe
--solo --world-folder=route602title --exit602 --bake-dir=isolated-probe
--solo --world-folder=route602safe --exit602 --guard602 --bake-dir=isolated-probe
```

```gdscript
extends SceneTree

const FILE := "res://mods/base/scripts/branches_directions.gd"
class Model:
	extends Node
	var world := Node3D.new()
	var map_id := "base:city"
	var city = self
	var in_game := false
	func height(_x,_z):
		return 0.0

var same_code := GDScript.new()

func _init() -> void:
	run.call_deferred()

func run() -> void:
	await process_frame
	await process_frame
	var args = OS.get_cmdline_user_args()
	var guarded: bool = "--guard602" in args
	var source := FileAccess.get_file_as_string(FILE)
	var key := "func _place() -> void:\n"
	var trace := "\tif not is_inside_tree():\n\t\tEngine.set_meta(\"late602\",int(Engine.get_meta(\"late602\",0))+1)\n\t\tprint(\"ROUTE602 detached id=\",get_instance_id(),\" queued=\",is_queued_for_deletion())\n"
	if guarded:
		trace += "\tif not is_inside_tree():\n\t\treturn\n"
	same_code.source_code = source.replace(key,key+trace)
	if not source.contains(key) or same_code.reload()!=OK:
		quit(2)
		return
	same_code.take_over_path(FILE)
	var hooks = root.get_node("Hooks")
	hooks.restart()
	await process_frame
	await process_frame
	var original = hooks.get_node("base_branches_directions")
	if original.get_script()!=same_code:
		quit(3)
		return
	print("ROUTE602 installed guard=",guarded," id=",original.get_instance_id())
	if "--fixture602" in args:
		var stage = Model.new()
		root.add_child(stage)
		stage.add_child(stage.world)
		current_scene = stage
		original._place()
		var empty: bool = stage.world.get_child_count()==0
		stage.map_id = "base:region"
		original._place()
		original._place()
		var route = stage.world.get_node_or_null("BranchesDirections")
		var t = load("res://tools/branches_trail.gd").new()
		var matches = t._directions(route,{"fields_second":1,"town_fourth":1,"service_turn_r":2,"approach_ahead":2,"lake_turn_l":1,"service_turn_l":1,"crossing":1,"reservoir_ahead":1,"parking_return":2,"water_arrival":1})
		t.free()
		var only_one: bool = stage.world.get_child_count()==1
		print("ROUTE602 city empty=",empty," one region group=",only_one," faces match=",matches)
		current_scene = null
		stage.queue_free()
		var extra = same_code.new()
		root.add_child(extra)
		root.remove_child(extra)
		extra.queue_free()
		await process_frame
		await process_frame
		var count := int(Engine.get_meta("late602",0))
		print("ROUTE602 deferred after removal=",count)
		quit(0 if empty and only_one and matches and count==1 else 5)
		return
	if change_scene_to_file("res://core/main.tscn")!=OK:
		quit(4)
		return
	await scene_changed
	if "--exit602" not in args:
		return
	await process_frame
	var main = current_scene
	var old_id = original.get_instance_id()
	print("ROUTE602 entered=",main.in_game," listening=",scene_changed.is_connected(original._place))
	main.leave_to_title()
	print("ROUTE602 retired old=",not original.is_inside_tree()," queued=",original.is_queued_for_deletion()," still listening=",scene_changed.is_connected(original._place))
	await scene_changed
	var next = hooks.get_node("base_branches_directions")
	var title = not current_scene.in_game and current_scene.start_menu.visible
	var replaced = next.get_instance_id()!=old_id and next.get_script()==same_code and scene_changed.is_connected(next._place)
	print("ROUTE602 title=",title," replacement=",replaced," late=",int(Engine.get_meta("late602",0)))
	quit(0 if title and replaced else 6)
```

Next independent check is the next unclaimed issue after reviewing the latest queue.
