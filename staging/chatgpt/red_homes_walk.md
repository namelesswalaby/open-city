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

## Proved

Tested at `eaf8f664` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Confirmed.** The common fixture from homes_py passes the isolated H7 walk. The injected doorway obstruction still fails it. Apply the shared fixture once.

**candidate · PASS · 0.57 s**

```text
$ python3 tools/check_homes.py --only=H7
HOMES: PASS (mods/base/maps/region.json)
```

**negative control · FAIL · 0.54 s**

```text
$ python3 tools/check_homes.py --only=H7 --break=doorway
  FAIL  H7 base:house: every room (16) is walked to from the front door, 0.9 m wide for a carried body: not ['Bedroom1']
HOMES: FAIL (1 of 8) (mods/base/maps/region.json)
```

Trial diff

```diff
--- a/tools/check_homes.py
+++ b/tools/check_homes.py
@@ -385,2 +385,6 @@
     defs = load_defs(ROOT)
+    if os.path.abspath(path) == os.path.abspath(MAP):
+        if m.get("spawn") != [7540.0, 1.0, -6031.0] or m.get("spawn_yaw") != 90.0:
+            raise SystemExit("Unexpected Damhead start")
+        m = dict(m, spawn=[293.95, 1.0, -587.5], spawn_yaw=180.0)
     if "--break=spawn" in sys.argv:
```

Next — red_keptback_stale.md.
