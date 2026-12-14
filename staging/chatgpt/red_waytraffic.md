# waytraffic | Why does the off-ramp car never arrive?

## Sweep evidence · 48416465

Expected `^WAYTRAFFIC: PASS` (sweep pattern). First failure or timeout below. Recorded duration 53 s.

```text
WAYTRAFFIC off the ring: FAILED. a base:borg_220 on the ring was sent down the off ramp at place 8: it drove the ramp's 4 stretches in order (true), stood at the avenue's give-way line (true, for 39.8 s) and went when the nearest avenue car was more than the road could show away, and was on the avenue towards the town 0 s after the ramp was chosen
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --fixed-fps 60 --path "$PWD" -- --port=25011 --host --waytraffic --skip-lap
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

tools/way_traffic.gd:132–162 initializes seconds to zero and gap to infinity. Neither records a departure. At 4, 8, 12 and 16 seconds another car near (633,11,619) held the crossing, test car second. A blocked reservation at mods/base/scripts/ambient.gd:1874–1883 is likely. Capture owner motion alongside the existing hold trace.

## Builder proposal

```diff
--- a/tools/way_traffic.gd
+++ b/tools/way_traffic.gd
@@
                         _why_held(avenue[5], first_off)
+                        var owner: Dictionary = ambient._crossing.get(avenue[5], {})
+                        if owner.has("node") and is_instance_valid(owner["node"]):
+                            print("Owner ", owner["node"].get_instance_id(), " velocity ", owner["node"].linear_velocity)
```

Diagnostic only. Identity and downstream clearance unmeasured. Preserve occupied-junction checks.

## Proved

Tested at `8360fc56` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Probe only.** Passing the instrumented run does not establish a repair. The added owner trace only observes the stalled queue. Sample blocker identity together with crossing ownership before changing right-of-way. A stalled occupant must still reserve its space.

Untested follow-up sketch

```diff
--- a/tools/way_traffic.gd
+++ b/tools/way_traffic.gd
@@
+    if crossing != null and is_instance_valid(crossing["node"]):
+        print("Owner line ", crossing.get("line"), " queued ", crossing.get("held"), " next ", crossing.get("next"))
```

**candidate · PASS · 41.78 s**

```text
$ godot --headless --fixed-fps 60 --path "$PWD" -- --port=26861 --host --waytraffic --skip-lap
Owner 1514949075776 velocity (-4.98046, -0.004405, -6.719728)
WAYTRAFFIC off the ring: ok. a base:sedan on the ring was sent down the off ramp at place 8: it drove the ramp's 4 stretches in order (true), stood at the avenue's give-way line (true, for 14.4 s) and went when the nearest avenue car was 11.1 s away, and was on the avenue towards the town 85 s after the ramp was chosen
WAYTRAFFIC: PASS (7 verdicts)
```

**original · FAIL · 48.8 s**

```text
$ godot --headless --fixed-fps 60 --path "$PWD" -- --port=26861 --host --waytraffic --skip-lap
WAYTRAFFIC off the ring: FAILED. a base:sedan on the ring was sent down the off ramp at place 8: it drove the ramp's 4 stretches in order (true), stood at the avenue's give-way line (true, for 14.6 s) and went when the nearest avenue car was 5.0 s away, and was on the avenue towards the town 0 s after the ramp was chosen
WAYTRAFFIC lanes: FAILED. 17293 looks at cars on the ring between its places: the furthest from the middle of its lane was 2.18 m off (lane 1, 9.43 m right of the middle line); the nearest to the ring's middle line was 3.61 m from it (the median is 4 m, so 2 m each side); lanes used, by way and lane (0 the kerb lane, 3 each way): ["down 0", "down 1", "down 2", "up 0", "up 1", "up 2"]
WAYTRAFFIC: FAIL: off the ring; lanes
```

Trial diff

```diff
--- a/tools/way_traffic.gd
+++ b/tools/way_traffic.gd
@@ -152,2 +152,5 @@
                         _why_held(avenue[5], first_off)
+                        var owner: Dictionary = ambient._crossing.get(avenue[5], {})
+                        if owner.has("node") and is_instance_valid(owner["node"]):
+                            print("Owner ", owner["node"].get_instance_id(), " velocity ", owner["node"].linear_velocity)
                 elif first_off["line"] == "go" and off_seen["went_gap"] == INF:
```

Next — red_ahead.md.
