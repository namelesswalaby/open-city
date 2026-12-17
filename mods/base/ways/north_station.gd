## A06. Local Z is metres south of the map edge. All public floors share one datum.
extends Node3D

const BRICK = "994e38"
const TILE = "cead83"
const STONE = "ded4b7"
const TEAL = "16514d"
const INK = "132e32"
const GLASS = "456570"
const TRIM = "71948b"
const WOOD = "ae6b37"
const DARK = "293235"
const PAINT = "fff4d5"
const GOLD = "f8bd41"
const RED = "aa3023"
const ROAD = "454950"
var mesh := SurfaceTool.new()
var glow := SurfaceTool.new()
var panes := SurfaceTool.new()
var collision := PackedVector3Array()
var city
var seat_places := {}

func build(land) -> void:
	city = land
	position = Vector3(0,29.5,-10450)
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	glow.begin(Mesh.PRIMITIVE_TRIANGLES)
	panes.begin(Mesh.PRIMITIVE_TRIANGLES)
	_roads()
	_wing()
	_release()
	_gallery()
	_hall()
	_details()
	var picture := MeshInstance3D.new()
	picture.mesh = mesh.commit()
	picture.mesh.surface_set_material(0,_material(false))
	glow.commit(picture.mesh)
	picture.mesh.surface_set_material(1,_material(true))
	add_child(picture)
	var windows := MeshInstance3D.new()
	windows.mesh = panes.commit()
	var glass := _material(false)
	glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass.albedo_color = Color(0.69,0.86,0.89,0.28)
	glass.roughness = 0.17
	glass.metallic = 0.23
	windows.material_override = glass
	windows.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(windows)
	var shell := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var sides := ConcavePolygonShape3D.new()
	sides.backface_collision = true
	sides.set_faces(collision)
	shape.shape = sides
	shell.add_child(shape)
	add_child(shell)

func _material(lit: bool) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	if lit:
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return mat

func _face(a: Vector3,b: Vector3,c: Vector3,d: Vector3,col,solid=false,lit=false) -> void:
	var tool = panes if col == "b6dcdf" else (glow if lit else mesh)
	tool.set_color(Color(col))
	tool.set_normal((d-a).cross(b-a).normalized())
	for v in [a,b,c,a,c,d]:
		tool.add_vertex(v)
		if solid:
			collision.append(v)

func _box(x,z,w,d,y,h,col,solid=false,lit=false) -> void:
	var l := Vector3(x-w*.5,y,z-d*.5)
	var r := Vector3(x+w*.5,y+h,z+d*.5)
	var u: Vector3 = Vector3.UP*h
	var e: Vector3 = Vector3.RIGHT*w
	var s: Vector3 = Vector3.BACK*d
	_face(l+u,l+u+e,r,l+u+s,col,solid,lit)
	_face(l,l+s,l+s+e,l+e,col,solid,lit)
	_face(l,l+e,l+e+u,l+u,col,solid,lit)
	_face(r,r-u,r-u-e,r-e,col,solid,lit)
	_face(l,l+u,l+u+s,l+s,col,solid,lit)
	_face(r,r-s,r-s-u,r-u,col,solid,lit)

func _text(x,z,y,t,height,angle=0,col=PAINT,distance=62) -> void:
	var label := Label3D.new()
	label.text = t
	label.font_size = 88
	label.outline_size = 1
	label.pixel_size = height/68.0
	label.modulate = Color(col)
	label.position = Vector3(x,y,z)
	label.rotation.y = angle
	label.visibility_range_end = distance
	label.visibility_range_end_margin = 6
	add_child(label)

func _light(x,z,y,r,energy=0.85) -> void:
	var bulb := OmniLight3D.new()
	bulb.light_color = Color("ffdfac")
	bulb.omni_range = r
	bulb.light_energy = energy
	bulb.position = Vector3(x,y,z)
	bulb.distance_fade_enabled = true
	bulb.distance_fade_begin = 48
	bulb.distance_fade_length = 18
	add_child(bulb)

func _tube(x,z,y,length=2.1) -> void:
	_box(x,z,length+.16,.38,y,.12,DARK)
	_box(x,z,length,.25,y-.045,.05,"fff4cf",false,true)

