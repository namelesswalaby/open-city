extends "res://core/human_rig.gd"
## A painted person: one smooth skin on the same nineteen bones, each point tied to up to four of them,
## drawn with one small image (art/town_woman.py is the first; walaby, 2026-12-22: "they dont look like
## 2004 characters"). Each takes the place of one street design, by its number, in the figure's data:
##
##     "human_rig": {..., "painted": {"16": {"name": "town_woman", "tall": 0.94}}}
##
## with the skin in models/people_painted/<name>.json and the parts and the image in models/<name>.glb.
## Everything a person does (walking, sitting, holding, falling, getting up) is human_rig.gd's own: this
## script only loads the skin, binds it to where the body was modelled, and stands her feet under her hips.
## The image is the one inside the figure's own model (the eleven parts a body is hit and cut by), so the
## skin and a severed limb are painted alike.

const SKIN_CODE := """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D image : source_color, filter_linear_mipmap, repeat_disable;
instance uniform float seat_plane = -5.0;
instance uniform vec4 feel = vec4(0.0);     // smile, mouth open, brows up (down and in below 0), eyes narrowed
void vertex(){
	// COLOR.r: how much of the point rests on a seat (hips and thighs). COLOR.g, how much is head, is for a driver seen from
	// their own seat; no painted person drives yet, and dropping points by it here would cost every one of them time.
	if (seat_plane > 0.0) {
		VERTEX.y += max(0.0, seat_plane - VERTEX.y) * COLOR.r * (1.0 - smoothstep(0.265, 0.38, VERTEX.z));
	}
	//@snap
}
void fragment(){
	vec2 at = UV;
	vec3 inside = vec3(0.0);
	float gap = 0.0;
	// The face's corner of the image is laid out alike on everybody (art/town_woman.py): metres across and up from the head's joint.
	vec2 f = vec2((UV.x - 0.7969) / 1.74, 0.052 + (0.2227 - UV.y) / 1.195);
	if (dot(feel, feel) > 0.0001 && abs(f.x) < 0.066 && f.y > 0.006 && f.y < 0.185) {
		float x = abs(f.x);
		vec2 s = f;
		float line = 0.0515;
		float wide = 0.0232 * (1.0 + 0.20 * feel.x + 0.10 * feel.y * max(feel.x, 0.0) - 0.04 * feel.y * (1.0 - max(feel.x, 0.0)));
		// the corners go up or down, and out
		float corner = exp(-pow((x - wide) / 0.0125, 2.0) - pow((f.y - line) / 0.016, 2.0));
		float bend = 0.0075 * feel.x * smoothstep(0.004, wide, x);
		s.y -= bend * exp(-pow((f.y - line) / 0.017, 2.0)) * (1.0 - smoothstep(wide, wide + 0.022, x));
		float mouth = exp(-pow((f.y - line) / 0.014, 2.0)) * (1.0 - smoothstep(wide, wide + 0.02, x));
		s.x *= mix(1.0, 0.0232 / wide, mouth);
		// the jaw drops: what is under the line of the lips goes down with it
		float across = clamp(1.0 - pow(x / (wide * 0.93), 2.0), 0.0, 1.0);
		float top = line + bend + 0.0016 * feel.y * across;
		float drop = 0.026 * feel.y * pow(across, 0.6);
		float low = top - drop;
		s.y -= 0.0016 * feel.y * across * step(top, f.y) * exp(-(f.y - top) / 0.008);
		if (f.y < low) {
			s.y += drop * exp(-(low - f.y) / 0.020);
		}
		float soft = fwidth(f.y) + 0.0002;
		gap = smoothstep(0.0, soft, top - f.y) * smoothstep(0.0, soft, f.y - low) * step(0.0015, drop);
		float teeth = smoothstep(0.0, soft, 0.0048 - (top - f.y)) * smoothstep(0.0, 0.004, wide * 0.8 - x);
		float tongue = smoothstep(0.0, 0.003, 0.007 - (f.y - low)) * smoothstep(0.0, 0.004, wide * 0.55 - x);
		inside = mix(mix(vec3(0.045, 0.008, 0.008), vec3(0.30, 0.07, 0.07), tongue), vec3(0.62, 0.58, 0.50), teeth * step(0.006, drop));
		// the eyes narrow towards their middle, cheeks pushing from under
		float eye = exp(-pow((x - 0.0335) / 0.024, 4.0) - pow((f.y - 0.114) / 0.0125, 4.0));
		s.y += (f.y - 0.1135) * 1.15 * feel.w * eye;
		// the brows
		float brow = exp(-pow((f.y - 0.139) / 0.0125, 2.0)) * smoothstep(0.056, 0.046, x);
		float inner = 1.0 - smoothstep(0.008, 0.042, x);
		s.y -= brow * (feel.z > 0.0 ? 0.0085 * feel.z * (0.75 + 0.35 * inner) : feel.z * (0.0095 * inner - 0.0020));
		at = vec2(s.x * 1.74 + 0.7969, 0.2227 - (s.y - 0.052) * 1.195);
	}
	ALBEDO = mix(textureGrad(image, at, dFdx(UV), dFdy(UV)).rgb, inside, gap);
	ROUGHNESS = 0.91;
}
"""
static var skin_shader: Shader
static var materials := {}      # a skin's file -> the one material every copy draws with
static var sound := {}          # a skin's file -> could it be read? asked once (works())
static var trust_all := false   # made fault (tools/painted_people.gd, --painted-people-break=trust): every skin is taken for whole, every trunk for there
const LEFT_KEPT := 12           # how many ways of having lost limbs are kept ready for the next to lose the same
const PALM := 0.065             # metres from the wrist to the middle of the palm, where a held thing lies
static var open_hands := false  # made fault (--painted-people-break=hands): what they hold lies in an open hand, as it did before they closed
const ELBOW := Vector3(0.45, -1, -0.1)   # which way the left elbow points under a long gun (the right one the other way)
const ACROSS := 0.70            # radians the fingers under a gun's front point forward of straight across it
const TUCK := 0.13              # metres a long gun is drawn back with that turn, its butt to the shoulder that went back
const UNDER := 0.60             # radians the front hand is rolled from flat under it toward its near side
const BLADE := 0.82             # radians the chest turns behind a long gun, the left shoulder forward: without it the front hand comes short
const REACH := 0.555            # metres from the shoulder the front hand goes out to
var asked := ["", ""]           # the hold a move has asked of the left hand and the right (closed())
var gripped := ["", ""]         # the hold what is in their hands asks for: it goes before a move's
var open_near: Mesh             # the skin their closed hands were made from, while they wear it (core/bodies.gd counts who wears one)
var stance := Vector2(0.145, 0.0983)     # metres from the middle to each ankle: standing, walking


