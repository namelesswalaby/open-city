# Antagonistic Code Review — Round 17: `"core": true` Checks `load_solo` & `parkedtheft` (`tools/sweep.json:6, 21`)

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`f87cb722f`), `[MODELED]` from execution paths, or marked `[UNCHECKED]` where headless test execution is required.*

**Single Question Audited (`USE_6_review.md` §4 — `"core": true` Check Passing While What It Guards Is Broken):** How do the `"core": true` sweep gates `load_solo` (`tools/sweep.json:6`) and `parkedtheft` (`tools/sweep.json:21`, `tools/parkedtheft.gd`) stay completely green while solo-only runtime errors and four real-world parked/police-car theft scenarios fail?

## Findings (Ordered Worst First)

### R17-1 (P1, `shown`): `"core": true` check `load_solo` (`tools/sweep.json:6`) omits `"ERROR"` from `"fail"` and passes `--host` alongside `--solo`, leaving solo-only runtime errors and standalone `--solo` unguarded
- **Evidence:**
  - Compare lines `5` and `6` of `tools/sweep.json`:
    - Line `5` (`load`): `{"name": "load", "core": true, "args": ["--host", "--dump=8"], "pass": "LOAD fixed=311", "fail": "ERROR|Parse Error"}` `[READ tools/sweep.json:5]`.
    - Line `6` (`load_solo`): `{"name": "load_solo", "core": true, "args": ["--host", "--dump=8", "--solo"], "pass": "LOAD fixed=311", "fail": "Parse Error"}` `[READ tools/sweep.json:6]`.
  - Because `load_solo` omits `"ERROR|"` from `"fail"`, **any** Godot `ERROR:`, `SCRIPT ERROR:`, or `USER ERROR:` emitted exclusively on the offline `Net.host_offline()` (`OfflineMultiplayerPeer`) path passes the `load_solo` core gate completely green as long as `LOAD fixed=311` still prints `[MODELED]`.
  - Furthermore, in `core/main.gd:473-482`, passing `["--host", "--dump=8", "--solo"]` takes the `args.has("--host")` branch rather than testing `--solo` on its own (`elif args.has("--solo")`), and lacks a negative control verifying that `load_solo` actually entered `Net.offline == true` (`OfflineMultiplayerPeer`) rather than ENet `[READ core/main.gd:473-485]`.
- **Minimal Fix (`tools/sweep.json`):** Match `load`'s `"ERROR|Parse Error"` failure pattern and drop the redundant `"--host"` flag so `load_solo` exercises standalone `"--solo"`.

```diff
--- a/tools/sweep.json
+++ b/tools/sweep.json
@@ -3,7 +3,7 @@
   "checks": [
     {"name": "load", "core": true, "args": ["--host", "--dump=8"], "pass": "LOAD fixed=311", "fail": "ERROR|Parse Error"},
-    {"name": "load_solo", "core": true, "args": ["--host", "--dump=8", "--solo"], "pass": "LOAD fixed=311", "fail": "Parse Error"},
+    {"name": "load_solo", "core": true, "args": ["--dump=8", "--solo"], "pass": "LOAD fixed=311", "fail": "ERROR|Parse Error"},
```

