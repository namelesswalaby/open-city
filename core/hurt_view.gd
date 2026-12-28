extends Control
## What being hurt is like for the player who is hurt: a red flash at the edges of the
## screen, strongest on the side the harm came from, and a short sound. Only the hurt
## player's own machine shows it; the host tells that machine (see core/combat.gd).
##
## The settings are a data file, hud/hurt.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "color": "#c81e14", "seconds": 0.55, "full_at": 30, "least": 0.5, "most": 0.7,
##       "depth": 0.2, "around": 0.25, "sound": "sounds/hurt.wav", "sound_gain_db": -6,
##       "sound_gap": 0.12, "bleed": 0.5 }
##   color      the colour of the flash           seconds   how long it takes to fade
##   full_at    health lost in one go that gives the strongest flash; less gives a weaker one,
##              but never weaker than "least" (0..1)
##   most       how solid the flash is at its strongest, right at the edge (0..1)
##   depth      how far in from each edge it reaches, as a share of the screen's shorter side
##   around     how much of it shows on the sides the harm did NOT come from (0..1)
##   sound      an audio file in the same mod (.wav, .ogg or .mp3), played flat (not placed in
##              the world) on the hurt player's machine. Swap the file to change it. "" = none.
##   sound_gap  the least time between two plays, in seconds
##   bleed      how strong the pulse from bleeding is next to a blow (it has no sound)
##
## Low health (there is no health bar in the base game, hud/health.json): below "low_below" of
## full health the edges stay red and the picture loses some colour, more the lower it goes,
## easing in and out as health falls and comes back (rules/health_regen.json):
##     { "low_below": 0.5, "low_color": "#a0100a", "low_most": 0.55, "low_depth": 0.3,
##       "low_grey": 0.35, "low_ease": 1.5, "low_sound": "sounds/heartbeat.wav",
##       "low_sound_gain_db": -8, "low_beat_slow": 1.1, "low_beat_fast": 0.55 }
##   low_below  the share of full health (0..1) under which it shows; 0 = never
##   low_most   how solid the red edges are at no health left       low_depth  how far in they reach
##   low_grey   how much colour is taken out at no health left (0..1)
##   low_ease   how fast it follows health, in strength a second (it moves from 0 to 1 in 1/low_ease s)
##   low_sound  a heartbeat, played flat each low_beat_slow s just under low_below, quickening to
##              each low_beat_fast s near death, louder as it grows. Swap the file; "" = none.
##
## Where the harm came from is known for shots and blows (where they were fired from) and
## for cars (where the car is). Bleeding, and harm a script does without saying where from,
## show on all four edges alike.
##
## For script mods, through get_tree().current_scene.hurt_view (this machine's player only):
##     hurt_view.strength          how strong the flash is right now, 0..1
##     hurt_view.low               how strong the low-health state is right now, 0..1
##     hurt_view.last              the last hurt felt: {amount, from, known, quiet, side, edges, at}
##                                 side: x right, y in front (as the camera faces), or zero
##                                 edges: left, right, top (in front), bottom (behind), 0..1 each
##     hurt_view.felt(amount, from, known, quiet)    show one without anyone being hurt
## Event (on the hurt player's machine): hurt_felt {amount, from, known, quiet, side}.
## A script on the host can make harm come from somewhere:  combat.damage(player, 10, 0, {"from": pos})

const DEFAULTS := {"color": "#c81e14", "seconds": 0.55, "full_at": 30.0, "least": 0.5, "most": 0.7, "depth": 0.2,
	"around": 0.25, "sound": "sounds/hurt.wav", "sound_gain_db": -6.0, "sound_gap": 0.12, "bleed": 0.5,
	"low_below": 0.5, "low_color": "#a0100a", "low_most": 0.55, "low_depth": 0.3, "low_grey": 0.35, "low_ease": 1.5,
	"low_sound": "sounds/heartbeat.wav", "low_sound_gain_db": -8.0, "low_beat_slow": 1.1, "low_beat_fast": 0.55}

