extends Node
## Debug overlay 5 (core/debug_menu.gd): a view distance multiplier, live, on this machine only:
## how far real blocks are built (city.set_view_distance) and where the haze closes (haze.set_view),
## as the rule "View distance" (base:view_distance) times the slider, from 0.25 to 3. Turned off,
## the rule's own distance comes back. The rule changing meanwhile keeps the multiplier.

const TITLE := "View distance multiplier (this machine)"
const ORDER := 50
const LEAST := 0.25
const MOST := 3.0
const RULE := "base:view_distance"

var main: Node
var times := 1.0
var _readout: Label


func start(m: Node) -> void:
	main = m
	Rules.changed.connect(_on_rule)


func _exit_tree() -> void:
	times = 1.0
	_apply_view()


func _on_rule(id: String, _value) -> void:
	if id == RULE:
		_apply_view.call_deferred()      # (after main has applied the rule's own)


func set_times(t: float) -> void:
	times = clampf(t, LEAST, MOST)
	_apply_view()


func metres() -> float:
	return maxf(float(Rules.get_value(RULE, 800.0)), 160.0) * times


func _apply_view() -> void:
	if main == null:
		return
	var far := metres()
	if main.get("city"):
		main.city.set_view_distance(far)
	if main.get("haze"):
		main.haze.set_view(far)
	if _readout and is_instance_valid(_readout):
		_readout.text = "x%.2f: %d m" % [times, roundi(far)]


func panel() -> Control:
	var row := HBoxContainer.new()
	var s := HSlider.new()
	s.min_value = LEAST
	s.max_value = MOST
	s.step = 0.05
	s.value = times
	s.custom_minimum_size.x = 180
	s.value_changed.connect(set_times)
	row.add_child(s)
	_readout = Label.new()
	_readout.text = "x%.2f: %d m" % [times, roundi(metres())]
	row.add_child(_readout)
	return row


func report() -> Dictionary:
	var city = main.get("city")
	return {"times": times, "metres": metres(), "built_within": float(city.shell_within) if city else 0.0}
