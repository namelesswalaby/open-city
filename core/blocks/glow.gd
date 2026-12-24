extends Node3D
## In a block scene: a piece whose model's surfaces of the named roles glow (a lit sign's
## tubes). Put the model inside a Node3D with this script and name its roles here:
## { "neon": Color(1, 0.23, 0.36) }. The role is the material's name in the model (art/,
## the role a Blender script gives it). The glow is on day and night, as a sign's is; the
## night makes it stand out. (The motel's sign is the first: mods/base/blocks/motel.tscn.)

const Look := preload("res://core/look.gd")

## Role -> the colour its surfaces glow.
@export var roles: Dictionary = {}
## How bright the glow is (Look's glow_power).
@export var power := 3.0

static var _mats := {}       # [colour, power] -> the one material every sign of it wears
var lit := 0                 # how many surfaces were lit (the checks read it)


func _ready() -> void:
	lit = light()


## Lights every surface of a named role under this node; returns how many.
func light() -> int:
	var n := 0
	for mi: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var src: Material = mi.mesh.surface_get_material(i)
			var role := str(src.resource_name) if src else ""
			if roles.has(role):
				var key := [roles[role], power]
				if not _mats.has(key):
					_mats[key] = Look.mat(roles[role], {"rough": 0.4, "glow": roles[role], "glow_power": power})
				mi.set_surface_override_material(i, _mats[key])
				n += 1
	return n
