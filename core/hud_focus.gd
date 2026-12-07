extends Node
## Each part of the bottom row of the HUD shown only while it is relevant (walaby,
## 2026-12-07: "the weapon selector ... only viewable when relevant like the rest of the UI
## should be"). Every frame it decides, for this machine's own player:
##   the weapons    on foot, the weapons row; in a vehicle, nothing, unless the vehicle has
##                  a gun its driver fires (a file with "tank"), and then only that gun
##                  (core/combat.gd builds the row; this only says whether it is seen)
##   the crosshair  on foot, and in a vehicle with a gun; not at the wheel of anything else
##   the vitals     the panel of stamina, breath and the like only while one of them is up
##                  (each bar shows and hides itself: core/stamina_view.gd, core/water_view.gd)
##   the row        gone when both are, so the band above it in the stack along the bottom
##                  (main.vehicle_band: the flying instruments, the driving HUD) comes down
##                  to the edge; the band itself is gone when nothing in it is up
## Each fades in and out over the file's seconds rather than blinking.
##
## The settings are a data file, hud/focus.json in a mod (a later mod's replaces an earlier one's):
##     { "fade_in": 0.25, "fade_out": 0.15 }
##
## For script mods and tests, through get_tree().current_scene.hud_focus:
##     hud_focus.want      {"weapons": bool, "vitals": bool, "aim": bool}: what is relevant now
##     hud_focus.armed(v)  does vehicle v have a gun this machine's player fires?
## `-- --hudfocus-break` leaves the weapons row on in a vehicle (tools/hudfocus.gd must FAIL).

const DEFAULTS := {"fade_in": 0.25, "fade_out": 0.15}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var want := {"weapons": false, "vitals": false, "aim": true}
var _broken := false


func setup(m: Node) -> void:
	main = m
	name = "HudFocus"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "focus":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	_broken = "--hudfocus-break" in OS.get_cmdline_user_args()
	main.add_child(self)


## Does this vehicle have a gun this machine's player fires from the driver's seat?
func armed(car: Node) -> bool:
	if car == null or not is_instance_valid(car):
		return false
	var gun = car.get("tank")
	return gun is Dictionary and not (gun as Dictionary).is_empty() and int(car.get("driver_id")) == multiplayer.get_unique_id()


func _process(delta: float) -> void:
	if main == null or main.get("weapons_panel") == null:
		return
	var me: Node = main.local_player() if main.get("in_game") == true else null
	var car: Node = me.vehicle if me != null and is_instance_valid(me.vehicle) else null
	want["weapons"] = main.weapons_panel.get_child_count() > 0 and (car == null or armed(car) or _broken)
	var any := false
	for group in main.vitals.get_children():
		if (group as Control).visible:
			any = true
			break
	want["vitals"] = any
	want["aim"] = car == null or armed(car) or _broken
	if main.crosshair != null:
		_fade(main.crosshair, want["aim"], delta, "self_modulate")      # (core/player.gd colours its modulate while aiming)
	_fade(main.weapons_panel, want["weapons"], delta)
	_fade(main.vitals_panel, want["vitals"], delta)
	var band: Control = main.vehicle_band
	var band_on := false
	for part in band.get_children():
		if (part as Control).visible and not part.is_queued_for_deletion():
			band_on = true
			break
	if band.visible != band_on:
		band.visible = band_on
	var row: Control = main.weapons_panel.get_parent()
	var row_on: bool = main.weapons_panel.visible or main.vitals_panel.visible
	if row.visible != row_on:
		row.visible = row_on


## Fade a part towards shown or gone; it is hidden (takes no room) once gone.
func _fade(part: Control, on: bool, delta: float, prop: String = "modulate") -> void:
	var secs := float(conf["fade_in" if on else "fade_out"])
	var tint: Color = part.get(prop)
	var a: float = tint.a if part.visible else 0.0
	a = 1.0 if on and secs <= 0.0 else (0.0 if not on and secs <= 0.0 else move_toward(a, 1.0 if on else 0.0, delta / secs))
	tint.a = a
	part.set(prop, tint)
	var seen := a > 0.0
	if part.visible != seen:
		part.visible = seen
