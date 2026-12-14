# kerbs | Why do two squares allocate an extra body?

## Sweep evidence · 48416465

Expected `^KERBS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 35 s.

```text
KERBS FAIL: the bodies a square with a kerbed way costs: 87 squares, 109 bodies in all without kerb shapes and 128 with them (at most 4 and 4 in one square), 2 squares cost a body more (first: (72, 51), 1 bodies without, 2 with); 17 squares whose ways had no body got one for their kerbs (allowed: core/ways.gd _finish_kerbs); 3926 kerb shapes in all (counted in 2.8 s)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=25087 --host --kerbs --map=base:region
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for core/ways.gd.

## Diagnosis

17 formerly empty squares are allowed. Two already had bodies, first (72,51). core/ways.gd:1986–2002 reuses WayThings, lamp or deck before creating a body. tools/kerbs.gd:326–335 counts a larger set. Trace the actual children before choosing a compatible static parent.

## Builder proposal

```diff
--- a/core/ways.gd
+++ b/core/ways.gd
@@
         if body == null:
+            print("KERB new body beside ", root.get_children().map(func(n): return n.name))
             body = StaticBody3D.new()
             body.name = "WayThings"
```

Diagnostic only. Collision masks and transforms of existing bodies unmeasured.

## Proved

Tested at `a3ab116a` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Body names expose candidates for reuse. Select a static body only if its transform, masks and lifetime match the kerbs. Do not relax the zero-extra-body rule.

**candidate · FAIL · 33.19 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --kerbs --map=base:region
KERB new body beside [&"Ways", &"WaysPatterned"]
KERB new body beside [&"Ways", &"WaysPatterned"]
KERB new body beside [&"Ways", &"WaysPatterned"]
KERB new body beside [&"Ways", &"WaysPatterned"]
KERBS FAIL: the bodies a square with a kerbed way costs: 87 squares, 109 bodies in all without kerb shapes and 128 with them (at most 4 and 4 in one square), 2 squares cost a body more (first: (72, 51), 1 bodies without, 2 with); 17 squares whose ways had no body got one for their kerbs (allowed: core/ways.gd _finish_kerbs); 3926 kerb shapes in all (counted in 2.8 s)
KERB new body beside [&"Ground", &"Ways"]
KERBS: FAIL (1)
```

**negative control · FAIL · 32.88 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --kerbs --map=base:region --kerbs-none
KERBS FAIL: the bodies a square with a kerbed way costs: 87 squares, 109 bodies in all without kerb shapes and 128 with them (at most 4 and 4 in one square), 2 squares cost a body more (first: (72, 51), 1 bodies without, 2 with); 17 squares whose ways had no body got one for their kerbs (allowed: core/ways.gd _finish_kerbs); 3926 kerb shapes in all (counted in 2.7 s)
KERBS FAIL: a car at 20 m/s, 30 degrees to the kerb, rides up and over onto the pavement: its middle over the middle of the pavement true, standing -0.03 m higher than on the road (a 0.15 m kerb; 0.09 wanted), 96% of its speed kept (60% wanted)
KERBS FAIL: a car at 10 m/s, 45 degrees to the kerb, gets over it onto the pavement (item 80): its middle over the middle of the pavement true, standing -0.02 m higher than on the road (0.09 wanted), 95% of its speed kept
KERBS FAIL: a car at 5 m/s, 8 degrees to the kerb, is turned away by it: it ends 8.0 degrees towards the kerb (1 or less wanted: along it or away), its middle 5.11 m from the road's middle at most (the pavement begins at 4.30), 20.0 m driven
KERBS: FAIL (4)
```

Trial diff

```diff
--- a/core/ways.gd
+++ b/core/ways.gd
@@ -1999,2 +1999,3 @@
         if body == null:
+            print("KERB new body beside ", root.get_children().map(func(n): return n.name))
             body = StaticBody3D.new()
```

Next — red_lanes.md.
