# `shootout`

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `6a9001897`.*

## The question

Why does `shootout` remain red (40 h red in `STATUS.md`), and what causes its Part A failures (loose parts cap exceeded and too few vehicles wrecked) and Part S intermittent failure?

## Still red?

**Yes — red at `6a9001897`** (`2m17s` on Apple Silicon Mac, headless Godot 4.7.2):
```text
SHOOTOUT A blasts 12; loose parts seen 117, at most 29 at once, the oldest 7.8 s; police { "wrecks_cleared": 1, "wrecks_faded": 0, "parts_cleared": 96, "strays_capped": 0 }
SHOOTOUT FAIL the shootout is heavy: 12 blasts, 2 vehicles wrecked (most 2 at once, 1 cleared)
SHOOTOUT ok   parts were blown off (117)
SHOOTOUT FAIL loose parts go sooner in a fight: the oldest 7.8 s (<= 9.5), at most 29 at once (<= 24)
SHOOTOUT S 12 strays made; most after a second 8; units sent in 10 s 1; strays counted 8
SHOOTOUT ok   strays are capped: 12 made, at most 8 stay (<= 8)
SHOOTOUT ok   strays who can fight count towards the headcount: 1 units sent with them standing by (3 without)
SHOOTOUT: FAIL (2)
```
*(Note: `staging/claude_ag/claims.md:31-32` marked `shootout` `alone` in Iteration 691 without proving it green; line `81` later saw timing failures on a busy PC plus the Part S count failure `2 units sent with them standing by (3 without)`. In this quiet Mac run, timing passed easily at `median 4.65 ms < 10.0` and Part S passed with `strays counted 8`, while **two Part A verdicts failed**.)*

## Expected and actual

- **Expected**: `SHOOTOUT: PASS` (at least 3 vehicles wrecked in Part A, at most `parts_most = 24` loose parts at once, and `<= 1` unit sent with strays standing by in Part S).
- **Actual** (at `6a9001897`):
  ```text
  SHOOTOUT FAIL the shootout is heavy: 12 blasts, 2 vehicles wrecked (most 2 at once, 1 cleared)
  SHOOTOUT FAIL loose parts go sooner in a fight: the oldest 7.8 s (<= 9.5), at most 29 at once (<= 24)
  SHOOTOUT: FAIL (2)
  ```

## Where it broke

- `tools/shootout.gd` last changed at `8d76bd928` (Windows 264, 12 Dec) and `0ac08d7fa` (Iteration 635, 11 Dec, item 488).
- `mods/base/scripts/police.gd` and `mods/base/police/response.json` changed at `efd772bfd` (Windows 489, 18 Dec: faster police chase speeds up to `26 m/s` at 3 stars), `2e0476057` (Windows 490), and `63400fb04` (Windows 503).
- Note that `at most 28 at once (<= 24)` was already seen in `staging/chatgpt/red_shootout.md:62` at `7ce362f9`, so Bug 1 pre-dates Windows 489, while Bug 2 (`2 vehicles wrecked`) is worsened by faster police vans closing inside `14.0 m` (`dismount_at = 14`).

