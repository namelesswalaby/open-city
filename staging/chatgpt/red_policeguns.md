# policeguns | Did the passenger-seat fixture complete?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^POLICEGUNS: PASS`. First run 39 s, repeat 42 s. Neither run isolates a particular commit.

```text
POLICEGUNS FAIL C the stage: the host's player sits in a sedan's passenger seat (in a car false, riders [0])
POLICEGUNS guest: PASS
POLICEGUNS: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --policeguns --policeguns-guest &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --policeguns
wait
```

## Diagnosis

The separate setup assertion at tools/police_guns.gd:216–218 printed an empty passenger slot after a timed boarding attempt. The player was outside the sedan. That scenario cannot establish a downstream result. Sample the local seat state immediately before the existing check and keep the stage failure separate from the other assertion. The cause of the failed boarding and the other assertion remain unmeasured.

Proposed diagnostic only. Source anchor verified at 410deccf. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/police_guns.gd
+++ b/tools/police_guns.gd
@@ 216 @@
     if not (me.in_car and car.riders.size() > 0 and car.riders[0] == 1):
+        print("Seat setup failed at frame ", Engine.get_physics_frames(), " separation ", me.global_position.distance_to(car.global_position))
```

Next item is `portlessons_sound`.
