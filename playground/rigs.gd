extends Node
const Proof = preload("res://playground/proof.gd")
# A build tool for the isolated yard. Consume only undisturbed stock and
# hand it back to the ordinary grab, joint, rider and recovery paths.
var yard
var cfg: Dictionary
var machines := {}
var used := {}
var args := OS.get_cmdline_user_args()
var relay := preload("res://playground/relay.gd").new()
var cradle := preload("res://playground/cradle.gd").new()
var demo := "--cradle" in args or "--relay" in args or "--throw" in args or "--sling" in args or "--coast" in args or "--chain" in args or "--bowl" in args
var fault := "--fault" in OS.get_cmdline_user_args()

func _ready():
	yard = get_parent()
	cfg = yard.stock.rigs
	relay.setup(self)
	cradle.setup(self)

func input(key, hit):
	var point: Vector3 = hit.get("position", Vector3.INF)
	match key.keycode:
		KEY_7: request.rpc_id(1,"cradle",point)
		KEY_6: request.rpc_id(1,"relay",Vector3.ZERO)
		KEY_5: request.rpc_id(1,"bowl",point)
		KEY_4: request.rpc_id(1,"chain",point)
		KEY_3: request.rpc_id(1, "left" if key.alt_pressed else ("right" if key.shift_pressed else "straight"),point)
		KEY_C: request.rpc_id(1, "collapse",Vector3.ZERO)
		KEY_2: request.rpc_id(1, "sling", point)
		KEY_1:
			var kind := "seat" if key.alt_pressed else ("tyre" if key.shift_pressed else "crate")
			request.rpc_id(1, kind, point)
		KEY_P: request.rpc_id(1, "pack", Vector3.ZERO)
		KEY_L: request.rpc_id(1, "go", Vector3.ZERO)
		_: return false
	return true

func take(kinds: Array) -> Array:
	var result := []
	for kind in kinds:
		for p in yard.pieces:
			if p.kind == kind and not p.index in used and not p in result and not p.broken and not p.freeze and p.sleeping and not p.holder and not p.index in yard.riders.values() and p.position.distance_to(p.home.origin) < cfg.pick_tol and not yard.links.any(func(link): return p.index in [link[0],link[1]]):
				result.append(p)
				break
	if result.size() != kinds.size():
		return []
	return result

func park(p, where: Vector3, rot := Basis.IDENTITY):
	p.freeze = true
	p.transform = Transform3D(rot, where)
	p.linear_velocity = Vector3.ZERO
	p.angular_velocity = Vector3.ZERO

func free_part(p):
	p.freeze = false
	p.sleeping = false

func remember(peer: int, kind: String, parts: Array, at: Vector3):
	machines[peer] = {"kind":kind, "parts":parts, "at":at, "state":"ready"}
	for p in parts:
		used[p.index] = peer

func clear(peer: int):
	if relay.owner and (peer == relay.owner or peer < 0):
		relay.dismiss(true)
		return
	if not machines.has(peer):
		return
	for p in machines[peer].parts:
		used.erase(p.index)
	machines.erase(peer)

func cancel(i: int):
	if used.has(i):
		clear(used[i])

func recycle(peer: int):
	if machines.has(peer):
		var parts: Array = machines[peer].parts
		clear(peer)
		for p in parts:
			yard.recover(p.index)

func free_site(at: Vector3, radius: float) -> bool:
	for p in yard.pieces:
		if p.position.distance_to(at) < radius + p.size().length()/2:
			return false
	return true

