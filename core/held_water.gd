extends RefCounted
## Water held above the map's own, by a piece of a block scene (P43, the pool behind the mill's
## dam): a MeshInstance3D given the metadata "water_level" in the editor is a sheet of water. Where
## its mesh's box covers a point, seen from above, the water stands at the top of that box in the
## world, if that is higher than the map's water there (the sea's level or a "waters" entry).
## The ground decides as everywhere: where it is above the sheet, that is dry land.
## core/block_scene.gd hands each such node to hold() as the block is built; a node that has left
## the tree or been freed counts for nothing (and is dropped). square.gd water_at() asks level_at(),
## so swimming, boats, the drowning and the camera under water all read it, on host and guest alike.
## (The number in the metadata is for the reader of the scene: the sheet's own height is what counts.)

static var _held: Array = []       # the sheets: MeshInstance3D, each with "water_level"
static var off := false            # (tools/boat_dam.gd --boatdam-break: no sheet holds anything)


static func hold(node: MeshInstance3D) -> void:
	if node != null and not _held.has(node):
		_held.append(node)


## The water's level at (x, z): `base`, or a held sheet's, whichever is higher.
static func level_at(x: float, z: float, base: float) -> float:
	if _held.is_empty() or off:
		return base
	var top := base
	var i := 0
	while i < _held.size():
		var n = _held[i]
		if not is_instance_valid(n):
			_held.remove_at(i)
			continue
		i += 1
		if not (n as Node).is_inside_tree() or (n as MeshInstance3D).mesh == null:
			continue
		var box: AABB = (n as MeshInstance3D).mesh.get_aabb()
		var xf: Transform3D = (n as Node3D).global_transform
		var point := Vector3(x,xf.origin.y,z)
		var margin := 0.0
		if n.has_meta("sloped_water"):
			# Intersect a vertical line with the drawn plane, then test its
			# footprint. A horizontal sample would shorten the inclined end.
			var normal := xf.basis.y
			if absf(normal.y)<.001:
				continue
			point.y -= normal.dot(point-xf.origin)/normal.y
			margin = .003  # shared seam at kilometre-scale world coordinates
		var p: Vector3 = xf.affine_inverse() * point
		if p.x < box.position.x-margin or p.x > box.end.x+margin or p.z < box.position.z-margin or p.z > box.end.z+margin:
			continue
		top = maxf(top, (xf * Vector3(p.x, box.end.y, p.z)).y)
	return top


## How many sheets stand in the world now (for the tests).
static func count() -> int:
	var k := 0
	for n in _held:
		if is_instance_valid(n) and (n as Node).is_inside_tree():
			k += 1
	return k
