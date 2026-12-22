extends RefCounted
const Proof = preload("res://playground/proof.gd")
var rigs
var yard
var c: Dictionary
static var tones := {}
var heard := []

func setup(tools):
	rigs = tools
	yard = tools.yard
	c = rigs.cfg.cradle
	if tones.is_empty():
		tune()

func build(peer: int, at: Vector3) -> String:
	var parts: Array = rigs.take(["tube","tube","tube","tube","tube","ring","ring","ring","ring","ring","tyre","tyre","tyre","tyre","short","short"])
	if parts.is_empty():
		return "Need five rings, five tubes, two shorts and four tyres"
	var length: float = parts[0].size().x
	var spacing: float = c.pad + (parts[5].size().x+parts[10].size().x)/2 + c.gap
	for i in range(-2,3):
		var point := at + Vector3.RIGHT * (i*spacing)
		if not rigs.free_site(point,spacing+c.margin) or point.length() > rigs.cfg.bound:
			return "Find clear ground with room to swing on both sides"
	var top: Vector3 = at + Vector3.UP * (length+parts[0].size().y/2)
	for i in 2:
		var x := (2*i-1)*length
		rigs.park(parts[i],at+Vector3(x,length/2,-c.post),Basis(Vector3.BACK,PI/2))
		rigs.park(parts[i+14],top+Vector3(x,-parts[0].size().y,-c.post/2),Basis(Vector3.UP,PI/2))
	for i in 3:
		rigs.park(parts[i+2],top + Vector3.RIGHT*((i-1)*length))
	var rings := parts.slice(5,10)
	for i in rings.size():
		var ring = rings[i]
		var pivot: Vector3 = top + Vector3.RIGHT*((i-2)*spacing)
		var beam = parts[3+roundi((pivot.x-top.x)/length)]
		rigs.park(ring,pivot-Vector3.UP*float(rigs.cfg.sling.drop))
		rigs.free_part(ring)
		rigs.hinge(beam,ring,pivot,true)
		if i < rings.size()-1:
			# A real tyre welded just proud of the rim takes the impact.
			var pad = parts[i+10]
			var offset := Vector3.RIGHT*float(c.pad)
			rigs.park(pad,ring.position+offset)
			yard.pin(ring.index,pad.index,offset,Vector3.ZERO,true)
	rigs.remember(peer,"cradle",parts,at)
	var m: Dictionary = rigs.machines[peer]
	m.rings = rings
	m.spacing = spacing
	m.left = true
	return "Five bells   •   E ride the right ring   •   L pull from the left"

func kick(m: Dictionary) -> String:
	var ring = m.rings.front() if m.left else m.rings.back()
	if m.state == "listening" and Time.get_ticks_msec()-m.since < yard.stock.relay.timeout*1000:
		return "Listen for five notes   •   X cuts a hanger   •   P packs"
	if not yard.links.any(func(link): return link[1] == ring.index):
		return "Hanger cut   •   P packs the cradle"
	if ring.linear_velocity.length() > c.max:
		return "Let it swing back first"
	ring.apply_central_impulse((Vector3.LEFT if m.left else Vector3.RIGHT)*ring.mass*float(c.kick))
	m.state = "listening"
	m.since = Time.get_ticks_msec()
	m.next = 0
	m.direction = 1 if m.left else -1
	m.left = not m.left
	return "Listen for the high note   •   L pulls the other end"

# Only the first ring is pulled. The last ring gets a powered kick after
# all five have moved in sequence and the bumper has pushed it off centre.
func listen(m: Dictionary):
	if m.state != "listening":
		return
	var i: int = m.next if m.direction > 0 else 4-m.next
	var p = m.rings[i]
	var displacement: float = (p.position.x - m.at.x - (i-2)*m.spacing)*m.direction
	if displacement*(-1 if m.next == 0 else 1) <= c.trip:
		return
	rigs.chime.rpc(p.index,m.next)
	m.next += 1
	if m.next == m.rings.size():
		m.state = "sounding"
		p.apply_central_impulse(Vector3.RIGHT * float(m.direction*c.boost*p.mass))
		yard.flash.rpc(p.position,p.size().x)
		if m.kind == "cradle" and rigs.relay.owner == 0:
			yard.answer.rpc("Five bells!   •   L reverse   •   E bail out")

