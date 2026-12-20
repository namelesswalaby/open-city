# Which write wins on leaving to the title? Item 688

**The exit write wins.** This can roll the clock back and erase both delays and broken locks. A save before reset alone is insufficient. In a disposable solo host world the first title run printed the following on disk after scene change, in order of hour, delay, hold reason and broken locks.

```text
688 BEFORE base [21.25,{"test":[[0,12.5]]},{"test/0":{"dir":1.0,"shoved":false,"since":42.0,"why":"door"}},{"lock688":"shop"}]
688 AFTER base [16.5,{},{"test/0":{"dir":1.0,"shoved":false,"since":42.0,"why":"door"}},{}] same=false title=true
```

Expected the original four fields and `same=true title=true`. The held train kept its reason while losing its delay. Each test started with an actual saved 10:00 checkpoint, then set 21:15, a 12.5 s delay, a door hold and a broken shop lock in the host state.

## Evidence on Windows

Godot 4.7.2, 3e0cc1a75, base:city. The only subsequent change locally during the controls was the version diagnosis in staging. Each run used a new user and bake directory and a 180 s deadline. The log alone is insufficient. I separately read the final world.json after exit.

| Exit path | Seconds | Final state on disk |
| --- | ---: | --- |
| Leave to title | 50.41 | 16:30, no delay, door hold kept, no lock |
| Ordinary quit | 40.45 | All four kept |
| Save then leave with exit write enabled | 52.79 | First write correct, second write reverted three fields |
| Fail temporary write, stay, retry, disable exit write, then leave | 52.79 | Previous file unchanged on failure, all four kept on retry |

```text
688 REFUSED saved=false previous=true stillPlaying=true dirty=false keep=true
```

All four processes exited 0. The last three had empty stderr. The last run's raw `same=false` is a **text comparison artifact**. Godot serialized the train index as 0 in the original and 0.0 after parsing. The baseline and double-write differences survive a field comparison. The retry and ordinary quit are equal after parsing. Use numeric equality on these nested fields. Here is the independent check I ran against the four disposable directories.

```python
from pathlib import Path
import json
for mode in ('base','quit','double','fail'):
    folder=Path('.test/menu688'+mode)
    d=json.loads(next(folder.rglob('world.json')).read_text(encoding='utf-8'))
    before=json.loads(next(x for x in (folder/'probe.out').read_text(encoding='utf-8').splitlines() if x.startswith('688 BEFORE ')).split(' ',3)[3])
    after=[d['clock']['hour'],d['trains']['late'],d['trains']['meets'],d['hours_broken']]
    print(mode,'hour,late,meets,locks', [x==y for x,y in zip(before,after)],'same=',before==after)
    assert (before==after)==(mode in ('quit','fail'))
```

The first title run left one frame after scene change. It also emitted a detached-node error in `mods/base/scripts/branches_directions.gd:13` accessing current_scene. All follow-up controls used a two-second wait before touching world state. Treat that error separately.

## Cause and proposed change

The resets at `core/main.gd:3838–3839` precede scene reload. The outgoing `core/world_save.gd:221–223` saves on exit. Its saving signal runs `_keep_world` at `core/main.gd:2529–2549`, reading reset Rules and Net.shared but still reading meets from the old train node. Blame traces the resets to c8858c0c7 and the clock serialization to 52350a8a1. The first failing revision and last passing sweep were not established.

Put the final save before any teardown, disarm the second write only on success and keep the running world available on failure. Re-mark it dirty because save() clears the dirty bit **before** attempting the write. Keep guests and unkept worlds on the existing path. The probe exercises the order externally. The following production integration and wording are proposed.

