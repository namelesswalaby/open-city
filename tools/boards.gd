extends Node
## Check: the metro's boards as a rider reads them (the PC's P39, Windows 113). Until then a board's
## words hung in the air over its station's middle, 3.6 m up, turned to the eye (L5), where a train
## drives through them, while the dark panels the stations were built with (the board markers,
## core/blocks/board.gd) stayed blank. On the region, host only:
##     -- --host --boards --map=base:region --port=24611
## Verdicts:
##   faces     every station with board markers has one label on each marker's face: within 0.06 m
##             of it, not turned to the eye, looking level across at the line's middle (to 5°)
##   clear     no label of those stands over a track: each is 3 m or more from the line's middle
##   inside    each label's words fit inside its panel (the font's own measure of the text, at the
##             label's size, against the marker's width and height)
##   reads     each label reads the station's name (or the platform announcement holding now,
##             exactly as core/metro_voice.gd gives it), then the next train each way (">" and "<")
## With a window, a picture of each board from its platform in .test/boards/ (the game alone).
## Made fault: --boards-break=float (core/trains.gd leaves the labels hanging: faces, clear and
## inside FAIL). Ends with BOARDS: PASS or BOARDS: FAIL.

const SHOTS := ".test/boards"

var main: Node
var trains: Node
var failed: Array = []
var said := 0


func _ready() -> void:
	name = "BoardsCheck"


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	var t0 := Time.get_ticks_msec()
	while trains.lines == null and Time.get_ticks_msec() - t0 < 60000:
		await get_tree().physics_frame
	if trains.lines == null:
		print("BOARDS: FAIL (no lines: run with --map=base:region)")
		get_tree().quit(1)
		return
	var lines = trains.lines
	lines._make(main.city.cell_size)
	t0 = Time.get_ticks_msec()
	while not trains.clock_known() and Time.get_ticks_msec() - t0 < 30000:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout          # (the boards' tick, every 0.25 s, puts them on their faces)
	var faces_bad: Array = []
	var clear_bad: Array = []
	var inside_bad: Array = []
	var reads_bad: Array = []
	var stations_seen := 0
	var labels_seen := 0
	var worst_off := 0.0
	var nearest_mid := INF
	var shots: Array = []          # [name, label]
	for st: Dictionary in lines.stations:
		var marks: Array = st["markers"]["board"]
		if marks.is_empty():
			continue
		stations_seen += 1
		var mine: Array = trains.boards.filter(func(b): return b[2] == st["name"])
		if mine.size() != marks.size():
			faces_bad.append("%s: %d labels for %d boards" % [st["name"], mine.size(), marks.size()])
		var xf: Transform3D = st["xf"]
		var used := {}
		for b: Array in mine:
			var label: Label3D = b[0]
			labels_seen += 1
			var p: Vector3 = label.global_position
			# the nearest marker's face
			var best := -1
			var best_d := INF
			for i in marks.size():
				var w: Transform3D = xf * (marks[i]["at"] as Transform3D)
				var d := w.origin.distance_to(p)
				if d < best_d:
					best_d = d
					best = i
			worst_off = maxf(worst_off, best_d)
			var w: Transform3D = xf * (marks[best]["at"] as Transform3D)
			var to_mid: Vector3 = xf.basis.x * xf.basis.x.dot(xf.origin - w.origin)
			var look: Vector3 = label.global_transform.basis.z.normalized()
			var level := absf(look.y) < sin(deg_to_rad(5.0))
			var across: bool = to_mid.length() > 0.01 and look.dot(to_mid.normalized()) > cos(deg_to_rad(5.0))
			if best_d > 0.06 or used.has(best) or label.billboard != BaseMaterial3D.BILLBOARD_DISABLED or not level or not across:
				faces_bad.append("%s %s: %.2f m from board %d%s, %s, look (%.2f, %.2f, %.2f)" % [st["name"], label.name, best_d, best, " (taken)" if used.has(best) else "",
					"turned to the eye" if label.billboard != BaseMaterial3D.BILLBOARD_DISABLED else "fixed", look.x, look.y, look.z])
			used[best] = true
			var off_mid := absf(xf.basis.x.dot(p - xf.origin))
			nearest_mid = minf(nearest_mid, off_mid)
			if off_mid < 3.0:
				clear_bad.append("%s %s: %.2f m from the line's middle" % [st["name"], label.name, off_mid])
			var font: Font = label.font if label.font != null else ThemeDB.fallback_font
			var sz: Vector2 = font.get_multiline_string_size(label.text, HORIZONTAL_ALIGNMENT_CENTER, -1, label.font_size) * label.pixel_size
			var room: Vector2 = marks[best]["size"]
			if sz.x > room.x or sz.y > room.y:
				inside_bad.append("%s %s: words %.2f x %.2f m on a board %.2f x %.2f" % [st["name"], label.name, sz.x, sz.y, room.x, room.y])
			# The top row is the station's name, or, while a platform's announcement holds (P56,
			# Iteration 344, core/metro_voice.gd), that announcement's words: written afresh here
			# and read in the same frame, so the two cannot fall either side of the 0.25 s tick.
			trains._board_text(b)
			var voice = main.get("metro_voice")
			var held: String = voice.board_words(b[1], b[2]) if voice != null else ""
			var top_ok: String = held if held != "" else str(b[3])
			var rows: PackedStringArray = label.text.split("\n")
			if rows.size() != 3 or rows[0] != top_ok or not rows[1].begins_with(">") or not rows[2].begins_with("<"):
				reads_bad.append("%s %s: reads %s" % [st["name"], label.name, label.text.replace("\n", " | ")])
			shots.append(["%s_%d" % [st["name"], best], label])
	_verdict("faces", stations_seen > 0 and faces_bad.is_empty(), "%d stations with boards, %d labels; the farthest from its board's face %.3f m (0.06)%s" % [stations_seen, labels_seen, worst_off, _list(faces_bad)])
	_verdict("clear", labels_seen > 0 and clear_bad.is_empty(), "the nearest to a line's middle %.2f m (3.0)%s" % [nearest_mid, _list(clear_bad)])
	_verdict("inside", labels_seen > 0 and inside_bad.is_empty(), "each label's words inside its board%s" % _list(inside_bad))
	_verdict("reads", labels_seen > 0 and reads_bad.is_empty(), "each reads its station's name and the next train each way%s" % _list(reads_bad))
	if DisplayServer.get_name() != "headless":
		await _pictures(shots)
	print("BOARDS: %s (%d verdicts%s)" % ["PASS" if failed.is_empty() else "FAIL", said, (", failed: " + ", ".join(failed)) if failed else ""])
	await get_tree().create_timer(0.5).timeout
	get_tree().quit(0 if failed.is_empty() else 1)


