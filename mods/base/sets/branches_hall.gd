extends Node3D
## The shared upper floor between West 1 and West 2. Origin at its centre,
## on the deck. Each pair takes a walk and stops to talk off the main route.
## Coordinates are metres across and downstream. Keep the six metre crossing
## (z = 12 + .172*x) and the central path through the two courts clear.
const PAIRS := [
	[Vector2(-14,-3),Vector2(-8,-14),Vector2(-24,-20),Vector2(-28,-7),24],
	[Vector2(44,14),Vector2(41,13),Vector2(41,-4),Vector2(44,-2),23],
	[Vector2(16,-6),Vector2(8,-18),Vector2(29,-22),Vector2(34,-5),17],
	[Vector2(-6,19),Vector2(-19,23),Vector2(-33,20),Vector2(-16,15),0],
	[Vector2(-12,-9),Vector2(-6,-7),Vector2(-11,-20),Vector2(-30,-13),13],
	[Vector2(12,3),Vector2(22,-3),Vector2(31,3),Vector2(18,7),22],
	[Vector2(-28,15),Vector2(-20,17),Vector2(-10,22),Vector2(-31,24),19],
	[Vector2(35,22.4),Vector2(24,20.7),Vector2(12,21.3),Vector2(24,22),0],
	[Vector2(6,-4),Vector2(12,-12),Vector2(29,-8),Vector2(18,1),26],
	[Vector2(-21,-1),Vector2(-27,-12),Vector2(-22,-17),Vector2(-16,-4),0],
	# At the edge of the canopy, leave both stair returns and the brass lane open.
	[Vector2(48,16),Vector2(42,14),Vector2(41,7),Vector2(44,15),28],
	[Vector2(30,23.5),Vector2(22,21),Vector2(23,26.5),Vector2(34,26),16],
	[Vector2(-41,-6),Vector2(-31,-6),Vector2(-30,-15),Vector2(-41,-14),0],
	[Vector2(49,-6),Vector2(32,-12),Vector2(30,-18),Vector2(42,-12),17],
	[Vector2(-43,21),Vector2(-54,20),Vector2(-51,25),Vector2(-31,22),24],
	[Vector2(12,19),Vector2(8,20),Vector2(15,26),Vector2(15,20),23],
	# Four additional pairs for the 40-person performance check.
	[Vector2(34,13.5),Vector2(31,12.9),Vector2(29,12.7),Vector2(32,13.1),19],
	[Vector2(52,3),Vector2(42,1),Vector2(35,-8),Vector2(52,-6),0],
	[Vector2(-45,9),Vector2(-33,11),Vector2(-24,13.5),Vector2(-52,8),14],
	[Vector2(-17,-19),Vector2(-24,-10),Vector2(-11,-5),Vector2(-10,-16),0]
]
## The player the crowd gathers for. In normal play (a node in branches_w1.tscn)
## it is left empty and the host takes whichever player is nearest.
var player: CharacterBody3D
var limit := 32
var elapsed := 0.0
var active := false


func _ready() -> void:
	add_to_group("branches_hall")


func _physics_process(dt: float) -> void:
	elapsed -= dt
	if elapsed>0:
		return
	elapsed = .12
	var who := player
	if not is_instance_valid(who):
		# Normal play: the host gathers the crowd for the nearest player; guests
		# see the residents through the ordinary NPC spawner.
		if not multiplayer.is_server():
			return
		# A crowd driven for one player (the solo visit's) takes the hall:
		# this one stands down, so there are never two crowds.
		for other in get_tree().get_nodes_in_group("branches_hall"):
			if other != self and is_instance_valid(other.player):
				while get_child_count() > 0:
					get_child(-1).free()
				return
		var main := get_tree().current_scene
		if main == null or main.get("players") == null or not main.get("in_game"):
			return
		var best := INF
		for p in main.players.get_children():
			var d: float = to_local(p.global_position).length()
			if d < best:
				best = d
				who = p
		if not is_instance_valid(who):
			return
	var pos := to_local(who.global_position)
	active = absf(pos.y)<(3.7 if active else 2.0) and pos.length()<(95 if active else 82)
	var wanted := clampi(limit,0,PAIRS.size()*2) if active else 0
	while get_child_count()>wanted:
		get_child(-1).free()
	if get_child_count()>=wanted:
		return
	# A single arrival per tick. The leader has joined the ordinary NPC
	# system by the time the companion asks for their party.
	var index := get_child_count()
	var pair: Array = PAIRS[index>>1]
	var lead := 23+(index & ~1)
	var walker = load("res://mods/base/sets/branches_resident.gd").new()
	walker.number = 23+index
	walker.name = "Resident%d" % walker.number
	# The second set of twenty share the wardrobe. Change partners so the
	# same two outfits never arrive together twice.
	var look := index if index<20 else index+6+2*(index%2)
	walker.outfit = 1+(look*7+4)%20
	walker.group_lead = lead
	var points := PackedVector3Array()
	for i in 4:
		points.append(Vector3(pair[i].x,0,pair[i].y))
	if index%2:
		var first := get_child(index-1)
		if not is_instance_valid(first.actor):
			walker.free()
			return
		points[0] += (points[1]-points[0]).normalized().cross(Vector3.UP)*.8
		first.actor.talking = float(pair[4])
	walker.stops = points
	walker.pauses = {2:6.0+(index%20)*.4}
	add_child(walker)
