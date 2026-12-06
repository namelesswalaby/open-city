extends StaticBody3D
## One street thing that can be broken: a length of wooden fence. Its kind's file says so:
##     "breaks": { "health": 45,         damage it takes (shots, blows, a blast) before it breaks
##                 "rammed": 4.0,        a car this fast (m/s) or faster drives through it
##                 "slows": 0.2,         and loses this share of its speed doing so
##                 "bits": "#8a6a44" }   the colour of the splinters it breaks into
## Drawn with the rest of its kind in one batch (core/city.gd, _stand_street_things); this
## body holds only its boxes. The host decides when it breaks (core/city.gd, break_thing);
## everyone is told, and a block built again later leaves it out.

var key := ""                 # "cx,cz,n": its cell and its place in city.street_things(cell)
var thing_id := ""
var health := 0.0
var body_size := Vector3.ONE  # (core/combat.gd aims a blast at its middle)
var city: Node


## Host: a shot, a blow or a blast (core/combat.gd, damage).
func hurt(amount: float, by: int, _info: Dictionary) -> void:
	if not multiplayer.is_server() or health <= 0.0:
		return
	health -= amount
	if health <= 0.0:
		city.break_thing(key, by)


## Host: a car has run into it going at `way` (its speed the step before). True if it went
## through, and then the car is to keep most of that speed (core/vehicle.gd, _on_touched).
func rammed(way: Vector3, by: int) -> bool:
	var spec: Dictionary = Mods.data("street").get(thing_id, {}).get("breaks", {})
	if not multiplayer.is_server() or health <= 0.0 or way.length() < float(spec.get("rammed", INF)):
		return false
	health = 0.0
	city.break_thing(key, by)
	return true
