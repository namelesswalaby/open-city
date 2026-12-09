extends RefCounted
## Sealed volumes: boxes that are never water, even below a surface (item 354). A tunnel's bore, a
## station's box, a basement: the river's bed over one is solid and the water stays out of it.
## square.gd water_over() asks has() first, then the metro's boxes (city.under_at()), then whether the
## place lies in a body of water at all (the ground there under its surface).
##
## Where one comes from:
##   - the map's data: "dry": [ { "name": "the bore under the Wend", "min": [x, y, z], "max": [x, y, z] } ]
##     a box in metres, its sides along the map's axes (core/city.gd reads it as the map loads);
##   - a block scene: a node given the metadata "dry" in the editor. A MeshInstance3D: its mesh's box,
##     turned and placed as the node is (the mesh may be hidden); any other Node3D: the metadata's value
##     is the box's size (a Vector3), the box centred on the node and turned with it.
##     core/block_scene.gd hands each such node to hold() as the block is built; one that has left the
##     tree counts for nothing, and a freed one is dropped (as core/held_water.gd's sheets);
##   - the metro's line boxes and stations' halls, which are sealed by what they are (core/lines.gd).
## A point on a box's face counts as inside.

static var _boxes: Array = []      # the map's: [name, AABB]
static var _nodes: Array = []      # the block scenes': Node3D, each with "dry"
static var off := false            # (tools/dry.gd --dry-break: nothing is dry, the water stands as one level everywhere)


## The map's boxes, read again from its "dry" list (core/city.gd, as the map loads).
static func read_map(list) -> Array:
	_boxes.clear()
	var faults: Array = []
	if not (list is Array):
		return faults
	for d in list:
		if not (d is Dictionary) or not (d.get("min") is Array) or not (d.get("max") is Array) or (d["min"] as Array).size() != 3 or (d["max"] as Array).size() != 3:
			faults.append("a dry box needs \"min\" and \"max\", each [x, y, z]: %s" % str(d))
			continue
		var lo := Vector3(float(d["min"][0]), float(d["min"][1]), float(d["min"][2]))
		var hi := Vector3(float(d["max"][0]), float(d["max"][1]), float(d["max"][2]))
		add_box(str(d.get("name", "")), lo, hi)
	return faults


## One box, its corners in either order (the map's, or a tool's).
static func add_box(box_name: String, a: Vector3, b: Vector3) -> void:
	var lo := Vector3(minf(a.x, b.x), minf(a.y, b.y), minf(a.z, b.z))
	var hi := Vector3(maxf(a.x, b.x), maxf(a.y, b.y), maxf(a.z, b.z))
	_boxes.append([box_name, AABB(lo, hi - lo)])


static func remove_box(box_name: String) -> void:
	for i in range(_boxes.size() - 1, -1, -1):
		if _boxes[i][0] == box_name:
			_boxes.remove_at(i)


static func hold(node: Node3D) -> void:
	if node != null and not _nodes.has(node):
		_nodes.append(node)


## Is this point inside a sealed volume (the map's or a block scene's; the metro's are asked apart)?
## `even_off`: as if Dry.off were not set (city.sealed_at(), which keeps a body under the land).
static func has(p: Vector3, even_off: bool = false) -> bool:
	if off and not even_off:
		return false
	for b: Array in _boxes:
		var box: AABB = b[1]
		if p.x >= box.position.x and p.x <= box.end.x and p.y >= box.position.y and p.y <= box.end.y and p.z >= box.position.z and p.z <= box.end.z:
			return true
	var i := 0
	while i < _nodes.size():
		var n = _nodes[i]
		if not is_instance_valid(n):
			_nodes.remove_at(i)
			continue
		i += 1
		if not (n as Node).is_inside_tree():
			continue
		var box := _box_of(n as Node3D)
		if box.size == Vector3.ZERO:
			continue
		var q: Vector3 = (n as Node3D).global_transform.affine_inverse() * p
		if q.x >= box.position.x and q.x <= box.end.x and q.y >= box.position.y and q.y <= box.end.y and q.z >= box.position.z and q.z <= box.end.z:
			return true
	return false


## A node's box in its own space: a mesh's, or the size its metadata gives, centred on it.
static func _box_of(n: Node3D) -> AABB:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		return (n as MeshInstance3D).mesh.get_aabb()
	var size = n.get_meta("dry", null)
	if size is Vector3:
		return AABB(-(size as Vector3) * 0.5, size as Vector3)
	return AABB()


## How many there are now: the map's boxes and the scenes' nodes in the world (for the tests).
static func count() -> int:
	var k := _boxes.size()
	for n in _nodes:
		if is_instance_valid(n) and (n as Node).is_inside_tree():
			k += 1
	return k
