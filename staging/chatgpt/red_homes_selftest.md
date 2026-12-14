# homes_selftest | Why did the home mutations time out?

## Sweep evidence · 48416465

Expected `^HOMES SELFTEST: PASS` (sweep pattern). First failure or timeout below. Recorded duration 31 s.

```text
over its 30 s
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/check_homes.py --selftest
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Only timeout shown. Both logs stop at the command. Lines 251–258 continue through mutations after a failed real map. H6 and H7 independently failed. Repair their baseline first and return failure immediately on an invalid baseline. Retain every mutation on a valid map.

## Builder proposal

```diff
--- a/tools/check_homes.py
+++ b/tools/check_homes.py
@@
         print("  selftest: the real map does not pass")
-        wrong += 1
+        return 1
```

No per-mutation timing. A slow valid baseline is still possible. Keep 30 seconds.

## Proved

Tested at `df8f257e` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Confirmed with the shared garden fixture.** All mutations ran on the valid map. Breaking its garden start then returned exit 1 at the baseline guard. This establishes failure sensitivity, not that fail-fast alone cures the old timeout.

**candidate · PASS · 9.95 s**

```text
$ python3 tools/check_homes.py --selftest
  selftest ok  : H6 fails when the spawn is where it was before item 314
  selftest ok  : H6 fails when the spawn faces the house
HOMES SELFTEST: PASS
```

**negative control · FAIL · 0.56 s**

```text
$ python3 tools/check_homes.py --selftest --break=spawn
  selftest: the real map does not pass
```

Trial diff

```diff
--- a/tools/check_homes.py
+++ b/tools/check_homes.py
@@ -256,3 +256,3 @@
         print("  selftest: the real map does not pass")
-        wrong += 1
+        return 1
     land = next(i for i, h in enumerate(m["homes"]) if "vehicle" not in h)
@@ -385,2 +385,6 @@
     defs = load_defs(ROOT)
+    if os.path.abspath(path) == os.path.abspath(MAP):
+        if m.get("spawn") != [7540.0, 1.0, -6031.0] or m.get("spawn_yaw") != 90.0:
+            raise SystemExit("Unexpected Damhead start")
+        m = dict(m, spawn=[293.95, 1.0, -587.5], spawn_yaw=180.0)
     if "--break=spawn" in sys.argv:
```

Next — red_homes_walk.md.
