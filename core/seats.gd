extends Node
## Sitting, for a player (docs/objects.md, section 5; item 186, job 2 of the objects design). One
## node, "Seats" under main, the same path on every machine for its RPCs.
##
## The seats themselves are worked out by core/kinds.gd from the files (said by a thing or its kind,
## or found from a flat top). This node is the keeper: the shared table of who sits where,
## Net.shared["seats"] (seat name -> the sitter's peer id), and the host's checks.
##
## A seat's name is one string every machine turns into a place by itself (section 5, "A seat's name"):
##   s:<cx>,<cz>,<n>:<i>   seat i of street thing n of square (cx, cz) (city.street_things: known from
##                         the map alone, even for a square not built)
##   p:<entity>:<i>        seat i of a loose thing (an entity under main.entities), where it is now
##   t:<car>:<i>           seat i of a moving thing one walks in (a train's car, core/aboard.gd's
##                         "walkable", found by its name), its seats in its meta "seats" (item 205:
##                         core/trains.gd car_seats); the seat goes where the car goes
## Every machine draws each sitter at its seat's place worked out here, never at a place sent over.
##
## The player's own machine sits them at once (core/player.gd sit()) and asks the host
## (request_sit). The host checks (reach and pace with main.guest_may, the seat free, its thing there
## and upright, the asker on foot and alive), writes the table and shares it; refused, the asker
## stands up where they were. The host frees a seat when told (request_stand), and by itself when
## the sitter dies, leaves, gets into a vehicle, is no longer seated, or the thing is gone: a seat is
## never left taken by nobody. A late joiner gets the table with everything else Net shares.
##
## People sit too (objects job 4, item 188; section 5, "People sit too"): the table's value for a
## person is their entity's name (a String) where a player's is their peer id (an int). Who sits and
## when is the person's own (core/npc.gd, "sits"); the rule they keep is here (choose_for,
## person_leaves) with its numbers in "sitting" of the people's files (mods/base/people/sitting.json).
## A player who sits on a person's seat takes it: the person gets up.

const Kinds := preload("res://core/kinds.gd")
const Controls := preload("res://core/controls.gd")
const People := preload("res://core/people.gd")
const Figure := preload("res://core/figure.gd")
const Weather := preload("res://core/weather.gd")
const Aboard := preload("res://core/aboard.gd")
const LOOK_EVERY := 0.2              # seconds between the host's looks at who sits
const GRACE := 1.0                   # seconds after a seat is given before the sitter must be seen seated
const FACE := 55.0                   # degrees: a seat is offered only if the body faces it (as talking)
const UPRIGHT := 20.0                # degrees: a loose thing offers seats only this near upright
const STILL := 0.3                   # m/s: ...and this still
const LET_GO := 0.5                  # seconds a sat-on loose thing stays held after its last sitter leaves (their bodies, on the host a moment late for a guest, are clear of it by then)

var main: Node
var taken: Dictionary = {}           # host: seat name -> peer
var given_at: Dictionary = {}        # host: seat name -> msec it was given
var granted := 0                     # host: seats given (for the checks)
var refused := 0                     # host: asks refused (for the checks)
var grabs_refused := 0               # host: grabs of a sat-on loose thing refused (for the checks)
var knocked := 0                     # host: seats' things knocked loose by a car (for the checks)
var knock_speed := 0.0               # host: the speed of the last car that did it (for the checks)
var put_off_count := 0               # host: sitters stood up because their seat's thing was carried or moved
var people_sat := 0                  # host: seats given to people (for the checks)
var people_bumped := 0               # host: people stood up by a player taking their seat (for the checks)
var no_table := false               # tools/sit.gd --sit-break=table: no table kept (the check must FAIL)
## tools/sit.gd --sit-break=<what> (objects job 3; each must make its case FAIL): "shield" (a sitter is
## run over as if standing), "loose" (a car never knocks a seat's thing loose), "freeze" (a sat-on loose
## thing is not held still, and can be picked up), "ragdoll" (a sitter killed stays where the seat put
## them), "moved" (a seat's thing carried or moved leaves its sitter on it).
var breaks: Dictionary = {}
var _frozen: Dictionary = {}         # tests only (breaks "carry"): a car's name -> where it was first
var _held: Dictionary = {}          # host: a sat-on loose thing's name -> {"was": its freeze before, "at": where it was held}
var offered := ""                    # this machine: the seat the one prompt offers now, "" for none (set by core/offers.gd)
var _look_in := 0.0
var _published: Dictionary = {}
var _cells: Dictionary = {}          # square -> its street things (from the map: they never change)


func setup(m: Node) -> void:
	main = m
	# (the prompt is core/offers.gd's: one for every offer, objects job 5)


