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

Next — red_homes_walk.md.
