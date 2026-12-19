# Five checks that went red together at `cec8643` (`playinfo`, `popin`, `shove`, `stepcost`, `walkabout`)

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `8f7c35882`.*

## The question

Do the five checks that last passed at `8ad4ab4` (Windows 439) and all failed at `cec8643` (Windows 458) share one cause in `8ad4ab4..cec8643`, and what is the smallest fix for each?

## Short answer: no shared cause (**shown**)

They do **not** share one cause. Across the entire 86-commit range `8ad4ab4..cec8643`, `git log --oneline 8ad4ab4..cec8643 -- core/ mods/ tools/` contains only:

- **One gameplay commit** (`f40cee82f`, Windows 440): touches only `mods/base/scripts/police.gd` (level-7 roof chase) and `tools/lockdown.gd`, neither exercised by these five checks.
- **Sixteen figure-shape commits** (`0193f9102`..`cec86436f`, Windows 441–458): touch only `core/human_geometry.gd`, `core/human_rig.gd`, `mods/base/figures/person.json`, and `tools/figure_lineup.*`. At `core/figure.gd:149`:
  ```gdscript
  if def.has("human_rig") and not o.get("mechanical", false) and DisplayServer.get_name() != "headless":
  ```
  `human_rig` is skipped completely in headless mode, so none of those commits can affect any headless sweep check.
- **Seventeen new `.glb` models** in `mods/base/models/` (`805c3de5b`..`118b1d8fe`, unplaced in any block). Adding files under `mods/` changes `Baked.fed_part()` (`core/baked.gd:251-271`), which directly triggered **`stepcost`** by invalidating the `.baked` stamp index and forcing live re-hashing during play.

The other four checks (`playinfo`, `popin`, `shove`, `walkabout`) are **four separate pre-existing bugs or load/RNG flakes** that failed in the busy `cec8643` sweep.

| Check | Alone at `8f7c35882` (Mac, headless) | Triggered at `8f7c35882` | Same cause as `cec8643`? |
|---|---|---|---|
| `playinfo` | **PASS** (`1m51s`) | **FAIL** under `--max-fps 15` (`1m34s`) | Separate: line 1 file-open inside 1 ms timer |
| `popin` | **FAIL (1)** (`2m22s`) | Always reproduces at `--seed=13` | Separate: `_near_real()` ignores heading & drops without reason |
| `shove` | **PASS** (`51s`, `times=3`) | **FAIL (1)** at `--shove-times=8` (`1m26s`) & trace (`1m19s`) | Separate: `walk` runner sits on a street bench mid-trial |
| `stepcost` | **FAIL** (`3m06s`) | Reproduces every time index is stale | Triggered by new `.glb`s in `8ad4ab4..cec8643` + main-thread hash spikes |
| `walkabout` | **FAIL (1)** (`3m39s`) | Reproduces alone | Separate: `bus_shelter` on `"kerb"` line + `stand_spot()` behind-wall jump |

---

## 1. `playinfo`

### Still red?

- **Flaky (load-sensitive)** at `8f7c35882` on Apple Silicon Mac (headless Godot 4.7.2):
  - Quiet run (`godot --headless --path . -- --host --playinfo`, `1m51s`): **PASS**
    ```text
    PLAYINFO ok: no line of the log took 1 ms (the longest 525 us, line 1 of 63, its writing 438 us)
    PLAYINFO: PASS (11 verdicts, 0 failed)
    ```
  - Busy/capped run (`godot --headless --path . --max-fps 15 -- --host --playinfo`, `1m34s`): **FAIL**
    ```text
    PLAYINFO FAIL: no line of the log took 1 ms (the longest 1095 us, line 1 of 62, its writing 1024 us)
    PLAYINFO: FAIL (11 verdicts, 1 failed)
    ```

### Expected and actual

- **Expected**: `PLAYINFO: PASS` (every line of the play log takes `< 1000 us`).
- **Actual** (archived `cec8643` sweep in `33668c322:STATUS.md`): `PLAYINFO: FAIL (11 verdicts, 1 failed)`.
- **Actual** (at `8f7c35882` with `--max-fps 15`):
  ```text
  PLAYINFO FAIL: no line of the log took 1 ms (the longest 1095 us, line 1 of 62, its writing 1024 us)
  ```
- *(Note on `staging/chatgpt/red_playinfo.md` from 14 Dec: that older failure was line 37 taking 1253 us with only 68 us writing. Here it is **line 1** with **1024 us in `_write(0)`**, even on an idle Mac taking 438 us on line 1 alone.)*