## The person's numbers ("sit" in movement/on_foot.json).
static func conf() -> Dictionary:
	var c := Kinds.sit_conf()
	for k in [["reach", 1.6], ["time", 0.35], ["pose", "sit"], ["drop", 0.82], ["hold", 0.15]]:
		if not c.has(k[0]):
			if c.is_read_only():
				c = c.duplicate()        # (sit_conf() is shared and read-only: a mod's file without these keys gets a copy)
			c[k[0]] = k[1]
	return c


# --- a seat's place, on every machine ---

## The seat's place in the world: origin at the middle of the seat's top, -Z the way the sitter
## looks (for a seat that says no way, the thing's own -Z). null when there is no such seat (the
## thing broken, gone, tipped over, or the name is nonsense).
func place(seat: String) -> Variant:
	# A room names its scene-tree group in the seat key. A lookup should
	# never have to build every cushion in an apartment complex.
	if seat.begins_with("fixed:room:"):
		var room := get_tree().get_first_node_in_group("seat_room_"+seat.get_slice(":",2))
		return room.seat_places.get(seat) if room!=null else null
	if seat.begins_with("fixed:"):
		for provider in get_tree().get_nodes_in_group("fixed_seats"):
			if provider.seat_places.has(seat):
				return provider.seat_places[seat]
		return null
	var first := seat.find(":")
	var last := seat.rfind(":")
	if first != 1 or last <= first + 1 or main == null:
		return null
	var mid := seat.substr(2, last - 2)
	var i := int(seat.substr(last + 1))
	var xf: Transform3D
	var rec: Dictionary
	if seat.begins_with("s:"):
		var p := mid.split(",")
		if p.size() != 3 or main.city == null:
			return null
		var k := Vector2i(int(p[0]), int(p[1]))
		var n := int(p[2])
		var things := _things(k)
		if n < 0 or n >= things.size() or main.city.broken_things.has("%d,%d,%d" % [k.x, k.y, n]):
			return null
		var t: Dictionary = things[n]
		rec = Kinds.of("street/" + str(t["id"]))
		xf = Transform3D(Basis(), main.city.origin(k)) * (t["xform"] as Transform3D)
	elif seat.begins_with("p:"):
		var e := main.entities.get_node_or_null(NodePath(mid)) as Node3D if main.entities != null and not mid.contains("/") else null
		if e == null or e.is_queued_for_deletion() or str(e.get("def_id")) == "" or not upright(e):
			return null
		rec = Kinds.of("props/" + str(e.get("def_id")))
		xf = e.global_transform.orthonormalized()
	elif seat.begins_with("t:"):
		var car := carrier(seat)
		if car == null:
			return null
		rec = {"seats": car.get_meta("seats", [])}
		xf = car.global_transform.orthonormalized()
		if breaks.has("carry"):          # (tools/train_seats.gd --trainseats-break=carry: the seat stays where the car first was; "player" must FAIL)
			xf = _frozen.get_or_add(car.name, xf)
	else:
		return null
	var seats: Array = rec.get("seats", [])
	if i < 0 or i >= seats.size():
		return null
	var s: Dictionary = seats[i]
	var pos: Array = s["pos"]
	var at: Vector3 = xf * Vector3(float(pos[0]), float(pos[1]), float(pos[2]))
	var look: Vector3 = xf.basis * (Basis(Vector3.UP, float(s.get("yaw", 0.0))) * Vector3.FORWARD)
	look.y = 0.0
	if look.length() < 0.01:
		look = Vector3.FORWARD
	return Transform3D(Basis.looking_at(look.normalized(), Vector3.UP), at)


## Where a sitter's body (its feet, the player's origin) is put for a seat: under the seat's top by
## "drop", so the hips (0.9 over the feet when standing) rest on it.
func body_at(seat: String) -> Variant:
	var xf = place(seat)
	if xf == null:
		return null
	return (xf as Transform3D).origin - Vector3.UP * float(conf()["drop"])


## Item 205: the moving thing a seat is carried by (a train's car, for t:<car>:<i>), or null. Found by
## its name, the same on every machine (core/aboard.gd), with its seats in its meta "seats".
func carrier(seat: String) -> Node3D:
	if not seat.begins_with("t:") or main == null:
		return null
	var mid := seat.substr(2, seat.rfind(":") - 2)
	if mid == "" or mid.contains("/"):
		return null
	var car := Aboard.find(main.get_tree(), mid)
	return car if car != null and not car.is_queued_for_deletion() and car.has_meta("seats") else null


static func upright(e: Node3D) -> bool:
	return e.global_basis.y.normalized().dot(Vector3.UP) >= cos(deg_to_rad(UPRIGHT))


func _things(k: Vector2i) -> Array:
	if not _cells.has(k):
		_cells[k] = main.city.street_things(k)
	return _cells[k]