## What core/bodies.gd is asked for: a skin by its file, worked out on another thread when it can be waited for.
static func _job(path: String) -> Dictionary:
	return {"key": path, "path": path, "work": _work_out}


static func path_of(f) -> String:
	return f.mod_dir.path_join("models/people_painted/%s.json" % f.painted.name)


static func to_come(f, _config: Dictionary, _street: bool) -> bool:
	return ask(path_of(f))


static func ask(path: String) -> bool:
	return Geometry.Bodies.ask(_job(path)) if Geometry.Bodies.cache.has(path) or FileAccess.file_exists(path) else false


## Is there a skin to draw this painted person with? A file that is missing or damaged is read once, told of once, and that design
## keeps its old body (core/figure.gd). (Waits for the skin if it is being read; they all are before play: Figure.warm().)
static func works(dir: String, who: String) -> bool:
	var path := dir.path_join("models/people_painted/%s.json" % who)
	if not sound.has(path):
		sound[path] = trust_all or Geometry.Bodies.cache.has(path) or not Geometry.Bodies.now(_job(path)).is_empty()
		if not sound[path]:
			push_warning("Figure: the skin of the painted person '%s' is missing or damaged: the old body is drawn" % who)
	return sound[path]


## Has the file all a skin needs, each list as long as the others ask?
static func _whole(d) -> bool:
	if not d is Dictionary or not d.get("body") is Dictionary or not d.get("bounds") is Dictionary or not d.get("rest") is Dictionary:
		return false
	if not d.body.has_all(["leg", "hips", "span", "slope", "lean", "clearance", "stance"]) or not d.rest.has_all(Geometry.BONES) or not d.bounds.has_all(Geometry.BONES):
		return false
	for level in ["near", "far"]:
		var m = d.get(level)
		if not m is Dictionary or not m.has_all(["points", "normals", "uv", "flags", "bones", "weights", "triangles"]):
			return false
		var n: int = m.points.size() / 3
		if n == 0 or m.normals.size() != 3 * n or m.uv.size() != 2 * n or m.flags.size() != 2 * n or m.bones.size() != 4 * n or m.weights.size() != 4 * n:
			return false
		if m.triangles.is_empty() or m.triangles.size() % 3 != 0 or m.triangles.max() >= n or m.triangles.min() < 0 or m.bones.max() >= Geometry.BONES.size() or m.bones.min() < 0:
			return false
	return not d.has("closed") or _whole_hands(d.closed, int(d.near.points.size() / 3))


