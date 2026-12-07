extends RefCounted
## The quarry's moving parts posed by hand for a picture (the PC's item 73): tools/quarry_pit.gd and
## tools/quarry_works.gd, with their shots flag, take a view of the crane and the crusher with the
## parts at rest and again moved, so a look at a pivot is judged without waiting on the drive.
## The drive (core/blocks/quarry_drive.gd) is stopped first; each part's rest is the one the drive
## keeps ("drive_rest"), else where the scene stands it.

const MOVED := {          # how far "moved" puts each part, by the drive's own axis for it
	"quarry_jib": 30.0,          # degrees about its own up
	"quarry_hook": 3.0,          # metres down its own up axis
	"quarry_jaw": 4.0,           # degrees about its own x (the drive's swing)
	"quarry_flywheel": 90.0,     # degrees about its own x
	"quarry_roller": 90.0,
	"quarry_belt": 0.5,          # the uv offset
}


static func pose(tree: SceneTree, root: Node, moved: bool) -> int:
	for d in tree.get_nodes_in_group("quarry_drives"):
		(d as Node).process_mode = Node.PROCESS_MODE_DISABLED
	var n := 0
	for node in root.find_children("quarry_*", "Node3D", true, false):
		var key := ""
		for k: String in MOVED:
			if String(node.name) == k or String(node.name).begins_with(k + "_"):
				key = k
		if key == "":
			continue
		var p := node as Node3D
		if not p.has_meta("drive_rest"):
			p.set_meta("drive_rest", p.transform)
		var rest: Transform3D = p.get_meta("drive_rest")
		var f: float = MOVED[key] if moved else 0.0
		match key:
			"quarry_jib":
				p.transform = Transform3D(rest.basis * Basis(Vector3.UP, deg_to_rad(f)), rest.origin)
			"quarry_hook":
				p.transform = Transform3D(rest.basis, rest.origin - rest.basis.y.normalized() * f)
			"quarry_belt":
				for m in p.find_children("*", "MeshInstance3D", true, false):
					var mi := m as MeshInstance3D
					if mi.material_override is BaseMaterial3D:
						mi.material_override = mi.material_override.duplicate()
						(mi.material_override as BaseMaterial3D).uv1_offset.x = f
			_:
				p.transform = Transform3D(rest.basis * Basis(Vector3.RIGHT, deg_to_rad(f)), rest.origin)
		n += 1
	return n
