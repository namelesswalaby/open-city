# firsthints | Should full health show with free hands?

## Sweep evidence · 48416465

Expected `^FIRST_HINTS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 43 s.

```text
FIRST_HINTS FAIL: health: full health, free hands, the bar is on the HUD at every text size (small: seen false, on the screen false, reads '100'; normal: seen false, on the screen false, reads '100'; large: seen false, on the screen true, reads '100'; larger: seen false, on the screen true, reads '100')
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=25051 --host --firsthints
```

Last earlier green sweep 4a3d3b80, first red 9b3e4c35.

Changes to tools/first_hints.gd in that interval — none.

Main and first-minutes paths changed at f7efcc8b, 4767dd6a, 2563d3ba, 171cc980 and 9663d6d4.

## Diagnosis

Iteration 650 (4767dd6a) hides idle bars. tools/first_minutes.gd:168 requires exactly that. tools/first_hints.gd:85–89 still demands visibility. Retain the numeric label assertion at each size. Keep visible bounds coverage for an injured player.

## Builder proposal

```diff
--- a/tools/first_hints.gd
+++ b/tools/first_hints.gd
@@
-        var good: bool = seen and inside and words == str(int(ceil(combat.health_of(me.peer_id))))
+        var good: bool = not seen and words == str(int(ceil(combat.health_of(me.peer_id))))
@@
-    _say(ok and not me.armed(), "health: full health, free hands, the bar is on the HUD at every text size (%s)" % "; ".join(rows))
+    _say(ok and not me.armed(), "health: full health and free hands hide the bar at every size (%s)" % "; ".join(rows))
```

Do not land without retaining the visible damaged-state bounds test. No UI run.

Next — red_goreplaces.md.
