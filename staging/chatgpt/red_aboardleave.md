# aboardleave | Why is the guest moving after teleport?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^ABOARDLEAVE: PASS`. First run 30 s, repeat 29 s. The sweep changed ambient bus clearance, vehicle behaviour and idle baking. Neither run isolates a particular commit.

```text
CHECK FAIL: aboardleave, B2 teleported, the guest on its own machine: landed: aboard '', 'on foot', 0.0 km/h, kept 0.0 m/s, held 0; reported: aboard '', 'on foot', 14.1 km/h, kept 0.0 m/s, held 0; on the host it is aboard ''
ABOARDLEAVE: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --aboardleave &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --aboardleave
wait
```

## Diagnosis

At landing both speed fields were zero. Only the later sample reached 14.1 km/h, with no ride velocity or train ID. tools/aboard_leave.gd:76 and 202 test the entire recorded speed. core/lag_recorder.gd:420–423 uses the length of the on-foot velocity, including vertical motion. A fall while terrain streams is possible. A retained horizontal push was not measured. Log the components at both samples before changing the movement code or the standing limit.

Proposed diagnostic only. Source anchor verified at ce31aa03. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/aboard_leave.gd
+++ b/tools/aboard_leave.gd
@@ 70 @@
 func _state(when: String) -> Dictionary:
+    print("ABOARDLEAVE ", when, " velocity ", me.get("velocity"), " position ", me.global_position)
```

Next item is `body_found`.
