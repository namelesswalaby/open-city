extends Control
## The hands mark: a small word beside the health at the bottom left (main.vital's row) that says
## this machine's own player is in combat, and for a moment that the hands are free again. It is
## there only while it means something: in combat on foot, or just after putting the hands away;
## not in a vehicle, not dead, not with the rule base:hands_mode off. The mode itself is in
## core/player.gd ("Combat and free hands") and core/combat.gd.
##
## The settings are a data file, hud/hands.json in a mod. A later mod's file of the same name
## replaces an earlier one's:
##     { "combat": "FIGHT", "forced": "FIGHT (hit or chased)", "free": "HANDS FREE",
##       "combat_color": "#ff6b5e", "free_color": "#9fd8ff", "free_for": 2.0 }
##   combat, forced, free   the words: chosen combat, combat the game forced, hands just put away
##   free_for               seconds the free word stays after putting the hands away
##
## For script mods, through get_tree().current_scene.hands_view:
##     hands_view.showing    the word on the screen now, "" for none

const DEFAULTS := {"combat": "FIGHT", "forced": "FIGHT (hit or chased)", "free": "HANDS FREE",
	"combat_color": "#ff6b5e", "free_color": "#9fd8ff", "free_for": 2.0}
const Ui := preload("res://core/ui.gd")

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var showing := ""
var word: Label
var _was := -1                     # the mode last seen: 0 free, 1 combat, 2 forced; -1 not yet
var _free_left := 0.0


func setup(m: Node) -> void:
	main = m
	name = "HandsView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "hands":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	word = Ui.label("", Ui.SMALL, Ui.TEXT)
	word.name = "HandsWord"
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.vitals.add_child(word)
	word.hide()


func _process(delta: float) -> void:
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	var combat = main.get("combat") if main else null
	var now := -1
	if me != null and combat != null and combat.hands_on() and not me.dead and me.vehicle == null and not me.in_car:
		now = (2 if combat.forced_of(int(me.peer_id)) else 1) if me.armed() else 0
	if now == 0 and _was > 0:
		_free_left = float(conf["free_for"])
	_was = now
	_free_left = maxf(0.0, _free_left - delta)
	var text := ""
	var colour := str(conf["combat_color"])
	if now == 1:
		text = str(conf["combat"])
	elif now == 2:
		text = str(conf["forced"])
	elif now == 0 and _free_left > 0.0:
		text = str(conf["free"])
		colour = str(conf["free_color"])
	if text != showing:
		showing = text
		word.text = text
		word.add_theme_color_override("font_color", Color.from_string(colour, Color.WHITE))
	word.visible = text != ""
