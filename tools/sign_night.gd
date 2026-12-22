extends SceneTree
## Development tool, headless (item 819): a painted sign reads at full night and is plain by day.
##     godot --headless --path . -s tools/sign_night.gd [-- --signnight-break]
## A painted model's glTF material may carry an emissive image, the light on it at full night.
## Look.convert makes a material from one built in code (an albedo image and an emissive image),
## and it is held to:
##   1. it takes the night picture: the material's night_light is the model's emissive image;
##   2. night only: the shader adds it to EMISSION times clamp(oc_night), so by day (oc_night 0)
##      it adds nothing; it is no real light (no Light3D is made);
##   3. it keeps the surface's colour (multiplied by ALBEDO, a floor of 0.18 for neon on black);
##   4. a painted model with no emissive image is unchanged (no night_light, plain "t" shader);
##   5. kept: saved and loaded again (as the kept city holds materials) it still has night_light.
## --signnight-break drops the night picture (as before item 819): must FAIL.
## Ends with SIGNNIGHT: PASS or FAIL.

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var a := Image.create(8, 8, false, Image.FORMAT_RGBA8)
	a.fill(Color(0.8, 0.7, 0.2))
	var e := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	e.fill(Color(1, 0.9, 0.3))
	var src := StandardMaterial3D.new()
	src.resource_name = "painted"
	src.albedo_texture = ImageTexture.create_from_image(a)
	src.emission_enabled = true
	src.emission_texture = ImageTexture.create_from_image(e)
	var m = Look._converted(src, {})
	var nl = m.get_shader_parameter("night_light") if m is ShaderMaterial else null
	if not (nl is Texture2D):
		_fail("1: the sign's material has no night_light picture")
	else:
		print("night_light ", nl.get_width(), "x", nl.get_height())
	var code: String = m.shader.code
	if not code.contains("texture(night_light, UV)") or not code.contains("clamp(oc_night, 0.0, 1.0)") or not code.contains("EMISSION +="):
		_fail("2: the shader does not add the night picture times oc_night")
	if code.contains("Light3D"):
		_fail("2: a light")
	if not code.contains("max(ALBEDO, vec3(0.18))"):
		_fail("3: the light does not follow the surface's colour")
	var plain := StandardMaterial3D.new()
	plain.resource_name = "painted"
	plain.albedo_texture = src.albedo_texture
	var p = Look._converted(plain, {})
	if p.get_shader_parameter("night_light") != null or p.shader.code.contains("night_light"):
		_fail("4: a model without a night picture changed")
	var path := "user://sign_night_test.tres"
	if ResourceSaver.save(m, path) != OK:
		_fail("5: could not save")
	else:
		var back = ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE)
		if not (back is ShaderMaterial) or not (back.get_shader_parameter("night_light") is Texture2D):
			_fail("5: the kept material lost night_light")
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	_end()


func _fail(s: String) -> void:
	fails.append(s)
	print("FAIL ", s)


func _end() -> void:
	print("SIGNNIGHT: ", "PASS" if fails.is_empty() else "FAIL")
	quit(0 if fails.is_empty() else 1)
