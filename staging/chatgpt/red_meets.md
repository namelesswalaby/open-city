# meets | Which phase exceeded the budget?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^MEETS guest: \d+ looks`. First run 432 s, repeat 355 s. Neither run isolates a particular commit.

```text
failed once (over its 420 s), passed when run again
MEETS: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --meets &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --meets
wait
```

## Diagnosis

The sweep deadline was 420 s with 432 s recorded including shutdown. The last successful host line was the four-second door hold. tools/meets.gd:86–91 schedules the final phase immediately afterwards. That bounds where the first run stopped, not which phase consumed most time. Even the successful repeat took 355 s, beyond this assignment's limit. Neither run was repeated locally. Add elapsed markers to the existing phase boundaries before considering a split, preserving all verdicts.

Proposed diagnostic only. Source anchor verified at 64ab104c. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/meets.gd
+++ b/tools/meets.gd
@@ 89 @@
     await _doors(c)
+    print("MEETS doors complete at ms ", Time.get_ticks_msec())
```

Next item is `perimeter`.
