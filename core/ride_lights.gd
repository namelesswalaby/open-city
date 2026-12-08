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
## At night (item 217; walaby, playing, 2026-12-07: "it should turn off the interior light or turn the
## interior lights dim at nighttime") a car out in the open dims to the car file's "night" ({"energy",
## "glow_power", "color", "glow_color"}: a warm low light), and while it stands (at a station: every stop
## is one) comes up to the night's "station" ({"energy", "glow_power"}), so the doors open on a lit car.
## Under the land, and by day, it is lit in full. It eases from one to the next over EASE seconds.
## Made by core/trains.gd's _make_car; checked by tools/ride_check.gd (--ridecheck).

const Lines := preload("res://core/lines.gd")
const Look := preload("res://core/look.gd")
const Daylight := preload("res://core/daylight.gd")
const STEP := 0.25                  # how often it asks whether it is under the land (s)
const EASE := 1.5                   # seconds to go from one light to the next
const STANDING := 0.5               # m/s: slower than this, the car stands (at a station)

static var break_lights := false    # tools/ride_check.gd's made fault: no glow and no lights
static var break_under := false     # ... and the car never put on UNDER_LAYER
static var break_night := false     # ... and it never dims at night
static var night_test := -1         # tools/ride_check.gd: -1 follows the street lamps, 0 day, 1 night
static var standing_test := -1      # tools/ride_look.gd: -1 from how it moves, 0 running, 1 standing

var meshes: Array = []              # the model's MeshInstance3Ds (the layer is set on these)
var lights: Array = []
var glows: Array = []               # [material, its full glow colour] for each glowing surface (this car's own)
var under := false
var standing := false
var lines = null                    # core/lines.gd's object, when the map has lines
var full := {}                      # the full light: energy, glow_power, color, glow_color
var night := {}                     # the night's, in the open, running (empty: it never dims)
var station := {}                   # the night's while it stands
var now := {}                       # what it shows now (the checks read it)
var _in := 0.0
var _last := Vector3.INF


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
					over = over.duplicate()        # (its own, so one car can dim while another stands lit)
					mi.set_surface_override_material(i, over)
					var c := Color.from_string(str(roles[role]), Color.WHITE)
					Look.glow(over, true, c, power)
					me.glows.append([over, c])
	var l = il.get("light")
	var lc := Color.WHITE
	var le := 0.0
	if l is Dictionary:
		lc = Color.from_string(str(l.get("color", "#fff1d8")), Color.WHITE)
		le = float(l.get("energy", 1.0))
		var n := maxi(0, int(l.get("count", 2)))
		var length := float(car.get("length", 19.5))
		var y := float(car.get("floor", 1.0)) + float(l.get("height", 2.0))
		for k in n:
			var o := OmniLight3D.new()
			o.position = Vector3(0.0, y, length * ((k + 0.5) / n - 0.5))
			o.light_color = lc
			o.light_energy = le
			o.omni_range = float(l.get("range", 6.0))
			o.omni_attenuation = float(l.get("attenuation", 1.0))
			o.shadow_enabled = false
			o.distance_fade_enabled = true          # (as a car's cabin light: only the near ones cost)
			o.distance_fade_begin = float(l.get("fade_from", 80.0))
			o.distance_fade_length = 20.0
			me.add_child(o)
			me.lights.append(o)
	var gc: Color = me.glows[0][1] if not me.glows.is_empty() else lc
	me.full = {"energy": le, "glow_power": power, "color": lc, "glow_color": gc}
	var nt = il.get("night")
	if nt is Dictionary and not break_night:
		var ncol := Color.from_string(str(nt.get("color", "")), lc)
		var ngc := Color.from_string(str(nt.get("glow_color", "")), gc)
		me.night = {"energy": float(nt.get("energy", le)), "glow_power": float(nt.get("glow_power", power)), "color": ncol, "glow_color": ngc}
		var st = nt.get("station")
		if not st is Dictionary:
			st = {}
		me.station = {"energy": float(st.get("energy", le)), "glow_power": float(st.get("glow_power", power)), "color": ncol, "glow_color": ngc}
	me.now = me.full.duplicate()
	return me


## The light the car should show: in full by day and under the land; at night, the station's while
## it stands, the night's while it runs.
func target() -> Dictionary:
	var dark := Daylight.lamps if night_test < 0 else night_test == 1
	if night.is_empty() or not dark or under:
		return full
	return station if standing else night


func _show(to: Dictionary, k: float) -> void:
	if now.is_empty() or to.is_empty():
		return
	for key in ["energy", "glow_power"]:
		now[key] = lerpf(float(now[key]), float(to[key]), k)
	for key in ["color", "glow_color"]:
		now[key] = (now[key] as Color).lerp(to[key], k)
	for o in lights:
		if is_instance_valid(o):
			(o as OmniLight3D).light_energy = maxf(0.001, float(now["energy"]))
			(o as OmniLight3D).light_color = now["color"]
	for g in glows:
		Look.glow(g[0], true, now["glow_color"], maxf(0.001, float(now["glow_power"])))


func _physics_process(delta: float) -> void:
	_in -= delta
	if _in > 0.0:
		return
	_in = STEP
	var p := global_position
	standing = _last != Vector3.INF and p.distance_to(_last) < STANDING * STEP if standing_test < 0 else standing_test == 1
	_last = p
	var is_under := false
	if lines != null and not break_under:
		is_under = not lines.under_at(global_position + Vector3.UP * 1.5).is_empty()
	if is_under != under:
		under = is_under
		for mi in meshes:
			if is_instance_valid(mi):
				(mi as VisualInstance3D).layers = Lines.UNDER_LAYER if under else 1
	_show(target(), minf(1.0, STEP / EASE))
