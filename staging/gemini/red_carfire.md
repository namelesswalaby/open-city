# `carfire` (street part, flaky)

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `8dde8cd68`.*

## The question

Why does the street part of `carfire` intermittently fail with `"its driver is out on the road at once (false; nobody at the wheel), and is -1.0 m away and alive when it bursts 6.0 s later"`, and what does the driver getting out wait on?

## Still red?

**Yes — flaky at `8dde8cd68`** on Apple Silicon Mac (headless Godot 4.7.2).

- **Full run** (`godot --headless --path . -- --host --carfire`, `2m01s`):
  - Street part: **PASS**
    ```text
    CARFIRE ok: a traffic car set alight 51 m off: its driver is out on the road at once (true; nobody at the wheel), and is 24.6 m away and alive when it bursts 6.0 s later
    ```
  - *(Unrelated stage part failed once in this run — see bonus note below: `CARFIRE FAIL: the burst throws the car 0.97 m up, takes 3 of its 19 parts off (bumper_r,windscreen,rear_window)...` -> `CARFIRE: FAIL (1)`.)*
- **Five runs of `--carfire=street`** (`godot --headless --path . -- --host --carfire=street`): **4 PASS, 1 FAIL**:
  1. `44s` — **PASS**: `CARFIRE ok: a traffic car set alight 54 m off: its driver is out on the road at once (true; nobody at the wheel), and is 24.9 m away and alive when it bursts 6.0 s later`
  2. `1m09s` — **PASS**: `CARFIRE ok: a traffic car set alight 39 m off: its driver is out on the road at once (true; nobody at the wheel), and is 23.1 m away and alive when it bursts 6.0 s later`
  3. `48s` — **PASS**: `CARFIRE ok: a traffic car set alight 50 m off: its driver is out on the road at once (true; nobody at the wheel), and is 26.3 m away and alive when it bursts 6.0 s later`
  4. `51s` — **PASS**: `CARFIRE ok: a traffic car set alight 49 m off: its driver is out on the road at once (true; nobody at the wheel), and is 28.1 m away and alive when it bursts 6.0 s later`
  5. `1m24s` — **FAIL (1)**:
     ```text
     CARFIRE FAIL: a traffic car set alight 45 m off: its driver is out on the road at once (false; nobody at the wheel), and is -1.0 m away and alive when it bursts 6.0 s later
     CARFIRE (street only): FAIL (1)
     ```

## Expected and actual

