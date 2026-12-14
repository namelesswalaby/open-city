# playinfo | Was the host waiting for file writes?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^PLAYINFO: PASS`. First run 125 s, repeat 88 s. Neither run isolates a particular commit.

```text
PLAYINFO FAIL: no line of the log took 1 ms (the longest 1253 us, line 37 of 62, its writing 68 us)
PLAYINFO: PASS (11 verdicts, 0 failed)
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --playinfo
```

## Diagnosis

Line 37 of 62 took 1,253 µs. Only 68 µs were reported for writing. About 1,185 µs preceded it, enough by itself to fail the 1,000 µs limit. core/play_info.gd:197–206 times sampling and writing in one interval. The write-only read occurs a few instructions later. Capture both durations from the same endpoint before profiling sample collection. Avoid dropping fields or relaxing tools/playinfo.gd:82. No specific sampler was isolated.

Proposed diagnostic only. Source anchor verified at 6b11f43f. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/core/play_info.gd
+++ b/core/play_info.gd
@@ 203 @@
             if line_usec > log_most_usec:
+                var gather_us := tw - t0
+                print("PLAYINFO slowest sample us ", gather_us, " write us ", line_usec - gather_us)
```

Next item is `playinfo_guest`.