## The seat a player sits on by the table ("" for none), on any machine.
static func seat_of(peer: int) -> String:
	var t: Dictionary = Net.shared.get("seats", {})
	for s in t:
		if peer_in(t[s]) == peer:
			return str(s)
	return ""


## Who sits on a seat by the table (0 for nobody, -1 for a person, else a player's peer id).
static func sitter(seat: String) -> int:
	return peer_in((Net.shared.get("seats", {}) as Dictionary).get(seat, null))


## The seat a person (by their entity's name) sits on by the table, "" for none; on any machine.
static func seat_of_person(who: String) -> String:
	var t: Dictionary = Net.shared.get("seats", {})
	for s in t:
		if t[s] is String and str(t[s]) == who:
			return str(s)
	return ""


## The people's numbers ("sitting" in the people's files, mods/base/people/; a later mod's key wins).
static func people_conf() -> Dictionary:
	var files: Dictionary = Mods.data("people")
	if is_same(files, _people_from) and not _people_made.is_empty():
		return _people_made           # (perf/overnight: made once for each read of the people files, not each call)
	var c := {"sits": 0.0, "hours": [7, 22], "near": 6.0, "look_every": 2.0, "stay": [20, 120], "rest": 45.0,
		"shy_below": 0.3, "rain_from": 0.3, "cover": 0.5, "waiting": 0.0, "manners": {}, "walk_most": 10.0}
	for file in files.values():
		if file is Dictionary and file.get("sitting") is Dictionary:
			c.merge(file["sitting"], true)
	c.make_read_only()                # (shared now: a caller that wrote to it would change every other's)
	_people_from = files
	_people_made = c
	return c
static var _people_from: Dictionary = {}
static var _people_made: Dictionary = {}


## people_conf() made again at its next call: for what changes the people files' records in place (a check).
static func forget_conf() -> void:
	_people_made = {}


## A table value as a player's peer id: 0 for nobody, -1 for a person (their name, a String).
static func peer_in(v) -> int:
	if v == null:
		return 0
	if v is int or v is float:
		return int(v)
	return -1


## Every seat within `reach` of `at` (flat distance): [[name, place], ...]. Loose things only while
## upright and still.
func near(at: Vector3, reach: float, player_offer := false) -> Array:
	var out: Array = []
	if main == null or main.city == null:
		return out
	var providers := get_tree().get_nodes_in_group("fixed_seats")
	# A fixed room may have a seat up to one metre above its floor.
	for y in range(floori(at.y-reach-1.0),ceili(at.y+reach)+1):
		var rooms := get_tree().get_nodes_in_group("seat_floor_%d" % y)
		for room: Node3D in rooms:
			if room.global_position.distance_squared_to(at)<=pow(56.0+reach,2):
				providers.append(room)
	for provider in providers:
		var places: Dictionary = provider.seat_places
		for key in places:
			var place_at: Transform3D = places[key]
			if place_at.origin.distance_squared_to(at) <= reach * reach:
				out.append([key,place_at])
	var k0: Vector2i = main.city.cell_of(at)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var k := k0 + Vector2i(dx, dz)
			if not main.city.in_map(k):
				continue
			var o: Vector3 = main.city.origin(k)
			var things := _things(k)
			for n in things.size():
				var t: Dictionary = things[n]
				var foot: Vector3 = o + (t["xform"] as Transform3D).origin
				if Vector2(foot.x - at.x, foot.z - at.z).length() > reach + 3.0:
					continue
				var rec := Kinds.of("street/" + str(t["id"]))
				var count: int = (rec.get("seats", []) as Array).size()
				for i in count:
					_add_near(out, "s:%d,%d,%d:%d" % [k.x, k.y, n, i], at, reach + (float(rec.get("reach_edge", 0.0)) if player_offer else 0.0))
	if main.entities != null:
		for e in main.entities.get_children():
			if not e is RigidBody3D or str(e.get("def_id")) == "":
				continue
			if Vector2(e.global_position.x - at.x, e.global_position.z - at.z).length() > reach + 2.5:
				continue
			if (e as RigidBody3D).linear_velocity.length() > STILL:
				continue
			var rec := Kinds.of("props/" + str(e.get("def_id")))
			var count: int = (rec.get("seats", []) as Array).size()
			for i in count:
				_add_near(out, "p:%s:%d" % [e.name, i], at, reach + (float(rec.get("reach_edge", 0.0)) if player_offer else 0.0))
	# Item 205: the benches of a train's car near by (moving or not: the seat is carried by the car).
	for car in main.get_tree().get_nodes_in_group("walkable"):
		var list = car.get_meta("seats") if is_instance_valid(car) and car.has_meta("seats") else null
		if not list is Array or (list as Array).is_empty():
			continue
		var half := (car.get_meta("inside", AABB()) as AABB).size.length() * 0.5
		if Vector2(car.global_position.x - at.x, car.global_position.z - at.z).length() > reach + half:
			continue
		for i in (list as Array).size():
			_add_near(out, "t:%s:%d" % [car.name, i], at, reach)
	return out