## Are the hands closed on what they hold written for every corner they name?
static func _whole_hands(c, corners: int) -> bool:
	if not c is Dictionary or not c.get("left") is Array or not c.get("right") is Array or not c.get("holds") is Dictionary or c.left.size() != c.right.size():
		return false
	for side in [c.left, c.right]:
		if side.is_empty() or side.max() >= corners or side.min() < 0:
			return false
	return c.holds.values().all(func(h): return h is Dictionary and h.has_all(["at", "points", "normals"]) and h.at.size() == 3 and h.points.size() == 3 * c.left.size() and h.normals.size() == 3 * c.left.size())


## The work itself, on whichever thread: it reads the file and writes job.out (core/bodies.gd).
static func _work_out(job: Dictionary) -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(job.path)) if FileAccess.file_exists(job.path) else null
	if not _whole(d):
		return
	var body: Dictionary = d.body
	var near := arrays_of(d.near)
	var far := arrays_of(d.far)
	var parts := {"near": sorted(near), "far": sorted(far)}
	var out := {"near": near, "far": far, "near_arrays": near, "closed": d.get("closed", {}), "parts": parts, "limb_arrays": limbs_of(near, parts.near), "bounds": {}, "rest": {},
		"hips": float(body.hips), "span": float(body.span), "slope": float(body.slope), "leg": float(body.leg), "lean": float(body.lean),
		"clearance": float(body.clearance), "stance": Vector2(float(body.stance[0]), float(body.stance[1]))}
	for key in d.bounds:
		var b: Array = d.bounds[key]
		out.bounds[key] = AABB(Vector3(b[0], b[1], b[2]), Vector3(b[3], b[4], b[5]))
	for key in d.rest:
		var p: Array = d.rest[key][0]
		var t: Array = d.rest[key][1]
		# The file writes the turn a column at a time: x, then y, then z.
		out.rest[key] = Transform3D(Basis(Vector3(t[0], t[1], t[2]), Vector3(t[3], t[4], t[5]), Vector3(t[6], t[7], t[8])), Vector3(p[0], p[1], p[2]))
	job.out = out