### R17-2 (P1, `shown`): `parkedtheft` passes on freshly spawned `autopilot == false` cruisers while stealing an active or `R8-4`-abandoned police cruiser right in front of its officers gives `0` or `1` star instead of `2`
- **Evidence:**
  - `tools/parkedtheft.gd:24, 40` spawns a brand-new `"base:police_car"` (`autopilot == false`) and calls `car.request_enter()` directly `[READ tools/parkedtheft.gd:24, 40-50]`.
  - In real gameplay, police cruisers that arrive on scene or stand unattended after their crew steps out on foot have **`autopilot == true`** (`was_driven == true` at `core/vehicle.gd:2965`) `[READ core/vehicle.gd:2965-2974]`.
  - Because `core/vehicle.gd:2971` guards `police_car_stolen` with `if not was_driven`, `vehicle.gd` emits **nothing** when a player steals a dismounted police cruiser! Instead:
    1. While `u` is still in `police.units`, `police.gd` (`_on_vehicle_entered`) only emits generic `vehicle_stolen` (`1` star) or relies on active pursuit — NOT `police_car_stolen` (`2` stars, `"heat": 52` in `mods/base/crimes/police_car_theft.json:1`) `[READ mods/base/crimes/police_car_theft.json:1]`, `[READ mods/base/crimes/vehicle_theft.json:1]`.
    2. Once `u["crew"] = []` is wiped when officers chase `>= 12 m` from the doors (`R8-4`, `mods/base/scripts/police.gd:954-964`) or a unit is retired while leaving its car node in the world (`autopilot` still `true`), **neither `police.gd` nor `vehicle.gd` emits any crime event at all — `0.0` heat in broad daylight!** (`DEVLOG.md:74063` itself noted uncrewed patrol vehicles as left out, and `parkedtheft.gd` never tests a dismounted cruiser) `[READ DEVLOG.md:74061-74065]`, `[READ core/vehicle.gd:2965-2974]`.
