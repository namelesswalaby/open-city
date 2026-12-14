# playinfo_guest | Why did the guest omit PASS?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^PLAYINFO: PASS`. First run 84 s, repeat 85 s. Neither run isolates a particular commit.

```text
PLAYINFO FAIL: no line of the log took 1 ms (the longest 2852 us, line 62 of 63, its writing 2790 us)
PLAYINFO: PASS (11 verdicts, 0 failed)
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --map=base:region --host-until-alone &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --map=base:region --playinfo
wait
```

## Diagnosis

The guest log contains a specific line-time failure despite the host ending normally. The write portion was 2,790 of 2,852 µs on line 62 of 63. The residual is about 62 µs. Unlike the host run, collection alone was inexpensive. core/play_info.gd:312–334 combines rotation, formatting, storage and flush. Measure the flush separately before changing durability. A storage stall is plausible, not established. Keep the total-line threshold.

Proposed diagnostic only. Source anchor verified at c98fe482. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/core/play_info.gd
+++ b/core/play_info.gd
@@ 331 @@
     _file.store_line(line(mark_n))
+    var flush_start := Time.get_ticks_usec()
     _file.flush()
+    var flush_us := Time.get_ticks_usec() - flush_start
+    if flush_us >= 1000:
+        print("PLAYINFO slow flush us ", flush_us)
```

Next item is `policeguns`.
