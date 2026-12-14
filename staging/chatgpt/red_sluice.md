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

## Proved

Tested at `4a541a78` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Trial counting error.** My new open-state assertion raised the verdict count to ten. All ten passed on the candidate, including S5 at 0.000 s, but the guard expected nine. The reach control also failed S8. This run did not reproduce the late closure. The following correction applies only alongside the added assertion and is untested.

```diff
--- a/tools/sluice.gd
+++ b/tools/sluice.gd
@@
-const CHECKS := 9
+const CHECKS := 10
```

 An open acknowledgment tests the starting state. The reach control tests a different assertion. Keep the original one-second limit and distinguish an unanswered request from a timestamped closure.

**candidate · FAIL · 56.78 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --sluice
CHECK ok: sluice, S5 guest observed open before close
S5 host running false result
CHECK ok: sluice, S5 the host shuts it: the guest saw it 0.000 s later (1 allowed), and shows it shut (true)
CHECK FAIL: sluice, 10 verdicts, 9 expected (a step did not run)
SLUICE: FAIL (1)
ERROR: 3 resources still in use at exit (run with --verbose for details).
```

**negative control · FAIL · 56.81 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --sluice --sluice-break=reach
CHECK FAIL: sluice, S8 the guest 12.0 m from the lever (reach 2.0) is refused: still shut (false), the host's answer ''
CHECK FAIL: sluice, 10 verdicts, 9 expected (a step did not run)
SLUICE: FAIL (2)
ERROR: 5 resources still in use at exit (run with --verbose for details).
```

Trial diff

```diff
--- a/tools/sluice.gd
+++ b/tools/sluice.gd
@@ -99,5 +99,7 @@
     await _wait(1.1)
-    await _ask(a, "watch", 5.0)
+    var baseline: Dictionary = await _ask(a, "watch", 5.0)
+    _check(bool(baseline.get("open", false)), "S5 guest observed open before close")
     var t0 := Time.get_unix_time_from_system()
     main.sluice.press(ID)
+    print("S5 host running ", main.sluice.running(ID), " result ", main.sluice.last_answer.get(1))
     var r: Dictionary = await _ask(a, "seen", 5.0)
@@ -197,2 +199,3 @@
             _watch_from = main.sluice.running(ID)
+            r = {"open": _watch_from}
             _seen_at = -1.0
```

Next — red_station.md.
