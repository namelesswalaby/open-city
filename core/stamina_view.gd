extends Control
## The stamina bar: shown for this machine's own player while they are not fresh, beside
## the health at the bottom left of the screen (main.vital). Stamina itself is in core/player.gd.
##
## The settings are a data file, hud/stamina.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "bar": "#ffd866", "bar_low": "#ff8a3d", "low_at": 0.25, "bar_back": "#ffffff24", "bar_size": [80, 8] }
##   bar, bar_low  the bar's colour, and its colour once no more than "low_at" (0..1) is left or the player is spent
##   bar_back      what is behind it          bar_size   its width and height in pixels
##
## For script mods, through get_tree().current_scene.stamina_view:
##     stamina_view.shown    what the bar shows, 0..1          stamina_view.spent   drawn in the low colour

const DEFAULTS := {"bar": "#ffd866", "bar_low": "#ff8a3d", "low_at": 0.25, "bar_back": "#ffffff24", "bar_size": [80, 8]}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var shown := 1.0
var spent := false
var bar: Control                   # the bar itself (a Ui.Bar); its parent holds it and its name


func setup(m: Node) -> void:
	main = m
	name = "StaminaView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "stamina":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	var size_of: Array = conf["bar_size"]
	bar = main.vital("STAMINA", float(size_of[0]), float(size_of[1]), Color.from_string(str(conf["bar"]), Color.WHITE))
	bar.back = Color.from_string(str(conf["bar_back"]), bar.back)
	bar.get_parent().hide()


func _process(_delta: float) -> void:
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	var left: float = float(me.stamina) if me != null else 1.0
	var low: bool = me != null and (bool(me.winded) or left <= float(conf["low_at"]))
	if not is_equal_approx(left, shown) or low != spent:
		shown = left
		spent = low
		bar.value = shown
		bar.colour = Color.from_string(str(conf["bar_low" if spent else "bar"]), Color.WHITE)
	bar.get_parent().visible = shown < 0.999