func _add_near(out: Array, seat: String, at: Vector3, reach: float) -> void:
	var xf = place(seat)
	if xf == null:
		return
	var p: Vector3 = (xf as Transform3D).origin
	if Vector2(p.x - at.x, p.z - at.z).length() <= reach and absf(p.y - at.y - 0.45) < 1.0:
		out.append([seat, xf])


## The seat this body would sit on now: the nearest free one in reach that it faces. [name, distance]
## or ["", INF].
func offer_for(body: Node3D) -> Array:
	var c := conf()
	var face := -body.global_basis.z
	face.y = 0.0
	face = face.normalized()
	var best := ""
	var best_d := INF
	for row in near(body.global_position, float(c["reach"]), true):
		var p: Vector3 = (row[1] as Transform3D).origin
		var to := Vector3(p.x - body.global_position.x, 0, p.z - body.global_position.z)
		var d := to.length()
		if d > 0.15 and rad_to_deg(face.angle_to(to.normalized())) > FACE:
			continue
		var who := sitter(row[0])
		if who > 0 and who != body.get("peer_id"):        # (a person's seat is offered: taking it gets them up)
			continue
		if d < best_d:
			best = row[0]
			best_d = d
	return [best, best_d]


## Where someone getting up from a seat stands: 0.5 m in front of it, else to a side, else behind,
## else on top (the test core/player.gd exit_spot makes for a car), never under the ground there.
func stand_spot(seat: String, body: PhysicsBody3D) -> Vector3:
	var xf = place(seat)
	if xf == null:
		return body.global_position
	var x := xf as Transform3D
	var car := carrier(seat)
	if car != null:
		# Item 205: up off a car's bench, into the aisle in front of it on the car's floor (the ground
		# under the car is not where they stand: in a tunnel it is the land far above).
		var local: Vector3 = car.global_transform.affine_inverse() * x.origin
		return car.global_transform * Vector3(local.x * 0.3,Aboard.inside_of(car).position.y + 0.05, local.z)
	var ahead := -x.basis.z
	var side := x.basis.x
	var base := x.origin
	# (Further ahead before behind: behind a seat is the far side of its back or a shelter's panel more
	# often than not. Item 677.)
	var offs: Array = [ahead * 0.55, ahead * 0.55 + side * 0.6, ahead * 0.55 - side * 0.6, side * 0.75, -side * 0.75, ahead * 1.1,
		ahead * 0.55 + side * 1.2, ahead * 0.55 - side * 1.2, ahead * 1.1 + side * 0.7, ahead * 1.1 - side * 0.7, ahead * 1.5, -ahead * 0.75]
	var space := body.get_world_3d().direct_space_state
	var cap := CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.6
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	# (Not the seat's own thing either: a loose seat is let go once nobody sits on it, and a body left
	# a hand's breadth inside it then throws it across the street. Item 187.)
	q.exclude = [body.get_rid()]
	var seen: Array = []
	for off: Vector3 in offs:
		var p: Vector3 = base + off
		p.y = float(main.city.stand_on(p)) + 0.05 if main.city != null else base.y - 0.45
		# Item 677: room is not enough, the spot must be in sight of the seat. A shelter's back or side
		# panel is thin: a spot past it has room, and standing there was a step through the wall.
		if not _in_sight(space, base, p, body):
			continue
		seen.append(p)
		q.transform = Transform3D(Basis(), p + Vector3.UP * 0.9)
		if space.intersect_shape(q, 1).is_empty():
			return p
	if breaks.has("raise") and not seen.is_empty():    # (tools/stand_spot.gd --standspot-break=raise: the old way out; SS4 must FAIL)
		return seen[0] + Vector3.UP * 0.3
	# Item 677, run 2: no clear way out. Try again, slimmer (a person can squeeze where a full capsule
	# would not), among the spots in sight only. Raising a spot with no room 0.3 m was no way out: the
	# body was pushed out of what it overlapped, and through a thin panel as often as not.
	cap.radius = 0.2
	for p: Vector3 in seen:
		q.transform = Transform3D(Basis(), p + Vector3.UP * 0.9)
		if space.intersect_shape(q, 1).is_empty():
			return p
	# (Still nothing: on top of the seat, which is on this side of every wall.)
	return base + Vector3.UP * 0.3


