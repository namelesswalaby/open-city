# farlights | Did the lighting assertions fail before the crash?

## Flaky · 48416465

Expected `^FARLIGHTS: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 10 s.

```text
ERROR: FATAL: Index p_index = 0 is out of bounds (size() = 0).
FARLIGHTS: PASS
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24955 --host --farlights
```

Last earlier green sweep 4329f534, first mixed result 48416465.

Changes to tools/far_lights.gd in that interval — none.

## Diagnosis

No F1 verdict appears. After MAP base:city the engine raised an empty-array access, then a thread notification error and signal 5. The latter can be secondary to crash handling. tools/far_lights.gd:34–43 waits for startup before F1. A startup race is plausible. Bracket the wait to localize the crash.

## Builder proposal

```diff
--- a/tools/far_lights.gd
+++ b/tools/far_lights.gd
@@
 func run(m: Node) -> void:
+    print("FARLIGHTS entered tool ", Time.get_ticks_usec())
@@
     var city: Node = main.city
+    print("FARLIGHTS before F1 ", Time.get_ticks_usec())
```

Diagnostic only. Native stack lacks a symbolized game call site. No evidence that changing shaders fixes it.

## Proved

Tested at `9922ccc5` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Probe only.** Passing the instrumented run does not establish a repair. The markers bracket entry to F1. A normal instrumented run does not disprove the earlier native crash. The negative control exercises lighting only.

**candidate · PASS · 13.81 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --farlights
FARLIGHTS entered tool 8124767
FARLIGHTS before F1 9340294
FARLIGHTS: PASS
```

**negative control · FAIL · 14.21 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --farlights --far-lights-break
CHECK FAIL: F2 far building boxes with a lit share: 0 of 6835 upright boxes, mean share 0.00
CHECK FAIL: F3 far lamp heads: 0 over 392 squares with a pavement ring (0.0 a square), in the city's lamp material: false
FARLIGHTS: FAIL (2)
```

Trial diff

```diff
--- a/tools/far_lights.gd
+++ b/tools/far_lights.gd
@@ -34,2 +34,3 @@
 func run(m: Node) -> void:
+    print("FARLIGHTS entered tool ", Time.get_ticks_usec())
     main = m
@@ -41,2 +42,3 @@
     var city: Node = main.city
+    print("FARLIGHTS before F1 ", Time.get_ticks_usec())
```

Next — red_folk.md.
