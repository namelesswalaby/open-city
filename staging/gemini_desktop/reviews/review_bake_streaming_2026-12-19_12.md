# Review 12 (2026-12-19): Bake and streaming (`core/baked.gd`, `core/bake_ahead.gd`, `core/city.gd`)

*Gemini, use 6 (the antagonist), Round 12. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`) or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #6, the bake and streaming: `core/baked.gd`, `core/bake_ahead.gd`, `core/city.gd`, excluding `NOW.md` item `678`'s already-queued `_cache_block` `warm()` deferral bug).

**Question:** Outside `NOW.md` item `678`, where do `Baked` static stamp caches, `load_file` disk reads, `_block_part` scene dependencies, and `BakeAhead` title progress break across map switches and Windows streaming?

**Read at `origin/main` (`dd727dcab`):**
- `core/baked.gd:1-1079`
- `core/bake_ahead.gd:1-394`
- `core/city.gd:1420-1660, 2260-2405, 3410-3430`
- `core/title_desktop.gd:418-421, 458-459`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **`Baked` static caches (`_seen`, `_index`, `_trusted`, `_cache_cell`, `_cache_block`, `_cache_rec`, `_cache_way`) are never cleared on map switches (`Baked.forget()` has zero callers in `core/`), poisoning another map's `index.res` and rejecting valid squares as stale** | In `core/baked.gd:114-125`, `_world`, `_world_of`, `_index`, `_trusted`, `_seen`, `_cache_cell`, `_cache_block`, `_cache_rec`, and `_cache_way` are all **`static`** variables on the `Baked` script `[READ core/baked.gd:114-125]`. While `world_part(city)` checks `if _world != "" and _world_of == map_name: return _world` (`lines 137-139`), **none** of `_seen`, `_index`, `_trusted`, or `_cache_*` are scoped to `map_name`! And a search of `core/` confirms **`Baked.forget()` (`core/baked.gd:556-563`) has zero callers anywhere in `core/`** (`city.setup`, `city._exit_tree`, and `main.leave_to_title` never call it) `[READ core/baked.gd:543-596, core/city.gd:3420-3429]`. Because the live 3D title screen loads `"base:region"` and runs `BakeAhead` (`Baked.expected(city, k)`), `Baked._seen[Vector2i(x, y)]` and `Baked._index` fill with `"base:region"`'s 5,530 square stamps. If the player then hosts or joins `"base:city"` (or any mod map) in the same process: (a) `Baked.expected(city, k)` (`line 544`: `if _seen.has(k): return _seen[k]`) returns **`"base:region"`'s stamp** for every overlapping `(x, y)`, rejecting `"base:city"`'s cached `.res` files as `"stale"` (`core/city.gd:2289-2292`) and overwriting `user://baked/city/<x>_<y>.res` tagged with `"base:region"`'s hash; and (b) when `"base:city"` exits, `Baked.write_index(self)` (`core/baked.gd:591-595`) writes all of `"base:region"`'s `_seen` / `_index.stamps` into `user://baked/city/index.res`! | Boot to the `"base:region"` title screen (where `BakeAhead` stamps squares), then join a multiplayer server or run a mode/map on `"base:city"` (or a modded map): every square forces a slow live rebuild (`"stale"`), writes poisoned stamps to disk, and fails again on the next cold boot of `"base:city"`. | **shown** |
| 2 | **`Baked.load_file()` writes and deletes a temporary `read.<pid>_<tid>_<n>.part.res` file on disk on the main thread for every single square read** | Whenever `city._square_file` or `BakeAhead._fresh` loads a baked square (`core/baked.gd:1053-1078`), `load_file(path)` reads `bytes := FileAccess.get_file_as_bytes(path)`, verifies the `OCKEPT` SHA-256 header, **opens a brand-new file `read.<pid>_<tid>_<n>.part.res` in `user://baked/<map>/` for writing, writes the entire compressed payload back out to disk, closes it, calls `ResourceLoader.load(tmp, "", CACHE_MODE_IGNORE)`, and deletes `tmp` via `DirAccess.remove_absolute`**—all synchronously on the main thread `[READ core/baked.gd:1060-1075]`! On Windows NTFS (especially with Windows Defender real-time scanning on `%APPDATA%` file creation/rename/delete), turning every read of a warm cache into a synchronous disk **create + write + flush + read + delete** cycle multiplies main-thread I/O latency on fast highway drives (`item 537` `ahead` stalls), and leaves orphan `read.*.part.res` files behind whenever the game crashes or is terminated mid-read. | Drive or fly fast across `"base:region"` on Windows with a 100% warm baked cache: every square streamed in still triggers synchronous file creation, full payload write, and file deletion inside `%APPDATA%\Godot\app_userdata\Open City\baked\region\`. | **shown** |
| 3 | **`Baked._block_part()` reads `.tscn` files synchronously even during `warm()` deferral, recompiles its `RegEx` on every block, and misses nested `.tscn` / `.tres` dependencies in block stamps** | Alongside `NOW.md` item `678` (`_cache_block` caching `"-"` while `_deferring`), inspect `core/baked.gd:480-492` directly: when `block.has("scene")`, `_block_part` calls `FileAccess.get_file_as_string(scene)` synchronously even when `_deferring == true` (`Baked.warm`, `lines 297-299`), allocates and compiles `RegEx.new()` (`path="(res://[^\"]+\.(?:glb|gltf))"`) on every call, and hashes only direct `.glb`/`.gltf` references `[READ core/baked.gd:482-492]`. Any block `.tscn` that instances a sub-scene (`ext_resource` `.tscn`) or external `.tres` mesh/material resource—or whose sub-scene references a `.glb`—never includes that sub-scene's models in `_block_part`. If an artist updates a `.glb` inside a nested `.tscn` (and `index.res` is untrusted or cold), `stamp_of` produces the old square stamp and loads stale baked geometry (`res:<file>::<part>` mismatch). | Update a `.glb` or `.tres` referenced through a nested sub-scene inside a block `.tscn`: squares using that block keep their old `stamp_of` hash and either draw stale baked geometry or fail `_res_of` part lookup. | **shown** |
| 4 | **`BakeAhead._say()` attaches `BakeCount` inside the hidden `"Open City"` window (`windows["game"]`) instead of the visible desktop/taskbar** | `core/bake_ahead.gd:8` documents title baking *"with a count shown under the buttons"*, implemented by `_say(text)` (`lines 257-270`) looking up `main.start_menu.find_child("Menu", true, false)` and adding `BakeCount` as a child of `Menu` `[READ core/bake_ahead.gd:260-269]`. In `core/title_desktop.gd:432, 458-459`, `Menu` is the body of `windows["game"]`, which starts **hidden** (`win.hide()` at `line 432`) until the user opens the `"Open City"` app `[READ core/title_desktop.gd:432, 458-459]`! A player sitting on the title desktop watching the camera tour never sees `"Keeping the city: X of Y busy squares"` or `"The city is kept: 5530 squares"` unless they open the `"Open City"` window first. | Sit on the title screen after an update waiting for the city bake to finish before playing: the bake progress label (`BakeCount`) is invisible because it lives inside the closed `"Open City"` dialog window. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1 & 3. `core/baked.gd` (automatically `forget()` static map caches whenever `map_name` changes, hoist a static compiled `RegEx`, and scan nested `.tscn` / `.tres` dependencies)

```diff
--- a/core/baked.gd
+++ b/core/baked.gd
@@ -123,6 +123,7 @@ static var _cache_cell: Dictionary = {}   # square -> the hash of its land (inpu
 static var _cache_block: Dictionary = {}  # square -> the hash of its block and turn
 static var _cache_rec: Dictionary = {}    # a junction's place -> [the hash of its record, its arms' ways]
 static var _cache_way: Dictionary = {}    # a way -> [the hash of its row and look, the model files its look names]
