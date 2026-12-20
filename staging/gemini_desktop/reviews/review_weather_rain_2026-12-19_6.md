# Review 6 (2026-12-19): Weather and rain (`core/rain.gd`, `core/weather_keeper.gd`, `core/wet_look.gd`, `core/weather_sound.gd`)

*Gemini, use 6 (the antagonist), Round 6. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #1, weather and rain: `core/rain.gd`, `core/weather_keeper.gd`, `core/wet_look.gd`, `core/weather_sound.gd`).

**Question:** Do rain particles, roof/canopy shelter, wet road shaders, and weather sound hold together across camera cuts, indoor/covered spaces, and `leave_to_title()` scene reloads?

**Read at `origin/main` (`dd727dcab`, after `git log origin/main -5 -- <file>` on each cited path):**
- `core/rain.gd:1-375`
- `core/weather_keeper.gd:1-351`
- `core/wet_look.gd:1-276`
- `core/weather_sound.gd:1-310`
- `core/weather.gd:1-73`
- `core/square.gd:120-130, 1665-1675`, `core/building_detail.gd:358-370`, `core/title_desktop.gd:410-424`, `core/options.gd:315-343`
- `mods/base/looks/rain.json:1-32`, `mods/base/weather/states.json:1-45`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **`WetLook.ground_done` is a static boolean guarding a per-scene `city._ground_shader` instance, leaving every road, sidewalk, puddle, and curb gutter permanently dry after `leave_to_title()`** | `WetLook.ground_done` is declared `static var ground_done := false` `[READ core/wet_look.gd:35]`, which persists across `get_tree().reload_current_scene()` (`main.leave_to_title()`). By contrast, `_ground_shader` is an **instance** variable on each `City` node (`var _ground_shader: Shader` `[READ core/square.gd:124]`), created fresh via `Shader.new()` inside `_ground_material()` whenever a new `City` enters the tree `[READ core/square.gd:1667-1671]`. Once `WetLook.ground_wet(city)` patches the first scene's `city._ground_shader` during any wet spell (including on the live 3D title desktop before a player even clicks Single player!) and sets `ground_done = true` `[READ core/wet_look.gd:87-88, 196-211]`, every subsequent scene reload creates an unpatched `city._ground_shader` while `not ground_done` stays `false` forever. (Unlike `BuildingDetail._the_material()` at `core/building_detail.gd:361`, which is `static`, `city._ground_shader` is not.) In addition, `WetLook._watching` and `WetLook._tree` (`core/wet_look.gd:117-126`) stay `true` if the reloaded scene stays wet, and `WetLook.wet` (`line 30, 81`) skips re-pushing global shader uniform `"oc_wet"` when `wet_now == wet`. | Boot on a rainy hour (the title tour wets the title city's ground shader and sets `ground_done = true`), play a session, return to the title screen (`Esc` then Leave to title), and start or host again in a downpour: building walls glisten, rain falls, and tires hiss, while every square's asphalt road, sidewalk, puddle, and curb gutter draws bone-dry matte `ROUGHNESS = 0.95`. | **shown** |
| 2 | **`car_splash` rain beads (`Beads0..5`) spray off dry cars parked inside showrooms, multi-story garages, underpasses, and gas-station canopies** | `core/rain.gd:246` documents `_place_beads` as *"Shares the beads out to the nearest cars in the open, within the rain's box, twice a second."* In reality, `_place_beads` (`core/rain.gd:254-275`) filters `get_tree().get_nodes_in_group("vehicles")` only by `n3.is_visible_in_tree()` and `d < r` (`22.0 m`) `[READ core/rain.gd:256-263]`—it never checks `Weather.open_at`, roof raycasts, or vehicle cover. Furthermore, while `streaks` sets `pm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT` so `GPUParticlesCollisionHeightField3D` (`Roofs`) stops falling drops at roofs `[READ core/rain.gd:176, 190-199]`, `_build_beads` (`core/rain.gd:230-240`) leaves `pm.collision_mode` at `COLLISION_DISABLED` `[READ core/rain.gd:230-240]`. Since `Windows 531` (`f9ccffe04`) changed `core/weather_keeper.gd:145` to set `rain_node.open = float(sound.land)` (`1.0` everywhere above ground, even indoors, so windows can still show outdoor streaks), `shown` stays `1.0` under roofs `[READ core/weather_keeper.gd:145, core/rain.gd:282, 323]`. | Stand under Gully's or Walaby's forecourt canopy, walk inside Oxgate Motors' showroom, or park on P1/P2 of The Branches during rain: the roof blocks the falling rain streaks above, yet up to 6 dry cars parked indoors or under the canopy continuously erupt with bright upward `car_splash` rain droplets across their roofs and hoods. | **shown** |
| 3 | **`streaks.restart()` on camera cuts preprocesses `3.64 s` of rain against the OLD location's `GPUParticlesCollisionHeightField3D`, and drops a second cut within `1.0 s`** | `Windows 531` added `streaks.restart()` on camera cuts (`step > 8.0 m`) with `streaks.preprocess = streaks.lifetime` (`(16.0 + 24.0) / 11.0 = 3.636 s` `[READ core/rain.gd:159-160]`, `[MODELED: 40.0 / 11.0 = 3.636 s]`) so the `44 x 40 x 44 m` rain box is pre-filled on frame 1 `[READ core/rain.gd:344, 356-363]`. However, `global_position = eye` (`line 351`) and `streaks.restart()` (`line 361`) run in the same GDScript `_process` tick **before** Godot's renderer re-bakes `field` (`GPUParticlesCollisionHeightField3D`, `FOLLOW_VIEWPORT_ENABLED` off, `UPDATE_MODE_ALWAYS` rendered once per visual frame `[READ core/rain.gd:190-199]`) at the new `eye`. All `3.64 s` of preprocessed particle travel collide against the **previous** camera location's roof heightmap! Second, line `344` sets `refill = step > _n("cut_m", 8.0) and shown > 0.001 and _refill_wait <= 0.0` `[READ core/rain.gd:344, 363]`: if a second cut > `8 m` happens within `cut_refill_s` (`1.0 s`, e.g., death camera to respawn, or quick title tour / vehicle camera cut), `refill` is discarded rather than deferred until `_refill_wait` expires, bringing back the `1.5 s` dry curtain. | Teleport, respawn, or switch cameras from open street into a covered atrium or canopy: a pre-baked `3.64 s` volume of indoor rain bursts straight through the ceiling for the first ~`1.5 s` until the heightfield catches up. Cut from beneath a low roof to open street: a roof-shaped dry hole hangs in mid-air over the open road. Cut twice within `1.0 s`: the rain box goes empty for `1.5 s`. | **argued** |
| 4 | **On the title desktop (`!main.in_game`), `weather_keeper._settling()` returns `true` every frame—running the 6-spell SHA-256 `Weather.now()` integration at 60–240 Hz and fighting `title_desktop` wall-clock lighting** | `weather_keeper._process` throttles weather updates to `EVERY := 0.25` s (`4 Hz`) **except** when `settling` is true (`if _since >= EVERY or settling:` `[READ core/weather_keeper.gd:77-78]`). Look at `_settling()` (`core/weather_keeper.gd:155-158`): `if main == null or not bool(main.get("in_game")): return true` `[READ core/weather_keeper.gd:156-157]`. Because `main.in_game` is `false` for the entire lifetime of the title screen, `weather_keeper` never settles on the title desktop! Every single rendered frame (60–240 times per second), it executes `Weather.now(...)` (which integrates wet across `60` steps of `SHA-256` hashing `[READ core/weather.gd:38-39, 49-58]`), calls `WetLook.apply`, and at lines `102-105` calls `main.apply_light(float(Rules.get_value("base:time_of_day", 13.0)), false)` `[READ core/weather_keeper.gd:102-105]`—overwriting `title_desktop._tick()`'s local system-clock lighting (`main.apply_light(hour, false)` at `core/title_desktop.gd:414-417`, which only re-applies when `main.title_hour != hour`, i.e., once per minute!). | Sit on the title screen at night (say 22:14 local clock): `title_desktop._tick()` sets night lighting once on frame 1, and on frame 2 `weather_keeper._process` permanently clobbers the title screen back to 13:00 midday lighting for the next 59 seconds while burning 60+ SHA-256 chains per frame. | **shown** |
| 5 | **`WeatherSound.stream_of` hardcodes `Mods.dir_of("base")`, breaking any mod override of `weather/sound.json` `"files"`** | `WeatherSound.read_conf()` carefully collects and merges `weather/sound.json` across every loaded mod (`mods.data(Weather.FOLDER)` `[READ core/weather_sound.gd:63-72]`), advertising moddable weather sound layers. Yet `stream_of(part, loops)` (`core/weather_sound.gd:76-80`) loads `Mods.sound(Mods.dir_of("base").path_join(rel))` `[READ core/weather_sound.gd:80]`, unconditionally resolving every relative audio path inside `mods/base/` instead of searching the mod that provided the file (or `Mods` path resolution). | Load a mod that overrides `weather/sound.json` `"files"` with custom thunder or rain WAV/OGG assets in `mods/<mod_id>/sounds/...`: `Mods.sound` looks under `mods/base/sounds/...`, fails to find the file, and plays silence. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1. `core/wet_look.gd` (track the patched `Shader` reference instead of a permanent boolean so new `City` instances patch cleanly after `leave_to_title()`)