func _roof(x,z,w,d,y) -> void:
	_box(x,z,w,d,y,.28,STONE,true)
	_box(x,z,w+.12,d+.12,y+.18,.48,TEAL)
	_box(x,z,w+.16,d+.16,y+.6,.08,TRIM)
	_box(x,z,w-.38,d-.38,y+.68,.04,DARK)

func _window(x,z,w,h,y,angle=0) -> void:
	var side = angle != 0
	_box(x,z,.11 if side else w,w if side else .11,y,h,"b6dcdf",true)
	for b in [y,y+h,y+h*.75]:
		_box(x,z,.2 if side else w,w if side else .2,b,.075,TRIM)
	for i in range(ceil(w/1.65)+1):
		var a = w*(float(i)/ceil(w/1.65)-.5)
		_box(x if side else x+a,z+a if side else z,.16,.16,y,h,INK)

func _wing() -> void:
	# Two enclosed courts break up the north range. Separate transfer and intake porches.
	for row in [[759.5,53.5,19,17,-1.5],[759.5,79,19,24,-1.5],[809,51,78,12,0],
			[776,77,14,28,-1.5],[816,69.5,14,25,0],[835.5,69.5,25,25,0],[797,85,28,12,0]]:
		var x = row[0]
		var z = row[1]
		var w = row[2]
		var d = row[3]
		var y = row[4]
		_box(x,z,w,d,y-1,5.7,BRICK,true)
		_roof(x,z,w+.85,d+.85,y+4.7)
		_box(x,z,w+.15,d+.15,y+3.6,.7,GLASS)
		for i in range(1,int(w/3)):
			_box(x-w*.5+i*3,z,.22,d+.28,y,4.7,TILE)
		_box(x-2,z,3,2,y+5.42,.95,TRIM)
		_box(x-2,z,3.2,2.2,y+6.35,.11,DARK)
	_box(796,70.5,28,7,4.25,.45,TEAL,true)
	for i in 6:
		for z in [67.5,73.5]:
			_box(784+4*i,z,.22,.22,-1.5,5.8,INK,true)
	for z in [54,78]:
		_box(744,z,12,11,-3.0,1.52,STONE,true)
		_box(747,z,6,10,1.92,.44,TEAL,true)
		_box(749.9,z,.28,4,-1.5,3.25,INK)
		for offset in [-1,1]:
			_box(749.74,z+offset,.08,1.9,-1.47,2.93,TEAL)
			_box(749.68,z+offset,.07,1.6,-.16,1.17,GLASS)
			_box(749.63,z+offset*.27,.09,.06,-.77,.58,TILE)
			_box(749.64,z+offset,.08,1.8,-1.4,.37,TRIM)
			_box(749.78,z+offset*4.25,.41,3.5,-.2,1.19,INK)
			_window(749.51,z+offset*4.25,3.38,1.06,-.15,1)
		_box(749.7,z-2.44,.33,.5,-.49,.79,TRIM)
		_box(749.5,z-2.44,.08,.38,-.11,.3,DARK)
		_box(749.5,z-2.44,.08,.19,-.35,.18,GOLD)
		_tube(746.1,z,1.78,2.85)
		for a in [-4,4]:
			_box(744.4,z+a,.32,.32,-1.5,3.5,STONE,true)
		_box(744,z,.12,9.4,1.5,.8,INK)
		_text(743.9,z,1.9,"COURT   /   TRANSFER" if z==54 else "NORTH   /   INTAKE",.41,-PI/2)
		_light(747,z,1.45,7)
	_window(848.04,65,33,1.5,1.25,1)
	_window(797,91.04,24,1.45,1.18)
	_box(797,91.24,21,.26,3,.96,INK)
	_text(797,91.41,3.48,"PLANETARY   SECURITY     /     NORTH",.58)

