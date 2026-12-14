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

## Proved

Tested at `5761a2fb` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The expanded test checks hidden full health, then visible damage and label bounds for each text size. The forced hidden bar still fails.

**candidate · PASS · 42.05 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --firsthints
FIRST_HINTS ok: health: hidden at full health and visible inside the screen when hurt at every text size (small: seen false, on the screen false, reads '100'; normal: seen false, on the screen false, reads '100'; large: seen false, on the screen true, reads '100'; larger: seen false, on the screen true, reads '100'; small: seen true, on the screen true, reads '80'; normal: seen true, on the screen true, reads '80'; large: seen true, on the screen true, reads '80'; larger: seen true, on the screen true, reads '80')
FIRST_HINTS: PASS
```

**hidden bar control · FAIL · 41.96 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --firsthints --healthbar-break
FIRST_HINTS FAIL: health: hidden at full health and visible inside the screen when hurt at every text size (small: seen false, on the screen false, reads '-'; normal: seen false, on the screen false, reads '-'; large: seen false, on the screen false, reads '-'; larger: seen false, on the screen false, reads '-'; small: seen false, on the screen false, reads '-'; normal: seen false, on the screen false, reads '-'; large: seen false, on the screen false, reads '-'; larger: seen false, on the screen false, reads '-')
FIRST_HINTS: FAIL (1)
```

Trial diff

```diff
--- a/tools/first_hints.gd
+++ b/tools/first_hints.gd
@@ -71,20 +71,24 @@
     var ok := true
-    for size in ["small", "normal", "large", "larger"]:
-        Options.set_text_size(size, false)
-        await _wait(0.6)
-        var bar = combat.get("_health_bar")
-        var seen := false
-        var inside := false
-        var words := "-"
-        if bar != null and is_instance_valid(bar):
-            var group := bar.get_parent() as Control
-            seen = group.visible and group.modulate.a > 0.9 and main.vitals_panel.visible and main.vitals_panel.modulate.a > 0.9 and group.is_visible_in_tree()
-            var screen: Rect2 = get_viewport().get_visible_rect()
-            inside = screen.encloses(group.get_global_rect())
-            words = str(combat._health_label.text)
-        var good: bool = seen and inside and words == str(int(ceil(combat.health_of(me.peer_id))))
-        ok = ok and good
-        rows.append("%s: seen %s, on the screen %s, reads '%s'" % [size, seen, inside, words])
+    for injured in [false, true]:
+        if injured:
+            combat.damage(me, 20.0)
+        for size in ["small", "normal", "large", "larger"]:
+            Options.set_text_size(size, false)
+            await _wait(0.6)
+            var bar = combat.get("_health_bar")
+            var seen := false
+            var inside := false
+            var words := "-"
+            if bar != null and is_instance_valid(bar):
+                var group := bar.get_parent() as Control
+                seen = group.visible and group.modulate.a > 0.9 and main.vitals_panel.visible and main.vitals_panel.modulate.a > 0.9 and group.is_visible_in_tree()
+                var screen: Rect2 = get_viewport().get_visible_rect()
+                inside = screen.encloses(group.get_global_rect())
+                words = str(combat._health_label.text)
+            var good: bool = ((seen and inside) if injured else not seen) and words == str(int(ceil(combat.health_of(me.peer_id))))
+            ok = ok and good
+            rows.append("%s: seen %s, on the screen %s, reads '%s'" % [size, seen, inside, words])
+    combat.heal(me.peer_id)
     Options.set_text_size("normal", false)
-    _say(ok and not me.armed(), "health: full health, free hands, the bar is on the HUD at every text size (%s)" % "; ".join(rows))
+    _say(ok and not me.armed(), "health: hidden at full health and visible inside the screen when hurt at every text size (%s)" % "; ".join(rows))
```

Next — red_goreplaces.md.
