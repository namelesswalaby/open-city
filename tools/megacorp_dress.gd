extends SceneTree
## Check: Megacorp's metro stations dressed (the PC's item 332, Windows 190), the scenes on their own, no game
## and no port:
##     godot --headless --path . -s tools/megacorp_dress.gd [-- --break=strip | --break=lanes]
##   D1 both scenes (mods/base/blocks/megacorp_tower_station.tscn, wendwater_station.tscn) carry the dress
##      (the mark, the departures), the security line at both stairs' tops, and Wendwater the works' lobby;
##      each piece's lit rows glow (core/blocks/glow.gd lit more than 0 surfaces)
##   D2 nothing solid of the dressing stands on a platform within 6.3 m of the middle: the edge is at 3.32 m,
##      riders wait 0.9 m in from it (core/trains.gd _on_platform) and walk along beside them
##   D3 nothing solid of the dressing stands in either stair, from its foot's approach (z 6.5) to its top
##      (z 18.2), under the street (art/metro_station.py's numbers, turned half round for the left one)
##   D4 each security line leaves three lanes or more of 0.8 m or more between its cabinets (a body is 0.7 m)
## `--break=strip` makes D2's strip 8 m (the café's tables and the bench stand inside it: D2 must FAIL);
## `--break=lanes` asks D4 for four lanes (D4 must FAIL).
## Ends MEGADRESS: PASS or MEGADRESS: FAIL (n).

const SCENES := {"megacorp_tower_station": ["Dress", "Gate", "GateLeft"],
	"wendwater_station": ["Dress", "Gate", "GateLeft", "Lobby"]}
const PH := 1.0
const DROP := 6.1
const STAIR := {"x0": 7.2, "x1": 10.2, "z0": 6.5, "z1": 18.2}      # the scenes' metadata stair: 8 + (6.1 - 1) / 0.5
const WX0 := 6.9
const WX1 := 10.5


var _ran := false


## (The scenes are added to the tree on the first frame: in _initialize the root is not in it yet, so their
## glow never lit and their transforms read as nothing.)
func _process(_delta: float) -> bool:
	if not _ran:
		_ran = true
		_run()
	return false


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var strip := 8.0 if args.has("--break=strip") else 6.3
	var lanes_wanted := 4 if args.has("--break=lanes") else 3
	var failed := 0
	for scene_name: String in SCENES:
		var packed = load("res://mods/base/blocks/%s.tscn" % scene_name)
		if not packed is PackedScene:
			print("MEGADRESS D1 %s: FAIL (no scene)" % scene_name)
			failed += 1
			continue
		var node: Node3D = packed.instantiate()
		root.add_child(node)
		var inv := node.global_transform.affine_inverse()
		for piece: String in SCENES[scene_name]:
			var p := node.get_node_or_null(piece)
			if p == null:
				print("MEGADRESS D1 %s: FAIL (no %s)" % [scene_name, piece])
				failed += 1
				continue
			var lit := int(p.get("lit"))
			if lit < 1:
				print("MEGADRESS D1 %s %s: FAIL (no lit surfaces)" % [scene_name, piece])
				failed += 1
			var pts := PackedVector3Array()
			for cs: CollisionShape3D in p.find_children("*", "CollisionShape3D", true, false):
				var xf: Transform3D = inv * cs.global_transform
				if cs.shape is ConcavePolygonShape3D:
					for v in (cs.shape as ConcavePolygonShape3D).get_faces():
						pts.append(xf * v)
				elif cs.shape is ConvexPolygonShape3D:
					for v in (cs.shape as ConvexPolygonShape3D).points:
						pts.append(xf * v)
			if pts.is_empty():
				print("MEGADRESS D1 %s %s: FAIL (nothing solid)" % [scene_name, piece])
				failed += 1
				continue
			var in_strip := 0
			var in_stair := 0
			var worst := Vector3.ZERO
			for v in pts:
				if v.y > PH + 0.05 and v.y < PH + 2.5 and absf(v.x) < strip - 0.001:
					in_strip += 1
					worst = v
				# the stair's box: on the right (x > 0) from z0 to z1; turned half round on the left
				var sx := absf(v.x)
				var sz := v.z * signf(v.x)
				if sx > STAIR["x0"] + 0.01 and sx < STAIR["x1"] - 0.01 and sz > STAIR["z0"] and sz < STAIR["z1"] - 0.01 and v.y < DROP - 0.05:
					in_stair += 1
			print("MEGADRESS D1 %s %s: PASS (%d lit surfaces, %d solid points)" % [scene_name, piece, lit, pts.size()])
			if in_strip > 0:
				print("MEGADRESS D2 %s %s: FAIL (%d solid points within %.1f m of the middle on a platform, e.g. %s)" % [scene_name, piece, in_strip, strip, worst])
				failed += 1
			else:
				print("MEGADRESS D2 %s %s: PASS (nothing solid within %.1f m)" % [scene_name, piece, strip])
			if in_stair > 0:
				print("MEGADRESS D3 %s %s: FAIL (%d solid points in a stair)" % [scene_name, piece, in_stair])
				failed += 1
			else:
				print("MEGADRESS D3 %s %s: PASS" % [scene_name, piece])
			if piece.begins_with("Gate"):
				# the cabinets' edges across the well's way in, at waist height, in the stair's own space
				var sp: Transform3D = (p as Node3D).transform.affine_inverse()
				var xs: Array[float] = []
				for v in pts:
					var q := sp * v
					if q.y > DROP - 0.05 and q.y < DROP + 1.05 and q.z > STAIR["z1"] and q.z < STAIR["z1"] + 1.5 and q.x >= WX0 - 0.01 and q.x <= WX1 + 0.01:
						xs.append(snappedf(q.x, 0.001))
				xs.sort()
				if xs.is_empty():
					var bb := AABB(sp * pts[0], Vector3.ZERO)
					for v in pts:
						bb = bb.expand(sp * v)
					print("MEGADRESS D4 %s %s: the solid's box in the stair's space %s" % [scene_name, piece, bb])
				var lanes := 0
				var widths: Array[String] = []
				for i in range(1, xs.size()):
					var gap := xs[i] - xs[i - 1]
					if gap >= 0.8:
						lanes += 1
						widths.append("%.2f" % gap)
				if lanes >= lanes_wanted:
					print("MEGADRESS D4 %s %s: PASS (%d lanes: %s m)" % [scene_name, piece, lanes, ", ".join(widths)])
				else:
					print("MEGADRESS D4 %s %s: FAIL (%d lanes of 0.8 m or more, %d wanted: %s)" % [scene_name, piece, lanes, lanes_wanted, ", ".join(widths)])
					failed += 1
		node.queue_free()
	print("MEGADRESS: PASS" if failed == 0 else "MEGADRESS: FAIL (%d)" % failed)
	quit(0 if failed == 0 else 1)