static func arrays_of(m: Dictionary) -> Array:
	var n := int(m.points.size() / 3)
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var uv := PackedVector2Array()
	var flags := PackedColorArray()
	points.resize(n)
	normals.resize(n)
	uv.resize(n)
	flags.resize(n)
	for i in n:
		points[i] = Vector3(m.points[3 * i], m.points[3 * i + 1], m.points[3 * i + 2])
		normals[i] = Vector3(m.normals[3 * i], m.normals[3 * i + 1], m.normals[3 * i + 2])
		uv[i] = Vector2(m.uv[2 * i], m.uv[2 * i + 1])
		flags[i] = Color(m.flags[2 * i], m.flags[2 * i + 1], 0.0)
	# The file's triangles wind the other way from the ones Godot draws as fronts.
	var index := PackedInt32Array()
	index.resize(m.triangles.size())
	for i in range(0, m.triangles.size(), 3):
		index[i] = int(m.triangles[i])
		index[i + 1] = int(m.triangles[i + 2])
		index[i + 2] = int(m.triangles[i + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_COLOR] = flags
	arrays[Mesh.ARRAY_BONES] = PackedInt32Array(m.bones)
	arrays[Mesh.ARRAY_WEIGHTS] = PackedFloat32Array(m.weights)
	arrays[Mesh.ARRAY_INDEX] = index
	return arrays


## The corners of a skin's triangles, sorted by the part that comes off with them: the one whose bones they follow most
## ("" for the trunk, which stays).
static func sorted(whole: Array) -> Dictionary:
	var part_of_bone := PackedStringArray()
	part_of_bone.resize(Geometry.BONES.size())
	for key in Geometry.LIMBS:
		for bone in Geometry.LIMBS[key]:
			part_of_bone[Geometry.BONES.find(bone)] = key
	var bones: PackedInt32Array = whole[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = whole[Mesh.ARRAY_WEIGHTS]
	var index: PackedInt32Array = whole[Mesh.ARRAY_INDEX]
	var out := {}
	for i in range(0, index.size(), 3):
		var share := {}
		var best := ""
		for c in 3:
			for j in range(index[i + c] * 4, index[i + c] * 4 + 4):
				var key := part_of_bone[bones[j]]
				share[key] = float(share.get(key, 0.0)) + weights[j]
				if float(share[key]) > float(share.get(best, 0.0)):
					best = key
		if not out.has(best):
			out[best] = []
		out[best].append_array([index[i], index[i + 1], index[i + 2]])
	for key in out:
		out[key] = PackedInt32Array(out[key])
	return out


## Each part that comes off, as surface arrays of its own (human_geometry.gd's limb_meshes makes the meshes of them).
static func limbs_of(whole: Array, parts: Dictionary) -> Dictionary:
	var out := {}
	for key in Geometry.LIMBS:
		if not parts.has(key):
			continue
		var array := []
		array.resize(Mesh.ARRAY_MAX)
		for slot in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS, Mesh.ARRAY_INDEX]:
			array[slot] = whole[slot].slice(0, 0)
		var at := {}
		for v in parts[key]:
			if not at.has(v):
				at[v] = at.size()
				for slot in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR]:
					array[slot].append(whole[slot][v])
				for slot in [Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS]:
					array[slot].append_array(whole[slot].slice(v * 4, v * 4 + 4))
			array[Mesh.ARRAY_INDEX].append(at[v])
		out[key] = array
	return out


## A part comes off: what came off keeps the shape it had, and the body wears its skin without that part.
func cut(part_name: String, names: Array, part: Node3D, keep: bool) -> Skeleton3D:
	var out := super(part_name, names, part, keep)
	if blocks_again:
		return out
	var left := []                       # the parts still on
	for key in Geometry.LIMBS:
		if not gone.has(Geometry.BONES.find(Geometry.LIMBS[key][0])):
			left.append(key)
	var name_of := ",".join(PackedStringArray(left))
	var whole: Dictionary = design.get("whole", design)
	if not whole.has("left"):
		whole.left = {}
	if not whole.left.has(name_of):
		if whole.left.size() >= LEFT_KEPT:                     # (whoever wears that one keeps it)
			whole.left.erase(whole.left.keys()[0])
		var pair := {}
		for level in ["near", "far"]:
			var array: Array = whole[level].surface_get_arrays(0)
			var index: PackedInt32Array = whole.parts[level].get("", PackedInt32Array()).duplicate()
			for key in left:
				index.append_array(whole.parts[level].get(key, PackedInt32Array()))
			array[Mesh.ARRAY_INDEX] = index
			pair[level] = ArrayMesh.new()
			pair[level].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, array)
			if level == "near":
				pair.near_arrays = array
		whole.left[name_of] = pair
	var trunk := ["hips", "waist", "chest"].any(func(bone): return not gone.has(Geometry.BONES.find(bone)))
	design = whole.duplicate()           # (this one's own from now on; the shared one stays whole)
	design.whole = whole
	# Blown apart, there is none: the skin of the trunk is shared between its bones, and would hang from joint to joint as a sheet.
	design.near = whole.left[name_of].near if trunk or trust_all else null
	design.far = whole.left[name_of].far if trunk or trust_all else null
	design.near_arrays = whole.left[name_of].near_arrays
	if gone.has(Geometry.BONES.find("hand_r")):       # (what it held went with it)
		gripped = ["", ""]
	surface.mesh = design.far if distant else near_mesh()
	var now: Array = []
	for i in BONE_COUNT:
		now.append(get_bone_pose(i))
	apply_pose(now)
	return out


