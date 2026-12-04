extends Control
## The stamina bar: shown for this machine's own player while they are not fresh, just
## above where the breath bar goes. Stamina itself is in core/player.gd.
##
## The settings are a data file, hud/stamina.json in a mod. A later mod's file of the same
## name replaces an earlier one's:
##     { "bar": "#ffd866", "bar_low": "#ff8a3d", "low_at": 0.25, "bar_back": "#00000080", "bar_size": [150, 8] }
##   bar, bar_low  the bar's colour, and its colour once no more than "low_at" (0..1) is left or the player is spent
##   bar_back      what is behind it          bar_size   its width and height in pixels
##
## For script mods, through get_tree().current_scene.stamina_view:
##     stamina_view.shown    what the bar shows, 0..1          stamina_view.spent   drawn in the low colour

const DEFAULTS := {"bar": "#ffd866", "bar_low": "#ff8a3d", "low_at": 0.25, "bar_back": "#00000080", "bar_size": [150, 8]}

var main: Node
var conf: Dictionary = DEFAULTS.duplicate()
var shown := 1.0
var spent := false


func setup(m: Node) -> void:
	main = m
	name = "StaminaView"
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "stamina":
			conf = DEFAULTS.duplicate()
			conf.merge(found[id], true)
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(self)
	main.hud.move_child(self, 0)       # under the words on the screen


func _process(_delta: float) -> void:
	var me: Node = main.local_player() if main and main.get("in_game") == true else null
	var left: float = float(me.stamina) if me != null else 1.0
	var low: bool = me != null and (bool(me.winded) or left <= float(conf["low_at"]))
	if not is_equal_approx(left, shown) or low != spent:
		shown = left
		spent = low
		queue_redraw()


func _draw() -> void:
	if shown >= 0.999:
		return
	var bar: Array = conf["bar_size"]
	var w := float(bar[0])
	var h := float(bar[1])
	var at := Vector2(size.x - 14.0 - w, size.y - 84.0 - h - 8.0)
	draw_rect(Rect2(at - Vector2(2, 2), Vector2(w + 4, h + 4)), Color.from_string(str(conf["bar_back"]), Color(0, 0, 0, 0.5)))
	draw_rect(Rect2(at, Vector2(w * clampf(shown, 0.0, 1.0), h)), Color.from_string(str(conf["bar_low" if spent else "bar"]), Color.WHITE))
