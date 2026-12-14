# homes_py | Why does H6 reject the garden?

## Sweep evidence · 48416465

Expected `^HOMES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 8 s.

```text
  FAIL  H6 the spawn is in cottage_spawn's garden, beside its path, in front of its door, facing the street: ["the spawn is at (7240.6, -5431.0) from cottage_spawn's door, not 3.3 to 9 m beside its path, 8 to 16 m in front", 'spawn_yaw 90 faces the house, not the street']
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/check_homes.py
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Shown. Lines 196–216 test the Damhead start against cottage_spawn. Preserve an independent inn location check before injecting the former garden start and yaw from 7f5d1f08^ for H6 and H7. Keep both mutation switches.

## Builder proposal

```diff
--- a/tools/check_homes.py
+++ b/tools/check_homes.py
@@
+    if os.path.basename(path) == "region.json":
+        if abs(m["spawn"][0]-7540)>2 or abs(m["spawn"][2]+6031)>2:
+            raise SystemExit("Unexpected Damhead start")
+    if os.path.basename(path) == "region.json":
+        m = dict(m, spawn=[293.95, 1.0, -587.5], spawn_yaw=180.0)
     if "--break=spawn" in sys.argv:
```

Two-metre tolerance is provisional. Actual inn clearance unmeasured.

Next — red_homes_selftest.md.
