# cinecam | Why did an underground circuit require exterior shots?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^CINECAM: PASS`. First run 44 s, repeat 42 s. The sweep changed ambient bus clearance, vehicle behaviour and idle baking. Neither run isolates a particular commit.

```text
CHECK FAIL: cinecam round: ditch_line: 1062 looks (921 in the open) over 1061 s; offered { "trackside": 914, "high": 921, "alongside": 833, "front": 1062, "platform": 241, "portal": 54 }; picked { "platform": 85, "alongside": 205, "front": 227, "high": 219, "trackside": 302, "portal": 24 }; megacorp_wendwater: 702 looks (1 in the open) over 702 s; offered { "front": 702, "platform": 112, "high": 1 }; picked { "front": 645, "platform": 56, "high": 1 }. WRONG (2): megacorp_wendwater: trackside never offered in a whole round; megacorp_wendwater: alongside never offered in a whole round
CINECAM: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --cinecam --map=base:region
```

## Diagnosis

At tools/cine_cam.gd:76–84 the tunnel test samples a point 1.5 m above the train midpoint. One of 702 samples on megacorp_wendwater counted as open. That single exception activates the entire exterior coverage rule at lines 115–118. Only high was offered once. The open segment might be a real gap or a query at a boundary. Record its time and position and compare with the tunnel spans before changing the exterior rule.

Proposed diagnostic only. Source anchor verified at 0e280556. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/cine_cam.gd
+++ b/tools/cine_cam.gd
@@ 83 @@
                 open_looks += 1
+                if ride == "megacorp_wendwater":
+                    print("CINECAM open second ", k - 1, " midpoint ", info["mid"])
```

Next item is `helimix`.