func _release() -> void:
	_box(839,90,18,16,-.16,.22,"b8ad92",true)
	_roof(839,90,19,17,4.35)
	for x in [830,848]:
		_box(x,90,.28,16,0,4.4,BRICK,true)
	for z in range(83,98):
		_box(847.8,z,.21,.94,.25,3.9,WOOD)
		_box(847.68,z,.07,.075,.25,3.9,TILE)
	for x in range(831,848):
		_box(x,90,.016,16,.061,.002,"8f8878")
	for z in range(83,98):
		_box(839,z,18,.016,.061,.002,"8f8878")
	for a in [[835.85,11.7],[846.15,3.7]]:
		_box(a[0],98,a[1],.28,0,.79,TEAL,true)
		_window(a[0],98,a[1],2.05,.79)
	_box(839,98,18,.35,2.84,1.55,STONE,true)
	_box(843,97.7,6.6,.22,2.68,.94,INK,true)
	_text(843,97.78,3.99,"PORT ACCORD    /    NORTH ARRIVALS",.23,PI,INK)
	_box(843,97.57,6.6,.06,2.68,.07,GOLD)
	_text(843,97.55,3.19,"←   Cars       ↑   Pickups",.37,PI)
	_box(843,96.87,2.62,2.2,.065,.013,INK)
	_box(843,98.25,6.1,.25,2.79,.75,TEAL)
	_text(843,98.4,3.17,"RELEASE   /   KEYS",.34)
	_box(847.55,92,.14,8.8,1.17,2.05,TEAL)
	_text(847.46,92,2.55,"PORT   ACCORD",.24,-PI/2,GOLD)
	_text(847.46,92,1.95,"North Arrivals",.58,-PI/2)
	_box(839.5,82.1,2.4,.22,.02,2.82,INK)
	_text(839.5,82.24,1.84,"STAFF",.22)
	_box(833.15,90,1.06,11.5,.06,1,TEAL,true)
	_box(833.15,90,1.23,11.7,1.06,.12,WOOD)
	_box(833.78,90,.04,11.7,1.13,.055,TILE)
	_box(830.25,90,.2,10,1.05,2.05,INK)
	for i in 18:
		var z = 85.75+.5*i
		_box(830.39,z,.12,.44,1.24,1.63,WOOD)
		_box(830.47,z,.09,.28,2.45,.19,STONE)
		_text(830.53,z,2.55,"%02d"%(i+1),.13,PI/2,INK,15)
		_box(830.54,z,.17,.05,2.06,.07,DARK)
		if i%4:
			_box(830.63,z,.02,.11,1.86,.23,GOLD)
	for z in [85,89,93]:
		_box(833,z,.45,.73,1.18,.56,DARK)
		_box(833.25,z+.82,.33,.45,1.18,.045,PAINT)
	_box(833,90,.23,10.3,2.65,.75,TEAL)
	_text(833.14,90,3.02,"BELONGINGS     /     VEHICLE KEYS",.35,PI/2)
	for x in [835,843]:
		for z in [85,90,95]:
			_tube(x,z,4.19,3.3)
			_light(x,z,3.85,7,1.15)

func _gallery() -> void:
	_box(843,139,4.4,82,-.09,.14,STONE,true)
	_box(843,139,5.12,82,3.38,.24,TEAL,true)
	_box(843,139,5.16,82,3.59,.08,TRIM)
	for x in [840.92,845.08]:
		_box(x,139,.12,82,3.08,.33,INK)
		_box(x,139,.1,82,.051,.006,GOLD)
	for z in range(100,180,6):
		for x in [841,845]:
			_box(x,z,.17,.17,.03,3.35,TEAL,true)
			_box(x,z,.26,.26,0,.41,DARK)
		_box(843,z,4.5,.18,3.12,.27,TRIM)
		_tube(843,z+1,3.24)
		_light(843,z+1,3,6)
		_box(843,z,4.27,.022,.051,.003,DARK)
	_box(855.3,140,20.4,76,-.08,.1,ROAD)
	for i in 19:
		var z = 104+i*4
		_box(854,z,9,.115,.023,.009,PAINT)
		if i==18:
			break
		_box(849.1,z+3.49,.09,.09,.0,1.95,INK,true)
		_box(849.1,z+3.49,.11,1,1.42,.86,TEAL)
		_box(849.1,z+3.49,.13,1,1.42,.065,GOLD)
		_text(849.02,z+3.49,1.9,"%02d"%(i+1),.48,-PI/2)
		_box(849.1,z+2,.22,2.02,0,.13,TILE)
	for z in [104,140,176]:
		_box(843,z,4,.12,2.47,.65,TEAL,true)
		_text(843,z-.09,2.8,"←  Cars    ↑  Pickup" if z<140 else "Pickup  →",.26,PI)

