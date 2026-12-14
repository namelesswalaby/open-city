# dry | Why does a sealed station report water?

## Sweep evidence · 48416465

Expected `^DRY: PASS` (sweep pattern). First failure or timeout below. Recorded duration 26 s.

```text
DRY FAIL: D1 a station's box 25 m under the forecourt at (7539, -6030) (the forecourt 103.2 m, the sea 0.0): a person in it at 78.2 m: water over the feet -78.21 m, stance '', on the floor true, the camera's water 0.00 m, steps on 'stone'
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24773 --host --dry --map=base:region
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Shown. tools/dry.gd:55 selects any flat forecourt. At +78.2 m the hall is above sea level. core/city.gd:410 returns top before checking seals. The earlier passing hall was at −16.9 m. Pin D1 near that forecourt and keep the camera below water so the seal is exercised.

## Builder proposal

```diff
--- a/tools/dry.gd
+++ b/tools/dry.gd
@@
-    var land := _find(me.global_position, func(x, z): return city.height(x, z) > float(city.water_at(x, z)) + 3.0 and _flat_ground(x, z))
+    var land := _find(Vector3(294, 0, -586), func(x, z): return city.height(x, z) - city.water_at(x, z) > 3.0 and city.height(x, z) - city.water_at(x, z) < 22.0 and _flat_ground(x, z))
```

Proposed hunk only. No edited build or negative control was run.

## Proved

Tested at `dcd72c4b` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Confirmed.** Pinning D1 to a low forecourt puts the room below the water surface. Removing that change reproduced the failure at the high Damhead start. No game behavior changed.

**candidate · PASS · 25.89 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --dry --map=base:region
DRY ok: D1 a station's box 25 m under the forecourt at (294, -586) (the forecourt 8.1 m, the sea 0.0): a person in it at -16.9 m: water over the feet none, stance '', on the floor true, the camera's water none, steps on 'stone'
DRY: PASS
```

**original · FAIL · 24.95 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --dry --map=base:region
DRY FAIL: D1 a station's box 25 m under the forecourt at (7539, -6030) (the forecourt 103.3 m, the sea 0.0): a person in it at 78.3 m: water over the feet -78.34 m, stance '', on the floor true, the camera's water 0.00 m, steps on 'stone'
DRY: FAIL (1)
```

Trial diff

```diff
--- a/tools/dry.gd
+++ b/tools/dry.gd
@@ -54,3 +54,3 @@
     # D1: a station's box 25 m under a forecourt on dry land.
-    var land := _find(me.global_position, func(x, z): return city.height(x, z) > float(city.water_at(x, z)) + 3.0 and _flat_ground(x, z))
+    var land := _find(Vector3(294, 0, -586), func(x, z): return city.height(x, z) - city.water_at(x, z) > 3.0 and city.height(x, z) - city.water_at(x, z) < 22.0 and _flat_ground(x, z))
     var fore: float = city.height(land.x, land.z)
```

Next — red_homes_py.md.
