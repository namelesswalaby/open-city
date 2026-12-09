@tool
extends OccluderInstance3D
## In an underground or indoor block's scene (item 369; docs/lessons/what_we_missed.md row 12, the 2013
## game's rooms and portals): the place's rooms, the portals between them and to the street, and from
## them the occluder that keeps the city above from being drawn while the camera is inside.
##
## `rooms` names each room and its box (in this node's space: "at" its middle, "size" its width, height
## and length), for reading and for `room_at()`; the street outside is one more room, "street", with no
## box. `portals` names each opening: the two rooms it joins, the face of the shell it lies on ("top",
## "bottom", "+x", "-x", "+z", "-z") and its rectangle on that face, [u0, v0, u1, v1] in the face's two
## other axes in x, y, z order (top and bottom: x, z; +x and -x: y, z; +z and -z: x, y).
##
## The occluder is the `shell`, the box that holds every room, its faces `pad` metres outside it so that
## nothing on a wall, a ceiling or a floor is ever behind it, with each portal of the shell (a portal to
## the street or into a tunnel) cut out of it. Godot draws nothing whose whole box is behind it from the
## camera (project.godot: rendering/occlusion_culling/use_occlusion_culling): from a platform, the city
## over the slab and past the walls goes, and what is seen up a stair's well stays. From the street, the
## same shell hides the station under it. The rooms inside the shell are not walled from one another:
## what is in them costs a few dozen draws, the city above some thousands (item 369's numbers).
##
## tools/zones.gd checks it: every portal open from inside, the slab and walls shut.

## The box round every room, in this node's space: its middle and its size.
@export var shell_at := Vector3.ZERO
@export var shell_size := Vector3(10.0, 5.0, 10.0)
## How far outside the shell its faces are, metres.
@export var pad := 0.3
## [{"name", "at": Vector3, "size": Vector3}]
@export var rooms: Array = []
## [{"name", "from", "to", "face", "rect": [u0, v0, u1, v1]}]
@export var portals: Array = []

const FACES := {
	"top": [1, 1, 0, 2], "bottom": [1, -1, 0, 2],     # [the axis across the face, its side, u's axis, v's axis]
	"+x": [0, 1, 1, 2], "-x": [0, -1, 1, 2],
	"+z": [2, 1, 0, 1], "-z": [2, -1, 0, 1],
}

static var shut_fault := ""          # --zones-break=shut: this portal is left out of the cutting (tools/zones.gd must FAIL)


func _ready() -> void:
	build()


## Makes the occluder from the shell and its portals.
func build() -> void:
	var verts := PackedVector3Array()
	var idx := PackedInt32Array()
	var lo := shell_at - shell_size * 0.5 - Vector3.ONE * pad
	var hi := shell_at + shell_size * 0.5 + Vector3.ONE * pad
	for face: String in FACES:
		var f: Array = FACES[face]
		var axis: int = f[0]
		var ua: int = f[2]
		var va: int = f[3]
		var holes: Array = []
		for p: Dictionary in portals:
			if str(p.get("face", "")) == face and str(p.get("name", "")) != shut_fault:
				holes.append(p["rect"])
		var us: Array = [lo[ua], hi[ua]]
		var vs: Array = [lo[va], hi[va]]
		for r: Array in holes:
			for u: float in [float(r[0]), float(r[2])]:
				if u > lo[ua] and u < hi[ua] and not us.has(u):
					us.append(u)
			for v: float in [float(r[1]), float(r[3])]:
				if v > lo[va] and v < hi[va] and not vs.has(v):
					vs.append(v)
		us.sort()
		vs.sort()
		var w: float = hi[axis] if int(f[1]) > 0 else lo[axis]
		for i in us.size() - 1:
			for j in vs.size() - 1:
				var cu: float = (us[i] + us[i + 1]) * 0.5
				var cv: float = (vs[j] + vs[j + 1]) * 0.5
				var open := false
				for r: Array in holes:
					if cu > float(r[0]) and cu < float(r[2]) and cv > float(r[1]) and cv < float(r[3]):
						open = true
				if open:
					continue
				var base := verts.size()
				for c: Array in [[us[i], vs[j]], [us[i + 1], vs[j]], [us[i + 1], vs[j + 1]], [us[i], vs[j + 1]]]:
					var p := Vector3.ZERO
					p[axis] = w
					p[ua] = c[0]
					p[va] = c[1]
					verts.append(p)
				idx.append_array([base, base + 1, base + 2, base, base + 2, base + 3])
	var occ := ArrayOccluder3D.new()
	occ.set_arrays(verts, idx)
	occluder = occ


## The room this point (in this node's space) is in, or "street".
func room_at(p: Vector3) -> String:
	for r: Dictionary in rooms:
		if AABB(r["at"] - r["size"] * 0.5, r["size"]).has_point(p):
			return str(r["name"])
	return "street"
