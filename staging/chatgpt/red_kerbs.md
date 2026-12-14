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

Next — red_lanes.md.
