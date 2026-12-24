extends Node
## Pictures of every street body design side by side, to judge how people look (body shape, proportion).
## Solo region, in a window:
##     godot --path . --disable-vsync --audio-driver Dummy res://tools/figure_lineup.tscn -- --solo --map=base:region --no-capture
## Each of the street designs (mods/base/figures/person.json, human_rig.count) stands in a row on the spawn's street,
## on its first build pair (--lineup-build=N for another), stopped mid-stride. Pictures go to .test/lineup/:
## front and side at walking distance, groups of eight, and a close front view of each group.
## --lineup-only=7,12 pictures only those designs. Ends LINEUP: DONE (n designs), or LINEUP: FAIL saying why.
const Weather := preload("res://core/weather.gd")
const Figure := preload("res://core/figure.gd")
const SPACING := 1.3
const GROUP := 9
var main: Node
var cam := Camera3D.new()
var out := "res://.test/lineup"
## Picks below this (of 1000) are a vixen: human_rig.curves.vixen.share.
var vixen_cut := 0
var strong := false


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("LINEUP: a window is needed")
		get_tree().quit(2)
		return
	Net.no_capture = true
	call_deferred("run")


func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func arg(name: String, fallback: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % name):
			return a.split("=", true, 1)[1]
	return fallback


## A pick whose street body is `style` and whose build is the `build`th pair of its list.
## With `curve` a Vector2i, also its bust and seat steps (human_rig.curves) out of `steps`.
func pick_for(style: int, count: int, build: int, builds: int, curve := Vector2i(-1, -1), steps := Vector2i.ONE, vixen := -1) -> int:
	for p in 400000:
		if vixen >= 0 and int(Figure.number_for(p, "vixen") % 1000 < vixen_cut) != vixen:
			continue
		# --lineup-strong: the stronger jock and vixen both (each only shows where it applies).
		if strong and (Figure.number_for(p, "strong jock") % 1000 >= 999 * 35 / 100 or Figure.number_for(p, "strong vixen") % 1000 >= 999 * 35 / 100):
			continue
		if 1 + Figure.number_for(p, "street body") % count != style:
			continue
		if builds > 0 and Figure.number_for(p, "street build") % builds != build:
			continue
		if curve.x >= 0 and (Figure.number_for(p, "bust") % steps.x != curve.x or Figure.number_for(p, "seat") % steps.y != curve.y):
			continue
		return p
	return -1


func shot(name: String) -> void:
	await frames(6)
	var img := get_viewport().get_texture().get_image()
	img.save_jpg(ProjectSettings.globalize_path(out.path_join(name + ".jpg")), 0.9)
	print("LINEUP picture ", name)


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var conf: Dictionary = Mods.data("figures").get("base:person", {}).get("human_rig", {})
	if conf.is_empty():
		print("LINEUP: FAIL no human_rig in base:person")
		main.quit_quietly(1)
		return
	var count := int(conf.get("count", 23))
	var build := int(arg("lineup-build", "0"))
	vixen_cut = int(float(conf.get("curves", {}).get("vixen", {}).get("share", 0.0)) * 1000.0)
	# --lineup-vixen: every one drawn is a vixen (only designs with a form show it).
	var vixen := 1 if "--lineup-vixen" in OS.get_cmdline_user_args() else -1
	strong = "--lineup-strong" in OS.get_cmdline_user_args()
	var only := []
	for s in arg("lineup-only", "").split(",", false):
		only.append(int(s))
	var styles := []
	var curve_of := []
	var vary := int(arg("lineup-vary", "0"))
	var steps := Vector2i(conf.get("curves", {}).get("bust", [1]).size(), conf.get("curves", {}).get("seat", [1]).size())
	if vary > 0:
		# One design, once for every bust and seat step: smallest to fullest.
		for b in steps.x:
			for s in steps.y:
				styles.append(vary)
				curve_of.append(Vector2i(b, s))
	for s in range(1, count + 1):
		if vary == 0 and (only.is_empty() or s in only):
			styles.append(s)
			curve_of.append(Vector2i(-1, -1))
	var me: Node3D = main.local_player()
	me.visible = false
	var base := me.global_position + Vector3(-3, 0, 0)
	var walkers := []
	for i in styles.size():
		var s: int = styles[i]
		var builds: Array = conf.get("builds", {}).get("%02d" % s, [])
		var p := pick_for(s, count, build % maxi(1, builds.size()), builds.size(), curve_of[i], steps, vixen)
		if p < 0:
			print("LINEUP: FAIL no pick for design %02d" % s)
			main.quit_quietly(1)
			return
		var at := base - Vector3(i * SPACING, 0, 0)
		var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
		var w: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), origin),
			"path": [origin, origin + Vector3.BACK * 0.4], "pick": p, "nerve": 1.0, "temper": 0.0, "fighter": false,
			"armed": false, "transient": true})
		walkers.append(w)
	await frames(45)
	for w in walkers:
		if w != null:
			w.process_mode = Node.PROCESS_MODE_DISABLED
	add_child(cam)
	cam.current = true
	cam.fov = 40
	var groups := ceili(styles.size() / float(GROUP))
	for g in groups:
		var n := mini(GROUP, styles.size() - g * GROUP)
		var mid := base - Vector3((g * GROUP + (n - 1) * 0.5) * SPACING, 0, 0)
		var y: float = main.city.stand_on(mid)
		var tag := ("vary%02d_%d" % [vary, g]) if vary > 0 else "%02d-%02d" % [styles[g * GROUP], styles[g * GROUP + n - 1]]
		# Walking distance: the whole row, from the front (+Z is the way they face).
		cam.look_at_from_position(Vector3(mid.x, y + 1.6, mid.z + 15.0), Vector3(mid.x, y + 0.95, mid.z))
		await shot("front_" + tag)
		# Close: half the row at a time, chest height.
		cam.look_at_from_position(Vector3(mid.x, y + 1.3, mid.z + 7.0), Vector3(mid.x, y + 0.95, mid.z))
		await shot("close_" + tag)
		# Side: everyone in the group turned a quarter to their right, seen as the close view.
		for w in walkers.slice(g * GROUP, g * GROUP + n):
			if w != null:
				w.rotate_y(-PI / 2)
		await shot("side_" + tag)
		for w in walkers.slice(g * GROUP, g * GROUP + n):
			if w != null:
				w.rotate_y(PI / 2)
	print("LINEUP: DONE (%d designs, build %d)" % [styles.size(), build])
	main.quit_quietly()
