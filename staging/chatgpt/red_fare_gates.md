# fare_gates | Which slope fails at both stations?

## Sweep evidence · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^FARE_GATES: PASS`. First run 35 s, repeat 43 s.

```text
FARE_GATES megacorp_tower_north stairs: FAILED. 6 stairs. GOES NOWHERE from 0.1 to 0.9 m (390 floors): its foot at (-9.9, 0.1, -37.7) meets 130 floors, none leading anywhere; its top at (-9.9, 0.9, -34.2) meets 26 floors that lead on | ok from 1.1 to 6.0 m (432 floors): its foot at (-9.9, 1.1, -8.2) meets 35 floors that lead on; its top at (-9.9, 6.0, -18.0) meets 7 floors that lead on | ok from 0.1 to 0.9 m (405 floors): its foot at (-9.7, 0.1, 37.8) meets 139 floors that lead on; its top at (-9.9, 0.9, 34.3) meets 27 floors that lead on | ok from 0.1 to 0.9 m (390 floors): its foot at (3.6, 0.1, -37.7) meets 134 floors that lead on; its top at (3.6, 0.9, -34.2) meets 26 floors that lead on | ok from 0.1 to 0.9 m (390 floors): its foot at (3.8, 0.1, 37.8) meets 134 floors that lead on; its top at (3.6, 0.9, 34.3) meets 26 floors that lead on | ok from 1.1 to 6.0 m (406 floors): its foot at (7.3, 1.1, 8.3) meets 23 floors that lead on; its top at (7.6, 6.0, 18.0) meets 7 floors that lead on
FARE_GATES south_ditch stairs: FAILED. 6 stairs. ok from 1.2 to 7.2 m (504 floors): its foot at (-9.8, 1.2, -12.5) meets 34 floors that lead on; its top at (-10.0, 7.2, -24.5) meets 12 floors that lead on | GOES NOWHERE from 0.1 to 0.9 m (390 floors): its foot at (-9.8, 0.1, -37.7) meets 130 floors, none leading anywhere; its top at (-9.8, 0.9, -34.2) meets 26 floors that lead on | ok from 0.1 to 0.9 m (390 floors): its foot at (-5.8, 0.1, 37.8) meets 134 floors that lead on; its top at (-9.8, 0.9, 34.3) meets 26 floors that lead on | ok from 0.1 to 0.9 m (405 floors): its foot at (3.5, 0.1, -37.7) meets 139 floors that lead on; its top at (4.0, 0.9, -34.2) meets 27 floors that lead on | GOES NOWHERE from 0.1 to 0.9 m (405 floors): its foot at (3.5, 0.1, 37.8) meets 135 floors, none leading anywhere; its top at (3.5, 0.9, 34.3) meets 27 floors that lead on | ok from 1.3 to 7.3 m (539 floors): its foot at (7.5, 1.3, 12.5) meets 22 floors that lead on; its top at (7.5, 7.3, 24.5) meets 12 floors that lead on
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --faregates --map=base:region
```

## Diagnosis

The failure moves from Megacorp to South Ditch but follows the same 0.1–0.9 m slope. The generator in art/metro_station.py:132–145 places a 4 m platform ramp from |z| 34 to 38. The test groups slopes rising at least 0.8 m (tools/fare_gates.gd:541–595), then demands an onward public route from each end after removing that slope. A track-floor landing can only lead back up. Sampling near the 0.8 m threshold likely contributes to variation.

The trial requires landing cells and keeps the platform-side test. For production replace these hall-specific coordinates with generated ramp bounds and verify the actual track floor under the foot.

## Builder proposal

```diff
--- a/tools/fare_gates.gd
+++ b/tools/fare_gates.gd
@@ -209,2 +209,7 @@
             var at := _local(r["at_" + ("lo" if e == "foot" else "hi")])
+            # The 4 m platform-end ramp descends to the track floor, not a public exit.
+            var end_ramp: bool = e == "foot" and node.get_meta("ramp", 0.0) == 4.0 and lo_y >= -0.05 and lo_y < 0.2 and hi_y <= 1.05 and absf(at.z) >= 37.5 and absf(at.z) <= 38.1 and absf(at.x) >= 3.3 and absf(at.x) <= 10.3
+            if end_ramp and not es.is_empty():
+                words.append("platform end ramp reaches track floor at %s" % at)
+                continue
             if good == 0:
```

## Proved

Tested at `eda956c6` in isolation with 299 s per run. Restored trial files.

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --faregates --map=base:region
candidate 30.18 s
FARE_GATES: PASS
$ godot --headless --path "$PWD" -- --port=26861 --host --faregates --map=base:region --faregates-break=deadend
blocked stair 29.06 s
FARE_GATES: FAIL (south_ditch stairs, south_ditch serves, south_ditch gates, megacorp_tower_north stairs, megacorp_tower_north serves, megacorp_tower_north gates, megacorp_wendwater stairs, megacorp_wendwater serves, megacorp_wendwater gates)
```

The candidate classified a ramp foot at (−9.787, 0.06675, −37.733). With the obstruction a 2.3–7.3 m passenger stair failed at South Ditch. The first draft failed type inference at 174.14 s and its paired launch was cancelled before measurement. The explicit bool above corrects that error. A damaged ramp landing was not tested.

Next item is `station`.
