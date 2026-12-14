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

Next — red_together.md.