## The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --shootout --shootout-steps=10
```
Takes ~137 s on Apple Silicon Mac.

## The cause

### 1. Loose parts transiently exceed `parts_most = 24` (**shown**)

- `mods/base/scripts/police.gd:1598-1601` runs `_clear_parts()` only once every **`0.5 s`** in `_process()`.
- During Part A, `tools/shootout.gd:114` triggers `_blast()` every 2.0 s, and wrecked police vans also **burn for `6.0 s` and burst (`vehicle_exploded`)** asynchronously (`core/vehicle.gd:1450, 1561`), adding 5–12 new `"debris"` nodes (`core/figure.gd:915, 1004`) at an arbitrary time between `_parts_tick` cycles.
- When `tools/shootout.gd:119-121` samples `get_tree().get_nodes_in_group("debris").size()` at `t == 3`, a burst that happened `< 0.5 s` earlier leaves **`29` debris pieces** (ChatGPT measured `28`) sitting in the group before the next `_parts_tick` trims them back to `24` (note the 5 s snapshots: `15 s: parts 24`, `25 s: parts 24`, `30 s: parts 24`, `parts_cleared: 96`).
- In addition, `tools/shootout.gd:119` counts all nodes in group `"debris"` without skipping `is_queued_for_deletion()` (unlike `police.gd:1698`), so parts already queued for deletion on the same frame are still counted.

### 2. Only 2 vehicles wrecked out of 12 blasts (**shown**)

- At wanted level 3, police arrive in `base:police_van` (`mods/base/police/response.json:9`, `health = 600` in `mods/base/vehicles/police_van.json:9`).
- `tools/shootout.gd:151` blasts with `main.combat.explode(car.global_position + Vector3.UP * 0.5, {}, 1, "")`, which defaults to `grenade_launcher.json:3` (`radius = 7`, `damage = 260`), requiring **3 blasts** to wreck one 600-health police van.
- Look at `tools/shootout.gd:150`:
  ```gdscript
  if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(me.global_position) > 14.0 and car.global_position.distance_to(me.global_position) < 90.0:
  ```
  Police vans dismount at **`dismount_at = 14 m`** (`mods/base/police/response.json:26`). Once a van stops at `<= 14.0 m` (which happens faster since Windows 489 raised 3-star chase speed to `26 m/s`), `_blast()` **ignores the van completely** and falls back to blasting officers on foot (`tools/shootout.gd:153-157`). In this run, 5 units arrived and 12 blasts fired, yet only 2 vans were still `> 14.0 m` long enough to take 3 blasts and wreck.

### 3. Intermittent Part S failure: `2 units sent with them standing by` (**likely** — not reproduced in this run)

- At wanted level 3 (`response.json:9`), `want = 3` units and `crew = 4`. `mods/base/scripts/police.gd:1010` counts able strays by **integer division**: `have += free_n / 4`.
- With `strays_most = 8`, `8 / 4 = 2` -> 1 unit sent (`sent_now <= 1`, PASS). If **even 1** of the 8 remaining strays spawned across the street at `-look * 45.0 + side * (i - 6) * 1.5` (`tools/shootout.gd:212-214`) becomes not `_able()` (`police.gd:853`: knocked down by passing traffic, killed, or seated/frozen — ChatGPT logged `most after a second 8; strays counted 6`), `free_n / 4` drops from `2` to `1` (`6 / 4 = 1`), so police send `2` units instead of `1` and Part S fails.

## A fix (diff, not applied)

1. In `mods/base/scripts/police.gd`, also run `_clear_parts()` immediately on `explosion` and `vehicle_exploded` hooks so `"debris"` never exceeds `parts_most` between `0.5 s` ticks (respecting `--police-break=parts`), and in `tools/shootout.gd:119` skip `is_queued_for_deletion()` nodes (matching `police.gd:1698`).
2. In `tools/shootout.gd:150`, lower `_blast()`'s minimum vehicle distance from `14.0` to `8.0` (outside the `7.0 m` blast radius, while still hitting police vans stopped at `dismount_at = 14.0 m`).
3. In `tools/shootout.gd:214`, spawn Part S strays with `"sits": 0.0` so a stray cannot spontaneously sit (`freeze = true`) and drop `_able()` below `8`.

```diff
--- a/mods/base/scripts/police.gd
+++ b/mods/base/scripts/police.gd
@@ -259,6 +259,8 @@ func _ready() -> void:
 		if who != null and who.has_meta("police_unit"):
 			stats["shots"] += 1)
 	Hooks.on("crowd_called", _called)
+	Hooks.on("explosion", func(_info): _clear_parts())
+	Hooks.on("vehicle_exploded", func(_info): _clear_parts())
 	Net.shared_changed.connect(_on_shared)
 
 
--- a/tools/shootout.gd
+++ b/tools/shootout.gd
@@ -116,7 +116,7 @@ func _part_a() -> void:
 		for t in 4:
 			await _wait(0.25)
 			var now := Time.get_ticks_msec() / 1000.0
-			var pieces := get_tree().get_nodes_in_group("debris")
+			var pieces := get_tree().get_nodes_in_group("debris").filter(func(p): return is_instance_valid(p) and not p.is_queued_for_deletion())
 			if t == 3:
 				part_most = maxi(part_most, pieces.size())      # (a second after a blast: the cap is kept each half second)
 			for piece in pieces:
@@ -147,7 +147,7 @@ func _part_a() -> void:
 func _blast() -> bool:
 	for u in cops.units:
 		var car = u["node"]
-		if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(me.global_position) > 14.0 and car.global_position.distance_to(me.global_position) < 90.0:
+		if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(me.global_position) > 8.0 and car.global_position.distance_to(me.global_position) < 90.0:
 			main.combat.explode(car.global_position + Vector3.UP * 0.5, {}, 1, "")
 			return true
 	for u in cops.units:                   # (no vehicle to hand: a blast among the officers on foot)
@@ -211,7 +211,7 @@ func _part_s() -> void:
 	var made: Array = []
 	for i in 12:
 		var at: Vector3 = main.ground(me.global_position - look * 45.0 + side * (i - 6) * 1.5 + Vector3.UP * 0.5)
-		var o: Node = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), at), "transient": true})
+		var o: Node = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), at), "transient": true, "sits": 0.0})
 		if o != null:
 			o.set_meta("police_unit", true)
 			made.append(o)
```

## What you did not check

- Did not apply the diff or run the made faults (`--police-break=dead`, `--lagrec-break=top`, `--police-break=parts`, `--police-break=wrecks`, `--police-break=pileup`).
- Did not reproduce Part S's `strays counted 6` directly in this run (`strays counted 8` passed); if passing traffic cars still hit Part S strays after `"sits": 0.0`, temporarily setting `base:traffic` to `0` during `_part_s()` (as `tools/walkabout.gd:168` does) would also keep Part S strays on their feet.