```diff
--- a/core/wet_look.gd
+++ b/core/wet_look.gd
@@ -32,7 +32,8 @@ static var rain := 0.0
 static var _data: Dictionary = {}
 static var _pass: ShaderMaterial
 static var _pattern_done: Material      # the laid ways' material the look's numbers were last put on
-static var ground_done := false          # the squares' ground shader carries the wet
+static var ground_done := false          # true once the active city's _ground_shader carries the wet
+static var _ground_patched: Shader       # [NEW] the exact City._ground_shader instance last patched
@@ -84,6 +85,8 @@ static func apply(city: Node, wet_now: float, rain_now: float) -> void:
 		RenderingServer.global_shader_parameter_set("oc_rain", rain_now)
 	wet = wet_now
 	rain = rain_now
+	if city != null and city.get("_ground_shader") != _ground_patched:     # [NEW] new City after scene reload
+		ground_done = false
 	if wet > 0.0 and not ground_done and city != null:
 		ground_wet(city)
@@ -119,6 +122,9 @@ static var _tree: SceneTree
 
 static func models(city: Node, on: bool) -> void:
+	if _watching and city != null and city.is_inside_tree() and _tree != city.get_tree():   # [NEW]
+		_watching = false
 	if on and not _watching and city != null and city.is_inside_tree():
@@ -194,7 +200,7 @@ static func surface_of(material_name: String) -> String:
 static func ground_wet(city: Node) -> bool:
-	if ground_done:
+	if ground_done and city.get("_ground_shader") == _ground_patched:
 		return true
 	var shader: Shader = city.get("_ground_shader")
 	if shader == null:
@@ -207,6 +213,7 @@ static func ground_wet(city: Node) -> bool:
 	code = code.replace("shader_type spatial;", "shader_type spatial;\n" + inlined())
 	shader.code = code
 	ground_done = true
+	_ground_patched = shader                 # [NEW]
 	return true
```

