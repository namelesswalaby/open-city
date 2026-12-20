# Antagonistic Review — Round 24 (Kind 3: Core Subsystem Audit — Perimeter Barriers, Spike Strips, Treeline Sentinels & Planetary Tractor Beam)

*Rule 6 Execution Notice: Godot was **not** run during this review (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and rule data at `main` (`a86c8db96f40a20146e1e93e5bab609ff630b059`), `[MODELED]` with explicit arithmetic, or tagged `[UNCHECKED]` where runtime verification is required.*

## Single Review Question

Does the map-edge perimeter subsystem (`mods/base/scripts/perimeter.gd`, `mods/base/rules/perimeter.json`, `mods/base/ways/west_cut.gd`) enforce road spike strips, treeline sentinel rushes, and Planetary tractor-beam recovery consistently across aircraft, tall vehicles, pilotless craft, map switches, and late-joining guests?

## Summary Verdict

Four newly verified defects (`3` P1, `1` P2; `4` `shown`, `0` `guess`), none queued in `NOW.md`:

1. **`R24-1` (P1, `shown`) — Tractor-beam pull distance (`lock_at = 15 m` + `pull = 150 m`, placing targets `150..165 m` inward) exceeds the perimeter's sleep distance (`near + wake_margin = 150 m`), so solo held craft wake-off the perimeter at `150.01 m` before reaching `let_go`, skipping `_free_until` grace and `stats["let_go"]`, while pilotless/NPC craft never wake the perimeter at all.**
2. **`R24-2` (P1, `shown`) — `_spikes()` treats every `VehicleBody3D` as a wheeled road car (`v.get("tyres") != null` is `true` on helicopters, planes, and boats) and checks center-of-mass `absf(d.y) <= 1.6 m`, spiking low-flying aircraft in mid-air while letting high-center-of-mass trucks/buses roll over strips unspiked.**
3. **`R24-3` (P1, `shown`) — `tree_where()` ignores altitude (`p.y`) and aircraft state, blasting `"Past the treeline you will be killed"` toasts and spawning `4` foot sentinels `300 m` below aircraft crossing the north treeline, and `_find_sites()` leaks `rushes`, `_holds`, and `_shows` across map switches.**
4. **`R24-4` (P2, `shown`) — `_on_shared("beam", ...)` caches `held` and returns early before `main.world` exists on a joining guest, and `_draw()` never lazily creates `_shows[path]`, leaving late-joining guests with an invisible, silent tractor beam.**

## Detailed Findings

### `R24-1` (P1, `shown`) — Tractor-Beam `150..165 m` Pull Target Exceeds `150 m` Sleep Threshold, and Pilotless/NPC Craft Bypass Sleep Wakeup

- **Evidence:**
  - `[READ mods/base/rules/perimeter.json:29-34, 47, 56]` `near = 120.0`, `wake_margin = 30.0` (active threshold `150.0 m` `[READ mods/base/scripts/perimeter.gd:93]`), `beam.lock_at = 15.0`, `beam.pull = 150.0`, `beam.let_go = 3.0`, `beam.free_for = 3.0`.
  - `[READ mods/base/scripts/perimeter.gd:109-116, 139-143, 514-520, 530-534]` `_lock()` locks a boat or aircraft at inward distance `d_in <= 15.0 m` and sets `to = p - out * 150.0` (`d_in_target = d_in + 150.0`). `_lock()` only completes cleanly (`done = true`, recording `_free_until[path] = now + 3.0` and `stats["let_go"] += 1`) when horizontal distance to `to` is `<= 3.0 m` (`d_in >= d_in + 147.0`).
  - `[MODELED]` For any solo player locked at `3.01 m <= d_in <= 15.0 m` (for example `d_in = 14.0 m`, `d_in_target = 164.0 m`, release threshold `161.0 m`), `_draw()` pulls the craft and seated player inward across `d_in = 150.01 m` **`11.0 m` before reaching `let_go`**. At `150.01 m`, `edge_dist(p.global_position) <= 150.0` turns `false` (`:110`), `want` becomes `false` (even though `_holds` is non-empty), and `:140-142` abruptly runs `_holds.clear(); _share_holds()` — aborting the last `11–14 m` of the pull, omitting `_free_until[path]`, and leaving `stats["let_go"]` unincremented.
  - `[READ mods/base/scripts/perimeter.gd:109-116]` Furthermore, `want` inspects only `main.players.get_children()`. If a player bails out of an aircraft or boat at `130 m` (or stands at `130 m` watching an NPC/police car or runaway boat cross the edge), `awake` stays `false` and the craft exits the map unimpeded.
- **Minimal Fix (`mods/base/scripts/perimeter.gd:108-116`):**
  Keep `want = true` on the host whenever `_holds` is non-empty (so every active tractor-beam pull finishes at `let_go` or `most` and sets `_free_until`), and wake when any moving `VehicleBody3D` enters `near`:
  ```gdscript
  	if enabled:
  		if multiplayer.is_server() and not _holds.is_empty(): # [NEW]
  			want = true
  		for p: Node3D in main.players.get_children():
  ...
  		if not want and multiplayer.is_server() and main.get("entities") != null: # [NEW]
  			for v in main.entities.get_children():
  				if v is VehicleBody3D and edge_dist((v as Node3D).global_position) <= near:
  					want = true
  					break
  ```

### `R24-2` (P1, `shown`) — `_spikes()` Spikes Low-Flying Helicopters/Planes in Mid-Air and Misses High-Center-of-Mass Trucks

- **Evidence:**
  - `[READ mods/base/scripts/perimeter.gd:328-368, 494-501]` `_spikes()` iterates `for v in main.entities.get_children():` and filters only `if not (v is VehicleBody3D) or v.get("tyres") == null: continue`, then checks `absf(d.y) > low` (`low = 1.6 m`, `d = v.global_position - at`).
  - `[READ mods/base/scripts/perimeter.gd:495-500]` Every aircraft, helicopter, and boat in Open City is a `VehicleBody3D` instance (`core/vehicle.gd`) carrying `var tyres := 1.0`, differentiated by non-empty `v.fly` or `v.boat` dictionaries (`craft_kind(v)` returns `"air"` or `"sea"`).
  - `[MODELED]` A helicopter or light plane swooping below `1.6 m` AGL over a road spike strip without ground contact passes `v.get("tyres") != null` and `absf(d.y) <= 1.6`, setting `v.tyres = 0.22`, emitting `perimeter_spiked`, and adding `+2` police heat rungs (minimum rung `3`, `"Breaching the perimeter"`) to the pilot. Conversely, any tall box truck, bus, or fire engine whose rigid-body origin sits `> 1.6 m` above ground (`d.y > 1.6`) fails `absf(d.y) <= 1.6` even with all tires rolling directly across the strip.
- **Minimal Fix (`mods/base/scripts/perimeter.gd:338-350`):**
  Skip `"air"` and `"sea"` craft in `_spikes()`, and measure vertical clearance from the vehicle's lowest wheel contact/hub (falling back to `v.global_position.y` minus half chassis height) rather than rigid-body center of mass:
  ```gdscript
  		for v in main.entities.get_children():
  			if not (v is VehicleBody3D) or v.get("tyres") == null or craft_kind(v) != "": # [NEW]
  				continue
  			var wheel_y: float = (v as Node3D).global_position.y # [NEW]
  			if v.get("wheels") is Array and not (v.wheels as Array).is_empty(): # [NEW]
  				for w_node in v.wheels:
  					if is_instance_valid(w_node):
  						wheel_y = minf(wheel_y, (w_node as Node3D).global_position.y - float(v.get("wheel_radius") if v.get("wheel_radius") != null else 0.35))
  			var d: Vector3 = (v as Node3D).global_position - at
  			...
  			if absf(d.dot(across)) > half or absf(wheel_y - at.y) > low: # [NEW]
  				continue
  ```

### `R24-3` (P1, `shown`) — Treeline Warning and Sentinel Rush Trigger on Aircraft `300 m` Overhead and Leak State Across Map Switches

- **Evidence:**
  - `[READ mods/base/scripts/perimeter.gd:374-412, 416-455]` `where_on(p, stretches)` computes `along` (`p.x` or `p.z`) and `d` (`p.z - edge.position.y`, etc.) in 2D X/Z without reading `p.y`. Neither `_warn(main)` (`:416-430`) nor `_treeline(main, delta)` (`:433-455`) checks whether `p` is flying an aircraft (`craft_kind(p.vehicle) == "air"`) or high above `main.ground(p)`.
  - `[MODELED]` A player flying an aircraft at `y = 300 m` across `treeline.stretches` (`north`, `x in [-3000, -1000]`, `z` within `110 m` / `90 m` of the north edge `[READ mods/base/rules/perimeter.json:8-13]`) gets `"PERIMETER: turn back. Past the treeline you will be killed."` toasts in mid-air every `4.0 s` and after `1.0 s` spawns `4` `base:treeline_sentinel` fighters on the ground `300 m` below (`[READ mods/base/scripts/perimeter.gd:469]`: `main.ground(Vector3(at.x, 0.0, at.z)) + Vector3.UP`), keeping `rushes[pid]` active until the aircraft either crosses `15 m` (tractor beam) or flies back past `115 m`.
  - `[READ mods/base/scripts/perimeter.gd:88-89, 178-194]` When `main.map` changes, `_find_sites(main)` sets `awake = false` (`:193`) **without** running the `:137-142` sleep cleanup — leaving `rushes`, `_past`, `_holds`, `_free_until`, `held`, and `_shows` populated with stale entries from the previous map.
- **Minimal Fix (`mods/base/scripts/perimeter.gd`):**
  1. Add `_in_air(main: Node, p: Node3D) -> bool` `# [NEW]` returning `true` when `(p.get("in_car") and craft_kind(p.get("vehicle")) == "air")` or `p.global_position.y - main.ground(Vector3(p.global_position.x, 0.0, p.global_position.z)).y > 18.0`, and treat `_in_air` as outside the treeline in `_warn()` and `_treeline()` (calling `_call_off(pid)` if an already-rushed player takes off).
  2. In `_find_sites(main)`, call `_call_off(peer)` for all `rushes.keys()`, clear `_past`, `_holds`, `_free_until`, and `held`, and free all `_shows` nodes.

### `R24-4` (P2, `shown`) — Late-Joining Guests Miss `PerimeterBeam` Visuals and `beam_hum.wav` Audio When `_on_shared` Fires Before `main.world`

- **Evidence:**
  - `[READ mods/base/scripts/perimeter.gd:552-567]` `_on_shared("beam", value)` assigns `held = value` at `:555`, cleans removed `_shows`, and then checks `if main == null or main.get("world") == null: return` at `:561-563` before creating `_shows[path] = _show_beam(main)` (`:564-566`).
  - `[READ mods/base/scripts/perimeter.gd:627-636]` `_draw()` runs every physics tick while `not held.is_empty()`, reads `var show = _shows.get(path)`, and updates `show.global_position = v.global_position` if present — **never** calling `_show_beam(main)` when `held.has(path)` and `not _shows.has(path)`.
  - `[MODELED]` If `Net.shared["beam"]` arrives on a joining guest while `main.world` is still initializing (and no further `_holds` lock/release state change occurs on the host during the `<= 25 s` pull), `_shows[path]` is never created for the entire hold: the guest sees (or predicts on its own craft) a `14 m/s` inward pull with no Planetary ship disc, no light column, and no `beam_hum.wav`.
- **Minimal Fix (`mods/base/scripts/perimeter.gd:633-636`):**
  Lazily create `_shows[path]` in `_draw()` whenever `v != null` and `not _shows.has(path)`:
  ```gdscript
  		var show = _shows.get(path)
  		if (show == null or not is_instance_valid(show)) and get_tree().current_scene != null and get_tree().current_scene.get("world") != null: # [NEW]
  			show = _show_beam(get_tree().current_scene)
  			_shows[path] = show
  		if show != null and is_instance_valid(show):
  			show.global_position = v.global_position
  ```

## What Was Not Checked

- `[UNCHECKED]` Visual seam alignment of `WestCut` (`mods/base/ways/west_cut.gd`) expansion joints and torn asphalt after a kept square unloads and reloads from `Baked` (`Godot` was not run per Rule 6).
