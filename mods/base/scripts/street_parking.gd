extends Node
## A way's bays belong to the squares under their centers. Only the host
## puts cars out, using the same wake and sleep events as a block's things.

var parking: Dictionary
var by_cell := {}
var pending := []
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
	day = null


func _plan(main: Node) -> void:
	by_cell.clear()
	day = Net.shared.day
	for way in main.map.get("ways", []):
		var bays: Array = way.get("bays", [])
		if bays.is_empty():
			continue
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
			by_cell[cell].append({"id": id, "color": paint, "xform": pose, "transient": true,
				"street_parking": way.name, "bay": index})


func _wake(info) -> void:
	if parking.is_empty():
		return
	if day != Net.shared.day:
		_plan(get_tree().current_scene)
	for data in by_cell.get(info.cell, []):
		pending.append([info.cell, data])


func _sleep(info) -> void:
	pending = pending.filter(func(job): return job[0] != info.cell)


func _physics_process(_delta: float) -> void:
	# Spread the work when a player arrives in several squares at once.
	if pending.is_empty():
		return
	var main := get_tree().current_scene
	var data: Dictionary = pending.pop_front()[1].duplicate()
	var pose: Transform3D = data.xform
	pose.origin.y = main.city.surface(pose.origin.x, pose.origin.z)
	data.xform = pose
	var car: Node = main.spawn_entity(data)
	if car:
		car.sleeping = true


func _taken(info) -> void:
	var car: Node = info.vehicle
	var data: Dictionary = car.get_meta("data", {})
	if data.has("street_parking"):
		# From here on the city keeps it where the driver leaves it.
		car.set_meta("data", {"id": data.id, "color": data.color, "xform": car.transform})
