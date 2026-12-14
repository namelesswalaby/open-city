# helland | Is the shop roof collider offset?

## Sweep evidence · 48416465

Expected `^HELLAND: PASS` (sweep pattern). First failure or timeout below. Recorded duration 541 s.

```text
HELLAND host FAIL: shops roof: sank at most 2.9 m/s, down in 5.0 s; skids over the drawn surface [+0.16 -0.00 +0.16 -0.00], over the solid [+0.16 -0.00 +0.16 -0.00]; a corner out by more than 5 cm; moving 0.00 m/s against it; inside a solid: none; 3.0 degrees from level; health 260 of 260; at (1622.0, 14.4, -2470.1); under it drawn: root/Main/World/Cell_16_-25/Buildings; solid: /root/Main/World/Cell_16_-25/BuildingSolid
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --fixed-fps 60 --path "$PWD" -- --port=24705 --host --map=base:region --helland
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for tools/heli_land.gd.

## Diagnosis

Both surface measurements in tools/heli_land.gd:406 agree to displayed precision. Two corners sit 16 cm high at 3 degrees despite no residual motion. Likely residual tilt. Determine pitch versus roll before adjusting settled attitude.

## Builder proposal

```diff
--- a/tools/heli_land.gd
+++ b/tools/heli_land.gd
@@
+        print("HELLAND local corner ", c, " world ", p, " drawn gap ", gd, " solid gap ", gs, " pitch roll ", craft.rotation_degrees.x, " ", craft.rotation_degrees.z)
         solid.append("%+.2f" % gs)
```

Diagnostic insertion before line 435. Corner ordering and actual roof normal unknown. Keep the 5 cm limit.

Next — red_junctionsolid.md.
