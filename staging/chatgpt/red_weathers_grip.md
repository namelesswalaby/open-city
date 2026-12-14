# weathers_grip | Is the supposed outdoor control above ground?

## Sweep evidence · 48416465

Expected `^WEATHERS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 82 s.

```text
WEATHERS R4 Weather.open_at() in the metro's box 0.0 ((-271.9, 1.5, 94.4)), on the land straight above it 0.0 FAILED
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sweep.py run 4841646 --only=weathers_grip --no-rerun
```

Last earlier green sweep d0ed0867, first red f79cf0db.

Changes to tools/weathers_grip.gd in that interval — none.

Regional map or weather source changes in range include c765d624.

## Diagnosis

tools/weathers_grip.gd:265–270 uses the tunnel roof plus two metres. core/weather.gd:382–400 also checks overhead solids. A point outside the bore can still be beneath terrain or a building. Trial the same x,z above terrain as well as the roof, retaining both assertions.

## Builder proposal

```diff
--- a/tools/weathers_grip.gd
+++ b/tools/weathers_grip.gd
@@
-    var top := Vector3(p.x, mid.y + float(u[4]) + 2.0, p.z)
+    var top := Vector3(p.x, maxf(city.height(p.x, p.z), mid.y + float(u[4])) + 2.0, p.z)
```

Likely fixture issue. Actual overhead collider and terrain elevation unmeasured. A building at this position requires an independently known open segment.

Next — red_farlights.md.
