extends RefCounted
## What comes round every week: a fair, a market, a festival. Each is a file in a mod's events/ folder
## (mods/base/events/README.md), with the day and hour it opens and closes by the game's calendar.
## The HOST decides (mods/base/scripts/events.gd) and shares it, so a guest, one who joins in the middle
## of it too, has the same: Net.shared["events"] = {"on": {event id: true}, "held": {piece key: true}}.
## "held": a piece of the scenery (core/blocks/event.gd) that waits, because somebody is in its way.
##
## In a script:   Events.on("base:tolvermill_festival")

const Calendar := preload("res://core/calendar.gd")
const KEY := "events"
const FOLDER := "events"


## Every event of every mod, id -> its file.
static func all() -> Dictionary:
	return Mods.data(FOLDER)


## Is it on now? (Any machine: what the host has shared.)
static func on(id: String) -> bool:
	return (_shared().get("on", {}) as Dictionary).has(id)


## Is this piece waiting for somebody to get out of its way?
static func held(key: String) -> bool:
	return (_shared().get("held", {}) as Dictionary).has(key)


static func _shared() -> Dictionary:
	var s = Net.shared.get(KEY, {})
	return s if s is Dictionary else {}


## Is an event's file open on this day of the world at this hour? "from" and "to" are [day, hour];
## a "to" earlier in the week than its "from" runs over the weekend.
static func due(def: Dictionary, day: int, hour: float) -> bool:
	var a := _in_week(def.get("from"))
	var b := _in_week(def.get("to"))
	if a < 0.0 or b < 0.0:
		return false
	var now := Calendar.weekday(day) * 24.0 + hour
	return (now >= a and now < b) if a <= b else (now >= a or now < b)


## Hours since Sunday 00:00 of [day, hour]; -1 if it does not say one.
static func _in_week(at: Variant) -> float:
	if not at is Array or (at as Array).size() < 2:
		return -1.0
	var d := Calendar.day_named(str(at[0]))
	return -1.0 if d < 0 else d * 24.0 + float(at[1])


## Does an entry of a mod's file hold now? Its "days" (a list of day names), its "event" (one that is on)
## and its "not_event" (one that is not); what it leaves out holds always.
static func holds(entry: Dictionary, day: int) -> bool:
	if entry.has("days"):
		var today := Calendar.weekday(day)
		if not (entry["days"] as Array).any(func(d): return Calendar.day_named(str(d)) == today):
			return false
	if entry.has("event") and not on(str(entry["event"])):
		return false
	return not (entry.has("not_event") and on(str(entry["not_event"])))
