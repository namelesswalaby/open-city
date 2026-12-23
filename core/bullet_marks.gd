extends Node
## A shot wall keeps the mark (item 632; walaby's Conversation Rule: the game talks back).
## The host's combat calls `shot(point, normal)` where a bullet met a wall, a road or the ground;
## a small decal stays there. At most "most" stand (the oldest goes first, as core/bolt_look.gd's
## scorches do). The list is shared with every machine (Net.share "bullet_marks": point, normal,
## point, normal ...), at most every "send_every" seconds so a burst is one message, and a late
## joiner is handed it whole. Numbers and look: mods/base/gore/bullet_marks.json; rule
## base:bullet_marks. Not drawn on cars or people (a mark would stay behind when they move).

const KEY := "bullet_marks"

var main: Node
var conf: Dictionary = {}
var marks := PackedVector3Array()      # point, normal, point, normal ... oldest first (host's own list; guests' copy of it)
var stats := {"made": 0, "dropped": 0}
var _shown: Array = []                 # [Decal] on this machine, oldest first
var _tex: ImageTexture
var _wait := 0.0
var _dirty := false


func setup(m: Node) -> void:
	main = m
	name = "BulletMarks"
	var all: Dictionary = Mods.data("gore")
	for id in all:
		if str(id).get_slice(":", 1) == "bullet_marks":
			for k in all[id]:
				conf[k] = all[id][k]
	Net.shared_changed.connect(_on_shared)
	if Net.shared.has(KEY):
		_on_shared(KEY, Net.shared[KEY])


func on() -> bool:
	return bool(Rules.get_value("base:bullet_marks", true))


func most() -> int:
	return maxi(1, int(conf.get("most", 160)))


## The host's: a bullet landed at `point` on a surface facing `normal`. True if a mark was kept.
func shot(point: Vector3, normal: Vector3) -> bool:
	if not on() or not multiplayer.is_server():
		return false
	marks.append(point)
	marks.append(normal)
	while marks.size() > most() * 2:
		marks.remove_at(0)
		marks.remove_at(0)
		stats["dropped"] += 1
		if not _shown.is_empty():
			(_shown.pop_front() as Decal).queue_free()
	stats["made"] += 1
	_dirty = true
	_show()
	return true


func clear() -> void:
	marks = PackedVector3Array()
	_dirty = true
	_show()


func shown() -> int:
	return _shown.size()


func _process(delta: float) -> void:
	_wait -= delta
	if _dirty and _wait <= 0.0 and multiplayer.is_server():
		_dirty = false
		_wait = float(conf.get("send_every", 0.25))
		Net.share(KEY, marks)


func _on_shared(key: String, value) -> void:
	if key != KEY or not value is PackedVector3Array:
		return
	if multiplayer.is_server():
		return                     # (the host drew each as it was made)
	marks = value
	_show()


## Make what is drawn match `marks`: the oldest freed past the cap, new ones added at the end.
## (A guest that was sent a list that has rolled over redraws it whole.)
func _show() -> void:
	var want := marks.size() / 2
	if not multiplayer.is_server():
		for d in _shown:
			(d as Decal).queue_free()
		_shown.clear()
	while _shown.size() > want:
		(_shown.pop_front() as Decal).queue_free()
	if want > _shown.size() and _tex == null:
		_tex = _make_tex()
	for i in range(_shown.size(), want):
		_shown.append(_decal(marks[i * 2], marks[i * 2 + 1]))


func _decal(at: Vector3, n: Vector3) -> Decal:
	var d := Decal.new()
	var s := float(conf.get("size", 0.22))
	d.size = Vector3(s, float(conf.get("depth", 0.3)), s)
	d.texture_albedo = _tex
	d.albedo_mix = 1.0
	d.cull_mask = 1
	add_child(d)
	n = n.normalized() if n.length() > 0.01 else Vector3.UP
	var side := Vector3.RIGHT if absf(n.dot(Vector3.RIGHT)) < 0.9 else Vector3.FORWARD
	var x := side.cross(n).normalized()
	var z := x.cross(n).normalized()
	d.global_transform = Transform3D(Basis(x, n, z).rotated(n, fposmod(at.x * 12.9 + at.z * 7.3 + at.y * 3.1, TAU)), at)
	return d


func _look() -> Dictionary:
	return conf["look"] if conf.get("look") is Dictionary else {}


## A hole: dark in the middle, a ragged pale chip of what was knocked off around it.
func _make_tex() -> ImageTexture:
	var look := _look()
	var hole := Color.from_string(str(look.get("hole", "#0c0b0a")), Color.BLACK)
	var chip := Color.from_string(str(look.get("chip", "#b9b2a4")), Color.GRAY)
	chip.a = float(look.get("chip_alpha", 0.55))
	var ring := float(look.get("ring", 0.62))
	var n := 32
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var p := Vector2(x + 0.5, y + 0.5) / n * 2.0 - Vector2.ONE
			var d := p.length()
			var ang := atan2(p.y, p.x)
			var edge := ring * (0.85 + 0.15 * sin(ang * 7.0) * cos(ang * 3.0))
			var c := Color(0, 0, 0, 0)
			if d < 0.2:
				c = hole
			elif d < edge:
				c = chip
				c.a *= 1.0 - smoothstep(0.2, edge, d)
			img.set_pixel(x, y, c)
	return ImageTexture.create_from_image(img)
