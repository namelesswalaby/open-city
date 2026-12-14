# bus | Which contact ended the run?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^BUS: PASS`. First run 283 s, repeat 261 s. The sweep changed ambient bus clearance, vehicle behaviour and idle baking. Neither run isolates a particular commit.

```text
BUS: FAIL (the bus touched runabout (VehicleBody3D) at 254.7 s, at 2.9 m/s)
BUSGUEST: PASS doors seen open 3 times, up to 1 riders seen inside, the farthest 0.00 m from its inside, the bus seen to come 967 m, drawn as its model, 2 boards reading 'TOWN LINE'
BUS: PASS (3 stops (Town line 1 door 2.3 m off at 29 s, Town line 2 door 2.3 m off at 141 s, Town line 3 door 2.2 m off at 238 s), 3 got on, 3 got off, 4 people waiting were put at the stops, touched nothing, drawn as its model, 2 boards reading 'TOWN LINE'; the guest: doors seen open 3 times, up to 1 riders seen inside, the farthest 0.00 m from its inside, the bus seen to come 967 m, drawn as its model, 2 boards reading 'TOWN LINE')
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --bus --bus-guest &
sleep 3
godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --bus
wait
```

## Diagnosis

The host recorded a vehicle at local (1.04, −0.05, 6.30), moving at 8.3 m/s while the bus moved at 2.9 m/s. The routes share (0, −2). The bus had a go indication. The 187.9 s loose ball was explicitly ignored. Item 491 changed walker clearance at the bus flank in mods/base/scripts/ambient.gd. This failure concerns two vehicles. tools/bus.gd:563–569 gives an impact snapshot, insufficient to establish who entered first. Record the preceding second from the existing per-frame samples before selecting a right-of-way change. This smaller probe timestamps the contact on the physics clock for joining the traces.

Proposed diagnostic only. Source anchor verified at 2419c33d. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/bus.gd
+++ b/tools/bus.gd
@@ 565 @@
         touches.append(what)
+        if is_instance_valid(bus) and other is Node3D:
+            print("BUS impact frame ", Engine.get_physics_frames(), " world ", bus.global_position, " other ", (other as Node3D).global_position)
```

Next item is `cinecam`.
