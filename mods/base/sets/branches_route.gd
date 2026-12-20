extends RefCounted
## Freestanding or parapet-mounted signs. The foot is on a verge or
## coping, never in a travel lane. All artwork uses its native aspect.
const SIZES := {
	"fields_second": Vector2(4.2,1.12), "town_fourth": Vector2(4.2,1.12),
	"lake_turn_l": Vector2(3.6,1.12), "approach_ahead": Vector2(3,.94),
	"service_turn_l": Vector2(3,.94), "service_turn_r": Vector2(3,.94),
	"garage_entry": Vector2(4.2,.9), "deck_split": Vector2(2.6,.98),
	"residents_turn_r": Vector2(2.2,.5), "exit_ahead": Vector2(1.8,.5),
	"water_arrival": Vector2(2.2,.64), "crossing": Vector2(1.2,.56),
}


static func panel(root: Node3D, label: String, foot: Vector3, facing: Vector3, rise: float, hanging := false, frame := false) -> void:
	var ink := load("res://mods/base/sets/branches_signs/" + label + ".svg") as Texture2D
	var size: Vector2 = SIZES.get(label,Vector2(1.666,.445))
	var board := Node3D.new()
	board.name = label
	board.transform = Transform3D(Basis.looking_at(-facing.normalized()),foot)
	root.add_child(board,true)
	if hanging:
		# The board is just under the P2 slab. Leave more than 2.49 m clear.
		size *= .86
	var reach := 180.0 if size.x >= 3 else 76.0
	var box := BoxMesh.new()
	box.size = Vector3(size.x+.046,size.y+.046,.072)
	var rim := StandardMaterial3D.new()
	rim.albedo_color = Color("bd944c")
	rim.metallic = .55
	box.material = rim
	mount(board,box,Vector3(0,rise,0),reach)
	var shaft := BoxMesh.new()
	var height := .10 if hanging else rise-size.y*.5+.30
	shaft.size = Vector3(.085,height,.085)
	var post := StandardMaterial3D.new()
	post.albedo_color = Color("254a43")
	shaft.material = post
	var centre := rise+size.y*.5+.05 if hanging else height*.5-.30
	var spread := size.x*.32
	if not frame:
		for side in [-1,1]:
			mount(board,shaft,Vector3(side*spread,centre,0),reach)
	# Powder-coated backs avoid bright blank panels on the return trip.
	var back := BoxMesh.new()
	back.size = Vector3(size.x,size.y,.012)
	back.material = post
	mount(board,back,Vector3(0,rise,-.04),reach)
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	paint.albedo_texture = ink
	var face := QuadMesh.new()
	face.size = size
	face.material = paint
	mount(board,face,Vector3(0,rise,.038),reach)


static func mount(board: Node3D, mesh: Mesh, p: Vector3, reach: float) -> void:
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.position = p
	item.visibility_range_end = reach
	item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	board.add_child(item)


# The ramp cutting hides both verge boards on approach. Carry the two
# full-size faces over the apron instead. Bearings are outside the tread.
static func apron(root: Node3D) -> void:
	var frame := Node3D.new()
	frame.name = "RampHeader"
	frame.position = Vector3(98,17.5,63.5)
	root.add_child(frame)
	var green := StandardMaterial3D.new()
	green.albedo_color = Color("254a43")
	var beam := BoxMesh.new()
	beam.size = Vector3(12.8,1.23,.22)
	beam.material = green
	mount(frame,beam,Vector3(0,4.30,0),110)
	var bronze := BoxMesh.new()
	bronze.size = Vector3(12.84,.06,.26)
	var brass := StandardMaterial3D.new()
	brass.albedo_color = Color("bd944c")
	bronze.material = brass
	for y in [3.7,4.90]:
		mount(frame,bronze,Vector3(0,y,0),110)
	var leg := BoxMesh.new()
	leg.size = Vector3(.22,4.1,.24)
	leg.material = green
	for x in [-6.25,6.36]:
		mount(frame,leg,Vector3(x,2.05,0),110)
	panel(root,"garage_entry",Vector3(100.6,17.5,63.345),Vector3.FORWARD,4.3,false,true)
	panel(root,"deck_split",Vector3(95.6,17.5,63.345),Vector3.FORWARD,4.3,false,true)
	panel(root,"exit_ahead",Vector3(100,17.5,63.655),Vector3.BACK,4.3,false,true)
	panel(root,"reservoir_ahead",Vector3(103.12,17.5,63.655),Vector3.BACK,4.3,false,true)