## Whether nothing fixed stands between a seat and a spot by it (a ray from just over the seat to the
## spot's knee and waist heights; a loose thing in the way is not a wall, it is pushed).
func _in_sight(space: PhysicsDirectSpaceState3D, base: Vector3, p: Vector3, body: PhysicsBody3D) -> bool:
	for h: float in [0.5, 1.0]:
		var skip: Array[RID] = [body.get_rid()]
		var r := PhysicsRayQueryParameters3D.create(base + Vector3.UP * 0.25, p + Vector3.UP * h, 1, skip)
		r.collide_with_areas = false
		# Item 677, run 2: a loose thing first in line (the seat's own bench, a crate) is left out and the
		# ray carries on to the wall behind it: stopping at it hid the shelter's panel on both rays.
		for _i in 8:
			var hit := space.intersect_ray(r)
			if hit.is_empty():
				break
			if hit.collider is StaticBody3D:
				return false
			if breaks.has("firsthit"):    # (tools/stand_spot.gd --standspot-break=firsthit: the old stop; SS3 must FAIL)
				break
			skip.append(hit.rid)
			r.exclude = skip
	return true


## The loose thing a seat is on, or null (a street thing has no node of its own).
func _thing(seat: String) -> Node:
	if not seat.begins_with("p:") or main.entities == null:
		return null
	return main.entities.get_node_or_null(NodePath(seat.substr(2, seat.rfind(":") - 2)))


# --- the host ---

## The speed (m/s) at which a car knocks a seat's thing loose: its record's loose_at (a street bench's
## from the anchored rule; a loose thing has none, 0: any car moves it).
func loose_at(seat: String) -> float:
	var e := _thing(seat)
	if seat.begins_with("p:"):
		return float(Kinds.of("props/" + str(e.get("def_id"))).get("loose_at", 0.0)) if e != null else 0.0
	if seat.begins_with("s:"):
		var p := seat.substr(2, seat.rfind(":") - 2).split(",")
		var things := _things(Vector2i(int(p[0]), int(p[1]))) if p.size() == 3 and main.city != null else []
		var n := int(p[2]) if p.size() == 3 else -1
		if n >= 0 and n < things.size():
			return float(Kinds.of("street/" + str(things[n]["id"])).get("loose_at", 0.0))
	return 0.0


## Host, from core/combat.gd's run-over: car `v` going `speed` has reached player `p`. True if p is
## seated, so the seat decides (docs/objects.md, section 5, "Run over"): under the thing's loose_at
## the thing stops the car and the sitter is unhurt; at or over it, the thing is knocked loose.
func car_meets_sitter(p: Node, v: Node, speed: float) -> bool:
	if breaks.has("shield"):
		return false
	var on := seat_of(int(p.peer_id))
	if on == "" or str(p.get("stance")) != "sit":
		return false
	if speed >= loose_at(on):
		knock_loose(on, v, speed)
	return true


## Host, from core/vehicle.gd's touch: car `v` touched `other` going `vel` (the step before). A sat-on
## loose thing held still for its sitters is knocked loose at or over its loose_at (and the car goes on
## with the speed the two share); under it, it stays put and stops the car. True if it was one.
func car_touched(v: Node, other: Node, vel: Vector3) -> bool:
	if not other is RigidBody3D or not _held.has(str(other.name)) or other.get_parent() != main.entities:
		return false
	var seat := ""
	for s in taken:
		if str(s).begins_with("p:%s:" % other.name):
			seat = str(s)
	if seat == "" or vel.length() < loose_at(seat):
		return false
	var m: float = (v as RigidBody3D).mass
	(v as RigidBody3D).linear_velocity = vel * (m / (m + (other as RigidBody3D).mass))
	knock_loose(seat, v, vel.length())
	return true


## Host, from core/npc.gd _seat_struck: a car `v` has run down the sitter of `seat` before it touched the thing they sat on. With
## nobody else on it, the thing is let go with the car's way, as car_touched does (it was held still for half a second more,
## and the car stopped dead against it: car_touched declines a thing with nobody sitting on it).
func struck_by(seat: String, v: Node) -> void:
	if breaks.has("loose") or not v is RigidBody3D:
		return
	var e := _thing(seat)
	if not e is RigidBody3D:
		return
	var head := seat.substr(0, seat.rfind(":") + 1)
	for s in taken:
		if str(s).begins_with(head):
			return
	if not _held.has(str(e.name)):
		return
	_let_go(e)
	var way: Vector3 = (v as RigidBody3D).linear_velocity
	(e as RigidBody3D).linear_velocity = way * 1.1 + Vector3.UP * 1.0


