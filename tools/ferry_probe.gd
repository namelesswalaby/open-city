extends Node
## Probe (item 242): the ground's height round a place on the Wend, to put the ferry's berths
## and its way in on water the game really has.
##     -- --host --map=base:region --ferryprobe=X,Z,REACH,STEP ; prints PROBE rows (north to south), then quits.

func run(m: Node) -> void:
	while not m.in_game:
		await get_tree().physics_frame
	var city = m.city
	var at := [-960.0, -300.0, 100.0, 10.0]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ferryprobe="):
			var parts := a.get_slice("=", 1).split(",")
			for i in mini(4, parts.size()):
				at[i] = float(parts[i])
	var head := "PROBE      z\\x"
	var x: float = at[0] - at[2]
	while x <= at[0] + at[2]:
		head += "%6.0f" % x
		x += at[3]
	print(head)
	var z: float = at[1] - at[2]
	while z <= at[1] + at[2]:
		var s := "PROBE %8.0f " % z
		x = at[0] - at[2]
		while x <= at[0] + at[2]:
			s += "%6.1f" % city.height(x, z)
			x += at[3]
		print(s)
		z += at[3]
	m.get_tree().quit(0)
