# `flybys`

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `c526289a0`.*

## The question

Why does `flybys` fail F2 (`on leaving the door the next is at least 8 s off (5.00 s)`) on `base:region` (3 days red in `STATUS.md`)?

## Still red?

**Yes — red at `c526289a0`** (`1m43s` on Apple Silicon Mac, headless Godot 4.7.2):
```text
FLYBYS ok: the timer is held indoors (5.0 s before 3 s inside, 5.00 s after)
FLYBYS FAIL: on leaving the door the next is at least 8 s off (5.00 s)
FLYBYS ok: the timer is kept with the world ({ "due": 123.0 } read back as 123.0)
FLYBYS ok: the world's file carries it ("flybys" { "due": 123.0 })
FLYBYS ok: two in the air (2 begun, 2 dressed) cost 0.124 ms a frame of their own
FLYBYS ok: the weather and the hold are asked for 2.0 times a second (at most 3)
FLYBYS: FAIL (1)
```

## Expected and actual

- **Expected**: `FLYBYS: PASS`, with `on leaving the door the next is at least 8 s off` showing `> 7.5 s` (~`7.97 s`, raised to `AFTER_DOOR = 8.0`).
- **Actual** (at `c526289a0`):
  ```text
  FLYBYS FAIL: on leaving the door the next is at least 8 s off (5.00 s)
  FLYBYS: FAIL (1)
  ```

## Where it broke

- `flybys` has been red 3 days in `STATUS.md` — matching when `mods/base/maps/region.json`'s `"spawn"` moved back to the Circle at `[-200.0, 1.0, -559.0]` (`629d9a15`, 14 Dec, noted in `staging/claude_ag/claims.md:52, 56`).
- `core/flybys.gd` and `tools/flybys.gd` last changed in `8a732332b` (Iteration 679, 14 Dec, item 498), which already invalidates its `0.5 s` cache immediately when `hold_test` changes (`core/flybys.gd:99`).

## The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --map=base:region --flybys
```
Takes ~103 s on Apple Silicon Mac.

## The cause (**shown**)

The player at `mods/base/maps/region.json`'s spawn (`[-200.0, 1.0, -559.0]`, square `(-2, -6)`) is **permanently inside a `"no-fly"` zone**, so clearing `fb.hold_test = ""` never leaves the held state:

1. In `mods/base/maps/region.json`'s `grid`, square **`(-3, -6)`** (centre `(-300, -600)`, immediately west of spawn `(-200, -559)`) is **`base:towers`**.
2. `mods/base/traffic/air.json:27-32` marks `base:towers` as a `"no_fly"` block with `"margin": 120`.
3. `core/pilot.gd:216-228` (`zone_top`) computes `m = margin + cs * 0.5 = 120 + 50 = 170 m`. Spawn `(-200, -559)` is `|dx| = 100 m <= 170 m` and `|dz| = 41 m <= 170 m` from `(-300, -600)`, so `Pilot.zone_top(main.city, -200.0, -559.0)` is `> -INF`.
4. Therefore, in `core/flybys.gd:72-88`, when `tools/flybys.gd:257` clears `fb.hold_test = ""`, `held_why()` still returns `"no-fly"` at line `87`:
   ```gdscript
   if main.city != null and Pilot.zone_top(main.city, p.global_position.x, p.global_position.z) > -INF:
       return "no-fly"
   ```
5. Because `why != ""`, `core/flybys.gd:111-118` stays in the held branch (`_was_held = true`) and **never executes `due = maxf(due, AFTER_DOOR)` (`8.0`)**, leaving `fb.due` frozen at `5.00 s`.

This is a **test placement bug in `tools/flybys.gd:_timer()`**, not a bug in `core/flybys.gd`: standing beside `base:towers` is supposed to hold flybys by design (`air.json:32`), so `_timer()` cannot test stepping out of an indoor doorway into open sky while standing inside a no-fly square.

## A fix (diff, not applied)

In `tools/flybys.gd:_timer()`, move the player to an open-sky country point outside all no-fly zones (reusing the open country point `(3105.0, ..., 2105.0)` from `_wings()` at line 90) for the door-exit check, then restore the player's position. `core/flybys.gd` and every threshold and `--flybys-break` fault stay untouched.

```diff
--- a/tools/flybys.gd
+++ b/tools/flybys.gd
@@ -249,8 +249,13 @@ func _boxes_at(q: Vector3) -> Array:
 # --- F2 ---
 
 func _timer() -> void:
+	var me: Node3D = main.local_player()
+	var was_at: Vector3 = me.global_position
+	# Stand under open sky outside every no-fly square (region.json's spawn is beside base:towers).
+	var open_spot := Vector3(3105.0, city.height(3105.0, 2105.0) + 1.0, 2105.0)
+	me.global_position = open_spot
 	fb.break_mode = brk
 	fb.due = 5.0
 	fb.hold_test = "indoors"
@@ -269,6 +274,7 @@ func _timer() -> void:
 	main._keep_world(d)
 	_check("the world's file carries it (\"flybys\" %s)" % str(d.get("flybys")), d.get("flybys") is Dictionary)
 	fb.due = 1.0e9
+	me.global_position = was_at
 
 
 # --- F4: the weather is asked for at most three times a second ---
```

## What you did not check

- Did not verify whether `(3105.0, 2105.0)` on `base:region` has `Weather.open_at(...) >= 0.5` and `Pilot.zone_top(...) == -INF` at runtime (no buildings/bridges/towers there; `_wings()` at line 90 already assumes it is open country — a builder should verify once with `--flybys` and `--flybys-break=timer` / `--flybys-break=nokeep` / `--flybys-break=spawn`).
