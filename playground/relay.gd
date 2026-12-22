extends RefCounted

# Negative keys are local subassemblies. No network peer owns these slots.
const THROW := -1
const SLING := -2
const TRACK := -3
const CHAIN := -4
const BOWL := -5
const CRADLE := -6
const SLOTS := [THROW, SLING, TRACK, CHAIN, BOWL, CRADLE]
const Proof = preload("res://playground/proof.gd")
enum Phase { READY, THROWING, SWINGING, DRIVING, DROPPING, TOPPLING, ROLLING, RINGING, FINALE, JAM }
var phase := Phase.READY
var owner := 0
var rigs
var yard
var c: Dictionary
var machine: Dictionary
var started := 0

func setup(tools):
	rigs = tools
	yard = rigs.yard
	c = yard.stock.relay
	machine = rigs.machines

func build(peer: int) -> String:
	if not machine.is_empty() or not Proof.layout(yard):
		return "6 needs the whole yard at rest   •   host Shift R restores it"
	owner = peer
	phase = Phase.READY
	rigs.catapult(THROW,yard.vec(c.throw),"tyre")
	rigs.sling(SLING,yard.vec(c.sling))
	for kind in ["straight","right","straight"]:
		rigs.track(TRACK,yard.vec(c.track),kind)
	if TRACK in machine:
		rigs.start(TRACK)
	rigs.chain(CHAIN,yard.vec(c.chain))
	# Ten short tubes leave enough timber for three complete domino piles.
	rigs.bowl(BOWL,yard.vec(c.bowl),true)
	var assembly: String = rigs.cradle.build(CRADLE,yard.vec(c.cradle))
	if rigs.demo:
		print(assembly)
	if machine.size() != SLOTS.size() or machine[TRACK].parts.size() != 4:
		dismiss(true)
		return "Incomplete relay   •   check the stock and clearances"
	yard.overview.rpc_id(peer)
	return "THE WHOLE LOT   •   E ride any seat   •   L start   •   P pack"

func dismiss(pack := false):
	if not owner:
		return
	owner = 0
	for slot in SLOTS:
		if pack:
			rigs.recycle(slot)
		else:
			rigs.clear(slot)

func control(peer: int, action: String) -> String:
	if peer != owner:
		return "Whole yard in use   •   E to ride along"
	if action == "pack":
		if not yard.riders.is_empty() or yard.pieces.any(func(p): return p.holder != 0):
			return "Drop loose parts and hop off first"
		dismiss(true)
		return "Rides packed   •   host Shift R restores scattered stock"
	if action != "go" or phase != Phase.READY:
		return "L starts once   •   P packs the rides"
	var reply: String = rigs.start(THROW)
	if machine[THROW].state == "throwing":
		started = Time.get_ticks_msec()
		phase = Phase.THROWING
	return reply

func signal_at(next: Phase, p, message: String):
	phase = next
	yard.flash.rpc(p.position,c.signal)
	yard.answer.rpc(message)
	if rigs.demo:
		print("relay ",phase," ",message)

func step():
	if not owner or phase in [Phase.READY,Phase.FINALE,Phase.JAM]:
		return
	if Time.get_ticks_msec()-started > c.timeout*1000:
		phase = Phase.JAM
		yard.answer.rpc("Relay stalled   •   P pack   •   host Shift R reset")
		return
	var arm: Dictionary = machine[THROW]
	var chair = machine[SLING].parts.back()
	var track: Dictionary = machine[TRACK]
	var car = track.parts.back()
	var bend = track.parts[1]
	var beams: Array = machine[CHAIN].parts
	var wheel: Dictionary = machine[BOWL]
	match phase:
		Phase.THROWING:
			var tyre = arm.parts.back()
			if arm.state == "spent" and tyre.position.y > yard.stock.rigs.thrower.height + c.lift*0.5:
				rigs.start(SLING)
				signal_at(Phase.SWINGING,chair,"1   Tyre away   •   watch the swing")
		Phase.SWINGING:
			if absf(chair.position.z - machine[SLING].at.z) > c.arc:
				signal_at(Phase.DRIVING,car,"2   Full arc   •   coaster away")
		Phase.DRIVING:
			car.apply_central_force(-car.basis.z * float(yard.stock.motor))
			var seam: Vector3 = track.parts[0].to_global(track.parts[0].station(-0.5).origin)
			if Proof.on_curve(bend,car) and car.position.distance_to(seam) > c.depth:
				rigs.collapse(TRACK)
				signal_at(Phase.DROPPING,bend,"3   On the bend   •   splice released")
		Phase.DROPPING:
			if bend.position.y < rigs.cfg.track_height - c.fall:
				rigs.start(CHAIN)
				signal_at(Phase.TOPPLING,beams.front(),"4   Track down   •   three piles to go")
		Phase.TOPPLING:
			if beams.back().basis.y.y < c.tilt:
				rigs.start(BOWL)
				signal_at(Phase.ROLLING,wheel.parts[0],"5   Last timber   •   concrete rolling")
		Phase.ROLLING:
			if wheel.score >= c.pins and wheel.parts[0].position.z < wheel.at.z - rigs.cfg.bowl.lane*0.75:
				rigs.start(CRADLE)
				signal_at(Phase.RINGING,machine[CRADLE].rings.front(),"6   Steel down   •   listen for five bells")
		Phase.RINGING:
			var bells: Dictionary = machine[CRADLE]
			var last = bells.rings.back()
			if bells.state == "sounding" and last.position.x - bells.at.x - 2*bells.spacing > c.bell_arc:
				signal_at(Phase.FINALE,last,"7   High note   •   lift off!")
				for slot in SLOTS:
					for p in machine[slot].parts:
						if not p.holder:
							rigs.free_part(p)
				for link in yard.links.duplicate():
					if link[0] in rigs.used and link[1] in rigs.used:
						link[2].free()
						yard.links.erase(link)
				yard.sync_links()
				var count: int = yard.burst()
				yard.answer.rpc("THE WHOLE LOT   •   %d airborne   •   host Shift R resets" % count)