*(Keeping `ground_done` updated alongside `_ground_patched` preserves full compatibility with any existing `tools/weather_look.gd` check reading `WetLook.ground_done`.)*

### 2 & 3. `core/rain.gd` (check sky exposure above vehicles before assigning `car_splash` beads, defer `streaks.restart()` by one visual frame after `global_position = eye` so `field` bakes the new roof heightmap first, and queue pending refills across `cut_refill_s`)

```diff
--- a/core/rain.gd
+++ b/core/rain.gd
@@ -43,6 +43,8 @@ var _last_eye := Vector3.INF
 var _last_cam: Camera3D
 var _eye_velocity := Vector3.ZERO
 var _refill_wait := 0.0
+var _refill_due := false                     # [NEW] deferred 1 frame for Roofs heightfield + queued during cooldown
+var _refill_ready := false                   # [NEW] true on the frame after global_position moved to the new cut
 var refills := 0
@@ -253,12 +255,16 @@ func _place_beads(delta: float, eye: Vector3) -> void:
 		var near: Array = []
 		if shown > 0.001:
 			var r := _n("radius", 22.0)
+			var space := get_world_3d().direct_space_state if get_world_3d() else null
 			for v: Node in get_tree().get_nodes_in_group("vehicles"):
 				var n3 := v as Node3D
 				if n3 == null or not n3.is_visible_in_tree():
 					continue
 				var d := n3.global_position.distance_to(eye)
-				if d < r:
+				if d < r and _car_in_open(n3, space):     # [NEW] sheltered cars under roofs/garages stay dry
 					near.append([d, n3])
 			near.sort_custom(func(a, b): return a[0] < b[0])
@@ -283,6 +289,18 @@ func _place_beads(delta: float, eye: Vector3) -> void:
 		elif e.emitting:
 			e.emitting = false
 
+
+func _car_in_open(v: Node3D, space: PhysicsDirectSpaceState3D) -> bool:   # [NEW]
+	if space == null:
+		return true
+	var size: Vector3 = v.get("body_size") if v.get("body_size") is Vector3 else Vector3(1.8, 0.7, 4.2)
+	var top := v.global_position + Vector3(0.0, size.y + 0.6, 0.0)
+	var q := PhysicsRayQueryParameters3D.create(top, top + Vector3(0.0, 28.0, 0.0))
+	if v is CollisionObject3D:
+		q.exclude = [(v as CollisionObject3D).get_rid()]
+	return space.intersect_ray(q).is_empty()
+
@@ -332,7 +350,6 @@ func _process(delta: float) -> void:
 		return
 	var eye := cam.global_position
-	var refill := false
 	_refill_wait = maxf(_refill_wait - delta, 0.0)
 	if _last_eye != Vector3.INF and delta > 0.0:
 		var step := eye.distance_to(_last_eye)
 		if cam != _last_cam or step > _n("cut_m", 8.0):
 			_eye_velocity = Vector3.ZERO
-			refill = step > _n("cut_m", 8.0) and shown > 0.001 and _refill_wait <= 0.0
+			if step > _n("cut_m", 8.0) and shown > 0.001:
+				_refill_due = true
+				_refill_ready = false        # [NEW] let field render 1 frame at new eye before restart()
 		else:
@@ -353,7 +370,11 @@ func _process(delta: float) -> void:
 	var ahead := Vector3(_eye_velocity.x, 0, _eye_velocity.z) * (_n("height", 16.0) / _n("fall_speed", 11.0))
 	streaks.position = Vector3(ahead.x, _n("height", 16.0), ahead.z)
-	if refill:
+	if _refill_due and _refill_ready and _refill_wait <= 0.0:
+		_refill_due = false
 		streaks.restart()
 		refills += 1
 		_refill_wait = _n("cut_refill_s", 1.0)
+	elif _refill_due:
+		_refill_ready = true
```

