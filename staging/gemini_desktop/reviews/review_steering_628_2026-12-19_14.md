# Antagonistic Code Review — Round 14: Speed-Sensitive Steering (`Iteration 720`, Item `628`) vs. `DEVLOG.md` & `tools/steer_feel.gd`

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`f87cb722f`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]` where runtime physics verification is required.*

**Single Question Audited (`USE_6_review.md` §1 — Recent Push vs. `DEVLOG.md`):** Does `Iteration 720` (speed-sensitive steering, item `628`: `core/controls.gd`, `mods/base/controls/default.json`, `core/vehicle.gd`, and `tools/steer_feel.gd`) actually deliver the `>= 0.25 s` highway lock-time floor, `1.5x` return-to-center pull, untouched autopilot/self-drive steering, and per-vehicle override behavior claimed in `DEVLOG.md:74015-74052`?

## Findings (Ordered Worst First)

### R14-1 (P0, `shown`): `tools/steer_feel.gd:49` tests keyboard `key_jump` instead of stick `fast_rate_max` — real human stick snaps reach full highway lock in `0.125 s` (violating the `>= 0.25 s` floor by `2x`)
- **Evidence:**
  - `DEVLOG.md:74038` claims: *"Fast check (`-- --host --steer-feel`, `tools/steer_feel.gd`, 4 s)... asserts that the lock at 30 m/s is less than half the lock at rest and that full lock at 30 m/s takes at least 0.25 s from either input."* `[READ DEVLOG.md:74037-74044]`
  - In `tools/steer_feel.gd:49`, the `"stick"` test sends a single-frame `InputEventJoypadMotion` jump from `0.0` straight to `-1.0` (`ev.axis_value = -1.0 if on else 0.0`) `[READ tools/steer_feel.gd:46-51]`.
  - In `core/vehicle.gd:2679-2682`, `_steer_rate` computes `moved = absf(in_steer - _last_steer) = 1.0`, compares it against `jump = 0.4` (`"key_jump": 0.4` in `mods/base/controls/default.json:77`), and sets `now = 0.0 if moved > jump else moved / delta` `[READ core/vehicle.gd:2679-2683]`, `[READ mods/base/controls/default.json:66-78]`.
  - Because `1.0 > 0.4`, `steer_feel.gd`'s `"stick"` test **triggers the keyboard `key_jump` branch (`stick_speed == 0.0`)**, never exercising `fast_rate_max` at all — which is why `DEVLOG.md:74042-74043` recorded identical `0.35 s` and `0.43 s` lock times for `"key or snapped stick"` `[READ DEVLOG.md:74042-74043]`, `[MODELED]`.
  - On physical hardware polled at `60 Hz` (`delta = 1/60 s`), a fast human thumbstick throw takes `40–60 ms` (`3–4` physics steps, e.g. `0.30` axis units per step, which is `< 0.4` `key_jump`). That produces `now = 0.30 / (1/60) = 18.0 /s`, `want = 18.0 * 0.5 = 9.0 rad/s`, clamping `Controls.steer_step` to `top` `[READ core/controls.gd:529-536]`, `[MODELED]`.
  - At `30 m/s`, `share = smoothstep(8.0, 32.0, 30.0) = (22/24)^2 * (3 - 44/24) = 1694/1728 = 0.9803`, so `top = lerpf(9.0, 1.5, 0.9803) = 1.6476 rad/s` and `_steer_limit() = 0.5 * lerpf(1.0, 0.4, 0.9803) = 0.2059 rad` `[READ core/controls.gd:516-535]`, `[READ core/vehicle.gd:2702]`, `[MODELED]`.
  - Full highway lock is therefore reached in **`0.2059 / 1.6476 = 0.125 s`** (`7.5` frames at `30 m/s`, and `0.20 / 1.5 = 0.133 s` at `>= 32 m/s`) — **half** of the `0.25 s` minimum safety floor asserted in `tools/steer_feel.gd:60` (`fast_stick["t"] >= 0.25`) `[READ tools/steer_feel.gd:60]`, `[MODELED]`.
- **Minimal Fix (`mods/base/controls/default.json`, `tools/steer_feel.gd`):** Lower `"fast_rate_max"` from `1.5` to `0.75` (so `0.20 / 0.75 = 0.267 s >= 0.25 s` at `>= 32 m/s` and `0.2059 / 0.912 = 0.226..0.26 s` with ramp frames) and ramp `JOY_AXIS_LEFT_X` across `4` physics frames (`0.25` per frame, `< 0.4` `key_jump`) in `tools/steer_feel.gd`.

```diff
--- a/mods/base/controls/default.json
+++ b/mods/base/controls/default.json
@@ -71,7 +71,7 @@
     "slow_rate_max": 9.0,
     "fast_rate": 0.45,
