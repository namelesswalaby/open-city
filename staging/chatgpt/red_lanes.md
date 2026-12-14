# lanes | What is the largest obstruction?

## Sweep evidence · 48416465

Expected `^LANES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 500 s.

```text
LANES: FAIL (228 things in lanes over 8985 squares; biggest: Street of base:estate at square (17, -26) at (1686, -2599); and 138 at a lane's edge, 2 low over)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24707 --host --lanes --map=base:region
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for tools/lanes.gd.

## Diagnosis

Shown. tools/lanes.gd:414 groups point failures. Street at (17,−26) rises 25 cm into a lane for 60 samples. The next bungalow street shows the same height. Suspect shared street geometry. Log the worst group before changing a shared mesh or its alignment.

## Builder proposal

```diff
--- a/tools/lanes.gd
+++ b/tools/lanes.gd
@@
+        print("LANES worst group ", real.front())
```

Diagnostic before line 414. Mesh face and physical collision ownership unresolved. Preserve all lane and overhead gates.

## Proved

Tested at `27795503` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Inconclusive.** The candidate hit the time limit. The diagnostic dump preserves the obstruction gate. A 0.25 m street lip over a lane should be checked against the actual street profile and the top hit, not excluded by the Street label. A whole-map pass previously took 500 seconds.

**candidate · TIMEOUT · 299.11 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --lanes --map=base:region
         [2] _build_step (res://core/city.gd:1936)
         [3] _load (res://core/city.gd:1890)
         [4] run (res://tools/lanes.gd:125)
```

**negative control · TIMEOUT · 299.1 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --lanes --map=base:region --lanes-fault
         [2] _build_step (res://core/city.gd:1936)
         [3] _load (res://core/city.gd:1890)
         [4] run (res://tools/lanes.gd:125)
```

Trial diff

```diff
--- a/tools/lanes.gd
+++ b/tools/lanes.gd
@@ -413,2 +413,3 @@
     else:
+        print("LANES worst group ", real.front())
         print("LANES: FAIL (%d things in lanes over %d squares; biggest: %s of %s at (%.0f, %.0f); and %d at a lane's edge, %d low over)" % [real.size(), stats["squares"], real[0]["thing"], real[0]["block"], real[0]["mid"].x, real[0]["mid"].y, edge.size(), low.size()])
```

Next — red_landsolid.md.