func check():
	var ok: bool = await yard.loopback()
	await yard.ticks(12)
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	g.rigs.request.rpc_id(1,"relay",Vector3.ZERO)
	await yard.ticks(38)
	if owner != id:
		print("RELAY: FAIL ",g.note)
		yard.get_tree().quit(1)
		return
	var car = machine[TRACK].parts.back()
	g.locate.rpc_id(1,car.position+Vector3.UP*3)
	await yard.ticks(6)
	g.command.rpc_id(1,"ride",car.index,Vector3.ZERO)
	await yard.ticks(6)
	ok = ok and yard.riders.get(id) == car.index and g.follow == car.index
	yard.overview()
	if rigs.fault:
		machine[SLING].parts.back().freeze = true
	g.rigs.request.rpc_id(1,"go",Vector3.ZERO)
	var sightings := [[],[]]
	for times in sightings:
		times.resize(8)
		times.fill(-1)
	var pins := [0,0]
	var rack: Dictionary = machine[BOWL]
	var bells: Dictionary = machine[CRADLE]
	var before := []
	var final_tick := -1
	var photo := false
	var finished := false
	for tick in 900:
		await yard.ticks(1)
		if not owner or (rigs.fault and tick >= 200 and phase == Phase.SWINGING):
			break
		if final_tick < 0 and phase == Phase.FINALE:
			final_tick = tick
			before = [Proof.snapshot(yard),Proof.snapshot(g)]
			continue
		if final_tick >= 0:
			if tick == final_tick+18 and "--photos" in rigs.args:
				yard.eye.position = Vector3(-3,22,12)
				yard.eye.look_at(Vector3(0,4,-10))
				yard.hud.text = "THE WHOLE LOT     /     07     •     LIFT OFF"
				await RenderingServer.frame_post_draw
				yard.get_viewport().get_texture().get_image().save_png("res://playground/air.png")
			if tick == final_tick+24:
				finished = true
				for n in 2:
					var moved := Proof.moved([yard,g][n],before[n])
					print("finale ",n," moved ",moved)
					ok = ok and moved == 161
				break
			continue
		for n in 2:
			var side = [yard,g][n]
			var stock = side.pieces
			var tyre = stock[machine[THROW].parts.back().index]
			var swing = stock[machine[SLING].parts.back().index]
			var bend = stock[machine[TRACK].parts[1].index]
			var beam = stock[machine[CHAIN].parts.back().index]
			var wheel = stock[machine[BOWL].parts[0].index]
			var far = stock[bells.rings.back().index]
			if n == 1 and ("--no-pins" in rigs.args or "--two-pins" in rigs.args):
				for k in range(2 if "--two-pins" in rigs.args else 0,rack.rack.size()):
					stock[rack.parts[k+2].index].transform = Transform3D(Basis(Vector3.BACK,PI/2),rack.rack[k])
			var down: int = rigs.pins_down(side,rack)
			pins[n] = maxi(pins[n],down)
			var observed := [
				tyre.position.y > rigs.cfg.thrower.height + c.lift*0.5,
				absf(swing.position.z-machine[SLING].at.z) > c.arc*0.9,
				Proof.on_curve(bend,stock[car.index]) and side.riders.get(id) == car.index,
				bend.position.y < rigs.cfg.track_height-c.fall,
				beam.basis.y.y < c.tilt,
				wheel.position.z < rack.at.z-rigs.cfg.bowl.lane*0.75,
				down >= c.pins,
				far.position.x-bells.at.x-2*bells.spacing > rigs.cfg.cradle.min_travel
			]
			if n == 1 and "--reverse" in rigs.args:
				for k in 2:
					var tmp = observed[k]
					observed[k] = observed[4-k]
					observed[4-k] = tmp
			# Record every first sighting, even if its predecessor is missing.
			# Never allow a later replay or a flying pin to repair the order.
			for k in observed.size():
				if observed[k] and sightings[n][k] < 0:
					sightings[n][k] = tick
		if "--photos" in rigs.args and not photo and phase == Phase.TOPPLING:
			photo = true
			yard.hud.text = "THE WHOLE LOT     /     04     •     TIMBER"
			await RenderingServer.frame_post_draw
			yard.get_viewport().get_texture().get_image().save_png("res://playground/relay.png")
	print("first sightings ",sightings," pins ",pins," at ",final_tick," rider ",g.follow)
	ok = ok and finished and final_tick >= 0 and g.follow == car.index
	for n in 2:
		ok = ok and pins[n] >= c.pins
		for k in sightings[n].size():
			ok = ok and sightings[n][k] >= 0 and (k == 0 or sightings[n][k] > sightings[n][k-1])
	ok = ok and rigs.cradle.heard == [0,1,2,3,4] and g.rigs.cradle.heard == rigs.cradle.heard
	yard.reset_all()
	await yard.ticks(45)
	ok = ok and not owner and machine.is_empty() and rigs.used.is_empty() and Proof.layout(yard) and Proof.layout(g) and g.follow == -1
	print("RELAY: ", "PASS" if ok else "FAIL")
	yard.get_tree().quit(0 if ok else 1)
