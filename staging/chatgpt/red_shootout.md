# shootout | Does the test isolate its ten-second counter window?

## Sweep evidence · 48416465

Expected `^SHOOTOUT: PASS` (sweep pattern). First failure or timeout below. Recorded duration 110 s.

```text
SHOOTOUT FAIL strays who can fight count towards the headcount: 2 units sent with them standing by (3 without)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24825 --host --shootout --shootout-steps=10
```

Last earlier green sweep c652fbdf, first red 4a3d3b80.

Changes to tools/shootout.gd in that interval — 0ac08d7f.

The simulation script changed at 00369403, 181fc436 and 0ac08d7f.

## Diagnosis

Shown. tools/shootout.gd:227–231 merges units_spawned and adopted, with eight counted at the end. A final snapshot cannot distinguish earlier events. Record both counter deltas separately before drawing a conclusion about the game.

## Builder proposal

```diff
--- a/tools/shootout.gd
+++ b/tools/shootout.gd
@@
+    var adopted0 := int(cops.stats.get("adopted", 0))
     var most_strays := 0
@@
+    print("S adopted during sample ", int(cops.stats.get("adopted", 0)) - adopted0)
     var sent_now: int = int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0)) - sent
```

Diagnostic only. No change to the simulation or allowed count. Event breakdown unmeasured.

## Proved

Tested at `7ce362f9` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. This isolates the two test counters. An accumulated total alone cannot prove when the events occurred. Keep the existing threshold and record the before and after values separately.

**candidate · FAIL · 108.88 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --shootout --shootout-steps=10
S adopted during sample 0
SHOOTOUT S 12 strays made; most after a second 8; units sent in 10 s 2; strays counted 6
SHOOTOUT FAIL strays who can fight count towards the headcount: 2 units sent with them standing by (3 without)
SHOOTOUT: FAIL (1)
```

**original · FAIL · 108.9 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --shootout --shootout-steps=10
SHOOTOUT FAIL loose parts go sooner in a fight: the oldest 7.9 s (<= 9.5), at most 28 at once (<= 24)
SHOOTOUT S 12 strays made; most after a second 8; units sent in 10 s 1; strays counted 8
SHOOTOUT: FAIL (1)
```

Trial diff

```diff
--- a/tools/shootout.gd
+++ b/tools/shootout.gd
@@ -219,2 +219,3 @@
     var sent: int = int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0))
+    var adopted0 := int(cops.stats.get("adopted", 0))
     var most_strays := 0
@@ -226,2 +227,3 @@
             most_strays = maxi(most_strays, cops.strays.size())
+    print("S adopted during sample ", int(cops.stats.get("adopted", 0)) - adopted0)
     var sent_now: int = int(cops.stats["units_spawned"]) + int(cops.stats.get("adopted", 0)) - sent
```

Next — red_sound_files.md.
