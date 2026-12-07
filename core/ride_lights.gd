extends Node3D
## The look inside a train's car (pool P84, the PC's look pass; DEVLOG Windows 135). Pictures of the
## metro and the Quarry Branch from inside (tools/ride_look.gd) showed two faults:
##   - its ceiling lamps never lit: at night, and all the while in the tunnel, the inside was lit only by
##     the moon or the sky, a cold blue room, the lamp strips as dark as the ceiling;
##   - in the tunnel it was lit by the sun and the moon as if in the open (the box and its bays are on
##     core/lines.gd's UNDER_LAYER, which they leave out; the car was not), so at noon the car under the
##     town was a sunlit room with black windows.
## So the car file's "inside_lights" ({"roles": {role: colour}, "glow_power", "light": {"color",
## "energy", "range", "count", "height"}}) make those roles of the model glow, always (a metro car's
## lamps are never off), and stand "count" lights down the car's middle "height" over its floor; and
## while the car's middle is under the land (core/lines.gd, under_at), its meshes are put on
## UNDER_LAYER, so only the sky's fill and its own lamps and the tunnel's light it.
## Made by core/trains.gd's _make_car; checked by tools/ride_check.gd (--ridecheck).

const Lines := preload("res://core/lines.gd")
const Look := preload("res://core/look.gd")
const STEP := 0.25                  # how often it asks whether it is under the land (s)

static var break_lights := false    # tools/ride_check.gd's made fault: no glow and no lights
static var break_under := false     # ... and the car never put on UNDER_LAYER

var meshes: Array = []              # the model's MeshInstance3Ds (the layer is set on these)
var lights: Array = []
var under := false
var lines = null                    # core/lines.gd's object, when the map has lines
var _in := 0.0


## Dress a car: `model` its model (from the car file), `car` the car file's dictionary, `line_set`
## the map's lines (or null). Adds itself to `body`.
static func dress(body: Node3D, model: Node3D, car: Dictionary, line_set) -> Node3D:
	var me: Node3D = load("res://core/ride_lights.gd").new()
	me.name = "RideLights"
	me.lines = line_set
	body.add_child(me)
	if model == null:
		return me
	for mi: Node in model.find_children("*", "MeshInstance3D", true, false):
		me.meshes.append(mi)
	var il = car.get("inside_lights")
	if not il is Dictionary or break_lights:
		return me
	var roles = il.get("roles", {})
	var power := float(il.get("glow_power", 2.0))
	if roles is Dictionary:
		for mi: MeshInstance3D in me.meshes:
			if mi.mesh == null:
				continue
			for i in mi.mesh.get_surface_count():
				var src := mi.mesh.surface_get_material(i)
				var role := str(src.resource_name) if src else ""
				var over := mi.get_surface_override_material(i) as ShaderMaterial
				if roles.has(role) and over != null:
					Look.glow(over, true, Color.from_string(str(roles[role]), Color.WHITE), power)
	var l = il.get("light")
	if l is Dictionary:
		var n := maxi(0, int(l.get("count", 2)))
		var length := float(car.get("length", 19.5))
		var y := float(car.get("floor", 1.0)) + float(l.get("height", 2.0))
		for k in n:
			var o := OmniLight3D.new()
			o.position = Vector3(0.0, y, length * ((k + 0.5) / n - 0.5))
			o.light_color = Color.from_string(str(l.get("color", "#fff1d8")), Color.WHITE)
			o.light_energy = float(l.get("energy", 1.0))
			o.omni_range = float(l.get("range", 6.0))
			o.omni_attenuation = float(l.get("attenuation", 1.0))
			o.shadow_enabled = false
			o.distance_fade_enabled = true          # (as a car's cabin light: only the near ones cost)
			o.distance_fade_begin = float(l.get("fade_from", 80.0))
			o.distance_fade_length = 20.0
			me.add_child(o)
			me.lights.append(o)
	return me


func _physics_process(delta: float) -> void:
	_in -= delta
	if _in > 0.0:
		return
	_in = STEP
	var now := false
	if lines != null and not break_under:
		now = not lines.under_at(global_position + Vector3.UP * 1.5).is_empty()
	if now != under:
		under = now
		for mi in meshes:
			if is_instance_valid(mi):
				(mi as VisualInstance3D).layers = Lines.UNDER_LAYER if under else 1
