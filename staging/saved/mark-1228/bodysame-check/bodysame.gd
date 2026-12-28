extends Node
## Check (item 841): a host and a guest see the same bodies on the same people.
##     -- --host --bodysame --bodies-headless            (the host: compares, ends BODYSAME: PASS or FAIL)
##     -- --join=127.0.0.1 --bodysame --bodies-headless  (the guest: writes what it sees, ends BODYSAME guest: done)
## A street person's body shape is now built on a worker and put on when it is ready (core/figure.gd,
## core/human_geometry.gd ready), so the shape must still come from the person's pick alone. Each half waits
## until people on foot wear their drawn bodies, then writes every one's shape (core/human_rig.gd shape_key) by
## the person's node name to .test/bodysame/<host|guest>.json; the host compares the people both have.
## --bodies-skew given to the guest (the break) draws every body from the next pick along: the check must FAIL.

const OUT := "res://.test/bodysame"
const LEAST := 8                 # people both must have, with bodies, for the comparison to count
const WAIT_SECS := 120.0

var main: Node


func run(m: Node) -> void:
	main = m
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var guest := not multiplayer.is_server()
	var mine := OUT.path_join("guest.json" if guest else "host.json")
	if not guest:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(OUT.path_join("guest.json")))
	var t := 0.0
	var seen := {}
	while t < WAIT_SECS:
		await get_tree().create_timer(1.0).timeout
		t += 1.0
		seen = _bodies()
		if seen.size() >= LEAST * 2 and t >= 25.0:
			break
	var f := FileAccess.open(mine, FileAccess.WRITE)
	f.store_string(JSON.stringify(seen))
	f.close()
	if guest:
		print("BODYSAME guest: done (%d people with bodies)" % seen.size())
		await get_tree().create_timer(2.0).timeout
		get_tree().quit()
		return
	var theirs := {}
	while t < WAIT_SECS + 60.0:
		await get_tree().create_timer(1.0).timeout
		t += 1.0
		if FileAccess.file_exists(OUT.path_join("guest.json")):
			await get_tree().create_timer(0.5).timeout
			var got = JSON.parse_string(FileAccess.get_file_as_string(OUT.path_join("guest.json")))
			if got is Dictionary:
				theirs = got
				break
	var both := 0
	var differ: Array = []
	for who in seen:
		if theirs.has(who):
			both += 1
			if str(theirs[who]) != str(seen[who]):
				differ.append("%s: host %s, guest %s" % [who, seen[who], theirs[who]])
	print("BODYSAME: host %d people with bodies, guest %d, %d both, %d differ%s" % [seen.size(), theirs.size(), both, differ.size(), (": " + "; ".join(differ.slice(0, 3))) if not differ.is_empty() else ""])
	print("BODYSAME: %s" % ("PASS" if both >= LEAST and differ.is_empty() else "FAIL"))
	get_tree().quit()


## Every person on foot wearing a drawn body: their node name -> the shape's name.
func _bodies() -> Dictionary:
	var out := {}
	for n: Node in get_tree().get_nodes_in_group("npcs"):
		var fig = n.get("figure")
		if fig != null and is_instance_valid(fig) and fig.human != null and fig.human.shape_key != "":
			out[str(n.name)] = fig.human.shape_key
	return out
