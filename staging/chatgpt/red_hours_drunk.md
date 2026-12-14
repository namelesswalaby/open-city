# hours_drunk | Did the night sample lack walkers?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^HOURS: PASS`. First run 88 s, repeat 88 s. Neither run isolates a particular commit.

```text
HOURS FAIL: drunk pub: by (0, -7) at 23:30: 5 of 90 walkers drunk; at 13:00: 1 of 165
HOURS: PASS (5 verdicts)
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --hours=drunk &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --hours=drunk
wait
```

## Diagnosis

Night passed with five of 90. A single daytime walker out of 165 caused the failure. tools/hours.gd:1662–1683 clears the walkers, yields a physics frame and only then sets the hour during the fill loop. That leaves a window for the first daytime refill to use the previous night. The intervening ambient change concerns buses. Set the hour before clearing each fill too, keep the existing repeated assignment and retain zero daytime tolerance. A stale spawn is plausible. Neither its creation time nor its random seed was captured.

Proposed diagnostic only. Source anchor verified at b4d0c5b9. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/hours.gd
+++ b/tools/hours.gd
@@ 1667 @@
         for fill in (5 if hour == 23.5 else 3):
+            Rules.set_value("base:time_of_day", hour)
```

Next item is `lagrec`.