+static var _ext_re: RegEx                 # [NEW] compiled once for _block_part ext_resource scanning
@@ -135,8 +136,10 @@ static func _sha(data: Variant) -> String:
 static func world_part(city: Node) -> String:
 	var map_name := str(city.map.get("name", ""))
 	if _world != "" and _world_of == map_name:
 		return _world
+	if _world_of != "" and _world_of != map_name:   # [NEW] map changed in-process: clear per-map static caches
+		forget()
@@ -479,17 +482,25 @@ static func drop_cache() -> void:
 static func _block_part(block: Dictionary) -> Array:
 	var out: Array = [_plain(block)]
 	if block.has("scene"):
-		var scene := str(block["scene"])
-		out.append(_model_md5(scene))
-		var find := RegEx.new()
-		find.compile("path=\"(res://[^\"]+\\.(?:glb|gltf))\"")
-		for hit in find.search_all(FileAccess.get_file_as_string(scene)):
-			var model := hit.get_string(1)
-			out.append([model, _model_md5(model), _model_md5(model + ".import")])
+		if _ext_re == null:
+			_ext_re = RegEx.new()
+			_ext_re.compile("path=\"(res://[^\"]+\\.(?:glb|gltf|tscn|tres))\"")
+		var queue: Array = [str(block["scene"])]
+		var visited := {}
+		while not queue.is_empty():
+			var sc: String = queue.pop_front()
+			if visited.has(sc):
+				continue
+			visited[sc] = true
+			out.append([sc, _model_md5(sc)])
+			if sc.ends_with(".tscn") and FileAccess.file_exists(sc):
+				for hit in _ext_re.search_all(FileAccess.get_file_as_string(sc)):
+					var dep := hit.get_string(1)
+					if dep.ends_with(".tscn"):
+						queue.append(dep)
+					else:
+						out.append([dep, _model_md5(dep), _model_md5(dep + ".import")])
 	return out
@@ -541,6 +552,8 @@ static func stamp_of(city: Node, k: Vector2i) -> String:
 static func expected(city: Node, k: Vector2i) -> String:
+	if _world_of != "" and _world_of != str(city.map.get("name", "")):   # [NEW] guard expected() before world_part()
+		forget()
 	if _seen.has(k):
 		return _seen[k]
```

*(Also include `NOW.md` item `678`'s guard: in `inputs_of` line `391`, do not write `_cache_block[q]` while `_deferring` is true.)*

### 2 & 4. `core/baked.gd` and `core/title_desktop.gd`

- **Avoiding disk writes on every `load_file` (`core/baked.gd:988-1078`):** Store the `OCKEPT` integrity header in a tiny sidecar or trailing/index table—or write `.res` directly and store each `<x>_<z>.res` file's `size + sha256` inside `index.res` (verified via `FileAccess.get_file_as_bytes(path)` before calling `ResourceLoader.load(path, "", CACHE_MODE_IGNORE)` directly on `path`!). Then `ResourceLoader.load` reads `path` directly with **zero** temporary file writes or deletes on warm-cache loads, while keeping the exact same `SHA-256` pre-loader crash protection against corrupt files.
- **Showing `BakeAhead` progress on the taskbar (`core/title_desktop.gd:418-421`):** Surface `city.bake_ahead`'s stage (`"Keeping the city: %d / %d"` when `city.bake_ahead != null and city.bake_ahead.stage != "idle"`) right in `main.status.text` on the taskbar so players see bake progress without opening a window.

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Running `godot --headless -- --bake`, `--bakestamp`, `--bakefiles`, and `--ahead --bake` on the Windows PC and the Mac.