static func _list(bad: Array) -> String:
	return "" if bad.is_empty() else "; " + "; ".join(bad.slice(0, 6)) + (" (and %d more)" % (bad.size() - 6) if bad.size() > 6 else "")


## A picture of each board from its platform: 4 m out from it, 3 m along, at a rider's eye.
func _pictures(shots: Array) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	var city: Node = main.city
	var me: Node3D = main.local_player()
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	for sp: Array in shots:
		var label: Label3D = sp[1]
		var f: Transform3D = label.global_transform
		var eye: Vector3 = f.origin + f.basis.z * 4.0 + f.basis.x * 3.0 + Vector3.DOWN * 0.9
		var held := 0
		var waited := 0
		while waited < 600 and held < 30:
			me.global_position = eye + Vector3.DOWN * 1.6
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
			waited += 1
			if city.is_loaded(city.cell_of(eye)):
				held += 1
		me.visible = false
		cam.global_position = eye
		cam.look_at(f.origin, Vector3.UP)
		cam.make_current()
		for i in 20:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var path := "%s/%s.png" % [SHOTS, sp[0]]
		get_viewport().get_texture().get_image().save_png("res://" + path)
		print("BOARDS picture %s" % path)
	me.visible = true
	cam.queue_free()


func _verdict(v: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(v)
	print("  %s: %s (%s)" % [v, "PASS" if ok else "FAIL", text])
