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
## Where the harm came from is known for shots and blows (where they were fired from) and
## for cars (where the car is). Bleeding, and harm a script does without saying where from,
## show on all four edges alike.
##
## For script mods, through get_tree().current_scene.hurt_view (this machine's player only):
##     hurt_view.strength          how strong the flash is right now, 0..1
##     hurt_view.last              the last hurt felt: {amount, from, known, quiet, side, edges, at}
##                                 side: x right, y in front (as the camera faces), or zero
##                                 edges: left, right, top (in front), bottom (behind), 0..1 each
##     hurt_view.felt(amount, from, known, quiet)    show one without anyone being hurt
## Event (on the hurt player's machine): hurt_felt {amount, from, known, quiet, side}.
## A script on the host can make harm come from somewhere:  combat.damage(player, 10, 0, {"from": pos})

const DEFAULTS := {"color": "#c81e14", "seconds": 0.55, "full_at": 30.0, "least": 0.5, "most": 0.7, "depth": 0.2,
	"around": 0.25, "sound": "sounds/hurt.wav", "sound_gain_db": -6.0, "sound_gap": 0.12, "bleed": 0.5}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var conf_dir := ""                 # the folder of the mod the settings came from (the sound is looked for there)
var strength := 0.0                # how strong the flash is now, 0..1
var edges := [0.0, 0.0, 0.0, 0.0]  # left, right, top (in front), bottom (behind): each edge's share, before fading
var last: Dictionary = {}          # the last hurt felt on this machine
var stats := {"felt": 0, "quiet": 0, "sounds": 0}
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
	_voice.bus = "Effects"
	add_child(_voice)
	set_process(false)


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
	if not quiet and now - _last_sound >= int(float(conf["sound_gap"]) * 1000.0):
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
	set_process(true)
	queue_redraw()


func _process(delta: float) -> void:
	strength = maxf(0.0, strength - delta / maxf(0.05, float(conf["seconds"])))
	if strength <= 0.0:
		edges = [0.0, 0.0, 0.0, 0.0]
		set_process(false)
	queue_redraw()


func _draw() -> void:
	if strength <= 0.0:
		return
	var w := size.x
	var h := size.y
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