## Host: a car (`v`, going `speed`) has knocked a seat's thing loose. Every sitter on that thing is
## thrown off by the run-down push and harm for that speed, and freed in the table; a loose thing is
## let go with the car's way. A street thing stays where it is until objects job 8 (anchored things
## come loose): its sitters are thrown all the same.
func knock_loose(seat: String, v: Node, speed: float) -> void:
	if breaks.has("loose"):
		return
	var e := _thing(seat)
	var thing := seat.substr(0, seat.rfind(":") + 1)          # "p:<name>:" or "s:<cx,cz,n>:": every seat of it
	knocked += 1
	knock_speed = speed
	print("SIT knocked loose: %s by a car at %.1f m/s (its loose_at %.2f)" % [thing, speed, loose_at(seat)])
	for s in taken.keys():
		if not str(s).begins_with(thing):
			continue
		var val = taken[s]
		taken.erase(s)
		given_at.erase(s)
		if val is String:
			var npc := person(str(val))
			if npc != null:
				npc.stand_up("car")
				npc.thrown((v as Node3D).global_position, (v as RigidBody3D).linear_velocity * 0.9 + Vector3.UP * 3.0)
			continue
		var body: Node = main.players.get_node_or_null(str(int(val)))
		if body != null:
			main.combat.run_over_player(body, v, speed)
	if e is RigidBody3D:
		_let_go(e)
		var way: Vector3 = (v as RigidBody3D).linear_velocity if (v as RigidBody3D).linear_velocity.length() > 1.0 else (v as RigidBody3D).get("_last_vel")
		(e as RigidBody3D).linear_velocity = way * 1.1 + Vector3.UP * 1.5
		(e as RigidBody3D).angular_velocity = Vector3(randf_range(-2, 2), randf_range(-3, 3), randf_range(-2, 2))
	Hooks.emit("seat_knocked_loose", {"seat": seat, "vehicle": v, "speed": speed})
	_publish()


## Is a loose thing sat on just now (by the host's table)? A sat-on thing cannot be picked up.
func sat_on(e: Node) -> bool:
	if breaks.has("freeze"):
		return false
	var head := "p:%s:" % e.name
	for s in taken:
		if str(s).begins_with(head):
			return true
	return false


## Host: hold every sat-on loose thing still (a chair does not skid out from under someone), and let
## each go as it was once nobody sits on it.
func _hold_things() -> void:
	if breaks.has("freeze"):
		return
	var want: Dictionary = {}
	for s in taken:
		if str(s).begins_with("p:"):
			var e := _thing(str(s))
			if e is RigidBody3D:
				want[str(e.name)] = e
	var now := Time.get_ticks_msec()
	for n in want:
		if not _held.has(n):
			var e: RigidBody3D = want[n]
			_held[n] = {"was": e.freeze, "at": e.global_position}
			e.linear_velocity = Vector3.ZERO
			e.angular_velocity = Vector3.ZERO
			e.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
			e.freeze = true
		_held[n].erase("free_at")
	for n in _held.keys():
		if not want.has(n):
			var e: Node = main.entities.get_node_or_null(NodePath(n))
			if not e is RigidBody3D:
				_held.erase(n)
			elif not _held[n].has("free_at"):
				_held[n]["free_at"] = now + int(LET_GO * 1000.0)
			elif now >= int(_held[n]["free_at"]):
				_let_go(e)


static func _holder(e: Node) -> int:
	var h = e.get("holder")
	return int(h) if h != null else 0


func _let_go(e: RigidBody3D) -> void:
	var h: Dictionary = _held.get(str(e.name), {})
	_held.erase(str(e.name))
	if not bool(h.get("was", false)) and _holder(e) == 0:
		e.freeze = false
		e.sleeping = false


## The sitter's own machine: the host stood us up (our seat's thing was carried off or moved).
@rpc("authority", "call_remote", "reliable")
func put_off(seat: String) -> void:
	var me: Node = main.local_player() if main != null else null
	if me != null and str(me.get("seat")) == seat:
		me.unseat(true, false)