## The skin round a cut follows the lost bone a little: that bone stays fast to the last one still there, as it was modelled.
func gone_pose(i: int, values: Array) -> Transform3D:
	var on := i
	while gone.has(on):
		if not trust_all and not STUMP_ON.has(PART_OF[Geometry.BONES[on]]):          # the trunk itself is gone (a blast): nothing is left to stay fast to
			return super(i, values)
		on = Geometry.BONES.find(STUMP_ON[PART_OF[Geometry.BONES[on]]])
	return values[on] * (design.rest[Geometry.BONES[on]] as Transform3D).affine_inverse() * (design.rest[Geometry.BONES[i]] as Transform3D)


## The image the figure's own model was converted with (Look.convert keeps a painted model's image).
static func image_of(model: Node3D) -> Texture2D:
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		for s in (mi.mesh.get_surface_count() if mi.mesh else 0):
			var mat := mi.get_active_material(s) as ShaderMaterial
			if mat != null and mat.get_shader_parameter("image") is Texture2D:
				return mat.get_shader_parameter("image")
	return null


static func skin_material(path: String, model: Node3D) -> ShaderMaterial:
	if materials.has(path):
		return materials[path]
	if skin_shader == null:
		skin_shader = Shader.new()
		skin_shader.code = Look.with_snap(SKIN_CODE)
	var mat := ShaderMaterial.new()
	mat.shader = skin_shader
	mat.set_shader_parameter("image", image_of(model))
	materials[path] = mat
	return mat


func install(f, config: Dictionary, _street: bool, _fixed: Dictionary) -> bool:
	wardrobe = false
	soft = true
	style = int(f.painted.style)
	blood = str(f.def.get("blood", "#8a0a0a"))
	var path := path_of(f)
	design = Geometry.Bodies.now(_job(path))
	if design.is_empty():
		surface.free()
		return false
	name = "HumanRig"
	cutoff = float(config.distance)
	leg = float(design.leg)
	lean = deg_to_rad(design.lean)
	stance = design.stance
	step_length = float(config.step) * leg
	var settings := Kinds.sit_conf()
	seat_drop = float(settings.get("drop", 0.82))
	seat_time = maxf(0.12, float(settings.get("time", 0.35)))
	scale = f.size
	clock = (f.pick % 101) * 0.237
	build_skin(skin_material(path, f._model))
	for node in f._model.find_children("*", "MeshInstance3D", true, false):
		if is_instance_valid(f.held) and (node == f.held or f.held.is_ancestor_of(node)):
			continue                       # (this body came after the gun in its hand, which stays in sight)
		original[node] = node.layers
		_set_layers(node, 0)
	fit_limp(f)
	f.process_priority = 1 # Read the part transforms after Limp has stepped this frame.
	walk(0.0, 0.0, false)
	apply_pose(frames)
	return true


## Each bone is bound where the body was modelled, so a pose the rig sets moves the skin from there.
func build_skin(material: ShaderMaterial) -> void:
	var bind := Skin.new()
	for key in Geometry.BONES:
		add_bone(key)
		bind.add_bind(get_bone_count() - 1, (design.rest[key] as Transform3D).affine_inverse())
		frames.append(Transform3D.IDENTITY)
	surface.name = "Skin"
	surface.mesh = design.near
	surface.material_override = material
	surface.skin = bind
	surface.skeleton = NodePath("..")
	surface.custom_aabb = AABB(Vector3(-1.1, -0.8, -1.1), Vector3(2.2, 3.4, 2.2))
	add_child(surface)