func _hall() -> void:
	_box(830.5,157,18,24,-.12,.18,"bfaf96",true)
	_roof(830.5,157,19.5,25,4.35)
	for z in [145,169]:
		_box(830.5,z,18,.32,0,4.35,BRICK,true)
		_box(830.5,z,18,.52,0,.61,TEAL)
	# Opposing doors. The west canopy runs to the edge of the footway.
	for part in [[821.5,145,154.25],[821.5,157.25,169],[839.5,148.45,169]]:
		var x = part[0]
		var z = (part[1]+part[2])*.5
		var w = part[2]-part[1]
		_box(x,z,.29,w,0,.85,BRICK,true)
		_window(x,z,w,2.26,.85,1)
	for x in [821.5,839.5]:
		_box(x,157,.35,24,3.11,1.24,STONE,true)
	_box(840.3,147,1.7,3.6,0,.055,STONE)
	_box(840.3,147,1.7,4.2,3.34,.23,TEAL)
	_box(820.15,157,3.1,25,3.23,.27,TEAL,true)
	_box(818.55,157,.25,25,3.1,.67,INK)
	_box(818.4,157,.08,25,3.1,.05,GOLD)
	_text(818.39,155.75,3.46,"PORT   ACCORD      /      PICKUPS",.42,-PI/2)
	for z in [145,151,161,169]:
		_box(819.78,z,.15,.19,0,3.3,TEAL,true)
		_tube(820.2,z,3.11,1.3)
		_light(820.2,z,2.85,6)
	_box(830.5,145.23,13,.19,1.39,2.21,TEAL)
	_text(830.5,145.35,2.86,"Passenger pickup",.61)
	_text(830.5,145.35,2.05,"Please wait until they call.",.32,0,GOLD)
	_box(828,152.5,1.1,5,.05,1,WOOD,true)
	for i in 14:
		_box(827.44,150.17+.36*i,.06,.05,.11,.85,TILE)
	_box(828,152.5,1.26,5.28,1.05,.14,INK)
	_box(828,152,.56,.81,1.19,.55,TRIM)
	for i in 4:
		_box(827.8,153.1+i*.44,.37,.29,1.19,.028,PAINT)
	# Payphone and recessed directory.
	_box(824,151.1,.83,.38,.02,2.26,INK,true)
	_box(824,151.32,.63,.14,.92,1,TRIM)
	_box(824,151.34,.75,.12,1.94,.26,PAINT,false,true)
	_text(824,151.42,2.07,"PHONE",.13,0,INK)
	_box(823.82,151.48,.11,.15,1.18,.52,DARK)
	for h in [1.15,1.62]:
		_box(823.82,151.51,.19,.23,h,.14,DARK)
	for i in 12:
		_box(824.01+(i%3)*.085,151.41,.055,.05,1.32+floorf(i/3.0)*.08,.042,STONE)
	add_to_group("fixed_seats")
	for i in 5:
		var z = 158.68+i*.96
		seat_places["fixed:north:%d"%i] = Transform3D(Basis(Vector3.UP,PI/2),to_global(Vector3(826,.59,z)))
		_box(826,z,.54,.83,.46,.13,"b95629",true)
		_box(826.28,z,.11,.82,.53,.63,"bb592b",true)
		_box(826,z,.12,.14,0,.47,INK)
		_box(826,z,.56,.14,.06,.05,INK)
	_box(826,160.6,.18,4.75,.35,.1,INK)
	_box(835,159.5,8.5,18,0,4.36,TILE,true)
	_window(830.7,159.35,15,1.39,1.24,1)
	_box(830.64,159.5,.19,18,2.85,.77,TEAL)
	_text(830.52,159.5,3.25,"NORTH    /    ARRIVALS",.43,-PI/2)
	for z in [148,154,160,166]:
		_tube(826,z,4.2,4.7)
		_light(826,z,3.77,8,1.17)
	_box(821,169.38,4,.25,2.02,1.02,INK)
	_text(821,169.53,2.53,"PICKUPS",.56)

func _point(p: Vector2,height: float) -> Vector3:
	var ground = 0.0 if p.y < 297 else city.surface(p.x,p.y-10450)-29.5
	return Vector3(p.x,ground+height,p.y)

