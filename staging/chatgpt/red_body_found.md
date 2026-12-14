# body_found | Did the caller stand infinitely far away?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^BODYFOUND: PASS`. First run 41 s, repeat 48 s. The sweep changed ambient bus clearance, vehicle behaviour and idle baking. Neither run isolates a particular commit.

```text
BODYFOUND FAIL: the caller stands inf m off, the phone up
BODYFOUND: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --bodyfound
```

## Diagnosis

No distance was sampled. tools/body_found.gd:132–151 writes cd only while the selected caller has the phone pose. The infinity sentinel survived the ten-second loop. The existing message mentions the phone even when that predicate is false. A short pose between 100 ms samples and a caller that never arrives are both possible. Distinguish the missed pose in the failure text without changing the time or distance test.

Proposed diagnostic only. Source anchor verified at 2345d5cb. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/body_found.gd
+++ b/tools/body_found.gd
@@ 150 @@
     _say(knelt, "the friend kneels by the body")
+    if not phone:
+        print("BODYFOUND caller never sampled in phone pose, last pose ", p_caller.pose, " distance ", _flat(p_caller, v))
```

Next item is `bus`.
