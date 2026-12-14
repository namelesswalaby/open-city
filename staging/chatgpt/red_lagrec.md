# lagrec | Was the recorder missing physics steps?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^LAGREC: PASS`. First run 95 s, repeat 95 s. Neither run isolates a particular commit.

```text
CHECK FAIL: lagrec, L15 physics steps: over the calm minute the recorder counted 3600, the check 3600 (true; 60.0 a second), at 1.76 us a step of its own (under 20); the frame after the 150 ms hitch ran 2 steps and the slow second 62, the most in one frame 4 (30 to 70, and 2 to 4 in a frame: true); a step held 80 ms is a row whose worst step is - ms, - of it scripts, a step - + - ms on average over - steps (false); the copy says it on the moment's line false (''); the made file: the place's line true, the moment's true, nothing for the row of before true:
LAGREC: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --lagrec
```

## Diagnosis

Both counters saw 3,600 steps. The held step was missing from the selected hitch rows, so its breakdown and copied text were also missing. tools/lag_recorder.gd:316–326 takes only new rows after 0.5 s and filters for at least 78 ms. The log cannot distinguish a late row, a different kind, or a smaller recorded duration. Print the new-row fields before filtering, keeping the original timing and assertions.

Proposed diagnostic only. Source anchor verified at 2b958d73. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/lag_recorder.gd
+++ b/tools/lag_recorder.gd
@@ 321 @@
     for r in rec.recent.slice(maxi(0, rec.recent.size() - (rec.rows - rows0))):
+        print("L15 observed ", r.get("kind"), " steps ", r.get("steps"), " worst ", r.get("step_worst_ms"))
```

Next item is `meets`.
