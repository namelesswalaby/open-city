extends RefCounted
## A clock on the making of each car, person and thing (Main.spawn_entity), part by part: for tools/long_steps.gd, which turns it on.
## Off by default, and then it does nothing. A lap is the time since the lap before it, in microseconds.

static var on := false
static var made: Array = []      # [id, usec, {part: usec}] of what was made since the tool last looked
static var _what := ""
static var _from := 0
static var _t := 0
static var _parts := {}


static func open(what: String) -> void:
	if on:
		_what = what
		_from = Time.get_ticks_usec()
		_t = _from
		_parts = {}


static func lap(part: String) -> void:
	if _what != "":
		var now := Time.get_ticks_usec()
		_parts[part] = int(_parts.get(part, 0)) + now - _t
		_t = now


static func close() -> void:
	if _what != "":
		made.append([_what, Time.get_ticks_usec() - _from, _parts])
		_what = ""
