extends Node
## Add-only, headless. Read the ordinary mod catalog once, outside a gameplay trial.
const Reader := preload("res://core/block_scene.gd")
var _bad := false


func _require(ok: bool, label: String) -> void:
	if not ok:
		_bad = true
		print("OC276 ISSUE ", label)


func _digest(value: Variant) -> String:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(var_to_bytes(value))
	return ctx.finish().hex_encode()


func _plain(value: Variant) -> bool:
	match typeof(value):
		TYPE_OBJECT, TYPE_CALLABLE, TYPE_SIGNAL, TYPE_RID:
			return false
		TYPE_ARRAY:
			for elem in value:
				if not _plain(elem):
					return false
		TYPE_DICTIONARY:
			for key in value:
				if not _plain(key) or not _plain(value[key]):
					return false
	return true


func _cached(files: Array) -> Array:
	var kept := []
	for path: String in files:
		if ResourceLoader.has_cached(path):
			kept.append(path)
	return kept


func _stream() -> String:
	return _digest([Reader.stats, Reader._asked, Reader._packed, Reader._far_asked, Reader._far_held])


func _ready() -> void:
	if not "--oc276" in OS.get_cmdline_user_args() or DisplayServer.get_name() != "headless":
		print("CATALOG276: FAIL (headless probe only)")
		get_tree().quit(1)
		return
	var expected := {}
	var deps := []
	for m in Mods.mods:
		for folder in ["blocks", "sets", "models"]:
			var dir := str(m["dir"]).path_join(folder)
			if not DirAccess.dir_exists_absolute(dir):
				continue
			var files: Array = Array(DirAccess.get_files_at(dir))
			files.sort()
			for f: String in files:
				var path := dir.path_join(f)
				if folder == "blocks" and f.get_extension() == "tscn":
					expected[str(m["id"]) + ":" + f.get_basename()] = path
				elif f.get_extension() in ["tscn", "glb", "gltf", "png"]:
					deps.append(path)
	var raw: Dictionary = Mods.data("blocks")
	var raw_sum := _digest(raw)
	var initial := _stream()
	var before := _cached(expected.values())
	var before_deps := _cached(deps)
	var start_memory := OS.get_static_memory_usage()
	var start_peak := OS.get_static_memory_peak_usage()
	var t0 := Time.get_ticks_usec()
	var data: Dictionary = Reader.merge(raw)
	var elapsed := Time.get_ticks_usec() - t0
	var end_memory := OS.get_static_memory_usage()
	var end_peak := OS.get_static_memory_peak_usage()
	var after := _cached(expected.values())
	var after_deps := _cached(deps)
	_require(expected.size() == 901, "wrong number of scene blocks")
	_require(before.is_empty() and after.is_empty(), "top-level block remained cached")
	_require(initial == _stream(), "streaming state changed")
	_require(raw_sum == _digest(raw), "block inputs mutated")
	_require(_plain(data) and _plain(Reader._far_of), "non-value fields")
	var all_keys := raw.duplicate()
	all_keys.merge(expected, true)
	_require(data.keys() == all_keys.keys(), "block order or membership")
	var counts := {}
	for id in expected:
		var b: Dictionary = data.get(id, {})
		_require(b.get("scene", "") == expected[id], "missing or wrong scene")
		for k in ["buildings", "pieces", "entities", "paths", "lamps", "paint"]:
			if not b.has(k):
				_require(false, "missing block list")
			else:
				counts[k] = int(counts.get(k, 0)) + b[k].size()
	var stable := {
		"all":_digest(data), "ordered_keys":_digest(data.keys()), "inputs":raw_sum,
		"paths":_digest(expected), "far_dependencies":_digest(Reader._far_of),
		"stream":initial, "scenes":expected.size(), "blocks":data.size(), "counts":counts,
		"before_blocks":before.size(), "after_blocks":after.size(),
		"before_deps":_digest(before_deps), "after_deps":_digest(after_deps),
		"dep_paths":deps.size(), "before_count":before_deps.size(), "after_count":after_deps.size()
	}
	print("OC276 SUMMARY ", JSON.stringify(stable))
	print("OC276 COST ", JSON.stringify({"merge_us":elapsed, "before":start_memory, "after":end_memory,
		"peak_before":start_peak, "peak_after":end_peak}))
	print("CATALOG276: ", "FAIL" if _bad else "PASS")
	get_tree().quit(1 if _bad else 0)
