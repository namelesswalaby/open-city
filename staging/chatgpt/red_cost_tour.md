# Cost tour | Did the same moment regress twice?

## Proved

No. The sweep at `c7717c3c` failed twice against `48416465`, first on driving (255 s), then at the Yards (175 s). Expected `COST_TOUR: PASS`. The intervening runtime changes were idle baking in `b4ece29e` and bus behaviour in `c7717c3c`. Neither changed the judge. No individual commit is isolated.

```text
COST_TOUR: FAIL (slower than the build before: pickup 18.81 -> 21.87 ms a frame, +16% against build 48416465)
COST_TOUR: FAIL (slower than the build before: station 13.94 -> 16.13 ms a frame, +16% against build 48416465)
```

| Median frame, ms | Baseline | First | Repeat | Current d856b58a |
|---|---:|---:|---:|---:|
| Station | 13.94 | 15.80 | 16.13 | 16.18 |
| Pickup | 18.81 | 21.87 | 19.51 | 19.79 |
| Hover | 20.88 | 11.84 | 21.61 | 15.43 |

**Current result at d856b58a**, 174.63 s under a 299 s deadline. From the diagnostic clone, use a private copy of the sweep cost.csv ending with the four rows for 48416465. An empty history would bypass timing comparisons.

```sh
python3 tools/cost_tour.py --godot=godot --port=26861 --no-record --csv=./baseline/cost.csv
```

```text
COST_TOUR: draw calls under the ceiling of 4000 at every moment (the most: 2038)
COST_TOUR: FAIL (slower than the build before: station 13.94 -> 16.18 ms a frame, +16% against build 48416465)
```

**Shown.** The station crosses the 15% threshold at 16.031 ms, with the 1 ms floor also met. Its draws stayed at 1,964. The latest pickup is below its 21.6315 ms threshold. Keep the station regression open. These are frame costs and cannot be compared directly with downtown physics milliseconds per step.

**Next diagnostic diff, untested.** In tools/cost_tour.gd the wait for an outbound arrival can expire and fall through into measurement. Guard that precondition and report the actual wait. The recorded waits were below the timeout, so this guard alone cannot explain these results. Capture train presence throughout the hold before attributing cost to train processing.

```diff
--- a/tools/cost_tour.gd
+++ b/tools/cost_tour.gd
@@
     waited += (Time.get_ticks_msec() - t1) / 1000.0
+    if trains.next_at(LINE, STATION, "out") > 0.0:
+        print("COSTTOUR: FAIL (station sample missed outbound arrival)")
+        return
+    print("COSTTOUR station arrival wait ms ", Time.get_ticks_msec() - t1)
```

The GPU and a controlled reversal of either runtime change were not measured. Keep both original timing and draw thresholds.

Next item is `fare_gates`.
