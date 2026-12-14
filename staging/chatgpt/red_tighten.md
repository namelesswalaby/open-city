# tighten | What is producing the twenty pavement faults?

## Sweep evidence · 48416465

Expected `^TIGHTEN: PASS` (sweep pattern). First failure or timeout below. Recorded duration 102 s.

```text
TIGHTEN: FAIL (20) pavement 20, water 0, rail 0, junction counts 0
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24815 --host --tighten --map=base:region
```

Last earlier green sweep f79cf0db, first red 7e6dd5e1.

Changes to core/ways.gd in that interval — 7eca27bf.

## Diagnosis

tools/tighten.gd:1056 identifies paint past the mouth. First clusters near (1718,92) and (1718,96) affect both east_west slips. core/ways.gd:1406–1412 and 1466–1470 allow lane markings to use the uncut span. Likely contributor. Trial keeping only the unbroken outer shoulder exception.

## Builder proposal

```diff
--- a/core/ways.gd
+++ b/core/ways.gd
@@
-        var inside: bool = paint.get("at") in ["lanes", "inner"]
@@
-            var start := inner0 if inside or (side != 0.0 and side == edge0) else m0
-            var finish := inner1 if inside or (side != 0.0 and side == edge1) else m1
+            var start := inner0 if side != 0.0 and side == edge0 else m0
+            var finish := inner1 if side != 0.0 and side == edge1 else m1
```

Unverified. Check for unwanted gaps on continuous slip approaches. Remove the inside local only if unused.

## Proved

Tested at `76bf912a` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. The clipping change cannot alone establish every slip is covered. Use the residual pavement coordinates to distinguish a missing mouth span from an incorrectly selected line class.

**candidate · FAIL · 98.89 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --tighten --map=base:region
TIGHTEN fault pavement/line at (-6350, -6847) [country:rough]: way mill_town_bridge; way mill_town_street_ew; 1 samples (2 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (-6253, -6950) [country:rough]: way mill_town_link; way mill_town_street_ns; 1 samples (2 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (-6350, -6847) [country:rough]: way mill_town_street_ew; way mill_town_bridge; 1 samples (2 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (-6253, -6950) [country:rough]: way mill_town_street_ns; way mill_town_link; 1 samples (2 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN: FAIL (6) pavement 6, water 0, rail 0, junction counts 0
```

**original · FAIL · 98.56 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --tighten --map=base:region
TIGHTEN fault pavement/line at (1718, 92) [country:rough]: way east_west; way ring_to_east_west_4; 24 samples (48 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (1718, 96) [country:rough]: way east_west; way east_west_to_ring_4; 23 samples (46 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (2176, 78) [country:rough]: way east_west; way ring_to_east_west_3; 4 samples (8 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (2188, 73) [country:rough]: way east_west; way ring_to_east_west_3; 5 samples (10 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (2272, -2501) [country:rough]: way ring; way ring_to_lake_road_2; 23 samples (46 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN fault pavement/line at (2276, -2503) [country:rough]: way ring; way lake_road_to_ring_1; 23 samples (46 m); whose: Mac (core/ways.gd: a lane or centre line runs on past its arm's mouth, J5)
TIGHTEN: FAIL (20) pavement 20, water 0, rail 0, junction counts 0
```

Trial diff

```diff
--- a/core/ways.gd
+++ b/core/ways.gd
@@ -1465,7 +1465,6 @@
         var at_n := 0
-        var inside: bool = paint.get("at") in ["lanes", "inner"]
         for c: float in paint_lines(p, paint):
             var side := signf(c) if paint.get("at") == "outer" else 0.0
-            var start := inner0 if inside or (side != 0.0 and side == edge0) else m0
-            var finish := inner1 if inside or (side != 0.0 and side == edge1) else m1
+            var start := inner0 if (side != 0.0 and side == edge0) else m0
+            var finish := inner1 if (side != 0.0 and side == edge1) else m1
             at_n += 1
```

Next — red_together.md.