- **Expected**: `CARFIRE: PASS` (and `CARFIRE (street only): PASS`), with `bailed == true` and the bailed-out driver `> 9.0 m` away and alive when the car bursts.
- **Actual** (Trial 5 of 5 at `8dde8cd68`, matching Windows 491 and Claude's Dec 16 run in `staging/claude_ag/claims.md:80`):
  ```text
  CARFIRE FAIL: a traffic car set alight 45 m off: its driver is out on the road at once (false; nobody at the wheel), and is -1.0 m away and alive when it bursts 6.0 s later
  CARFIRE (street only): FAIL (1)
  ```

## Where it broke

Pre-existing since `mods/example/vehicles/runabout.json` (which has no `"driver"` section and no `"no_ambient": true`) entered ambient traffic alongside `tools/carfire.gd`. Not caused by Windows 491 (`18c71b013`, roof fire) or Windows 493 (`c95a1131a`, hose); `git log --oneline -n 5 -- mods/example/vehicles/runabout.json` shows `runabout.json` has been unchanged since `4249a5f72` (Iteration 277).

## The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --carfire=street
```
Takes 44–84 s per run on Apple Silicon Mac; fails roughly 1 in 6 runs whenever ambient traffic spawns `example:runabout` as the first moving car within 14–90 m.

## The cause (**shown**)

The driver getting out does **not** wait on a slow timer — it waits on **`ambient._drive()` calling `v.put_out_driver(0)` on the very next physics step** (`mods/base/scripts/ambient.gd:1069-1074`), which is immediate (within 1 physics frame) for every car that actually has a driver. The flake happens because **`tools/carfire.gd:66-70` picks an unmanned vehicle (`example:runabout`) that has no driver to put out**:

1. `mods/base/scripts/ambient.gd:2906-2911` (`_ids("vehicle")`) includes every vehicle across all 7 loaded mods that does not set `"no_ambient": true`. Across `mods/*/vehicles/*.json`, there are **6** ambient-eligible vehicles:
   - `base:borg_220` (`"driver"` present, `looks: "base:pedestrian"`)
   - `base:pickup` (`"driver"` present)
   - `base:sedan` (`"driver"` present)
   - `base:van` (`"driver"` present)
   - **`example:runabout`** (`mods/example/vehicles/runabout.json`: **no `"driver"` key**, no `"no_ambient": true`, default `burn.time = 6.0 s`)
   - `example_car:kestrel` (`"driver"` present)
2. `tools/carfire.gd:66-70` picks the first moving autopilot vehicle in `14–90 m` without checking whether it has a driver at the wheel:
   ```gdscript
   for v in get_tree().get_nodes_in_group("vehicles"):
       var gap: float = v.global_position.distance_to(me.global_position)
       if v.autopilot and v.driver_id == 0 and not v.wrecked and gap > 14.0 and gap < 90.0 and v.linear_velocity.length() > 3.0:
           taxi = v
           break
   ```
3. When ambient traffic happens to put `example:runabout` within 14–90 m first (~1 in 6 runs; measured 1 in 5):
   - `taxi.hurt(taxi.health + 1.0, 0, {})` wrecks and lights it (`fire = 1`, `burn.time = 6.0 s`).
   - On the next physics step, `mods/base/scripts/ambient.gd:1070-1072` calls `v.put_out_driver(0)` and clears `v.autopilot = false`.
   - `core/vehicle.gd:1255-1257` immediately returns `null` without spawning an NPC or emitting `driver_put_out`:
     ```gdscript
     var looks := str(_driver_def.get("looks", ""))
     if not multiplayer.is_server() or not Mods.defs.has(looks):
         return null
     ```
   - `tools/carfire.gd:79-83` therefore sees `Hooks.counts["driver_put_out"]` unchanged, `driver == null`, `bailed == false`, and `ran == -1.0` when `taxi` bursts `6.0 s` later — printing the exact failing line (`"; nobody at the wheel"` in line 96 is literal text, not a variable).
4. **Related latent bug in `core/vehicle.gd:1256`**: `mods/base/buses/town_line.json:13` also drives on the same streets with `"driverless": true` (`autopilot = true`), where `core/vehicle.gd:1125` hides the cab figure (`who == 0 and driverless`), yet `put_out_driver()` (`core/vehicle.gd:1256`) does not check `driverless` — so wrecking or hijacking a driverless bus currently spawns a human driver out of an empty cab.

### Bonus finding (seen once in the full `--carfire` run)

In the full `--carfire` run at `8dde8cd68`, the stage burst failed once with `takes 3 of its 19 parts off (bumper_r,windscreen,rear_window)` against `gone.size() >= 4` (`tools/carfire.gd:168`). In `core/vehicle.gd:1550`, each non-glass part takes `randf_range(0.5, 1.3)` of its health (`P(> 1.0) = 0.375`); on rare RNG rolls only 1 non-glass panel exceeds `1.0` alongside the 2 glass parts (`windscreen`, `rear_window`), giving 3 parts off instead of `>= 4`.

## A fix (diff, not applied)

1. In `tools/carfire.gd:68`, pick a traffic vehicle that actually has a game driver at the wheel (`v.driver_seen()["who"] == 0`), matching the rule being tested without loosening any assertion. (If `example:runabout` is not meant to drive empty in ambient traffic, adding `"no_ambient": true` or a `"driver"` entry in `mods/example/vehicles/runabout.json` is an alternative, though `mods/base/vehicles/README.md:54-55` documents that mod cars may omit `"driver"`.)
2. In `core/vehicle.gd:1256`, guard `put_out_driver()` on `driverless` so a Megacorp driverless bus never spawns a human driver out of an empty cab.

```diff
--- a/tools/carfire.gd
+++ b/tools/carfire.gd
@@ -65,7 +65,7 @@ func run(m: Node) -> void:
 		waited += 0.25
 		for v in get_tree().get_nodes_in_group("vehicles"):
 			var gap: float = v.global_position.distance_to(me.global_position)
-			if v.autopilot and v.driver_id == 0 and not v.wrecked and gap > 14.0 and gap < 90.0 and v.linear_velocity.length() > 3.0:
+			if v.autopilot and v.driver_id == 0 and not v.wrecked and v.driver_seen()["who"] == 0 and gap > 14.0 and gap < 90.0 and v.linear_velocity.length() > 3.0:
 				taxi = v
 				break
 	if taxi == null:
--- a/core/vehicle.gd
+++ b/core/vehicle.gd
@@ -1253,7 +1253,7 @@ func put_out_driver(by: int = 0) -> Node:
 func put_out_driver(by: int = 0) -> Node:
 	var main: Node = get_tree().current_scene
 	var looks := str(_driver_def.get("looks", ""))
-	if not multiplayer.is_server() or not Mods.defs.has(looks):
+	if not multiplayer.is_server() or driverless or not Mods.defs.has(looks):
 		return null
 	# Beside the driver's door if there is room; else the other side; else further back.
 	var seat := _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
```

## What you did not check

- Did not print `taxi.def_id` inside Trial 5 (no game files edited), so while `example:runabout` is the **only** ambient vehicle with no `"driver"` and a `6.0 s` burn time across all 7 mods, `taxi.def_id == "example:runabout"` was deduced from the code and observed 1-in-5 rate rather than logged directly from Trial 5.
- Did not apply the diff or re-run `tools/robots.gd` / `tools/carfire.gd` with `--rule=base:vehicle_fire=0` to verify the negative control.