### Where it broke

Last green `8ad4ab4`, first red `cec8643`. `git log --oneline 8ad4ab4..cec8643 -- core/play_info.gd tools/playinfo.gd` is **empty**.

### The smallest way to see it

```sh
timeout 600 godot --headless --path . --max-fps 15 -- --host --playinfo
```
Takes ~94 s on Apple Silicon Mac.

### The cause (**shown**)

In `core/play_info.gd:198-206` and `313-356`:
- Every second, lines `198-206` time `_sample(true)` and `_write(0)` together against the `1000 us` budget (`tools/playinfo.gd:82`).
- On **line 1**, `_file == null`, so `_write(0)` (`core/play_info.gd:315-316`) calls `_open(day)` (`336-356`): `DirAccess.dir_exists_absolute`, `DirAccess.make_dir_recursive_absolute`, `FileAccess.file_exists`, `FileAccess.open(..., WRITE)`, writes the session header line, then calls `_file.get_length()`, `_file.store_line(...)`, and `_file.flush()` — **all inside the single-line `1000 us` timer**.
- Even on a quiet Apple Silicon SSD, line 1's writing takes `438 us` (versus `< 70 us` for lines 2..63); under any disk/CPU contention (`--max-fps 15` or a concurrent sweep), `mkdir + open + header + flush` crosses `1000 us` (`1024 us` measured).

### A fix (diff, not applied)

Pre-open the day's log file before the per-line `t0` timer (when `writing` is active and `_file == null` or the date rolled over), and keep `_bytes` in memory instead of stat-ing `_file.get_length()` on every line. The `1000 us` per-line check is untouched.

```diff
--- a/core/play_info.gd
+++ b/core/play_info.gd
@@ -191,6 +191,10 @@ func _process(delta: float) -> void:
 	var writing := log_on()
 	if writing:
+		var day := Time.get_date_string_from_system()
+		if _file == null or day != _file_day:
+			_open(day)
 		_log_left -= delta
 		if _log_left <= 0.0:
 			_log_left += 1.0
```

### What you did not check

- Did not re-test `playinfo_guest` or apply the diff to verify `log_most_write_usec` drops under `--max-fps 15`.

---

## 2. `popin`

### Still red?

**Yes — reproduced alone at `8f7c35882`** on Apple Silicon Mac (headless Godot 4.7.2, `2m22s`):
```text
POPIN jet far crowd, every stand-in car that went through its inner edge (150 m) in sight (metres at its last look / share drawn): 123/1.0(?, id -131 151, 9 real)
POPIN FAIL: jet: of 1 far stand-in cars that went in sight at the inner edge, 1 were drawn half or more at their last look (popped out), in 224 looks
POPIN: FAIL (1)
```

### Expected and actual

- **Expected**: `POPIN: PASS` (0 far stand-in cars popped out in sight at the inner edge).
- **Actual** (at `cec8643` and `8f7c35882`):
  ```text
  POPIN FAIL: jet: of 1 far stand-in cars that went in sight at the inner edge, 1 were drawn half or more at their last look (popped out), in 224 looks
  ```
- *(Note on `staging/chatgpt/red_popin.md` from 14 Dec: the exact same `jet: 1 of 1 in 224 looks` signature appeared back at `48416465`, so this is a pre-existing bug, not a `8ad4ab4..cec8643` regression.)*

### Where it broke

Last green `8ad4ab4`, first red `cec8643`. `git log --oneline 8ad4ab4..cec8643 -- core/far_crowd.gd tools/popin.gd mods/base/scripts/ambient.gd` is **empty**.

