extends RefCounted
## One line of how a timed run was made: the window, the card, the renderer, the cap and the picture's own options.
## Two runs whose lines differ say nothing beside each other (tools/drive_compare.py refuses them).

const Options := preload("res://core/options.gd")


static func line(vp: Viewport) -> String:
	var headless := DisplayServer.get_name() == "headless"
	var size := vp.get_visible_rect().size if headless else Vector2(DisplayServer.window_get_size())
	return "window %dx%d%s, drawn at %.2f, anti-aliasing %d/%d, driver %s %s, card %s, cap %d, vsync %d, render cap %s, view %s m, debug build %s" % [
		size.x, size.y, " (none: headless)" if headless else "", vp.scaling_3d_scale, vp.msaa_3d, vp.screen_space_aa,
		RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_current_rendering_method(), RenderingServer.get_video_adapter_name(),
		Engine.max_fps, 0 if headless else DisplayServer.window_get_vsync_mode(), str(Options.render_cap), str(Rules.get_value("base:view_distance")), OS.is_debug_build()]