- **Minimal Fix (`core/vehicle.gd`):** Emit `police_car_stolen` in `request_enter` whenever `cop` is `true` and `home_place == ""` and the stealer did not spawn it, regardless of `was_driven` (`police.gd`'s `_crime_at` cooldown deduplicates any double report).

### R17-3 (P1, `shown`): `police._unseen` gives patrol cars X-ray vision through solid buildings (and even when empty), gives pedestrians `360°` rear-head vision, yet blinds officers `26 m` away (`12.5 m` in fog)
- **Evidence:**
  - Look at `mods/base/scripts/police.gd:402-424`:
    1. **Wall-piercing & empty-cruiser witnesses (`lines 404-410`):** `for u in units:` and `for car in get_tree().get_nodes_in_group("patrols"):` return `""` (crime witnessed!) whenever `distance_to(at) <= within` (`25 m`) — with **zero line-of-sight raycast**, **zero check that `u["node"] != thing`** (the car being stolen!), and **zero check that any officer is inside `u["node"]`** `[READ mods/base/scripts/police.gd:404-410]`! Stealing a parked sedan in an alley behind a solid brick wall `20 m` from a patrol car on the next street — or within `20 m` of an empty cruiser whose officers ran `80 m` away — triggers an instant "witnessed" crime through concrete!
    2. **`360°` back-of-head pedestrian vision (`lines 416-423` & `tools/parkedtheft.gd:45`):** `parkedtheft.gd:45` spawns its witness at `at + Vector3(5, 0, 0)` with `Basis()` (facing `-Z` / `+Z` parallel to the car, **90° sideways**, never turned toward the car) `[READ tools/parkedtheft.gd:45]`. It passes only because `police.gd:416-423` checks **no view cone / facing dot-product at all** — a pedestrian facing `180°` away with their back turned reports a silent car entry behind them `[READ mods/base/scripts/police.gd:416-423]`.
    3. **Station-lot blindness (`line 402`):** Conversely, `within` is `25.0 * _seen_share()` (`25 m` clear, **`12.5 m` in fog/heavy rain**), even for `police_car_stolen`! An armed officer standing `26 m` across an unobstructed police-station lot (`13 m` in fog) looking straight at a player stealing a cruiser fails `distance_to(at) > within` and gives **`0` heat** `[READ mods/base/scripts/police.gd:402, 419-420]`, `[MODELED]`.
- **Minimal Fix (`mods/base/scripts/police.gd`, `tools/parkedtheft.gd`):** Require a clear LOS raycast (and `u["node"] != thing` plus `crew_in > 0` or `autopilot`) for `units` / `patrols`, require civilian witnesses (`not body.is_in_group("police")`) to face within a `~140°` forward hemisphere (`dot >= -0.35`), allow crime defs like `police_car_theft.json` to specify `"seen_within": 45`, and face the witness toward `car` in `tools/parkedtheft.gd`.

### R17-4 (P2, `shown`): Unseen entry permanently stamps `taken_by = driver_id` (making later blatant re-entry in front of police `0` heat), and `has_meta("spawned_by")` legalizes stealing OTHER players' spawned cars
- **Evidence:**
  - In `core/vehicle.gd:2971-2972`:
    `if not was_driven and home_place == "" and not has_meta("spawned_by") and int(get_meta("taken_by", -1)) != driver_id:`
    `    set_meta("taken_by", driver_id)` `[READ core/vehicle.gd:2971-2974]`.
  - First, `set_meta("taken_by", driver_id)` is stamped **unconditionally before `police.gd` checks whether anyone saw it**! If player `1` slips into a parked police cruiser unseen (`0` heat), steps out, and later hops back into that stolen police cruiser `3 m` in front of five police officers, `int(get_meta("taken_by", -1)) == driver_id` is `true`, suppressing `police_car_stolen` forever (`0` heat) `[MODELED]`.
  - Second, `not has_meta("spawned_by")` (`core/vehicle.gd:2971`) and `thing.has_meta("spawned_by")` (`mods/base/scripts/police.gd:381-382`) check mere **presence** of `"spawned_by"` rather than `int(get_meta("spawned_by", -1)) == driver_id` (`by`)! In multiplayer, if Player `1` spawns a car (`spawned_by = 1`), Player `2` can steal Player `1`'s car right in front of the police for `0` heat because `police.gd:382` says `"nobody's: player 1 spawned it"` `[READ core/vehicle.gd:2971]`, `[READ mods/base/scripts/police.gd:381-382]`.
- **Minimal Fix (`core/vehicle.gd`, `mods/base/scripts/police.gd`):** Compare `int(get_meta("spawned_by", -1)) != driver_id` (and `!= by` in `police.gd:381`), and only stamp `"taken_by"` once a theft actually registers heat (or clear `"taken_by"` when exiting a `cop` vehicle).

```diff
--- a/core/vehicle.gd
+++ b/core/vehicle.gd
@@ -2970,8 +2970,8 @@
 		# Item 640: a parked car is somebody's. Traffic and a crewed police unit report their own theft
 		# (ambient.gd, police.gd); here is the rest. Whether anyone saw is the crime file's "seen".
-		if not was_driven and home_place == "" and not has_meta("spawned_by") and int(get_meta("taken_by", -1)) != driver_id:
-			set_meta("taken_by", driver_id)
-			var cop: bool = def_id.contains("police") or def_id.contains("cruiser")
+		var cop: bool = def_id.contains("police") or def_id.contains("cruiser")
+		if (cop or not was_driven) and home_place == "" and int(get_meta("spawned_by", -1)) != driver_id and int(get_meta("taken_by", -1)) != driver_id:
 			Hooks.emit("police_car_stolen" if cop else "vehicle_stolen", {"vehicle": self, "by": driver_id})
```

```diff
--- a/mods/base/scripts/police.gd
+++ b/mods/base/scripts/police.gd
@@ -378,7 +378,7 @@
 	if not is_instance_valid(thing):
 		thing = null
 	var by := int(info.get("by", 0))
-	if bool(crime.get("owned", false)) and thing != null and thing.has_meta("spawned_by"):
+	if bool(crime.get("owned", false)) and thing != null and int(thing.get_meta("spawned_by", -1)) == by:
 		return "nobody's: player %d spawned it" % int(thing.get_meta("spawned_by"))
```

## What Was Not Checked
- `godot --headless -- --dump=8 --solo` and `godot --headless -- --host --parkedtheft` execution after adding dismounted-cruiser, wall-occluded patrol, and other-player `spawned_by` test cases `[UNCHECKED]`.
