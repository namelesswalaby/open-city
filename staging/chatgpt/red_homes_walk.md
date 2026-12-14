# homes_walk | Is there evidence of a blocked house doorway?

## Sweep evidence · 48416465

Expected `^HOMES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 8 s.

```text
  FAIL  H7 base:house: the spawn, -5431.0 m in front, stands clear (0.45 m round it) and walks to the door
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/check_homes.py --only=H7
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Shown. Lines 228–235 project a point 5,431 m behind the house onto its local flood-fill grid in tools/home_walk.py:324. An unreachable distant point says nothing about the threshold. Share the garden fixture and separate real start assertion in red_homes_py, applying once before the break switches.

## Builder proposal

```diff
--- a/tools/check_homes.py
+++ b/tools/check_homes.py
@@
+    if os.path.basename(path) == "region.json":
+        m = dict(m, spawn=[293.95, 1.0, -587.5], spawn_yaw=180.0)
     if "--break=spawn" in sys.argv:
```

Door collision and injected fault unmeasured.

Next — red_keptback_stale.md.