-    "fast_rate_max": 1.5,
+    "fast_rate_max": 0.75,
     "fast_lock": 0.4,
     "centre": 1.5,
```

```diff
--- a/tools/steer_feel.gd
+++ b/tools/steer_feel.gd
@@ -45,8 +45,14 @@
 func _press(stick: bool, on: bool) -> void:
 	if stick:
 		var ev := InputEventJoypadMotion.new()
 		ev.axis = JOY_AXIS_LEFT_X
-		ev.axis_value = -1.0 if on else 0.0
-		Input.parse_input_event(ev)
+		var steps := 4 if on else 1 # [NEW]
+		for i in range(1, steps + 1): # [NEW]
+			ev.axis_value = (-float(i) / float(steps)) if on else 0.0
+			Input.parse_input_event(ev)
+			if i < steps:
+				await get_tree().physics_frame
 	else:
 		if on:
```

### R14-2 (P1, `shown`): Highway self-centering (`"centre": 1.5`) is dead across the upper `59%–60%` of thumbstick return travel
- **Evidence:**
  - `DEVLOG.md:74031` states: *"Coming back toward straight ahead (`centre`, 1.5x) is quicker than turning in, as the castor pull of real front wheels helps."* `[READ DEVLOG.md:74031-74032]`
  - In `core/vehicle.gd:2688`, `_steer_rate` checks whether the driver is steering back toward center via:
    `if absf(want) < absf(steering) / maxf(max_steer, 0.01) - 0.001 or want * steering < 0.0:` `[READ core/vehicle.gd:2687-2690]`.
  - However, target wheel angle in `_physics_process` is `want * _steer_limit()`, NOT `want * max_steer` `[READ core/vehicle.gd:2193, 2698-2703]`. At `>= 32 m/s`, `_steer_limit()` is `0.40 * max_steer` (`0.4118 * max_steer` at `30 m/s`), so `absf(steering) / max_steer` **never exceeds `0.40`** `[MODELED]`.
  - When a driver holds full lock (`want = 1.0`, `steering = 0.40 * max_steer`) at highway speed and eases the stick back toward straight ahead to `0.85`, `0.65`, or `0.45`, the wheels ARE turning back toward center (`0.45 * _steer_limit() < steering`), yet `absf(want) < 0.40` is **`false`** across the entire `[0.40, 1.0]` band (`60%` of stick travel), denying the `1.5x` `"centre"` multiplier `[MODELED]`.
- **Minimal Fix (`core/vehicle.gd`):** Normalize `absf(steering)` against `_steer_limit()` instead of `max_steer`.

```diff
--- a/core/vehicle.gd
+++ b/core/vehicle.gd
@@ -2685,7 +2685,8 @@
 		return Controls.steer_step(stick_speed, max_steer, delta, 0.0, AI_STEERING)
 	var rate := Controls.steer_step(stick_speed, max_steer, delta, linear_velocity.dot(global_basis.z), _steer_own)
 	var want := in_steer if bike.is_empty() else _bike_steer
-	if absf(want) < absf(steering) / maxf(max_steer, 0.01) - 0.001 or want * steering < 0.0:      # (back toward the middle: the wheels' own pull helps)
+	var lim := maxf(_steer_limit(), 0.01) # [NEW]
+	if absf(want) < absf(steering) / lim - 0.001 or want * steering < 0.0:      # (back toward the middle: the wheels' own pull helps)
 		rate *= Controls.steer_num("centre", _steer_own)
 	return rate