```diff
--- a/core/world_save.gd
+++ b/core/world_save.gd
@@ -221,1 +221,11 @@
+func finish_for_title() -> bool:
+	if not keep or not _begun or not multiplayer.is_server():
+		return true
+	if not save():
+		changed()
+		return false
+	keep = false
+	return true
+
+
 func _exit_tree() -> void:
--- a/core/main.gd
+++ b/core/main.gd
@@ -3835,1 +3835,4 @@
 func leave_to_title(note: String = "") -> void:
+	if world_save != null and not world_save.finish_for_title():
+		toast("Could not save this world. Still in game. Try again.")
+		return
```

Also cover scene reload refusal in the builder test. If the old scene is still active after a failed reload, it must have a working save path. I did not trigger that case, see the message in the menu, exercise a guest, generate real train and shop events or inspect a separate unpublished candidate. Do a hosted title test and a fresh reload before shipping.

## Reproduction

Put the script below in `.test/diag688.gd` in an isolated import. With disposable user folders run `godot --headless --path . -s .test/diag688.gd -- --solo --world-folder=diag688double --diag688=double --bake-dir=isolated-probe`. Substitute quit, fail or base in both switch values for each separate run. For the original fast exit use `await process_frame` in place of the two-second timer. The fail mode creates an empty directory at the temporary output name, checks the preserved file, then moves the empty directory aside before retry. Read the final saved fields after the process stops. A zero exit alone does not indicate a pass.

```gdscript
extends SceneTree
var mode := "base"
func read_mode() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--diag688="): mode = arg.get_slice("=",1)
func _init() -> void:
	read_mode()
	start.call_deferred()

func snapshot(d) -> String:
	return JSON.stringify([d.clock.hour,d.trains.late,d.trains.meets,d.hours_broken])

func start() -> void:
	if change_scene_to_file("res://core/main.tscn") != OK:
		quit(2)
		return
	await scene_changed
	await create_timer(2.0).timeout
	var main = current_scene
	var ws = main.world_save
	var net = root.get_node("Net")
	var rules = root.get_node("Rules")
	if not (main.in_game and ws.keep and ws._begun and ws.folder.begins_with("user://worlds/diag688") and main.trains != null and main.hours_keeper != null):
		print("688 setup failed ",main.in_game," ",ws.keep," ",ws._begun," ",ws.folder)
		quit(3)
		return
	var file = ws.folder+"world.json"
	rules.set_value("base:day_length",0.0)
	rules.set_value("base:time_of_day",10.0)
	if not ws.save():
		quit(4)
		return
	var old = FileAccess.get_file_as_string(file)
	rules.set_value("base:time_of_day",21.25)
	net.share("trains",{"test":[[0,12.5]]})
	main.trains.meets["test/0"] = {"why":"door","since":42.0,"dir":1.0,"shoved":false}
	net.share("hours_broken",{"lock688":"shop"})
	var before = ws.data.duplicate(true)
	main._keep_world(before)
	print("688 BEFORE ",mode," ",snapshot(before))
	ws.saving.connect(func(d): print("688 WRITING ",snapshot(d)))
	if mode == "quit":
		quit()
		return
	if mode == "fail":
		var block = ProjectSettings.globalize_path(file+".new")
		if DirAccess.make_dir_absolute(block) != OK:
			quit(5)
			return
		var saved = ws.save()
		var same = FileAccess.get_file_as_string(file) == old
		print("688 REFUSED saved=",saved," previous=",same," stillPlaying=",main.in_game," dirty=",ws._dirty," keep=",ws.keep)
		if saved or not same or not main.in_game or not ws.keep or DirAccess.rename_absolute(block,block+".spent") != OK:
			quit(6)
			return
		ws.changed()
	if mode in ["guard","fail","double"]:
		if not ws.save():
			quit(7)
			return
		if mode != "double":
			ws.keep = false
	main.leave_to_title()
	await scene_changed
	var after = JSON.parse_string(FileAccess.get_file_as_string(file))
	print("688 AFTER ",mode," ",snapshot(after)," same=",snapshot(after)==snapshot(before)," title=",not current_scene.in_game)
	quit()
```

Next independent work is the flight cost breakdown for items 653 and 654.
