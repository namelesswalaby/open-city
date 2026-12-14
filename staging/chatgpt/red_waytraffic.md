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

Next — red_ahead.md.
