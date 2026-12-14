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

Next — red_sound_files.md.