@rpc("any_peer", "call_local", "reliable")
func request(action: String, point: Vector3):
	if not multiplayer.is_server():
		return
	var peer := Net.sender()
	var body = yard.players.get_node_or_null(str(peer))
	if not body:
		return
	var reply := "Aim at clear ground nearby"
	if relay.owner:
		reply = relay.control(peer,action)
	elif action == "relay":
		reply = relay.build(peer)
	elif action == "go":
		reply = start(peer)
	elif action == "collapse":
		reply = collapse(peer)
	elif action in ["left","right","straight"]:
		if machines.has(peer) or body.position.distance_to(point) <= yard.stock.reach + 1:
			reply = track(peer,point,action)
	elif action == "pack":
		reply = "No build to pack"
		if machines.has(peer) and not machines[peer].parts.any(func(p): return p.holder or p.index in yard.riders.values()):
			recycle(peer)
			reply = "Returned to the piles"
	elif machines.has(peer):
		reply = "P packs your previous build"
	elif point.is_finite() and absf(point.y) < cfg.pick_tol and point.length() < cfg.bound and body.position.distance_to(point) <= yard.stock.reach + 1:
		point.y = 0
		if action in ["crate","tyre","seat"] and free_site(point, cfg.clear):
			reply = catapult(peer, point, action)
		elif action == "cradle":
			reply = cradle.build(peer,point)
		elif action == "bowl" and free_site(point,cfg.clear):
			reply = bowl(peer,point)
		elif action == "chain" and free_site(point,cfg.clear):
			reply = chain(peer,point)
		elif action == "sling" and free_site(point,cfg.clear):
			reply = sling(peer, point)
	yard.answer.rpc_id(peer, reply)

func catapult(peer: int, at: Vector3, kind: String) -> String:
	var parts := take(["timber","tube","ring",kind])
	if parts.is_empty():
		return "Return a timber, steel tube, concrete ring and load to stock"
	var c: Dictionary = cfg.thrower
	var pivot: Vector3 = at + Vector3.UP * float(c.height)
	var tilt := Basis(Vector3.BACK, deg_to_rad(c.angle))
	park(parts[0], at + Vector3.UP * parts[0].size().y / 2 + Vector3.FORWARD * float(c.stand))
	park(parts[1], pivot + tilt.x * float(c.offset), tilt)
	park(parts[2], pivot - tilt.x * float(c.weight), tilt)
	var load_height: float = (parts[1].size().y + parts[3].size().y) / 2
	park(parts[3], pivot + tilt.x * float(c.tip) + tilt.y * load_height, tilt)
	remember(peer, "throw", parts, at)
	return "Ring cocked   •   L release   •   P pack" if kind != "seat" else "E sit on the yellow seat, then L release"

func latch(i: int) -> bool:
	if not used.has(i):
		return false
	var m: Dictionary = machines[used[i]]
	return m.kind == "throw" and m.state == "ready" and m.parts[3].index == i

func hinge(a, b, pivot: Vector3, cable := false):
	var joint := HingeJoint3D.new()
	joint.position = pivot
	yard.add_child(joint)
	joint.node_a = joint.get_path_to(a)
	joint.node_b = joint.get_path_to(b)
	var link := [a.index,b.index,joint,a.to_local(pivot)]
	if cable:
		link.append("sling")
	yard.links.append(link)
	yard.sync_links()

func start(peer: int) -> String:
	if not machines.has(peer):
		return "Build on clear ground first"
	var m: Dictionary = machines[peer]
	if m.kind == "cradle":
		return cradle.kick(m)
	if m.kind == "bowl":
		return roll(peer,m)
	if m.kind == "chain":
		if m.state != "ready":
			return "Already pushed"
		var beam = m.parts[0]
		beam.apply_impulse(Vector3.RIGHT * float(cfg.chain.hit), Vector3.UP * beam.size().y / 2)
		m.state = "spent"
		return "Watch the far end!"
	if m.kind == "rail":
		return stage_car(peer,m)
	if m.kind == "sling":
		var chair = m.parts.back()
		if not yard.links.any(func(link): return link[1] == chair.index):
			return "Cable cut   •   P packs the parts"
		var tangent: Vector3 = chair.basis.z
		var sign_z := 1 if chair.linear_velocity.dot(tangent) > 0 else -1
		if absf(chair.linear_velocity.dot(tangent)) > cfg.sling.limit:
			return "At speed   •   coast through the top"
		chair.apply_central_impulse(tangent * sign_z * float(cfg.sling.push))
		return "Pushed!"
	if m.state != "ready":
		return "Already released   •   P to pack"
	var parts: Array = m.parts
	if parts.any(func(p): return p.holder or not p.freeze):
		return "Rig disturbed   •   P to pack"
	var arm = parts[1]
	free_part(arm)
	hinge(parts[0], arm, m.at + Vector3.UP * float(cfg.thrower.height))
	for p in [parts[2],parts[3]]:
		yard.pin(arm.index, p.index, arm.to_local(p.position), Vector3.ZERO, true)
	m.state = "throwing"
	return "Counterweight released"