### The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --popin --map=base:region --seed=13
```
Takes ~142 s on Apple Silicon Mac.

### The cause (**shown**)

In `core/far_crowd.gd:640-653, 710-725`:
- During the `jet` run (`40 m` up >= `SKY_LOW = 10 m`), `sky = true`. For motorway `way 2` (`east_west`, id `-131 151`), `sky_keeps = true` (`core/far_crowd.gd:556`), so `_sky_gone` returns `0` inside the ring and `_view_gone` reaches lines `640-642`:
  ```gdscript
  if not sky_roads and _near_real(p):
      stats_view["merged"] = int(stats_view.get("merged", 0)) + 1
      return 15
  ```
- **Two defects combine here**:
  1. `_gather_real()` (`core/far_crowd.gd:710-724`) stores **only `v.global_position` (no heading)**, and `_near_real(p)` (`648-652`) hides any far car within `MERGE` (`7.0 m`, line 85) of **any** real vehicle — including an **oncoming real car in the opposite carriageway** of the motorway. When an oncoming real car passes a motorway far car, the far car vanishes whole in plain view at `123 m`. Because oncoming cars close at ~60 m/s (`6 m` per `0.1 s` look in `tools/popin.gd:132`), by the time `popin` checks `far_merged` (`tools/popin.gd:162`), the real car is already past `MERGE + 1.0 m`, so `popin` rightly flags a visible pop-out.
  2. Line `640-642` also fails to record `drops[key]` when `_shown.has(key)`, which is why `popin` printed `?` in `123/1.0(?, id -131 151, 9 real)`.

### A fix (diff, not applied)

Store each real vehicle's forward heading beside its position in `_gather_real()`, require `_near_real(p, dir)` to match direction (`fwd.dot(dir) > 0.5`) so oncoming traffic never deletes a far car in the opposite lane, and record `drops[key] = "near real"` when a shown car is merged.

```diff
--- a/core/far_crowd.gd
+++ b/core/far_crowd.gd
@@ -97,6 +97,7 @@ var handovers: Array = []        # ...and gets [id string, place, heading, speed
 var stats_view := {"twins": 0, "held_out": 0, "kept_in": 0}
 var drops: Dictionary = {}       # far car id -> why a car drawn on the last placing was not drawn on this one (tools/popin.gd)
 var _real: PackedVector3Array = PackedVector3Array()     # the real vehicles' places, gathered when a player is up high
+var _real_dir: PackedVector3Array = PackedVector3Array() # ...and their forward unit vectors, so oncoming traffic does not merge opposite-lane far cars
 var stats_sky := {"kept": 0, "faded": 0, "hidden": 0}    # the last placing: far cars kept inside a high player's ring, of them partly faded, and those a real car left out
