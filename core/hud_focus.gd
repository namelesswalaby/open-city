extends Node
## Each part of the bottom row of the HUD shown only while it is relevant (walaby,
## 2026-12-07: "the weapon selector ... only viewable when relevant like the rest of the UI
## should be"). Every frame it decides, for this machine's own player:
##   the weapons    on foot, the weapons row only in fight mode (player.armed(): the hands key,
##                  a weapon drawn, a blow or a shot taken, a chase; item 239, walaby,
##                  2026-12-07: "weapon selector persists, should only be visible when in
##                  combat mode"), and for "linger" seconds after the weapon is changed, then
##                  fading as fight mode ends; in a vehicle, nothing, unless the vehicle has
##                  a gun its driver fires (a file with "tank"), and then only that gun; in a
##                  menu (spawn, rules, map, options, bug report), nothing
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
##     { "fade_in": 0.25, "fade_out": 0.15, "linger": 1.5 }
##
## For script mods and tests, through get_tree().current_scene.hud_focus:
##     hud_focus.want      {"weapons": bool, "vitals": bool, "aim": bool}: what is relevant now
##     hud_focus.armed(v)  does vehicle v have a gun this machine's player fires?
##     hud_focus.fighting  is the row up for fight mode (or a weapon just changed) now?
## `-- --hudfocus-break` leaves the weapons row on in a vehicle (tools/hudfocus.gd must FAIL);
## `-- --hudfocus-break=fight` leaves it on, on foot, out of fight mode and in menus, as before
## item 239 (tools/hudfocus.gd must FAIL, host and guest).

const Ui := preload("res://core/ui.gd")
const DEFAULTS := {"fade_in": 0.25, "fade_out": 0.15, "linger": 1.5}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var want := {"weapons": false, "vitals": false, "aim": true}
var fighting := false
var _broken := false
var _broken_fight := false
var _weapon_seen := ""
var _hold := 0.0                # seconds the row stays up after the weapon is changed


func setup(m: Node) -> void:
	main = m
	name = "HudFocus"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "focus":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	_broken = "--hudfocus-break" in OS.get_cmdline_user_args()
	_broken_fight = "--hudfocus-break=fight" in OS.get_cmdline_user_args()
	main.add_child(self)


## Does this vehicle have a gun this machine's player fires from the driver's seat?
func armed(car: Node) -> bool:
	if car == null or not is_instance_valid(car):
		return false
	var gun = car.get("tank")
	return gun is Dictionary and not (gun as Dictionary).is_empty() and int(car.get("driver_id")) == multiplayer.get_unique_id()


var _full_weapons := 0.0


func _process(delta: float) -> void:
	if main == null or main.get("weapons_panel") == null:
		return
	var me: Node = main.local_player() if main.get("in_game") == true else null
	var car: Node = me.vehicle if me != null and is_instance_valid(me.vehicle) else null
	_hold = maxf(0.0, _hold - delta)
	if me != null and str(me.weapon) != _weapon_seen:
		if _weapon_seen != "" or str(me.weapon) != "":
			_hold = float(conf.get("linger", 1.5))
		_weapon_seen = str(me.weapon)
	fighting = me != null and (me.armed() or _hold > 0.0 or _broken_fight) and (not menu_open() or _broken_fight)
	want["weapons"] = main.weapons_panel.get_child_count() > 0 and ((car == null and fighting) or (car != null and (armed(car) or _broken)))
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
	var room: MarginContainer = main.bottom.get_parent()
	var available: float = main.hud.size.x - 2 * Ui.MARGIN
	var map: Control = main.map_view.mini if main.map_view != null else null
	var reserve := int(map.size.x) + Ui.MARGIN if map != null and map.visible else 0
	if main.combat != null and main.combat._weapon_row != null:
		var vit: float = main.vitals_panel.get_combined_minimum_size().x
		var wide: float = main.weapons_panel.get_combined_minimum_size().x
		var width := available - reserve - 24.0
		if not main.combat.tight and vit + wide > width:
			_full_weapons = wide
			main.combat.tight = true
			if me != null:
				main.combat.refresh_weapon_row(me)
		elif main.combat.tight and vit + _full_weapons <= width:
			main.combat.tight = false
			if me != null:
				main.combat.refresh_weapon_row(me)
	var row_on: bool = main.weapons_panel.visible or main.vitals_panel.visible
	if row.visible != row_on:
		row.visible = row_on
	# On narrow screens a full combat row or a long hint needs the width above the map.
	var above: bool = reserve > 0 and main.bottom.get_combined_minimum_size().x > available - reserve
	var left := 0 if above else reserve
	var foot := int(map.size.y) + Ui.MARGIN if above else 0
	if room.get_theme_constant("margin_left") != left:
		room.add_theme_constant_override("margin_left", left)
	if room.get_theme_constant("margin_bottom") != foot:
		room.add_theme_constant_override("margin_bottom", foot)


## Test (tools/hudfocus.gd, --hudfocus-host): a guest's verdict line, printed in the host's log.
@rpc("any_peer", "reliable")
func said(line: String) -> void:
	if multiplayer.is_server() and "--hudfocus-host" in OS.get_cmdline_user_args():
		print(line)


## Test: the host half, started with the fight fault, puts it on the guest too (so the sweep's
## --break of hudfocus_guest bites: its switches reach only the host).
@rpc("authority", "reliable")
func break_fight() -> void:
	_broken_fight = true


## Is one of the menus over the game open (the weapons row gives way to it)?
func menu_open() -> bool:
	for k in ["spawn_menu", "rules_panel", "options_panel"]:
		var c = main.get(k)
		if c is Control and (c as Control).visible:
			return true
	for k in ["map_view", "bug_report"]:
		var v = main.get(k)
		if v != null and is_instance_valid(v) and v.has_method("is_open") and v.is_open():
			return true
	return false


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