func _physics_process(_dt):
	if not multiplayer.is_server():
		return
	for peer in machines.keys():
		var m: Dictionary = machines[peer]
		if m.kind == "cradle":
			cradle.listen(m)
		if m.state == "rolling":
			score(peer,m)
		if m.state == "throwing" and m.parts[1].basis.x.y >= sin(deg_to_rad(cfg.thrower.release)):
			if "--attached" in args:
				continue
			if demo:
				print("release ", m.parts[3].linear_velocity)
			# Opening the catch leaves the load with the arm's actual velocity.
			if yard.sever(m.parts[3].index) == "Joints released":
				m.state = "spent"

	relay.step()

@rpc("authority","call_local","reliable")
func chime(index: int, pitch: int):
	cradle.strike(index,pitch)

func run():
	if "--cradle" in args:
		await cradle.check()
		return
	if "--relay" in args:
		await relay.check()
		return
	if "--bowl" in args:
		await bowl_check()
		return
	if "--chain" in args:
		await chain_check()
		return
	if "--coast" in args:
		await coast_check()
		return
	if "--sling" in args:
		await sling_check()
		return
	if not await yard.loopback():
		get_tree().quit(1)
		return
	await yard.ticks(12)
	var guest = yard.guest
	var id: int = guest.multiplayer.get_unique_id()
	var at := Vector3(0,0,29)
	guest.locate.rpc_id(1, at + Vector3(0,3,7))
	await yard.ticks(5)
	var ok := true
	for kind in ["crate","tyre","seat"]:
		guest.rigs.request.rpc_id(1, kind, at)
		await yard.ticks(18)
		if not machines.has(id):
			print("refused ",guest.note)
			ok = false
			break
		var m: Dictionary = machines[id]
		var load = m.parts[3]
		var other = guest.pieces[load.index]
		if kind == "seat":
			guest.command.rpc_id(1,"ride",load.index,Vector3.ZERO)
			await yard.ticks(5)
			ok = ok and guest.follow == load.index and yard.riders.get(id) == load.index
		var origin: Vector3 = load.position
		var remote: Vector3 = other.position
		var pivot := at + Vector3.UP * float(cfg.thrower.height)
		var radius := Vector2(origin.distance_to(pivot), remote.distance_to(pivot))
		var apart := Vector2.ZERO
		var joined := false
		if not fault:
			guest.rigs.request.rpc_id(1, "go", Vector3.ZERO)
		var heights := Vector2.ZERO
		var left := Vector2.ZERO
		for t in 115:
			await yard.ticks(1)
			if guest.follow >= 0:
				guest.chase()
			if "--fixed" in args:
				other.position = remote
			joined = joined or (yard.links.size() == 3 and guest.markers.size() == 3)
			if m.state == "spent" and yard.links.size() == 2 and guest.markers.size() == 2:
				apart = apart.max(Vector2(load.position.distance_to(pivot),other.position.distance_to(pivot)) - radius)
			heights = heights.max(Vector2(load.position.y-origin.y,other.position.y-remote.y))
			left = left.max(Vector2(origin.x-load.position.x,remote.x-other.position.x))
		if kind == "seat":
			ok = ok and guest.follow == load.index and yard.riders.get(id) == load.index
		ok = ok and joined and minf(apart.x, apart.y) > 0.5 and not yard.links.any(func(l): return load.index in [l[0],l[1]])
		print("beyond arm ",apart)
		print(kind, " ", m.state, " rise ", heights, " travel ", left)
		ok = ok and m.state == "spent" and minf(heights.x, heights.y) > 2.8 and minf(left.x,left.y) > 4
		guest.dismount.rpc_id(1)
		guest.rigs.request.rpc_id(1, "pack", Vector3.ZERO)
		await yard.ticks(35)
		ok = ok and not machines.has(id) and guest.follow == -1
	print("THROW: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

func sling(peer: int, at: Vector3) -> String:
	var parts := take(["timber","timber","tube","drum","seat"])
	if parts.is_empty():
		return "Need two timbers, a tube, a cable drum and a seat"
	var height: float = parts[0].size().y
	var pivot: Vector3 = at + Vector3.UP * (height + parts[2].size().y/2)
	for i in 2:
		park(parts[i], at + Vector3((2*i-1)*cfg.sling.span, height/2, 0))
	park(parts[2], pivot)
	park(parts[3], pivot + Vector3.UP * (parts[3].size().y + parts[2].size().y)/2, Basis(Vector3.UP,PI/2))
	var seat = parts[4]
	park(seat, pivot - Vector3.UP * float(cfg.sling.drop))
	free_part(seat)
	var joint := HingeJoint3D.new()
	joint.transform = Transform3D(Basis(Vector3.UP,PI/2), pivot)
	yard.add_child(joint)
	joint.node_a = joint.get_path_to(parts[2])
	joint.node_b = joint.get_path_to(seat)
	yard.links.append([parts[2].index, seat.index, joint, Vector3.ZERO, "sling"])
	yard.sync_links()
	remember(peer, "sling", parts, at)
	return "Cables hung   •   E sit   •   L pump   •   X cuts the crossbar loose"

func cables(seat):
	for side in [-1,1]:
		var cable := CylinderMesh.new()
		cable.top_radius = cfg.sling.radius
		cable.bottom_radius = cfg.sling.radius
		cable.height = cfg.sling.drop
		var line := MeshInstance3D.new()
		line.mesh = cable
		line.material_override = preload("res://core/look.gd").mat(Color(cfg.sling.color))
		line.position = Vector3(side * seat.size().x/2,cable.height/2,0)
		if seat.kind == "ring":
			line.position = Vector3(0,cable.height/2,side*seat.size().z/2)
		seat.add_child(line)
		yard.markers.append(line)

func sling_check():
	var ok: bool = await yard.loopback()
	await yard.ticks(10)
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	var at := Vector3(0,0,29)
	g.locate.rpc_id(1, at + Vector3(0,3,7))
	yard.eye.position = at + Vector3(4,3,5)
	await yard.ticks(5)
	g.rigs.request.rpc_id(1,"sling",at)
	await yard.ticks(20)
	if not machines.has(id):
		print("SLING: FAIL ",g.note)
		get_tree().quit(1)
		return
	var parts: Array = machines[id].parts
	var i: int = parts.back().index
	g.command.rpc_id(1,"ride",i,Vector3.ZERO)
	await yard.ticks(8)
	ok = ok and g.markers.size() == 3 and g.follow == i and yard.riders.get(id) == i
	if not fault:
		g.rigs.request.rpc_id(1,"go",Vector3.ZERO)
	var lo := Vector2.ZERO
	var hi := Vector2.ZERO
	var drift := 0.0
	var remote_drift := 0.0
	var gseat = g.pieces[i]
	var gbar = g.pieces[parts[2].index]
	var level: float = gseat.position.y
	for t in 205:
		await yard.ticks(1)
		if "--slide" in args:
			gseat.position.y = level
		remote_drift = maxf(remote_drift,absf(gseat.position.distance_to(gbar.position)-cfg.sling.drop))
		g.chase()
		var delta := Vector2(yard.pieces[i].position.z,g.pieces[i].position.z) - Vector2.ONE * at.z
		lo = lo.min(delta)
		hi = hi.max(delta)
		drift = maxf(drift, absf(parts[2].position.distance_to(parts[4].position) - cfg.sling.drop))
	yard.cut(parts[2].index)
	await yard.ticks(12)
	ok = ok and g.markers.is_empty() and g.follow == i and yard.links.is_empty()
	g.dismount.rpc_id(1)
	await yard.ticks(5)
	ok = ok and g.follow < 0 and remote_drift < 0.04 and drift < 0.04 and maxf(lo.x,lo.y) < -1 and minf(hi.x,hi.y) > 1
	print("arc ",lo," to ",hi," drift ",drift," remote ",remote_drift)
	print("SLING: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

func track(peer: int, at: Vector3, action: String) -> String:
	var m: Dictionary = machines.get(peer,{})
	if not m.is_empty() and (m.kind != "rail" or m.state != "ready"):
		return "Pack your other build first"
	var first := m.is_empty()
	if first and (not at.is_finite() or absf(at.y) > cfg.pick_tol or at.length() > cfg.bound or not free_site(at,cfg.clear)):
		return "Aim at clear ground"
	var bits := take(["straight" if action == "straight" or first else "curve"])
	if bits.is_empty():
		return "No loose track left"
	var p = bits[0]
	if first:
		park(p, at + Vector3.UP * float(cfg.track_height))
		remember(peer, "rail", bits, at)
		machines[peer].exit = -0.5
	else:
		var prev = m.parts.back()
		var side := -0.5 if action == "left" else 0.5
		var end: Transform3D = prev.transform * prev.station(m.exit)
		var dir: Vector3 = end.basis.z * signf(m.exit)
		if (end.origin + dir * p.size().z).length() >= yard.stock.return_radius - 1:
			return "Yard edge   •   finish the ride here"
		yard.pin(prev.index,p.index,prev.station(m.exit).origin,p.station(side).origin,true)
		m.exit = -side
		m.parts.append(p)
		used[p.index] = peer
	return "%d lengths   •   3 straight   Shift / Alt bend   L add seat" % machines[peer].parts.size()

func stage_car(peer: int, m: Dictionary) -> String:
	if m.state != "ready":
		return "Car already placed"
	var seat := take(["seat"])
	if seat.is_empty():
		return "Return a seat first"
	var p = seat[0]
	var lead = m.parts[0]
	var height: float = (p.size().y - lead.size().y)/2 + yard.stock.rail + cfg.pick_tol
	park(p, lead.to_global(Vector3(0,height,lead.size().z/4)),lead.basis)
	free_part(p)
	m.parts.append(p)
	used[p.index] = peer
	m.state = "running"
	return "E board at the first section   •   W drive    C drop track"

func collapse(peer: int) -> String:
	var m: Dictionary = machines.get(peer,{})
	if m.get("kind") != "rail" or m.state != "running" or m.parts.size() < 3:
		return "Lay at least two sections and add a seat"
	yard.sever(m.parts[0].index)
	m.state = "collapsed"
	return "First splice let go!"

func coast_check():
	var ok: bool = await yard.loopback()
	await yard.ticks(10)
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	var at := Vector3(0,0,-26)
	g.locate.rpc_id(1, at + Vector3(0,5,7))
	await yard.ticks(5)
	for action in ["straight","right","straight","go"]:
		g.rigs.request.rpc_id(1,"straight" if action == "right" and "--straight" in args else action,at)
		await yard.ticks(10)
	if not machines.has(id) or machines[id].parts.size() != 4:
		print("COASTER: FAIL ",g.note)
		get_tree().quit(1)
		return
	var parts: Array = machines[id].parts
	var seat = parts.back()
	var remote = g.pieces[seat.index]
	var curve = parts[1]
	var bend = g.pieces[curve.index]
	ok = ok and g.markers.size() == 2 and yard.links.size() == 2
	g.command.rpc_id(1,"ride",seat.index,Vector3.ZERO)
	await yard.ticks(8)
	for side in [yard,g]:
		var entry = side.pieces[parts[0].index]
		var exit = side.pieces[parts[2].index]
		var turn: float = rad_to_deg(entry.basis.z.signed_angle_to(exit.basis.z,Vector3.UP))
		print("right turn ",turn)
		ok = ok and absf(turn + yard.stock.parts.curve.turn) < 1.0
	var crossed := false
	for t in 100:
		g.drive.rpc_id(1,Vector2.DOWN)
		await yard.ticks(1)
		if g.follow == seat.index:
			g.chase()
		if Proof.on_curve(curve,seat) and Proof.on_curve(bend,remote):
			crossed = true
			break
	print("on bend ",crossed," ",seat.position, " guest ",remote.position," deck ",curve.position)
	if not fault:
		g.rigs.request.rpc_id(1,"collapse",Vector3.ZERO)
	await yard.ticks(44)
	print("fallen ",curve.position.y," ",bend.position.y, " riders ",yard.riders)
	ok = ok and crossed and yard.links.size() == 1 and g.markers.size() == 1 and g.follow == seat.index and yard.riders.get(id) == seat.index and maxf(curve.position.y,bend.position.y) < cfg.track_height - 1
	g.dismount.rpc_id(1)
	await yard.ticks(8)
	ok = ok and g.follow == -1 and not yard.riders.has(id)
	print("COASTER: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

func chain(peer: int, at: Vector3) -> String:
	var c: Dictionary = cfg.chain
	var kinds := []
	for i in int(c.groups)*int(c.per_group):
		kinds.append("timber")
	var parts := take(kinds)
	if parts.is_empty():
		return "Return the loose timber first"
	for i in parts.size():
		var group := i / int(c.per_group)
		var step := i % int(c.per_group)
		var x: float = (group - (c.groups - 1)/2) * c.spacing + (step - 1) * c.gap
		var p = parts[i]
		park(p, at + Vector3(x,p.size().y/2,0))
		free_part(p)
		p.sleeping = true
	remember(peer,"chain",parts,at)
	return "L pushes the first beam   •   or drive into either end"

func chain_check():
	var ok: bool = await yard.loopback()
	await yard.ticks(10)
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	var at := Vector3(0,0,29)
	g.locate.rpc_id(1,at + Vector3(0,3,7))
	await yard.ticks(6)
	g.rigs.request.rpc_id(1,"chain",at)
	await yard.ticks(45)
	if not machines.has(id):
		print("CHAIN: FAIL ",g.note)
		get_tree().quit(1)
		return
	var parts: Array = machines[id].parts
	if fault:
		for i in [3,4,5]:
			parts[i].freeze = true
	g.rigs.request.rpc_id(1,"go",Vector3.ZERO)
	var arrivals := [[],[]]
	for k in 2:
		arrivals[k].resize(int(cfg.chain.groups))
		arrivals[k].fill(-1)
		var side = yard if k == 0 else g
		for p in parts:
			ok = ok and side.pieces[p.index].basis.y.y > 0.99
	for t in 270:
		await yard.ticks(1)
		for k in 2:
			var times: Array = arrivals[k]
			for group in times.size():
				var i: int = parts[group*int(cfg.chain.per_group)].index
				var beam = yard.pieces[i] if k == 0 else g.pieces[i]
				if "--together" in args and t == 2:
					beam.rotation.z = -PI/3
				if times[group] < 0 and beam.basis.y.x > 0.35:
					times[group] = t
	for times in arrivals:
		ok = ok and times[0] >= 0
		for group in range(1,times.size()):
			ok = ok and times[group] > times[group-1]
	for p in parts:
		ok = ok and p.basis.y.y < 0.85 and g.pieces[p.index].basis.y.y < 0.85
	print("arrivals ", arrivals, " last up ",parts.back().basis.y.y)
	g.rigs.request.rpc_id(1,"pack",Vector3.ZERO)
	await yard.ticks(48)
	ok = ok and Proof.layout(yard) and Proof.layout(g)
	print("CHAIN: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)

# Put the rider inside the bowling ball. The hinge runs along the axle.
# Gravity keeps the seat below the axle while the concrete rotates.
func bowl(peer: int, at: Vector3, steel := false) -> String:
	var c: Dictionary = cfg.bowl
	var kinds := ["ring","seat"]
	for i in 10:
		kinds.append("short" if steel else "timber")
	var bits := take(kinds)
	if bits.is_empty():
		return "Need a concrete ring, seat and ten timbers"
	var center := at + Vector3.FORWARD * float(c.lane)
	if center.length() > cfg.bound or not free_site(center, cfg.clear) or not free_site(at.lerp(center,0.5),cfg.clear):
		return "Need a clear lane to the north"
	var wheel = bits[0]
	var chair = bits[1]
	var axle: Vector3 = at + Vector3.UP * (wheel.size().y/2 + yard.stock.clearance)
	park(wheel,axle,Basis(Vector3.UP,PI/2))
	park(chair,axle - Vector3.UP * float(c.drop))
	free_part(wheel)
	free_part(chair)
	var bearing := HingeJoint3D.new()
	bearing.transform = Transform3D(Basis(Vector3.UP,PI/2), axle)
	yard.add_child(bearing)
	bearing.node_a = bearing.get_path_to(wheel)
	bearing.node_b = bearing.get_path_to(chair)
	yard.links.append([wheel.index,chair.index,bearing,Vector3.BACK * wheel.size().z/2])
	yard.sync_links()
	var i := 2
	var rack := []
	for row in 4:
		for col in row+1:
			var skittle = bits[i]
			var height: float = skittle.size().x if steel else skittle.size().y
			var pos := center + Vector3((col-row*0.5)*c.width,height/2,-row*c.depth)
			park(skittle,pos,Basis(Vector3.BACK,PI/2) if steel else Basis.IDENTITY)
			free_part(skittle)
			rack.append(pos)
			i += 1
	remember(peer,"bowl",bits,at)
	machines[peer].rack = rack
	machines[peer].score = 0
	return "Concrete bowling   •   E sit inside   •   L roll north"

func roll(peer: int, m: Dictionary) -> String:
	if peer > 0 and yard.riders.get(peer,-1) != m.parts[1].index:
		return "Board the seat through the ring first"
	if m.state != "ready":
		return "One shot   •   E leave   •   P rack up again"
	var wheel = m.parts[0]
	wheel.apply_central_impulse(Vector3.FORWARD * wheel.mass * float(cfg.bowl.speed))
	wheel.apply_torque_impulse(Vector3.LEFT * float(cfg.bowl.torque))
	m.state = "rolling"
	return "Rolling!   •   0 / 10"

func pins_down(side, m: Dictionary) -> int:
	var n := 0
	for i in m.rack.size():
		var pin = side.pieces[m.parts[i+2].index]
		var axis: Vector3 = pin.basis.x if pin.kind == "short" else pin.basis.y
		if pin.position.distance_to(m.rack[i]) > cfg.bowl.displaced or absf(axis.y) < cfg.bowl.tilt:
			n += 1
	return n

func score(peer: int, m: Dictionary):
	var n := pins_down(yard, m)
	if n > m.score:
		m.score = n
		if peer < 0:
			return
		yard.answer.rpc_id(peer,"STRIKE!   •   10 / 10" if n == 10 else "Concrete bowling   •   %d / 10" % n)

func bowl_check():
	var ok: bool = await yard.loopback()
	await yard.ticks(10)
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	var at := Vector3(0,0,-25)
	g.locate.rpc_id(1,at + Vector3(0,2,5))
	await yard.ticks(5)
	g.rigs.request.rpc_id(1,"bowl",at)
	await yard.ticks(35)
	if not machines.has(id):
		print("BOWL: FAIL ",g.note)
		get_tree().quit(1)
		return
	var m: Dictionary = machines[id]
	var wheel = m.parts[0]
	var chair = m.parts[1]
	var remote = g.pieces[chair.index]
	g.command.rpc_id(1,"ride",chair.index,Vector3.ZERO)
	await yard.ticks(6)
	ok = ok and g.follow == chair.index and yard.riders.get(id) == chair.index
	for i in 10:
		ok = ok and m.parts[i+2].position.distance_to(m.rack[i]) < 0.1
	if not fault:
		g.rigs.request.rpc_id(1,"go",Vector3.ZERO)
	yard.eye.position = at + Vector3(6,3,-14)
	yard.eye.look_at(at + Vector3(0,1,-9))
	var spin := Vector2.ZERO
	var error := 0.0
	var seen := 0
	var local := 0
	for t in 215:
		if "--photos" in args and t in [57,88]:
			yard.hud.text = "OXGATE    /    CONCRETE BOWLING      •      %d / 10" % m.score
			await RenderingServer.frame_post_draw
			yard.get_viewport().get_texture().get_image().save_png("res://.test/bowl%d.png" % t)
		await yard.ticks(1)
		g.chase()
		spin = spin.max(Vector2(-wheel.basis.y.y, -g.pieces[wheel.index].basis.y.y))
		error = maxf(error, absf(wheel.position.distance_to(chair.position)-cfg.bowl.drop))
		if "--missing-pin" in args:
			g.pieces[m.parts[2].index].transform = Transform3D(Basis.IDENTITY,m.rack[0])
		local = maxi(local,pins_down(yard,m))
		seen = maxi(seen,pins_down(g,m))
	ok = ok and local == seen and m.score == local
	print("spin ",spin," score ",m.score," remote ",seen," drift ",error," distance ",at.z-chair.position.z," guest ",at.z-remote.position.z)
	ok = ok and minf(spin.x,spin.y) > 0.85 and m.score >= 3 and seen >= 3 and error < 0.08 and g.follow == chair.index
	ok = ok and at.z-maxf(chair.position.z,remote.position.z) > cfg.bowl.lane-1
	g.dismount.rpc_id(1)
	g.rigs.request.rpc_id(1,"pack",Vector3.ZERO)
	await yard.ticks(55)
	ok = ok and Proof.layout(yard) and Proof.layout(g)
	print("BOWL: ", "PASS" if ok else "FAIL")
	get_tree().quit(0 if ok else 1)
