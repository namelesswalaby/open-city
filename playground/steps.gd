extends RefCounted
const Proof = preload("res://playground/proof.gd")
var yard
var cfg: Dictionary
var runs := {}
var record := 0
var transfers := {}

func setup(place):
	yard = place
	cfg = yard.stock.steps

func airborne(p) -> bool:
	if p.freeze or p.sleeping or p.broken or p.queued or p.holder:
		return false
	# Clearance uses the rotated extent, so an upright beam resting on
	# one end does not count as an airborne foothold.
	var up: Vector3 = p.basis.transposed()*Vector3.UP
	return p.position.y - up.abs().dot(p.size())/2 > cfg.clearance and p.linear_velocity.length() > cfg.speed

func update(id: int, mount):
	if id in runs and not airborne(mount):
		var count: int = runs[id].visited.size()-1
		runs.erase(id)
		yard.answer.rpc_id(id, "Landed   •   %d hops   •   yard best %d" % [count,record])

func hop(id: int) -> String:
	if id not in yard.riders:
		return "E to board first"
	var p = yard.pieces[yard.riders[id]]
	if not airborne(p):
		return "Wait for lift-off   •   F launches your ride"
	var run: Dictionary = runs.get(id,{"visited":[p.index],"next":0})
	var now := Time.get_ticks_msec()
	if now < run.next:
		return "Catch your balance!"
	var best: float = cfg.reach*cfg.reach
	var next = null
	var occupied: Array = yard.riders.values()
	for target in yard.pieces:
		var distance: float = p.position.distance_squared_to(target.position)
		if distance >= best or target.index in run.visited or target.index in occupied or not airborne(target):
			continue
		best = distance
		next = target
	if not next:
		return "No new foothold within %.1f m" % cfg.reach
	# The request carries no position, target, score or player ID.
	if "--steps" in yard.args:
		# Snapshot before either impulse. Capture host positions at the
		# actual handoff, independent of the receive tick on the guest.
		transfers[id] = {"from_id":p.index,"to_id":next.index,
			"source":p.position,"destination":next.position,
			"takeoff":airborne(p),"catch":airborne(next)}
		if "--far-hop" in yard.args:
			transfers[id].destination += Vector3.RIGHT*80
	yard.riders[id] = next.index
	yard.driving.erase(id)
	yard.last_drive.erase(id)
	run.visited.append(next.index)
	run.next = now + cfg.pause_ms
	runs[id] = run
	var count: int = run.visited.size()-1
	record = maxi(record,count)
	yard.show_riders.rpc(yard.riders)
	yard.flash.rpc(p.position,cfg.pulse)
	yard.flash.rpc(next.position,cfg.pulse)
	p.apply_central_impulse(Vector3.DOWN*float(cfg.kick))
	next.apply_central_impulse(Vector3.UP*float(cfg.kick))
	return "SKY STEPS   •   %d hops   •   %s   •   yard best %d" % [count,next.kind,record]

func check():
	var ok: bool = await yard.loopback()
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	await yard.ticks(12)
	var first = yard.first("seat")
	var second = yard.pieces[first.index+1]
	yard.eye.position = second.position + Vector3.UP*4
	g.locate.rpc_id(1,first.position+Vector3.UP*4)
	await yard.ticks(5)
	yard.command.rpc_id(1,"ride",second.index,Vector3.ZERO)
	g.command.rpc_id(1,"ride",first.index,Vector3.ZERO)
	await yard.ticks(5)
	yard.hop.rpc_id(1)
	g.hop.rpc_id(1)
	await yard.ticks(5)
	ok = ok and g.follow == first.index and yard.follow == second.index and runs.is_empty()
	yard.burst()
	await yard.ticks(19)
	if "--frozen" in yard.args:
		for part in g.pieces:
			part.set_physics_process(false)
	var paths := {1:[second.index],id:[first.index]}
	for i in 3:
		yard.hop.rpc_id(1)
		g.hop.rpc_id(1)
		await yard.ticks(4)
		var positions := Proof.snapshot(g)
		var on_arrival: Dictionary = g.riders.duplicate()
		await yard.ticks(6)
		if "--fault" in yard.args:
			g.follow = first.index
		for peer in [1,id]:
			var mount: int = yard.riders.get(peer,-1)
			var side = yard if peer == 1 else g
			ok = ok and mount >= 0 and mount not in paths[peer] and side.follow == mount and g.riders.get(peer,-1) == mount
			if mount < 0 or not transfers.has(peer):
				ok = false
				continue
			var sample: Dictionary = transfers[peer]
			var span: float = sample.source.distance_to(sample.destination)
			var travel: float = g.pieces[mount].position.distance_to(positions[mount].origin)
			print("hop ",i," ",sample.source," -> ",sample.destination," span ",span," guest travel ",travel)
			ok = ok and sample.from_id == paths[peer].back() and sample.to_id == mount
			ok = ok and sample.takeoff and sample.catch and span < cfg.reach
			ok = ok and on_arrival.get(peer,-1) == mount and travel > 0.05
			paths[peer].append(mount)
			ok = ok and runs.get(peer,{}).get("visited",[]) == paths[peer]
			ok = ok and g.badges.has(peer) and g.badges[peer].get_parent() == g.pieces[mount]
		ok = ok and yard.follow != g.follow
	print("hops ", paths[1]," guest ", paths[id]," record ",record," ",g.note)
	ok = ok and record == 3 and "3 hops" in g.note
	if "--photos" in yard.args:
		yard.eye.position = yard.pieces[yard.follow].position + Vector3(3,3,10)
		yard.eye.look_at(yard.pieces[yard.follow].position)
		yard.hud.text = yard.note
		await RenderingServer.frame_post_draw
		yard.get_viewport().get_texture().get_image().save_png("res://playground/steps.png")
	if "--frozen" in yard.args:
		for part in g.pieces:
			part.set_physics_process(true)
	await yard.ticks(190)
	ok = ok and runs.is_empty()
	g.dismount.rpc_id(1)
	yard.dismount.rpc_id(1)
	await yard.ticks(8)
	yard.reset_all()
	await yard.ticks(42)
	ok = ok and g.follow == -1 and yard.follow == -1 and Proof.layout(yard) and Proof.layout(g)
	print("STEPS: ", "PASS" if ok else "FAIL")
	yard.get_tree().quit(0 if ok else 1)
