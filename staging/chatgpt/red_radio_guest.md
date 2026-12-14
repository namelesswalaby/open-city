# radio_guest | Was zero timing error evidence of audible playback?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^RADIO guest: PASS`. First run 70 s, repeat 69 s. Neither run isolates a particular commit.

```text
RADIO FAIL: Claude Radio is playing, in step with its broadcast
RADIO guest: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --host-until-alone &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --radio=4
wait
```

## Diagnosis

The guest logged track 0 of 70 with position and duration both −1 and a peak of −200 dB. The later dedicated first-tune check reported 11 ms and two files read. tools/radio.gd:60–76 initializes worst_off to zero and updates it only on valid playback. An empty sample set can therefore display perfect sync. Count valid frames, keeping the existing playback and timing checks. Startup delay, a missed tune and an audio failure are not distinguished. This headless fixture cannot establish why a real guest lost sound.

Proposed diagnostic only. Source anchor verified at b78c8e1b. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/radio.gd
+++ b/tools/radio.gd
@@ 58 @@
         radio.ask(car, id)
+        var sampled_frames := 0
@@ 75 @@
             if h["playing"] and h["station"] == id:
+                sampled_frames += 1
@@ 82 @@
+        if id != "":
+            print("RADIO valid frames ", id, " ", sampled_frames)
         if id == "":
```

Next item is the first unclaimed red of the next completed sweep.
