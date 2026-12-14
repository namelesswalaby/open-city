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

Next — red_folk.md.
