extends RefCounted
# Distant stock. Keep the real silhouette and open bores. The shared paint
# strip carries the planks, stains, bands and hardware across flat faces.
static var paint: StandardMaterial3D
static var palette := ["tube","short","timber","ring","drum","straight","curve","crate","seat","tyre","plank","cement"]
static var cache := {}
var points := PackedVector3Array()
var normals := PackedVector3Array()
var uvs := PackedVector2Array()
var indices := PackedInt32Array()
var row: int

static func make_paint(config):
	var image := Image.create(256,256,false,Image.FORMAT_RGB8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 165
	for j in palette.size():
		var key: String = palette[j]
		var y := j * 20
		var base := Color(config.paint[key])
		var dark := base.darkened(0.4)
		image.fill_rect(Rect2i(0,y,256,20), base)
		for k in 70:
			image.fill_rect(Rect2i(rng.randi_range(0,234), y+rng.randi_range(1,18),rng.randi_range(2,22),1),base.darkened(rng.randf_range(0.02,0.16)))
		if key in ["crate","timber","plank","drum","tyre","straight","curve"]:
			for h in [5,10,15]:
				image.fill_rect(Rect2i(0,y+h,256,1),dark)
		if key in ["tube","short","timber","crate","seat","plank","drum","cement"]:
			var band := Color(config.paint.strap) if key == "seat" else dark
			for x in [24,215]:
				image.fill_rect(Rect2i(x,y,13,20),band)
				for h in [4,14]:
					image.fill_rect(Rect2i(x+4,y+h,5,2),base.lightened(0.32))
		if key in ["crate","cement","seat","tube"]:
			image.fill_rect(Rect2i(86,y+4,47,10),Color(config.paint.label))
			for k in [6,10]:
				image.fill_rect(Rect2i(89,y+k,35,2),dark)
		if key in ["straight","curve"]:
			for h in [2,16]:
				image.fill_rect(Rect2i(0,y+h,256,2),Color(config.rail_color))
			for x in range(8,256,40):
				image.fill_rect(Rect2i(x,y+4,6,12),dark)

	# Square tiles with a gutter keep nearby rows out of distant mip levels.
	var atlas := Image.create(256,256,false,Image.FORMAT_RGB8)
	for j in palette.size():
		var tile := image.get_region(Rect2i(0,j*20,256,20))
		tile.resize(64,64,Image.INTERPOLATE_LANCZOS)
		atlas.blit_rect(tile,Rect2i(0,0,64,64),Vector2i(j%4,j/4)*64)
	atlas.generate_mipmaps()
	paint = StandardMaterial3D.new()
	paint.albedo_texture = ImageTexture.create_from_image(atlas)
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	paint.roughness = 0.87

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3):
	var n := points.size()
	points.append_array([a,b,c,d])
	var normal := (c-a).cross(b-d).normalized()
	for i in 4:
		normals.append(normal)
		uvs.append((Vector2(row%4,row/4) + Vector2(0.95 if i in [1,2] else 0.05,0.86 if i>1 else 0.14))/4)
	indices.append_array([n,n+1,n+2,n,n+2,n+3])

func box(t: Transform3D, dim: Vector3):
	for i in 3:
		var j := (i+1)%3
		var k := (i+2)%3
		var u := t.basis[j]*dim[j]/2
		var v := t.basis[k]*dim[k]/2
		for sign_side in [-1,1]:
			var at: Vector3 = t.origin + t.basis[i]*dim[i]*0.5*sign_side
			var x: Vector3 = u*sign_side
			quad(at-x-v,at-x+v,at+x+v,at+x-v)

func annulus(t: Basis, r: float, bore: float, depth: float, segments: int):
	var z := t.z*depth*0.5
	for i in segments:
		var a := t*Vector3.RIGHT.rotated(Vector3.BACK,TAU*i/segments)
		var b := t*Vector3.RIGHT.rotated(Vector3.BACK,TAU*(i+1)/segments)
		quad(a*r-z,a*r+z,b*r+z,b*r-z)
		quad(a*bore-z,b*bore-z,b*bore+z,a*bore+z)
		quad(a*bore+z,b*bore+z,b*r+z,a*r+z)
		quad(a*bore-z,a*r-z,b*r-z,b*bore-z)

func build(p) -> Mesh:
	if cache.has(p.kind):
		return cache[p.kind]
	if not paint:
		make_paint(p.config)
	row = palette.find(p.kind)
	var size: Vector3 = p.size()
	if p.kind == "drum":
		# Seven surfaces of revolution, including both projecting end flanges.
		var z := size.z/2
		var r := size.x/2
		var profile := [Vector2(0,-z),Vector2(r,-z),Vector2(r,-z*0.8),Vector2(r*0.62,-z*0.8),Vector2(r*0.62,z*0.8),Vector2(r,z*0.8),Vector2(r,z),Vector2(0,z)]
		for i in 8:
			var a := Vector3.RIGHT.rotated(Vector3.BACK,TAU*i/8)
			var b := Vector3.RIGHT.rotated(Vector3.BACK,TAU*(i+1)/8)
			for j in profile.size()-1:
				var h: Vector2 = profile[j]
				var k: Vector2 = profile[j+1]
				quad(a*h.x+Vector3.BACK*h.y,a*k.x+Vector3.BACK*k.y,b*k.x+Vector3.BACK*k.y,b*h.x+Vector3.BACK*h.y)
	elif p.spec.has("rim"):
		annulus(Basis.IDENTITY,size.x/2,size.x/2-p.spec.get("rim",size.x*0.44),size.z,int(p.config.rim_segments))
	elif p.kind in ["tube","short"]:
		annulus(Basis(Vector3.UP,PI/2),size.y/2,size.y*0.33,size.x,8)
	elif p.spec.has("turn"):
		var n := int(p.config.curve_segments) if p.spec.turn else 1
		var width := float(p.config.rail)
		for side in [-1,1]:
			var offset: float = (size.x-width)*0.5*side
			for i in n:
				var a: Transform3D = p.station(float(i)/n-0.5).translated_local(Vector3.RIGHT*offset)
				var b: Transform3D = p.station(float(i+1)/n-0.5).translated_local(Vector3.RIGHT*offset)
				var h := width/2
				var up := size.y/2
				quad(a*Vector3(-h,up,0),a*Vector3(h,up,0),b*Vector3(h,up,0),b*Vector3(-h,up,0))
				for edge in [-h,h]:
					quad(a*Vector3(edge,-up,0),a*Vector3(edge,up,0),b*Vector3(edge,up,0),b*Vector3(edge,-up,0))
		for i in 5:
			box(p.station((i-2)*0.2).translated_local(Vector3.DOWN*(size.y-width)/2),Vector3(size.x,width,width))
	elif p.kind == "seat":
		box(Transform3D(Basis.IDENTITY,Vector3.DOWN*size.y/4),Vector3(size.x,size.y/2,size.z))
		box(Transform3D(Basis.IDENTITY,Vector3(0,size.y/4,size.z/3)),Vector3(size.x,size.y/2,size.z/3))
	else:
		box(Transform3D.IDENTITY,size)
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_TEX_UV] = uvs
	data[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	mesh.surface_set_material(0,paint)
	cache[p.kind] = mesh
	return mesh