## The rig's own walk, with her feet as far apart as her data says and not the rig's 0.145 and 0.098.
func walk(phase: float, moving: float, terrain: bool, individual := true) -> void:
	super(phase, moving, terrain, individual)
	for i in 2:
		var shoe: Transform3D = frames[Geometry.BONES.find("shoe" + SIDES[i])]
		shoe.origin.x = (1.0 if i == 0 else -1.0) * lerpf(stance.x, stance.y, moving)
		frames[Geometry.BONES.find("shoe" + SIDES[i])] = shoe
	var hips: Transform3D = frames[Geometry.BONES.find("hips")]
	legs(hips.origin, hips.basis)


## The hands a move wants: "fist", "phone" and the rest of the holds written in the skin's file (art/town_woman.py, HOLDS), "" for a hand
## hanging open. What is in the hands goes before it: a gun stays gripped whatever a move asks.
func closed(left: String, right: String) -> void:
	if asked[0] != left or asked[1] != right:
		asked = [left, right]
		_dress_hands()


func feel(how: Vector4) -> void:
	surface.set_instance_shader_parameter("feel", how)


## Something was put in the hand, or taken out of it. A weapon's file says how it is held ("hands", mods/base/weapons/README.md); what
## follows the arm (a bat, an umbrella) is held in a fist.
func holding(f) -> void:
	gripped = ["", ""]
	if is_instance_valid(f.held):
		var spec: Dictionary = f.held.get_meta("hands", {})
		gripped[1] = "fist" if f.held_follows else "trigger"
		if spec.get("front") is Array and not f.held_follows:
			gripped[0] = str(spec.get("front_hold", "fore"))
	_dress_hands()


func _dress_hands() -> void:
	if not distant and not design.is_empty():
		surface.mesh = near_mesh()


## The near skin with the hands closed as they are now. Each way of closing them is made once for a design and kept with its mesh.
func near_mesh() -> Mesh:
	var left: String = gripped[0] if gripped[0] != "" else asked[0]
	var right: String = gripped[1] if gripped[1] != "" else asked[1]
	var holds: Dictionary = design.get("closed", {}).get("holds", {})
	if not holds.has(left):
		left = ""
	if not holds.has(right):
		right = ""
	open_near = null
	if design.near == null or open_hands or (left == "" and right == ""):
		return design.near
	var kept := "hands_%s_%s" % [left, right]
	if not design.near.has_meta(kept):
		var arrays: Array = design.near_arrays.duplicate()
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX].duplicate()       # (a copied list still shares what is in it)
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL].duplicate()
		for side in [["left", left, 1.0], ["right", right, -1.0]]:       # (written for the left hand: the right is the same turned over)
			if side[1] == "":
				continue
			var at: Array = design.closed[side[0]]
			var p: Array = holds[side[1]].points
			var n: Array = holds[side[1]].normals
			for i in at.size():
				points[at[i]] = Vector3(side[2] * p[3 * i], p[3 * i + 1], p[3 * i + 2])
				normals[at[i]] = Vector3(side[2] * n[3 * i], n[3 * i + 1], n[3 * i + 2])
		arrays[Mesh.ARRAY_VERTEX] = points
		arrays[Mesh.ARRAY_NORMAL] = normals
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		design.near.set_meta(kept, mesh)
	open_near = design.near
	return design.near.get_meta(kept)


## Where the middle of what a hand holds lies, in that hand's own space.
func hold_at(i: int) -> Vector3:
	var h: Dictionary = design.get("closed", {}).get("holds", {}).get(gripped[i], {})
	return Vector3(h.at[0] * (1.0 if i == 0 else -1.0), h.at[1], h.at[2]) if not h.is_empty() else Vector3.INF


