extends Node
## A way's bays belong to the squares under their centers. Only the host
## puts cars out, using the same wake and sleep events as a block's things.

var parking: Dictionary
var by_cell := {}
var pending := []
var taken := {}
var day = null


func _ready() -> void:
	Hooks.on("world_opened", _open)
	Hooks.on("cell_woke", _wake)
	Hooks.on("cell_slept", _sleep)
	Hooks.on("vehicle_entered", _taken)


func _open(_info) -> void:
	parking = Mods.data("ways").get("base:street_parking", {})
	by_cell.clear()
	pending.clear()
	taken.clear()
	day = null


func _plan(main: Node) -> void:
	by_cell.clear()
	day = Net.shared.day
	for way in main.map.get("ways", []):
		var bays: Array = way.get("bays", [])
		if bays.is_empty():
			continue
		var half := _bay_half(main, way)
		# Pick the whole row before looking at which squares are awake.
		var rng := RandomNumberGenerator.new()
		rng.seed = hash([Net.shared.seed.seed, day, main.map_id, way.name])
		var order := range(bays.size())
		var count := roundi(bays.size() * float(parking.share))
		for i in count:
			var j := rng.randi_range(i, order.size() - 1)
			var index: int = order[j]
			order[j] = order[i]
			var bay: Array = bays[index]
			var at := Vector3(bay[0], 0, bay[1])
			var cell: Vector2i = main.city.cell_of(at)
			var heading := Basis(Vector3.UP, deg_to_rad(bay[2]))
			at += heading.x * rng.randf_range(-parking.offset, parking.offset)
			var turn := rng.randf_range(-parking.turn, parking.turn)
			var id: String = parking.cars[rng.rand_weighted(parking.weights)]
			var paint: String = parking.paints[rng.randi_range(0, parking.paints.size() - 1)]
			var pose := Transform3D(heading.rotated(Vector3.UP, deg_to_rad(turn)), at)
			if not by_cell.has(cell):
				by_cell[cell] = []
			var data := {"id": id, "color": paint, "xform": pose, "transient": true,
				"street_parking": way.name, "bay": index}
			by_cell[cell].append([data, Transform3D(heading, Vector3(bay[0], 0, bay[1])), half])


func _bay_half(main: Node, way: Dictionary) -> Vector2:
	var look: Dictionary = main.city.ways.look_of(way.get("look", way.kind))
	for paint in look.get("paint", []):
		if paint.get("at") == "bays":
			return Vector2(way.parking, paint.dash[0] + paint.dash[1]) * 0.5
	return Vector2(way.parking, way.get("bay_length", way.parking)) * 0.5


func _wake(info) -> void:
	if parking.is_empty():
		return
	if day != Net.shared.day:
		_plan(get_tree().current_scene)
	for slot in by_cell.get(info.cell, []):
		pending.append([info.cell, slot])


func _sleep(info) -> void:
	pending = pending.filter(func(job): return job[0] != info.cell)


func _physics_process(_delta: float) -> void:
	# Spread the work when a player arrives in several squares at once.
	if pending.is_empty():
		return
	var main := get_tree().current_scene
	var job: Array = pending.pop_front()
	var slot: Array = job[1]
	var data: Dictionary = slot[0].duplicate()
	if taken.get([data.street_parking, data.bay]) == Net.shared.day:
		return
	if _occupied(main, job[0], slot[1], slot[2]):
		return
	var pose: Transform3D = data.xform
	pose.origin.y = main.city.surface(pose.origin.x, pose.origin.z)
	data.xform = pose
	var car: Node = main.spawn_entity(main.city._faded(data))
	if car:
		car.sleeping = true


func _occupied(main: Node, cell: Vector2i, bay: Transform3D, half: Vector2) -> bool:
	# The square has restored its cars by cell_woke. A car straddling a
	# boundary may still be put away in the next square.
	var local := bay.affine_inverse()
	for car in get_tree().get_nodes_in_group("vehicles"):
		if not car.is_queued_for_deletion() and _overlaps(local * car.global_transform, car.body_size, half):
			return true
	for x in range(-1, 2):
		for z in range(-1, 2):
			var neighbor = main.city._have(cell + Vector2i(x, z))
			if neighbor == null or neighbor.live:
				continue
			var waiting: Array = neighbor.stash
			var waking: Dictionary = neighbor.get("waking", {})
			if waking.get("todo") != null:
				waiting = waking.todo.slice(waking.next)
			for item in waiting:
				var def: Dictionary = Mods.defs.get(item.id, {})
				if def.get("kind") != "vehicle":
					continue
				var body: Array = def.get("body", [])
				var size := Vector3(body[0], body[1], body[2]) if body.size() >= 3 else Vector3.ZERO
				if _overlaps(local * item.xform, size, half):
					return true
	return false


func _overlaps(pose: Transform3D, size: Vector3, half: Vector2) -> bool:
	var center := Vector2(pose.origin.x, pose.origin.z)
	var side := Vector2(pose.basis.x.x, pose.basis.x.z) * size.x * 0.5
	var end := Vector2(pose.basis.z.x, pose.basis.z.z) * size.z * 0.5
	# Test the two edges of each rectangle. A nose can cross a line
	# even when the middle and all four corners are outside the bay.
	for axis: Vector2 in [Vector2.RIGHT, Vector2.DOWN, side.orthogonal(), end.orthogonal()]:
		var reach: float = axis.abs().dot(half) + absf(axis.dot(side)) + absf(axis.dot(end))
		if absf(axis.dot(center)) > reach:
			return false
	return true


func _taken(info) -> void:
	var car: Node = info.vehicle
	var data: Dictionary = car.get_meta("data", {})
	if data.has("street_parking"):
		taken[[data.street_parking, data.bay]] = Net.shared.day
		# From here on the city keeps it where the driver leaves it.
		car.set_meta("data", {"id": data.id, "color": data.color, "xform": car.transform})
