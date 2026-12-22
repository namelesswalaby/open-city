extends MultiMeshInstance3D

# A fixed ring buffer on each peer. One draw for overlapping blasts,
# breakage and ride signals. Reuse the oldest slot if the yard is flooded.
var origins := PackedVector3Array()
var radii := PackedFloat32Array()
var ages := PackedFloat32Array()
var life: float
var capacity: int
var head := 0
var count := 0

func setup(stock: Dictionary):
	life = stock.flash_time
	capacity = maxi(1,int(stock.flash_count))
	origins.resize(capacity)
	radii.resize(capacity)
	ages.resize(capacity)
	var mesh := TorusMesh.new()
	mesh.rings = 20
	mesh.ring_segments = 6
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(stock.flash)
	mesh.material = mat
	multimesh = MultiMesh.new()
	multimesh.mesh = mesh
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.instance_count = capacity
	multimesh.visible_instance_count = 0
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	set_process(false)

func emit(at: Vector3, radius: float):
	var slot := (head+count)%capacity
	if count == capacity:
		head = (head+1)%capacity
	else:
		count += 1
	origins[slot] = at
	radii[slot] = radius
	ages[slot] = 0
	set_process(true)

func _process(delta: float):
	var shown := 0
	for j in count:
		var i := (head+j)%capacity
		ages[i] += delta
		if ages[i] >= life:
			continue
		var radius := lerpf(1,radii[i],ages[i]/life)
		multimesh.set_instance_transform(shown,Transform3D(Basis.from_scale(Vector3.ONE*radius),origins[i]))
		shown += 1
	head = (head+count-shown)%capacity
	count = shown
	multimesh.visible_instance_count = shown
	if count == 0:
		set_process(false)

func check(yard):
	var ok: bool = await yard.loopback()
	await yard.ticks(12)
	for i in capacity+1:
		yard.flash.rpc(Vector3(i,1,0),yard.stock.blast_radius)
	await yard.ticks(5)
	if "--fault" in yard.args:
		yard.guest.pulses.hide()
	for side in [yard,yard.guest]:
		var batch = side.pulses
		var draws: MultiMesh = batch.multimesh
		print("pulse count ",draws.visible_instance_count," visible ",batch.is_visible_in_tree())
		ok = ok and batch.is_visible_in_tree() and draws.visible_instance_count == capacity
		for i in capacity:
			var pose := draws.get_instance_transform(i)
			ok = ok and pose.origin.x == i+1 and pose.basis.x.length() > 1.0
	await yard.ticks(30)
	for side in [yard,yard.guest]:
		ok = ok and side.pulses.multimesh.visible_instance_count == 0 and not side.pulses.is_processing()
	print("PULSES: ", "PASS" if ok else "FAIL")
	yard.get_tree().quit(0 if ok else 1)