## A player asks to sit. The host's own player calls it directly.
@rpc("any_peer", "call_remote", "reliable")
func request_sit(seat: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if who == 0:
		who = multiplayer.get_unique_id()
	var why := _may_sit(who, seat)
	if why != "":
		refused += 1
		print("SIT refused %d %s: %s" % [who, seat, why])
		if who == multiplayer.get_unique_id():
			refused_here(seat)
		else:
			refused_here.rpc_id(who, seat)
		return
	granted += 1
	if no_table:
		return
	for s in taken.keys():
		if peer_in(taken[s]) == who:
			taken.erase(s)
	if taken.get(seat) is String:
		# A person sits there: the player takes the seat, and the person gets up (section 5).
		var npc := person(str(taken[seat]))
		taken.erase(seat)
		people_bumped += 1
		if npc != null:
			npc.stand_up("taken")
	taken[seat] = who
	given_at[seat] = Time.get_ticks_msec()
	_hold_things()
	_publish()


func _may_sit(who: int, seat: String) -> String:
	if seat.length() > 160:
		return "a name too long"
	var xf = place(seat)
	if xf == null:
		return "no such seat"
	if not main.guest_may(who, (xf as Transform3D).origin, float(conf()["reach"]) + 1.5, "sit", 4):
		return "out of reach, or asked too often"
	if not no_table and taken.has(seat) and peer_in(taken[seat]) > 0 and peer_in(taken[seat]) != who:
		return "taken by %d" % int(taken[seat])
	var body: Node3D = main.players.get_node_or_null(str(who))
	if body == null or main.combat.is_dead(who) or body.get("vehicle") != null:
		return "not on foot"
	var e := _thing(seat)
	if e != null and _holder(e) != 0:
		return "its thing is being carried"
	return ""


@rpc("any_peer", "call_remote", "reliable")
func request_stand() -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if who == 0:
		who = multiplayer.get_unique_id()
	for s in taken.keys():
		if peer_in(taken[s]) == who:
			taken.erase(s)
	_hold_things()
	_publish()


## The asker's machine: the host said no (someone was first). Stand up where we were.
@rpc("authority", "call_remote", "reliable")
func refused_here(seat: String) -> void:
	var me: Node = main.local_player() if main != null else null
	if me != null and str(me.get("seat")) == seat:
		me.unseat(false, false)


func _process(delta: float) -> void:
	if main == null:
		return
	if multiplayer.multiplayer_peer != null and multiplayer.is_server() and main.in_game:
		_look_in -= delta
		if _look_in <= 0.0:
			_look_in = LOOK_EVERY
			_look()


## Host: free every seat whose sitter is gone, dead, in a vehicle, no longer seated, or whose thing is.
func _look() -> void:
	var now := Time.get_ticks_msec()
	for s in taken.keys():
		if taken[s] is String:
			# A person: gone, dead, or no longer on it by their own picture, or the seat is. Its loose
			# thing carried or moved: they are stood up, as a player is.
			var npc := person(str(taken[s]))
			var e0 := _thing(str(s))
			if npc != null and e0 != null and not breaks.has("moved") and (_holder(e0) != 0 or (_held.has(str(e0.name)) and (e0 as Node3D).global_position.distance_to(_held[str(e0.name)]["at"]) > 0.25)):
				put_off_count += 1
				npc.stand_up("moved")
			if npc == null or npc.dead or str(npc.seat) != str(s) or place(s) == null:
				if npc != null and str(npc.seat) == str(s):
					npc.stand_up("gone")
				taken.erase(s)
				given_at.erase(s)
			continue
		var who := int(taken[s])
		var body: Node3D = main.players.get_node_or_null(str(who))
		var gone: bool = body == null or main.combat.is_dead(who) or body.get("vehicle") != null or place(s) == null
		if not gone and now - int(given_at.get(s, 0)) > int(GRACE * 1000.0) and str(body.get("stance")) != "sit":
			gone = true
		# Its loose thing carried off, or moved by anything but sitting on it (a mod, a blast): the
		# sitter is stood up, never left floating on a seat that is going.
		var e := _thing(str(s))
		if not gone and e != null and not breaks.has("moved") and (_holder(e) != 0 or (_held.has(str(e.name)) and (e as Node3D).global_position.distance_to(_held[str(e.name)]["at"]) > 0.25)):
			gone = true
			put_off_count += 1
			print("SIT put off %s: its thing was %s" % [s, "carried" if _holder(e) != 0 else "moved"])
			if who == multiplayer.get_unique_id():
				put_off(str(s))
			elif body != null:
				put_off.rpc_id(who, str(s))
		if gone:
			taken.erase(s)
			given_at.erase(s)
	_hold_things()
	_publish()


# --- people (objects job 4) ---

## A person (an entity under main.entities, by name), or null.
func person(who: String) -> Node:
	if main == null or main.entities == null or who == "" or who.contains("/"):
		return null
	var n: Node = main.entities.get_node_or_null(NodePath(who))
	return n if n != null and n.has_method("stand_up") and not n.is_queued_for_deletion() else null


## Host: is a seat free for this person (nobody on it, or themselves)?
func free_for(seat: String, npc: Node) -> bool:
	return not taken.has(seat) or (taken[seat] is String and str(taken[seat]) == str(npc.name))


## Is it raining now, by the people's "rain_from"?
static func raining(c: Dictionary) -> bool:
	return float(Weather.now().get("rain", 0.0)) >= float(c.get("rain_from", 0.3))


## Host: is anyone but `npc` on another seat of the same thing as `seat` (a stranger beside)?
func stranger_beside(seat: String, npc: Node) -> bool:
	var thing := seat.substr(0, seat.rfind(":") + 1)
	for s in taken:
		if str(s) != seat and str(s).begins_with(thing) and not (taken[s] is String and str(taken[s]) == str(npc.name)):
			return true
	return false


## Is the game's hour inside the people's sitting hours?
static func in_hours(c: Dictionary) -> bool:
	var h: Variant = c.get("hours", [0, 24])
	if not h is Array or (h as Array).size() < 2 or (float(h[0]) == 0.0 and float(h[1]) >= 24.0):
		return true
	return People.in_hours([fposmod(float(h[0]), 24.0), fposmod(float(h[1]), 24.0)], fposmod(float(Rules.get_value("base:time_of_day", 13.0)), 24.0))


## Host: the seat this person would make for now ("" for none), by the rule of section 5: in the
## hours (someone waiting for a bus: any hour), a free seat within "near" of them, under a roof in the
## rain, none beside a stranger for the shy (nerve under "shy_below"), and the person's own draw for
## that seat under their "sits" (the same person and seat draw the same, so a check repeats it).
## The nearest that passes.
func choose_for(npc: Node) -> String:
	var c := people_conf()
	var sits := float(npc.sits)
	if bool(npc.sit_first):
		sits = maxf(sits, float(c.get("waiting", 1.0)))
	if sits <= 0.0 or main == null or no_table:
		return ""
	if not bool(npc.sit_first) and not in_hours(c):
		return ""
	var wet := raining(c)
	var shy := float(npc.nerve) < float(c.get("shy_below", 0.3))
	var feet: Vector3 = (npc as Node3D).global_position - Vector3.UP * float(npc.FEET)
	var best := ""
	var best_d := INF
	for row in near(feet, float(c.get("near", 6.0))):
		var seat := str(row[0])
		if taken.has(seat) or seat == str(npc._sit_last):
			continue
		if shy and stranger_beside(seat, npc):
			continue
		var at: Vector3 = (row[1] as Transform3D).origin
		if wet and Weather.open_at(at + Vector3.UP * 0.6, [(npc as CollisionObject3D).get_rid()]) > float(c.get("cover", 0.5)):
			continue
		if Figure.number_for(int(npc.person), "sit " + seat) % 1000 >= int(clampf(sits, 0.0, 1.0) * 1000.0):
			continue
		if walled(npc, feet, at, seat):
			continue
		var d := Vector2(at.x - feet.x, at.z - feet.z).length()
		if d < best_d:
			best = seat
			best_d = d
	return best


## Host: a wall between a person and a seat, at waist height (a chair inside a shop, seen from the
## pavement outside its window). Such a seat is not for now: walking at it only pushes them into the
## wall until "walk_most" runs out, and a shop's next chair draws them in again (kerbstep_plot's
## twitch at shop_s4, Windows 338). The seat's own loose thing is not a wall.
func walled(npc: Node, feet: Vector3, at: Vector3, seat: String) -> bool:
	var body := npc as CollisionObject3D
	if body == null or not body.is_inside_tree():
		return false
	var ex: Array[RID] = [body.get_rid()]
	var e := _thing(seat)
	if e is CollisionObject3D:
		ex.append((e as CollisionObject3D).get_rid())
	var from := feet + Vector3.UP * 1.0
	var q := PhysicsRayQueryParameters3D.create(from, Vector3(at.x, maxf(at.y + 0.9, from.y), at.z), 1, ex)
	return not body.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


## Host, every half second for someone seated: why they would get up now, or "" (the hours over;
## the rain on a seat with no roof; a stranger sat down beside the shy).
func person_leaves(npc: Node) -> String:
	var c := people_conf()
	var seat := str(npc.seat)
	if not bool(npc.sit_first) and not in_hours(c):
		return "time"
	if raining(c):
		var xf = place(seat)
		if xf != null and Weather.open_at((xf as Transform3D).origin + Vector3.UP * 0.6, [(npc as CollisionObject3D).get_rid()]) > float(c.get("cover", 0.5)):
			return "rain"
	if float(npc.nerve) < float(c.get("shy_below", 0.3)) and stranger_beside(seat, npc):
		return "stranger"
	return ""


## Host: a person sits down on a seat they have walked to. False if it is taken, or gone.
func person_sit(seat: String, npc: Node) -> bool:
	if no_table or place(seat) == null or not free_for(seat, npc):
		return false
	var e := _thing(seat)
	if e != null and _holder(e) != 0:
		return false
	taken[seat] = str(npc.name)
	given_at[seat] = Time.get_ticks_msec()
	people_sat += 1
	_hold_things()
	_publish()
	return true


## Host: a person got up (or was stood up): their seat is freed.
func person_stood(seat: String, npc: Node) -> void:
	if taken.get(seat) is String and str(taken[seat]) == str(npc.name):
		taken.erase(seat)
		given_at.erase(seat)
		_hold_things()
		_publish()


func _publish() -> void:
	if taken != _published:
		_published = taken.duplicate()
		Net.share("seats", taken.duplicate())
