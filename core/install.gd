extends RefCounted
## The menu needs the base theme even before the mod loader has started.


static func mods_dir() -> String:
	if OS.has_feature("editor"):
		# --main-pack uses the editor binary, with the pack's folder as the project root.
		if ProjectSettings.get_setting("open_city/packaged", false):
			return ProjectSettings.globalize_path("res://").path_join("mods")
		return "res://mods"
	var dir := OS.get_executable_path().get_base_dir()
	if OS.has_feature("macos") and dir.ends_with(".app/Contents/MacOS"):
		# Editable files live outside the app's signed contents.
		dir = dir.get_base_dir().get_base_dir().get_base_dir()
	return dir.path_join("mods")