func _ribbon(points: Array, w: float, col, height=.018) -> void:
	var left: Vector3
	var right: Vector3
	for i in points.size():
		var p: Vector2 = points[i]
		var n: Vector2 = (points[mini(i+1,points.size()-1)]-points[maxi(i-1,0)]).normalized().orthogonal()*w*.5
		var a = _point(p+n,height)
		var b = _point(p-n,height)
		if i:
			_face(right,left,a,b,col)
		left = a
		right = b

func _bend(x1,z1,x2,z2) -> Array:
	var out := []
	for i in 21:
		var t := i/20.0
		out.append(Vector2(lerpf(x1,x2,smoothstep(0,1,t)),lerpf(z1,z2,t)))
	return out

func _arrow(x,z,angle) -> void:
	var p := Vector2(x,z)
	var f := Vector2(sin(angle),cos(angle))
	_ribbon([p-f*2,p+f],.21,PAINT,.046)
	for k in [-1,1]:
		_ribbon([p+f*.05+f.orthogonal()*k*.85,p+f*1.3],.26,PAINT,.047)

func _board(x,z,title,angle,w=5.6,col=TEAL) -> void:
	var ground = _point(Vector2(x,z),0).y
	var side = absf(sin(angle))>.5
	_box(x,z,.13,.13,ground-.25,3.45,DARK,true)
	_box(x,z,.16 if side else w,w if side else .16,ground+1.66,1.52,col)
	_text(x+sin(angle)*.1,z+cos(angle)*.1,ground+2.42,title,minf(.61,w*1.13/title.length()),angle,PAINT,170)

func _roads() -> void:
	var loop = _bend(788,260,811,208)
	var drive = [Vector2(866,104)]
	for i in 41:
		loop.append(Vector2(783,130)+Vector2.RIGHT.rotated(-PI*i/40.0)*28)
		if i<=20:
			drive.append(Vector2(842,293)+Vector2.RIGHT.rotated(PI*i/40.0)*24)
			if i==20:
				for j in 13:
					drive.append(Vector2(796,329)+Vector2.UP.rotated(-PI*j/24.0)*12)
	loop.append_array(_bend(755,219,784,260))
	drive.append(Vector2(784,334))
	_ribbon(loop,5.25,ROAD)
	_ribbon(drive,7.1,ROAD,.022)
	_box(814.25,156,6.5,36,-.035,.056,ROAD)
	_box(816.5,205,11,32,-.04,.061,ROAD)
	for z in [153,160]:
		_box(814.5,z,2.02,.12,.024,.01,PAINT)
	for i in 8:
		_ribbon([Vector2(815.5,153+i*.85),Vector2(817.5,153.6+i*.85)],.12,PAINT,.04)
	for i in 9:
		_box(818,190+i*3.84,7.8,.11,.026,.01,PAINT)
	_box(819.5,156,4,36,-.02,.062,STONE)
	_box(829.4,177,27.6,5.85,-.02,.061,STONE)
	for x in [849,860,867]:
		_box(x,102,.22,.22,.02,.84,TEAL,true)
	for z in [122,166,226,283]:
		_arrow(866,z,0)
	_arrow(821,317,-PI/2)
	_arrow(811,183,PI)
	_arrow(755,166,0)
	_arrow(783,102,-PI/2)
	var walk := [Vector2(825.5,179),Vector2(825.5,222),Vector2(806,268)]
	for z in range(280,376):
		walk.append(Vector2(806-13*smoothstep(340,375,z),z))
	_ribbon(walk,2,STONE,.047)
	var path := []
	for i in 211:
		var z = 375+i*2
		var t = clampf((z-400)/300.0,0,1)
		path.append(Vector2(793+164*smoothstep(0,1,t),z))
	_ribbon(path,2,STONE,.088)
	for i in 8:
		_box(806,313.9+i*.89,2.68,.41,.056,.01,PAINT)
	_box(809.4,317,.43,7,.051,.01,PAINT)
	_control(809.6,311.4,true)
	_control(796,312.2,false)
	_board(836,311,"←  The Plat",PI/2)
	_board(871,169,"Exit  →",-PI/2,4)
	_board(796,275,"Pickups  ↑",0)
	_board(943,763,"The Plat   →",PI)
	_board(916,806,"←  North Arrivals",-PI/2,8.4)
	_board(981,794,"North Arrivals  →",PI/2,8.4)
	for i in 5:
		var z = 132+i*39
		_box(871,z,.18,.18,-.1,6.7,INK,true)
		_box(869.55,z,3.1,.19,6.41,.15,DARK)
		_tube(868.4,z,6.32,1.4)
		_light(868.4,z,6,14,1.75)

