# sluice | Did the guest observe an open state before waiting for closure?

## Flaky · 48416465

Expected `^SLUICE: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 59 s.

```text
CHECK FAIL: sluice, S5 the host shuts it: the guest saw it inf s later (1 allowed), and shows it shut (false)
SLUICE: PASS
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24875 --host --sluice
```

Last earlier green sweep 4329f534, first mixed result 48416465.

Changes to tools/sluice.gd in that interval — none.

## Diagnosis

S4 establishes host open. S5 sees no timestamp and S6 still reports rotation. tools/sluice.gd:196–201 saves the guest state without asserting it is open. At 221 a timestamp requires a transition. Require an acknowledged open baseline and display the host result before blaming transport.

## Builder proposal

```diff
--- a/tools/sluice.gd
+++ b/tools/sluice.gd
@@
-    await _ask(a, "watch", 5.0)
+    var baseline: Dictionary = await _ask(a, "watch", 5.0)
+    _check(bool(baseline.get("open", false)), "S5 guest observed open before close")
@@
     main.sluice.press(ID)
+    print("S5 host running ", main.sluice.running(ID), " result ", main.sluice.last_answer.get(1))
@@
         "watch":
             _watch_from = main.sluice.running(ID)
+            r = {"open": _watch_from}
```

Diagnostic only. The host may also have rejected the operation. Keep the one-second deadline.

Next — red_station.md.