func tune():
	for pitch in c.notes.size():
		var sound := AudioStreamWAV.new()
		sound.mix_rate = int(c.rate)
		sound.format = AudioStreamWAV.FORMAT_16_BITS
		var data := PackedByteArray()
		data.resize(2*int(c.duration*c.rate))
		for i in data.size()/2:
			var t: float = i/c.rate
			var a: float = TAU*t*c.notes[pitch]
			var wave := (sin(a)+sin(a*c.overtone)*exp(-t*c.decay))*exp(-t*c.decay)
			data.encode_s16(i*2,clampi(roundi(wave*c.volume*32767),-32767,32767))
		sound.data = data
		tones[pitch] = sound

func strike(index: int, pitch: int):
	if rigs.demo:
		heard.append(pitch)
	var voice := AudioStreamPlayer3D.new()
	voice.stream = tones[pitch]
	voice.max_distance = c.audible
	voice.unit_size = yard.stock.reach
	yard.pieces[index].add_child(voice)
	voice.finished.connect(voice.queue_free)
	voice.play()

func check():
	var ok: bool = await yard.loopback()
	var g = yard.guest
	var id: int = g.multiplayer.get_unique_id()
	var at := Vector3(0,0,-26)
	await yard.ticks(12)
	g.locate.rpc_id(1,at+Vector3(3,2,6))
	await yard.ticks(6)
	g.rigs.request.rpc_id(1,"cradle",at)
	await yard.ticks(38)
	if not rigs.machines.has(id):
		print("CRADLE: FAIL ",g.note)
		yard.get_tree().quit(1)
		return
	var m: Dictionary = rigs.machines[id]
	var last = m.rings.back()
	g.command.rpc_id(1,"ride",last.index,Vector3.ZERO)
	await yard.ticks(8)
	ok = ok and yard.links.size() == 9 and g.markers.size() == 19 and g.follow == last.index and yard.riders.get(id) == last.index
	if rigs.fault:
		m.rings[2].freeze = true
	yard.eye.position = at+Vector3(2,5,11)
	yard.eye.look_at(at+Vector3.UP*2)
	yard.hud.text = "FIVE BELLS     /     2,700 KG     •     GUEST ABOARD"
	g.rigs.request.rpc_id(1,"go",Vector3.ZERO)
	var starts := [[],[]]
	var peaks := [[],[]]
	for n in 2:
		for ring in m.rings:
			starts[n].append(-1)
			peaks[n].append(0.0)
	for tick in 220:
		await yard.ticks(1)
		for n in 2:
			var side = [yard,g][n]
			for i in 5:
				var p = side.pieces[m.rings[i].index]
				var travel: float = (p.position.x - at.x - (i-2)*m.spacing)*(-1 if i == 0 else 1)
				if starts[n][i] < 0 and travel > 0.045:
					starts[n][i] = tick
				peaks[n][i] = maxf(peaks[n][i],travel)
		if "--photos" in rigs.args and tick == 30:
			await RenderingServer.frame_post_draw
			yard.get_viewport().get_texture().get_image().save_png("res://playground/bells.png")
	print("first motion ",starts," peak ",peaks," bells ",heard," ",g.rigs.cradle.heard)
	ok = ok and heard == [0,1,2,3,4] and heard == g.rigs.cradle.heard and tones.size() == 5
	for n in 2:
		for i in 5:
			ok = ok and starts[n][i] >= 0 and (i == 0 or starts[n][i] > starts[n][i-1])
		ok = ok and peaks[n][4] > c.min_travel
	ok = ok and g.follow == last.index and yard.riders.get(id) == last.index
	g.dismount.rpc_id(1)
	await yard.ticks(6)
	g.rigs.request.rpc_id(1,"pack",Vector3.ZERO)
	await yard.ticks(42)
	ok = ok and Proof.layout(yard) and Proof.layout(g) and g.follow == -1 and rigs.used.is_empty()
	print("CRADLE: ", "PASS" if ok else "FAIL")
	yard.get_tree().quit(0 if ok else 1)
