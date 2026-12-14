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

Next — red_landsolid.md.
