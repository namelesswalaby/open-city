extends SceneTree
## The second writer of the kept-files check (tools/bake_files.gd, item 84): a copy of Godot that
## saves a kept square, again and again for a while, to the same file another copy is writing and
## reading, as host and guest of the two-copy test once did in one shared cache.
##   godot --headless --path . -s tools/bake_writer.gd -- <file> <seconds> <size> [--shared-part]
## Its squares differ from the other copy's (their heights are <size> long), so a file made of
## the two is not either one. Prints BAKEWRITER: <saves> saves, <errors> errors.

var _started := false


func _process(_delta: float) -> bool:
	if _started:
		return false
	_started = true
	_write.call_deferred()
	return false


func _write() -> void:
	# (Loaded here, not at the top: core/baked.gd names the autoloads, which are there only now.)
	var Baked = load("res://core/baked.gd")
	var a := OS.get_cmdline_user_args()
	var path: String = a[0]
	var secs := float(a[1])
	var size := int(a[2])
	Baked.fault_shared_part = "--shared-part" in a
	var data = Baked.new()
	data.form = Baked.FORM
	data.stamp = "writer %d" % OS.get_process_id()
	var h := PackedFloat32Array()
	h.resize(size)
	for i in size:
		h[i] = float(i % 97) * 0.25 + size
	data.heights = h
	var saves := 0
	var errors := 0
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < end:
		if Baked.save(data, path) != OK:
			errors += 1
		saves += 1
	print("BAKEWRITER: %d saves, %d errors" % [saves, errors])
	quit()