### 4 & 5. `core/weather_keeper.gd` and `core/weather_sound.gd` (respect `main.title_hour` and `4 Hz` cadence on the title screen; resolve mod audio paths across all loaded mods)

```diff
--- a/core/weather_keeper.gd
+++ b/core/weather_keeper.gd
@@ -100,7 +100,8 @@ func _step() -> void:
 	WetLook.apply(city, float(state.get("wet", 0.0)), rain_now)
 	if main != null and main.has_method("apply_light"):
-		main.apply_light(float(Rules.get_value("base:time_of_day", 13.0)), false)
+		var h := float(main.get("title_hour")) if not bool(main.get("in_game")) and float(main.get("title_hour")) >= 0.0 else float(Rules.get_value("base:time_of_day", 13.0))   # [NEW]
+		main.apply_light(h, false)
@@ -153,7 +154,7 @@ func _apply_inside(on: bool) -> void:
 
 func _settling() -> bool:
-	if main == null or not bool(main.get("in_game")):
+	if main == null:
 		return true
```

In `core/weather_sound.gd:80`, iterate loaded mods in reverse load order (`for i in range(Mods.mods.size() - 1, -1, -1)`) and pick the first `mod.dir.path_join(rel)` where `FileAccess.file_exists(...)` holds, falling back to `Mods.dir_of("base").path_join(rel)`.

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Frame-order timing between Godot's Vulkan/Forward+ `GPUParticlesCollisionHeightField3D` `UPDATE_MODE_ALWAYS` bake and `GPUParticles3D.restart()` (`preprocess`) on a 1-frame vs. 2-frame delay (requires a live check in `tools/weather_look.gd` on the Windows PC).