@@ -514,7 +515,7 @@ func _place_cars(eye: Vector3, t: float, anchors: Array, draw: bool, into: Array
 				if not view_old:
 					var key := Vector2i(mine, who)
 					var ringed := gone >= 15
-					gone = _view_gone(key, p, eye, anchors, gone)
+					gone = _view_gone(key, p, dir, eye, anchors, gone)
 					if gone >= 15:
 						continue
@@ -576,7 +577,7 @@ func _place_cars(eye: Vector3, t: float, anchors: Array, draw: bool, into: Array
 			if not view_old:
 				var key := Vector2i(mine, who)
 				var ringed := gone >= 15
-				gone = _view_gone(key, p, eye, anchors, gone)
+				gone = _view_gone(key, p, dir, eye, anchors, gone)
 				if gone >= 15:
 					continue
@@ -619,7 +620,7 @@ func _gather_twins() -> void:
 ## Item 291: whether a far car is drawn (0) or not (15), by its twin and this machine's sight; `gone`
 ## is what the rings say.
-func _view_gone(key: Vector2i, p: Vector3, eye: Vector3, anchors: Array, gone: int) -> int:
+func _view_gone(key: Vector2i, p: Vector3, dir: Vector3, eye: Vector3, anchors: Array, gone: int) -> int:
 	if _twins.has(key):
 		stats_view["twins"] += 1
 		return 15
@@ -637,19 +638,24 @@ func _view_gone(key: Vector2i, p: Vector3, eye: Vector3, anchors: Array, gone: i
 	if not _shown.has(key) and _flat2(p, eye) < APPEAR_FROM * APPEAR_FROM and _seen(p):
 		stats_view["held_out"] += 1
 		return 15
-	if not sky_roads and _near_real(p):
+	if not sky_roads and _near_real(p, dir):
+		if _shown.has(key):
+			drops[key] = "near real"
 		stats_view["merged"] = int(stats_view.get("merged", 0)) + 1
 		return 15           # (item 424: past the ring a real car kept in sight drove through the far ones on its road)
 	return gone
 
 
 ## Item 424: a real vehicle within MERGE of `p`, from the places gathered when a player is up high
 ## (_gather_real: empty on the ground, so nothing changes there). A far car there goes into it.
-func _near_real(p: Vector3) -> bool:
-	for r: Vector3 in _real:
-		if r.distance_squared_to(p) < MERGE * MERGE:
+func _near_real(p: Vector3, dir: Vector3) -> bool:
+	for i in _real.size():
+		if _real[i].distance_squared_to(p) < MERGE * MERGE and _real_dir[i].dot(dir) > 0.5:
 			return true
 	return false
@@ -709,6 +715,7 @@ func hand_overs(anchors: Array, t: float, going: Array = []) -> Array:
 func _gather_real(anchors: Array) -> bool:
 	_real.clear()
+	_real_dir.clear()
 	if sky_old:
 		return false
@@ -721,4 +728,7 @@ func _gather_real(anchors: Array) -> bool:
 	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
 		if not v.is_queued_for_deletion():
 			_real.append(v.global_position)
+			var fwd := v.global_basis.z * Vector3(1, 0, 1)
+			_real_dir.append(fwd.normalized() if fwd.length_squared() > 0.001 else Vector3.ZERO)
 	return true
```

### What you did not check

- Did not verify whether `v.global_basis.z` or `-v.global_basis.z` is forward on every vehicle kind (`tools/shove.gd:110` says `# (a vehicle faces +Z)` — double-check with `far_sky` and `popin` after applying).
- Did not run `tools/far_sky.gd --farsky-at` with the diff applied to confirm item 424's same-lane merge still passes and `--farsky-break=overlap` still fails.

---

## 3. `shove`

### Still red?

- **Flaky** at `8f7c35882` on Apple Silicon Mac (headless Godot 4.7.2):
  - Default (`--shove`, `times=3`, `51s`): **PASS** (`SHOVE: PASS`).
  - With `--shove-times=8` (`1m26s`): **FAIL (1)** (2 of 8 trials failed):
    ```text
    SHOVE FAIL: base:pedestrian, walk, a parked car broadside in the way: gets past it and does not shove it (how near the player's line, how long, what the car did: ["4.6 m in 16.0 s, the car 0.00 m at 0.0 m/s", "4.5 m in 16.0 s, the car 0.00 m at 0.0 m/s", "1.8 m in 6.3 s, the car 0.00 m at 0.0 m/s", "1.8 m in 5.8 s, the car 0.00 m at 0.0 m/s", "1.8 m in 7.1 s, the car 0.00 m at 0.0 m/s", "1.8 m in 6.0 s, the car 0.00 m at 0.0 m/s", "1.7 m in 6.6 s, the car 0.00 m at 0.0 m/s", "1.8 m in 5.9 s, the car 0.00 m at 0.0 m/s"])
    SHOVE: FAIL (1)
    ```
  - Traced (`--shove=trace --shove-only=broadside --shove-times=6`, `1m19s`): **FAIL (1)** on trial `#0` (`1.9 m in 16.0 s, the car 0.00 m at 0.0 m/s`).

### Expected and actual

- **Expected**: `SHOVE: PASS` (every runner reaches `< 1.8 m` along the line without shoving the parked car).
- **Actual** (at `cec8643` and `8f7c35882`): `SHOVE: FAIL (1)` on `base:pedestrian, walk, a parked car broadside in the way`, with the car completely unmoved (`0.00 m at 0.0 m/s`).

### Where it broke

Last green `8ad4ab4`, first red `cec8643`. `git log --oneline 8ad4ab4..cec8643 -- tools/shove.gd core/npc.gd core/seats.gd` is **empty**.

### The smallest way to see it

```sh
timeout 600 godot --headless --path . --fixed-fps 60 -- --host --shove=trace --shove-only=broadside --shove-times=6
```
Takes ~79 s on Apple Silicon Mac.

### The cause (**shown**)

Look at the trace of failing trial `#0` (`base:pedestrian, walk, broadside`):
```text
SHOVE trace ... #0 4.8 s: 4.54 m along, 2.69 m aside, going 1.6 m/s, facing a heavy thing no 0.00 m off on side 0, stuck 0.0, down 0.0; the car at 0.00 m/s
SHOVE trace ... #0 7.4 s: 2.09 m along, 5.85 m aside, going 2.8 m/s, facing a heavy thing no 0.00 m off on side 0, stuck 0.0, down 0.0; the car at 0.00 m/s
SHOVE trace ... #0 7.6 s: 1.87 m along, 6.10 m aside, going 0.0 m/s, facing a heavy thing no 0.00 m off on side 0, stuck 0.0, down 0.0; the car at 0.00 m/s
... (unchanged at 1.87 m along, 6.10 m aside, going 0.0 m/s, stuck 0.0 until 16.0 s)
```
1. The walker cleanly steered past the parked car (car moved `0.00 m`).
2. `tools/shove.gd:127` spawns `base:pedestrian` without disabling spontaneous sitting (`"sits"` is omitted, so `core/npc.gd:489` assigns a random `sits` from `Seats.people_conf()`).
3. In `"chase"` and `"flee"`, `angry > 0` / `scared > 0` bypasses `_sit_choose()`, so only `"walk"` calls `_sit_choose(delta)` (`core/npc.gd:1230, 1581-1597`) every 2 s.
4. Once near a pavement bench beside the test stretch (~`6.1 m` aside), `Seats.choose_for(self)` assigns a bench; `_sit_step()` (`core/npc.gd:1646-1678`) walks the pedestrian off the path, snaps them onto the seat (`freeze = true`, `linear_velocity = Vector3.ZERO`), and leaves them sitting for `stay` (20–120 s) — well past `shove`'s `16.0 s` limit.

### A fix (diff, not applied)

Disable spontaneous bench-sitting on `tools/shove.gd`'s test runner (`"sits": 0.0`), since `shove` tests obstacle avoidance around a parked car, not bench-sitting. The pass thresholds and `--shove-break=blind` are unchanged.

```diff
--- a/tools/shove.gd
+++ b/tools/shove.gd
@@ -124,7 +124,7 @@ func _case(who: String, how: String, turn: float, stand: String) -> void:
 			var spot: Vector3 = parks[0].global_transform * Vector3(-0.7 - 0.05 * (go % 3), 0.0, parks[0].body_size.z * 0.5 + 0.4)
 			start = main.ground(Vector3(spot.x, 0.95, spot.z))
-		var runner: Node3D = main.spawn_entity({"id": who, "xform": Transform3D(Basis(), start), "transient": true, "fighter": how == "chase", "armed": false})
+		var runner: Node3D = main.spawn_entity({"id": who, "xform": Transform3D(Basis(), start), "transient": true, "fighter": how == "chase", "armed": false, "sits": 0.0})
 		if stand.contains("beside its corner"):
 			for i in 2 + go % 3:         # (sent at once, before they wander off the spot; a different step of the three)
 				await get_tree().physics_frame
```

### What you did not check

- Did not check whether a spawned `base:pedestrian` in `"walk"` can also enter a spontaneous bad-mood `sulk`/`cry` (`core/npc.gd:496`) within 16 s; if seen after `"sits": 0.0`, `"mood": 0.5` would also keep the walk deterministic.

---

## 4. `stepcost`

### Still red?

**Yes — reproduced alone at `8f7c35882`** on Apple Silicon Mac (headless Godot 4.7.2, `3m06s`):
```text
STEPCOST: BAKE stage=stamps every=5689 at=4771 idle_most=145.3 at title idle_ms=9785 pieces=5258
STEPCOST: FAIL (the idle bake's slowest piece 145.3 ms, over 40)
BAKE HASHES: 772 model and scene files read for the stamps in 3077.0 ms (most 191.2 ms, branches_edge_e.glb)
```

### Expected and actual

- **Expected**: `STEPCOST: PASS` (every idle-bake piece `<= 40 ms`).
- **Actual** (archived `cec8643` sweep in `33668c322:STATUS.md`): `STEPCOST: FAIL (the idle bake's slowest piece 95.3 ms, over 40)`.
- **Actual** (at `8f7c35882`): `STEPCOST: FAIL (the idle bake's slowest piece 145.3 ms, over 40)`.

### Where it broke

Last green `8ad4ab4`, first red `cec8643` (also green later at `f71bbfc` when no new `.glb` files had invalidated the cached `.baked` index). `git log --oneline 8ad4ab4..cec8643 -- core/baked.gd core/bake_ahead.gd tools/stepcost.gd` is **empty**, **but** `8ad4ab4..cec8643` added **17 new `.glb` files** under `mods/base/models/` (`805c3de5b`..`118b1d8fe`).

### The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --stepcost --map=base:region --stepcost-ceiling=8.5 --stepcost-trains=1.5
```
Takes ~186 s on Apple Silicon Mac (fails whenever `.baked` stamps are invalidated or absent).

### The cause (**shown**)

Three issues in `core/baked.gd` and `core/bake_ahead.gd`:
1. **Trigger in `8ad4ab4..cec8643`**: `Baked.fed_part()` (`core/baked.gd:251-271`) hashes the path, size, and mtime of **every file under `mods/`** (including unplaced `.glb` models). Adding 17 art models in `8ad4ab4..cec8643` changed `fed_part()`, setting `_trusted = false` and forcing `BakeAhead` (`core/bake_ahead.gd:93-106`, `stage = "stamps"`) to re-stamp all 5,689 squares during play — exposing the main-thread stall below.
2. **Main-thread stall in `Baked.warm()` (`core/baked.gd:286-331`) and `BakeAhead` (`core/bake_ahead.gd:102-104`)**:
   - Even with chunked hashing (`524288` bytes = 512 KB per call on the main thread, line `318`), a single cold `FileAccess.open()` + `get_buffer(524288)` on a large `.glb` (`branches_edge_e.glb`, 18 MB) or a cold `FileAccess.get_file_as_string(scene)` + fresh `RegEx.new().compile()` inside `_block_part()` (`core/baked.gd:487-491`) stalls a single frame well over `40 ms` (`95.3 ms` on the PC at `cec8643`; `145.3 ms` on Mac at `8f7c35882`, and `329 ms` for `city_library_old.glb` observed during `popin`).
   - Furthermore, on the title screen (`not main.in_game`), `core/bake_ahead.gd:102` **skips `Baked.warm()` completely** and calls `Baked.expected()` synchronously, which calls `FileAccess.get_md5()` on the whole file in one piece (`idle_most=145.3 at title`!).
3. **Cache-poisoning bug while warming (`core/baked.gd:391-392`)**: While `Baked.warm()` runs `inputs_of(city, k)` with `_deferring = true`, `_model_md5()` returns `"-"` for unhashed models — and `inputs_of()` immediately stores that placeholder `"-"` digest permanently in `_cache_block[q]` (`core/baked.gd:392`), so the subsequent `Baked.expected(city, k)` computes a stamp from `"-"` instead of the real model MD5s!

### A fix (diff, not applied)

1. Always use `Baked.warm()` in `stage == "stamps"` (on the title screen too, since `stepcost` measures `idle_most` across both title and play!).
2. Stop poisoning `_cache_block[q]` when `_deferring` is true, compile the `.glb` regex once as a static var, and shrink the main-thread hash slice to 64 KB (or better, hash `_want` files on a `WorkerThreadPool` task if 64 KB cold `open` still spikes on spinning/busy disks).

```diff
--- a/core/bake_ahead.gd
+++ b/core/bake_ahead.gd
@@ -99,7 +99,7 @@ func step(usec: int) -> bool:
 						Baked.write_index(city)
 					stage = "idle"
 					return false
-				if main.in_game and not Baked.warm(city, every[at], 6000):
+				if not Baked.warm(city, every[at], 6000):
 					return true               # (item 490: its model files are hashed a chunk a frame)
 				Baked.expected(city, every[at])
 				stats["stamped"] += 1
--- a/core/baked.gd
+++ b/core/baked.gd
@@ -279,6 +279,7 @@ static var _slice_path := ""          # the file being hashed a chunk at a time
 static var _slice_file: FileAccess = null
 static var _slice_ctx: HashingContext = null
 static var _slice_ms := 0.0
+static var _scene_glb_rx: RegEx = null
 
 
 ## Item 490: the idle bake's slowest piece was a stamp reading a whole model file for its hash
@@ -315,7 +316,7 @@ static func warm(city: Node, k: Vector2i, usec: int) -> bool:
 			_slice_ctx = HashingContext.new()
 			_slice_ctx.start(HashingContext.HASH_MD5)
 		var a := Time.get_ticks_usec()
-		_slice_ctx.update(_slice_file.get_buffer(524288))
+		_slice_ctx.update(_slice_file.get_buffer(65536))
 		_slice_ms += (Time.get_ticks_usec() - a) / 1000.0
 		if _slice_file.eof_reached():
 			_md5[_slice_path] = _slice_ctx.finish().hex_encode()
@@ -388,9 +389,12 @@ static func inputs_of(city: Node, k: Vector2i) -> Array:
 				_cache_cell[q] = _sha(e)
 			cells.append(_cache_cell[q])
 			if cell != null and absi(i) <= near and absi(j) <= near:
-				if not _cache_block.has(q):
-					_cache_block[q] = _sha([str(cell["block_id"]), int(cell.get("turn", 0)), _block_part(cell["block"])])
-				cells.append(_cache_block[q])
+				if _deferring:
+					_block_part(cell["block"])
+				else:
+					if not _cache_block.has(q):
+						_cache_block[q] = _sha([str(cell["block_id"]), int(cell.get("turn", 0)), _block_part(cell["block"])])
+					cells.append(_cache_block[q])
 			if w != null:
 				for id in w.in_cell.get(q, PackedInt32Array()):
@@ -484,8 +488,10 @@ static func _block_part(block: Dictionary) -> Array:
 		out.append(_model_md5(scene))
 		# The models it is assembled from, and how each was imported: a kept piece names their parts
 		# ("res:<model>::<part>"), so a model changed or imported again must not be read under an old name.
-		var find := RegEx.new()
-		find.compile("path=\"(res://[^\"]+\\.(?:glb|gltf))\"")
+		if _scene_glb_rx == null:
+			_scene_glb_rx = RegEx.new()
+			_scene_glb_rx.compile("path=\"(res://[^\"]+\\.(?:glb|gltf))\"")
+		var find := _scene_glb_rx
 		for hit in find.search_all(FileAccess.get_file_as_string(scene)):
 			var model := hit.get_string(1)
 			out.append([model, _model_md5(model), _model_md5(model + ".import")])
```

### What you did not check

- Did not test whether `FileAccess.open()` + 64 KB `get_buffer` on a cold disk stays under `40 ms` on Windows, or whether hashing `_want` asynchronously on `WorkerThreadPool` is also needed to guarantee `< 40 ms` under heavy disk load.

---

## 5. `walkabout`

### Still red?

**Yes — reproduced alone at `8f7c35882`** on Apple Silicon Mac (headless Godot 4.7.2, `3m39s`):
```text
WALK stuck: pedestrian34 at -158,-181 (7.8 m from the road's middle), round their block, point 1 of 2, 0.8 m from it, speed 1.6 m/s, sitting false, watching 0.0 s, breaking '', back to <null>, stopped 0.0 s, reaction '', ahead: StaticBody3D /root/Main/World/Cell_-2_-2/Street (shape Street/@CollisionShape3D@108 (3.2, 2.4, 0.1) at (-158.13, 7.532826, -179.4578)...) at 0.3 m
WALK after the shot (45 looks, 46 people): stuck 1 (pedestrian34 at -158,-181 (7.8 m from the road's middle, 0.2 m off their pavement, scared 0.0)), through a wall 1 (pedestrian35 at -158,-180 (8.5 m from the road's middle, 0.9 m off their pavement, scared 0.0)), in the road 0 (), fell 0, overlapped 0, appeared 10 (0 within 20 m in view)
WALK FAIL: after the shot: nobody walks through a wall (1)
WALKABOUT: FAIL (1)
```

### Expected and actual

- **Expected**: `WALKABOUT: PASS` (0 walkers through a wall).
- **Actual** (archived `cec8643` sweep in `33668c322:STATUS.md`): `WALKABOUT: FAIL (1)`.
- **Actual** (at `8f7c35882`): `WALK FAIL: after the shot: nobody walks through a wall (1)` -> `WALKABOUT: FAIL (1)`.
- *(Note on `staging/chatgpt/red_walkabout.md` and `staging/claude_ag/claims.md:12`: both saw stuck walkers at the exact same `Cell_-2_-2` shelter `(-157, -178)` back on 14 Dec, confirming this is pre-existing.)*

### Where it broke

Last green `8ad4ab4`, first red `cec8643`. `git log --oneline 8ad4ab4..cec8643 -- tools/walkabout.gd core/npc.gd core/seats.gd core/square.gd mods/base/street/bus_shelter.json` is **empty**.

### The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --walkabout
```
Takes ~219 s on Apple Silicon Mac.

### The cause (**shown** for shelter placement, **likely** for `stand_spot` crossing)

1. **Bus shelter splits the pavement (**shown**)**: `mods/base/street/bus_shelter.json:5, 11` sets `"line": "kerb"` (`KERB_LINE = 0.65 m` in from the kerb, `core/square.gd:42, 2052`) with a `3.2 m × 2.4 m × 0.1 m` glass back wall at `z = -0.48`. On `Cell_-2_-2`'s east kerb (`x = -157.0`, `7.0 m` from road middle), that puts the `3.2 m` back glass wall at `x = -158.13` (`8.13 m` from road middle) — **dead across the pavement walking lane** (`7.6`–`9.4 m` from road middle; `ambient.gd:750`), unlike `mods/base/street/bench.json:5` which uses `"line": "back"` (`BACK_LINE = 3.45 m`, against the lot). That is the exact collider `Street/@CollisionShape3D@108 (3.2, 2.4, 0.1) at (-158.13, 7.53, -179.46)` that trapped `pedestrian34` (`7.8 m` from road middle).
2. **Crossing the `0.1 m` glass wall after the shot (**likely**)**: `pedestrian35` was caught at `(-158, -180)` (`8.5 m` from road middle — `0.37 m` directly behind that exact `-158.13` glass panel) during `after the shot`. In `core/seats.gd:346, 357-364`, `stand_spot()` includes `-ahead * 0.75` (behind the bench — i.e., **on the other side of the `0.1 m` glass back wall** at `-0.26 - 0.75 = -1.01 < -0.48`) and checks only whether the destination capsule overlaps a solid, **never raycasting between `base` and `p`**. When a seated NPC gets up on `"alarm"` (`core/npc.gd:1616, 1722`) while `pedestrian34` blocks the front offsets, `stand_spot()` teleports them directly through the `0.1 m` glass wall, and `tools/walkabout.gd:436-441` catches the wall between `mk["last"]` and `p`. (A secondary path if `pedestrian35` was not seated is rigid-body squeezing/tunneling across the `0.1 m` thin box when crowded against `pedestrian34`.)

### A fix (diff, not applied)

1. In `core/seats.gd:stand_spot()`, reject any candidate spot that has a static wall between `base` and `p`, and try `ahead * 1.1` before `-ahead * 0.75`.
2. In `mods/base/street/bus_shelter.json`, put the shelter on `"line": "back"` (matching `bench.json`) so its `3.2 m` back panel sits against the lot instead of cutting the walking pavement in half.

```diff
--- a/core/seats.gd
+++ b/core/seats.gd
@@ -343,7 +343,7 @@ func stand_spot(seat: String, body: PhysicsBody3D) -> Vector3:
 	var ahead := -x.basis.z
 	var side := x.basis.x
 	var base := x.origin
-	var offs: Array = [ahead * 0.55, ahead * 0.55 + side * 0.6, ahead * 0.55 - side * 0.6, side * 0.75, -side * 0.75, -ahead * 0.75, ahead * 1.1]
+	var offs: Array = [ahead * 0.55, ahead * 0.55 + side * 0.6, ahead * 0.55 - side * 0.6, ahead * 1.1, side * 0.75, -side * 0.75, -ahead * 0.75]
 	var space := body.get_world_3d().direct_space_state
 	var cap := CapsuleShape3D.new()
 	cap.radius = 0.3
@@ -360,7 +360,11 @@ func stand_spot(seat: String, body: PhysicsBody3D) -> Vector3:
 		if first == Vector3.INF:
 			first = p
 		q.transform = Transform3D(Basis(), p + Vector3.UP * 0.9)
-		if space.intersect_shape(q, 1).is_empty():
+		var ray := PhysicsRayQueryParameters3D.create(base + Vector3.UP * 0.4, p + Vector3.UP * 0.9, 1, [body.get_rid()])
+		ray.collide_with_areas = false
+		var hit := space.intersect_ray(ray)
+		var blocked := not hit.is_empty() and hit.collider is StaticBody3D
+		if not blocked and space.intersect_shape(q, 1).is_empty():
 			return p
 	return base + Vector3.UP * 0.3 if first == Vector3.INF else first + Vector3.UP * 0.3
--- a/mods/base/street/bus_shelter.json
+++ b/mods/base/street/bus_shelter.json
@@ -2,7 +2,7 @@
   "name": "Bus shelter",
   "model": "models/bus_shelter.glb",
   "seen_to": 400,
-  "line": "kerb",
+  "line": "back",
   "faces": "road",
   "share": 0.7,
   "tinted": ["sign"],
```

### What you did not check

- Did not trace whether `pedestrian35` had `stood_for == "alarm"` on the step it crossed `x = -158.13` (confirming `stand_spot` vs. crowd-squeeze through the `0.1 m` panel).
- Did not run `tools/sit_people.gd`, `tools/kerbs.gd`, or `tools/busside.gd` with `bus_shelter.json` moved to `"line": "back"` (worth running when landing to confirm no shelter clips a building front or bus stop check).