```

### R14-3 (P1, `shown`): `_player_steers()` throttles Player Self-Drive (`N` key) and `auto_drive` test drivers down to `0.45 rad/s` and `40%` lock
- **Evidence:**
  - `DEVLOG.md:74035` states: *"Traffic, the police and the other autopiloted drivers keep the old 2.5/9 rad/s and the full lock, so their path following is untouched."* `[READ DEVLOG.md:74035-74036]`
  - `core/vehicle.gd:2694-2695` defines `_player_steers()` as `return driver_id != 0 and not autopilot` `[READ core/vehicle.gd:2694-2695]`.
  - Player **Self-Drive** (`N` key, `core/self_drive.gd:1-4`) and scripted `auto_drive` harnesses (`core/player.gd:908-940`) run inside `player.gd` while `vehicle.driver_id == peer_id` and **`vehicle.autopilot == false`** `[READ core/self_drive.gd:1-15]`, `[READ core/player.gd:901-940]`.
  - Because `driver_id != 0 and not autopilot` is `true`, Self-Drive's pure-pursuit controller (tuned for full `max_steer` and `2.5..9.0 rad/s` response, and sending continuous frame-to-frame `steer` deltas below `key_jump` or step changes above `key_jump`) is unexpectedly capped to `40%` lock and `0.45 rad/s` above `8 m/s`, causing wide understeer on highway ramps, lane passes, and `NOW.md:215` item `648` (`drivenet`) `[MODELED]`.
- **Minimal Fix (`core/vehicle.gd`, `core/player.gd`):** Track `computer_steers` (or check the local driver's `self_drive != null or auto_drive != null`) so computer path-followers keep `AI_STEERING` and full `max_steer`.

```diff
--- a/core/vehicle.gd
+++ b/core/vehicle.gd
@@ -243,6 +243,7 @@
 var _last_steer := 0.0
 var stick_speed := 0.0
+var assist_steer := false # [NEW] true while SelfDrive or auto_drive holds the player's wheel
 var _steer_own: Dictionary = {}
@@ -2692,7 +2693,7 @@
 ## A player is at the wheel (item 628's feel is theirs; traffic and the police steer as before).
 func _player_steers() -> bool:
-	return driver_id != 0 and not autopilot
+	return driver_id != 0 and not autopilot and not assist_steer
```

### R14-4 (P2, `shown`): `"key_jump"` ignores per-vehicle `_steer_own`, `stick_speed` leaks across driver transitions, and remote observers still lerp `steering` at fixed `2.5 rad/s`
- **Evidence:**
  - `DEVLOG.md:74034` states: *"A vehicle file's own `'steering'` dictionary replaces any of those keys for one machine (a heavy truck, a nippy coupe)."* `[READ DEVLOG.md:74034-74035]`
  - `core/vehicle.gd:2681` reads `float(Controls.steering.get("key_jump", 0.4))` directly instead of `Controls.steer_num("key_jump", _steer_own)` `[READ core/vehicle.gd:2681]`, `[READ core/controls.gd:509-513]`, silently ignoring `"key_jump"` in a vehicle JSON's `"steering"` block.
  - Neither `clear_driver()` nor `request_enter()` resets `_last_steer = 0.0` or `stick_speed = 0.0`, so taking over an active traffic car mid-turn inherits a residual deltaspike `[READ core/vehicle.gd:2679-2683, 2965-2980]`.
  - On non-predicting peers (`core/vehicle.gd:3296`), `steering = move_toward(steering, steer_seen / 8.0 * max_steer, delta * 2.5)` still uses hardcoded `2.5 rad/s` and `1/8` (`0.0625 rad` at `max_steer = 0.5`) quantization steps `[READ core/vehicle.gd:542, 3296]`.
- **Minimal Fix (`core/vehicle.gd`):** Read `"key_jump"` via `Controls.steer_num("key_jump", _steer_own)` and zero `_last_steer` / `stick_speed` on driver change.

```diff
--- a/core/vehicle.gd
+++ b/core/vehicle.gd
@@ -2678,7 +2678,7 @@
 func _steer_rate(delta: float) -> float:
 	var moved := absf(in_steer - _last_steer)
 	_last_steer = in_steer
-	var jump := float(Controls.steering.get("key_jump", 0.4))
+	var jump := Controls.steer_num("key_jump", _steer_own)
 	var now := 0.0 if moved > jump or delta <= 0.0 else moved / delta
```

## What Was Not Checked
- Subjective steering feel on physical Xbox/DualSense thumbsticks across `sedan.json`, `muscle.json`, and `semi.json` in a windowed 60/120 Hz session `[UNCHECKED]`.
- `godot --headless -- --host --steer-feel` and `--drivenet` execution after lowering `fast_rate_max` to `0.75` and adding the 4-frame stick throw `[UNCHECKED]`.