func _control(x: float,z: float,stop: bool) -> void:
	_box(x,z,.08,.08,0,2.39,TRIM,true)
	var centre := Vector3(x,2.27,z)
	var count := 8 if stop else 3
	for layer in 3:
		var radius = [0.54,0.515,0.474][layer] if stop else [0.71,0.68,0.55][layer]
		var color = [RED,PAINT,RED][layer] if stop else [PAINT,RED,PAINT][layer]
		for i in count:
			var a := TAU*i/count+(PI/8 if stop else PI)
			var b := a+TAU/count
			var p = centre+Vector3(0,cos(a),sin(a))*radius
			var q = centre+Vector3(0,cos(b),sin(b))*radius
			_face(centre,q,p,centre,color)
		centre.x += .008
	_text(centre.x+.016,z,2.27 if stop else 2.36,"STOP" if stop else "YIELD",.253 if stop else .15,PI/2,PAINT if stop else RED,100)

func _details() -> void:
	# Teal enamel and yellow brass follow the key tags out to the curb.
	for z in [98,145,169]:
		var x = 843 if z==98 else 830.5
		if z==98:
			for side in [-1,1]:
				_box(x+side*1.33,z,.12,.4,.05,2.79,INK)
				_box(x+side*1.33,z-.23,.08,.09,.72,.87,GOLD)
		else:
			for post in range(6):
				_box(x-7.5+post*3,z,.24,.5,.42,3.89,TILE)
			for row in range(1,15):
				_box(x,z,17.98,.33,.6+row*.245,.014,"b86e52")
	for x in range(822,831):
		_box(x,157,.014,23.5,.061,.002,"997f6b")
	for z in range(146,169):
		_box(826.15,z,8.7,.014,.061,.002,"997f6b")
	for z in [148.6,165.9]:
		# Casting, drain slots and the yellow curb ends.
		_box(818.5,z,1.94,.45,.043,.018,INK)
		for i in 13:
			_box(817.68+i*.136,z,.056,.44,.062,.01,TRIM)
		_box(817.65,z,.18,4.5,.044,.006,GOLD)
	for z in [112,136,154,172]:
		_box(841,z,.34,.28,.89,.42,INK)
		_box(841,z-.15,.24,.03,.95,.29,GOLD)
	for x in [835.8,839.1]:
		# Canvas cases left beside the counter.
		_box(x,96,.84,.46,.064,.64,"795238",true)
		for dx in [-.29,.29]:
			_box(x+dx,96,.054,.47,.07,.65,"d19755")
		_box(x,96,.24,.08,.71,.08,DARK)
		_box(x+.15,95.76,.119,.02,.35,.23,STONE)
	# The window timetable is a local notice rather than an outside departure board.
	_box(825,168.73,5.3,.18,1.24,2.11,INK)
	_text(825,168.61,2.98,"NORTH  APPROACH",.29,PI,GOLD)
	_text(825,168.61,2.35,"ARRIVALS ONLY",.4,PI)
	_text(825,168.61,1.7,"Collection at the west window",.18,PI)
	# A claim stub at the phone, with a shallow shelf and a cord return.
	_box(824,151.45,.84,.39,.92,.08,WOOD)
	_box(824.19,151.49,.26,.18,1.01,.015,STONE)
	_box(823.79,151.46,.033,.038,1.03,.24,DARK)
	_box(823.86,151.46,.14,.038,1.03,.035,DARK)
	_box(823.93,151.46,.033,.038,1.03,.24,DARK)
	for i in 6:
		_box(862,110+12*i,.13,4,.027,.011,PAINT)
	# Low lights by the exit make the crossing legible from the driver's seat.
	for x in [811,800]:
		_box(x,322,.15,.15,.0,4.55,INK,true)
		_box(x,322,.48,.48,4.3,.49,"fff1bf",false,true)
		_box(x,322,.64,.64,4.8,.14,TEAL)
		_light(x,321.8,4.1,12,1.7)