const GREY_SHADER := "shader_type canvas_item;\nuniform sampler2D screen : hint_screen_texture, filter_linear;\nuniform float amount = 0.0;\nvoid fragment() {\n\tvec3 c = texture(screen, SCREEN_UV).rgb;\n\tfloat g = dot(c, vec3(0.299, 0.587, 0.114));\n\tCOLOR = vec4(mix(c, vec3(g), amount), 1.0);\n}\n"

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var conf_dir := ""                 # the folder of the mod the settings came from (the sound is looked for there)
var strength := 0.0                # how strong the flash is now, 0..1
var edges := [0.0, 0.0, 0.0, 0.0]  # left, right, top (in front), bottom (behind): each edge's share, before fading
var last: Dictionary = {}          # the last hurt felt on this machine
var stats := {"felt": 0, "quiet": 0, "sounds": 0, "beats": 0}
var low := 0.0                     # how strong the low-health state is now, 0..1 (eases toward low_target)
var low_target := 0.0              # what this machine's player's health asks for, 0..1
var _grey: ColorRect               # takes colour out of the picture when health is low
var _beat: AudioStreamPlayer
var _next_beat := 0.0
var hushed := false              # set only for final shutdown
var _voice: AudioStreamPlayer
var _last_sound := -100000


func setup(m: Node) -> void:
	main = m
	name = "HurtView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "hurt":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
			conf_dir = Mods.dir_of(str(id).get_slice(":", 0))
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	main.hud.move_child(self, 0)       # under the words on the screen, so they stay readable
	_voice = AudioStreamPlayer.new()
	_voice.volume_db = float(conf["sound_gain_db"])
	_voice.bus = "Foley"
	add_child(_voice)
	_beat = AudioStreamPlayer.new()
	_beat.bus = "Foley"
	add_child(_beat)
	_grey = ColorRect.new()
	_grey.name = "LowGrey"
	_grey.set_anchors_preset(Control.PRESET_FULL_RECT)
	_grey.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = GREY_SHADER
	mat.shader = sh
	_grey.material = mat
	_grey.visible = false
	add_child(_grey)
	_grey.show_behind_parent = true       # (under the red edges this draws)


## How hurt this machine's player is, as the low-health state wants it: 0 at or above
## low_below of full health, rising to 1 at none. 0 when dead or with no player here.
func low_wanted() -> float:
	var below := float(conf["low_below"])
	var me: Node = main.local_player() if main != null else null
	if me == null or below <= 0.0 or main.combat == null:
		return 0.0
	var full: float = main.combat.max_health()
	var hp: float = main.combat.health_of(me.peer_id)
	if hp <= 0.0 or full <= 0.0:
		return 0.0
	return clampf((below - hp / full) / below, 0.0, 1.0)


## Move the low-health state toward what health asks for, by `delta` seconds (called each
## frame; a test can call it with its own steps).
func ease_low(delta: float) -> void:
	low_target = low_wanted()
	var step := float(conf["low_ease"]) * delta
	low = move_toward(low, low_target, step if step > 0.0 else 1.0)
	var grey := low * float(conf["low_grey"])
	_grey.visible = grey > 0.003
	(_grey.material as ShaderMaterial).set_shader_parameter("amount", grey)
	if low > 0.01 and str(conf["low_sound"]) != "":
		_next_beat -= delta
		if _next_beat <= 0.0:
			_next_beat = lerpf(float(conf["low_beat_slow"]), float(conf["low_beat_fast"]), low)
			var stream: AudioStream = Mods.sound(conf_dir.path_join(str(conf["low_sound"])))
			if stream != null:
				stats["beats"] += 1
				if DisplayServer.get_name() != "headless":
					_beat.stream = stream
					_beat.volume_db = float(conf["low_sound_gain_db"]) + linear_to_db(clampf(0.35 + 0.65 * low, 0.01, 1.0))
					_beat.play()
	else:
		_next_beat = 0.0


## Which way something is from this machine's player, as the camera faces: x to the right,
## y in front. Zero if it is on top of them, or there is no player here.
func side_of(from: Vector3) -> Vector2:
	var me: Node3D = main.local_player()
	if me == null:
		return Vector2.ZERO
	var cam := get_viewport().get_camera_3d()
	var facing: Basis = cam.global_basis if cam != null else me.global_basis
	var local := facing.inverse() * (from - me.global_position)
	var flat := Vector2(local.x, -local.z)
	return flat.normalized() if flat.length() > 0.2 else Vector2.ZERO