## The arms as the pose has them, and then the hands on what they hold: the thing stays where it was, and the wrists come to it.
func copy_action(f) -> void:
	super(f)
	if not is_instance_valid(f.held) or open_hands or not f.parts.has("forearm_r"):
		return
	var palm := hold_at(1)
	if palm == Vector3.INF:
		return
	if f.held_follows:                     # (it turns with the arm: it is moved into the fist)
		f.held.global_position = global_transform * (frames[Geometry.AT.hand_r] * palm)
		return
	var spec: Dictionary = f.held.get_meta("hands", {})
	if not spec.get("grip") is Array:
		return
	f.held.position = f.hand()
	var front_hold := str(spec.get("front_hold", "fore")) if spec.get("front") is Array and f.parts.has("forearm_l") else ""
	if gripped[0] != front_hold:           # (up again after a fall, or an arm the fewer)
		gripped[0] = front_hold
		_dress_hands()
	if gripped[0] != "":
		var reached := smoothstep(0.0, 1.0, aimed(f, "upper_arm_l"))
		var turned := Basis(Vector3.UP, -BLADE * reached)
		f.held.global_position -= f.held.global_basis.z.normalized() * TUCK * reached
		var chest: Basis = turned * frames[Geometry.AT.chest].basis
		spine(pos("hips"), frames[Geometry.AT.hips].basis, frames[Geometry.AT.waist].basis.slerp(chest, 0.5), chest, frames[Geometry.AT.head].basis, 0)
		# (the arms hang from the shoulders where those are now)
		for side in SIDES:
			if f.parts.has("forearm" + side):
				var hand_now: Transform3D = frames[Geometry.AT["hand" + side]]
				arm(SIDES.find(side), hand_now.origin, hand_now.basis, pos("fore" + side) - pos("upper" + side))
	var thing: Transform3D = global_transform.affine_inverse() * f.held.global_transform
	var level := thing.basis.orthonormalized()
	var grip := Vector3(spec.grip[0], spec.grip[1], spec.grip[2])
	# The gun upright in the right hand: the fingers go round the grip from behind it, which leans as the file says.
	to_thing(1, thing * grip, level * Basis(Vector3.RIGHT, -PI * 0.5 + deg_to_rad(float(spec.get("lean", 0.0)))), palm, pos("fore_r") - pos("upper_r") if gripped[0] == "" else ELBOW * Vector3(-1, 1, 1), aimed(f, "upper_arm_r"))
	palm = hold_at(0)
	if palm == Vector3.INF:
		return
	# And its front lying in the left: the palm under it and a little to its near side, the fingers round its far side, the thumb along it. As far forward as the file says, or as the arm reaches.
	var front := Vector3(spec.front[0], spec.front[1], spec.front[2])
	var hand := level * Basis(Vector3.BACK, UNDER) * Basis(Vector3.UP, ACROSS) * Basis(Vector3.DOWN, Vector3.RIGHT, Vector3.BACK)
	var along := float(spec.get("along", 0.0))
	palm.x -= float(spec.get("front_half", 0.03)) / scale.x
	var shoulder := pos("upper_l")
	var near := 0.0                        # how much of `along` the hand slides back: none, or as little as the arm needs
	if (thing * front - hand * palm).distance_to(shoulder) > REACH:
		var far := 1.0
		for step in 6:
			var half := (near + far) * 0.5
			if (thing * (front + Vector3(0, 0, -along * half)) - hand * palm).distance_to(shoulder) > REACH:
				near = half
			else:
				far = half
		near = far
	to_thing(0, thing * (front + Vector3(0, 0, -along * near)), hand, palm, ELBOW, aimed(f, "upper_arm_l"))


## How far an arm is into the pose the gun is held in: 0 while the body is in some other.
func aimed(f, part: String) -> float:
	return f.pose_reached(part) if f.pose == str(f.held.get_meta("pose", f.pose)) and f.pose_turns().has(part) else 0.0


## Lying loose, the front hand lets go: only the right one has the gun.
func ragdoll(f) -> void:
	if gripped[0] != "":
		gripped[0] = ""
		_dress_hands()
		if is_instance_valid(f.held) and not f.held_follows:
			f.held.position = f.hand()     # (from the shoulder it was drawn back to)
	super(f)


## A hand brought to what it holds: the middle of its hold (`palm`) at `at`, turned as `hand`, by as much as the pose is reached.
func to_thing(i: int, at: Vector3, hand: Basis, palm: Vector3, pole: Vector3, reached: float) -> void:
	var was: Transform3D = frames[Geometry.AT["hand" + SIDES[i]]]
	var k := smoothstep(0.0, 1.0, reached)
	arm(i, was.origin.lerp(at - hand * palm, k), was.basis.orthonormalized().slerp(hand, k), (pos("fore" + SIDES[i]) - pos("upper" + SIDES[i])).lerp(pole, k))