## Show a hurt on this machine. `from` only counts when `known`; `quiet` is bleeding (a
## soft pulse, no sound).
func felt(amount: float, from: Vector3 = Vector3.ZERO, known: bool = false, quiet: bool = false) -> void:
	var power := clampf(amount / maxf(1.0, float(conf["full_at"])), float(conf["least"]), 1.0)
	if quiet:
		power *= float(conf["bleed"])
	var side := side_of(from) if known else Vector2.ZERO
	var share := [1.0, 1.0, 1.0, 1.0]
	if side != Vector2.ZERO:
		var around := clampf(float(conf["around"]), 0.0, 1.0)
		var toward := [maxf(0.0, -side.x), maxf(0.0, side.x), maxf(0.0, side.y), maxf(0.0, -side.y)]
		for i in 4:
			share[i] = around + (1.0 - around) * float(toward[i])
	else:
		share = [0.6, 0.6, 0.6, 0.6]
	# A second hurt before the first has faded keeps what is left of the first on each edge.
	for i in 4:
		edges[i] = minf(1.0, maxf(float(edges[i]) * strength * strength, float(share[i]) * power))
	strength = 1.0
	stats["felt"] += 1
	if quiet:
		stats["quiet"] += 1
	var now := Time.get_ticks_msec()
	var heard := false
	if not hushed and not quiet and now - _last_sound >= int(float(conf["sound_gap"]) * 1000.0):
		var stream: AudioStream = Mods.sound(conf_dir.path_join(str(conf["sound"]))) if str(conf["sound"]) != "" else null
		if stream != null:
			heard = true
			_last_sound = now
			stats["sounds"] += 1
			if DisplayServer.get_name() != "headless":
				_voice.stream = stream
				_voice.pitch_scale = randf_range(0.94, 1.06)
				_voice.play()
	last = {"amount": amount, "from": from, "known": known, "quiet": quiet, "side": side, "edges": edges.duplicate(), "at": now, "heard": heard}
	Hooks.emit("hurt_felt", {"amount": amount, "from": from, "known": known, "quiet": quiet, "side": side})
	queue_redraw()


func _process(delta: float) -> void:
	var was := strength + low
	if strength > 0.0:
		strength = maxf(0.0, strength - delta / maxf(0.05, float(conf["seconds"])))
		if strength <= 0.0:
			edges = [0.0, 0.0, 0.0, 0.0]
	ease_low(delta)
	if was > 0.0 or strength + low > 0.0:
		queue_redraw()


func _draw() -> void:
	var w := size.x
	var h := size.y
	if low > 0.004:
		var ld := float(conf["low_depth"]) * minf(w, h)
		var lc := Color(str(conf["low_color"]))
		var la := low * float(conf["low_most"])
		var lsolid := Color(lc, la)
		var lclear := Color(lc, 0.0)
		for q in [[Vector2(0, 0), Vector2(0, h), Vector2(ld, h), Vector2(ld, 0)],
				[Vector2(w, 0), Vector2(w, h), Vector2(w - ld, h), Vector2(w - ld, 0)],
				[Vector2(0, 0), Vector2(w, 0), Vector2(w, ld), Vector2(0, ld)],
				[Vector2(0, h), Vector2(w, h), Vector2(w, h - ld), Vector2(0, h - ld)]]:
			draw_polygon(PackedVector2Array(q), PackedColorArray([lsolid, lsolid, lclear, lclear]))
	if strength <= 0.0:
		return
	var d := float(conf["depth"]) * minf(w, h)
	var fade := strength * strength * float(conf["most"])        # quick at first, then lingering
	var base := Color(str(conf["color"]))
	var clear := Color(base, 0.0)
	var quads := [
		[Vector2(0, 0), Vector2(0, h), Vector2(d, h), Vector2(d, 0)],              # left
		[Vector2(w, 0), Vector2(w, h), Vector2(w - d, h), Vector2(w - d, 0)],      # right
		[Vector2(0, 0), Vector2(w, 0), Vector2(w, d), Vector2(0, d)],              # top
		[Vector2(0, h), Vector2(w, h), Vector2(w, h - d), Vector2(0, h - d)]]      # bottom
	for i in 4:
		var a := float(edges[i]) * fade
		if a <= 0.004:
			continue
		var solid := Color(base, a)
		draw_polygon(PackedVector2Array(quads[i]), PackedColorArray([solid, solid, clear, clear]))
