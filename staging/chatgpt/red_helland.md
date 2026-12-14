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

## Proved

Tested at `f9e94953` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Inconclusive.** The candidate hit the time limit. The trace measures pitch, roll and corner clearance. The previous sweep took 541 s. Split locations for independent diagnostics without relaxing the five-centimetre gate.

**candidate · TIMEOUT · 299.08 s**

```text
$ godot --headless --fixed-fps 60 --path "$PWD" -- --port=26861 --host --map=base:region --helland
SKID (1.0, 0.03, -1.13) drawn 0.15808010101318 solid 0.15809154510498 pitch roll 3.03009462356567 -0.04005400836468
SKID (-1.0, 0.03, -1.13) drawn 0.1594762802124 solid 0.1594877243042 pitch roll 3.03009462356567 -0.04005400836468
HELLAND host FAIL: shops roof: sank at most 2.9 m/s, down in 5.0 s; skids over the drawn surface [+0.16 -0.00 +0.16 -0.00], over the solid [+0.16 -0.00 +0.16 -0.00]; a corner out by more than 5 cm; moving 0.00 m/s against it; inside a solid: none; 3.0 degrees from level; health 260 of 260; at (1622.0, 14.4, -2470.1); under it drawn: root/Main/World/Cell_16_-25/Buildings; solid: /root/Main/World/Cell_16_-25/BuildingSolid
HELLAND host FAIL: clerks_rows roof: sank at most 2.9 m/s, down in 5.1 s; skids over the drawn surface [-0.07 -0.06 -0.07 -0.06], over the solid [-0.01 -0.00 -0.01 -0.00]; a corner out by more than 5 cm; moving 0.00 m/s against it; inside a solid: none; 0.2 degrees from level; health 260 of 260; at (-610.0, 15.5, -710.0); under it drawn: root/Main/World/Cell_-6_-7/Station/police_station; solid: /root/Main/World/Cell_-6_-7/Station/solid
HELLAND host ok: wendwater_f2 roof solid: 120 drawn tops looked at, every flat one has its solid
HELLAND host ok: wendwater_f2 roof: sank at most 2.9 m/s, down in 5.1 s; skids over the drawn surface [-0.01 -0.00 -0.01 -0.00], over the solid [-0.01 -0.00 -0.01 -0.00]; every corner within 5 cm; moving 0.00 m/s against it; inside a solid: none; 0.2 degrees from level; health 260 of 260; at (-522.0, 38.7, -8198.0); under it drawn: root/Main/World/Cell_-5_-82/Hall1/pharma_hall; solid: /root/Main/World/Cell_-5_-82/Hall1/solid
HELLAND host ok: wendwater_g2 roof solid: 71 drawn tops looked at, every flat one has its solid
```

**negative control · TIMEOUT · 299.07 s**

```text
$ godot --headless --fixed-fps 60 --path "$PWD" -- --port=26861 --host --map=base:region --helland --helland-break=lid
HELLAND host FAIL: shops roof: sank at most 2.9 m/s, down in 5.0 s; skids over the drawn surface [+0.16 -0.00 +0.16 -0.00], over the solid [+0.16 -0.00 +0.16 -0.00]; a corner out by more than 5 cm; moving 0.00 m/s against it; inside a solid: none; 3.0 degrees from level; health 260 of 260; at (1622.0, 14.4, -2470.1); under it drawn: root/Main/World/Cell_16_-25/Buildings; solid: /root/Main/World/Cell_16_-25/BuildingSolid
HELLAND host FAIL: clerks_rows roof: sank at most 2.9 m/s, down in 5.1 s; skids over the drawn surface [-0.07 -0.06 -0.07 -0.06], over the solid [-0.01 -0.00 -0.01 -0.00]; a corner out by more than 5 cm; moving 0.00 m/s against it; inside a solid: none; 0.2 degrees from level; health 260 of 260; at (-610.0, 15.5, -710.0); under it drawn: root/Main/World/Cell_-6_-7/Station/police_station; solid: /root/Main/World/Cell_-6_-7/Station/solid
HELLAND host FAIL: towers roof solid: 3 places 5 m across drawn 3.0 m or more over the land have no solid at their top, e.g. at (-282.0, 0.0, -578.0) drawn at 74.11, the solid under it at 73.81 (mesh root/Main/World/Cell_-3_-6/Buildings)
HELLAND host FAIL: towers roof: sank at most 2.9 m/s, down in 5.1 s; skids over the drawn surface [-0.31 -0.31 -0.31 -0.31], over the solid [-0.01 -0.01 -0.01 -0.01]; a corner out by more than 5 cm; moving 0.00 m/s against it; inside a solid: none; 0.1 degrees from level; health 260 of 260; at (-282.0, 73.8, -578.0); under it drawn: root/Main/World/Cell_-3_-6/Buildings; solid: /root/Main/World/Cell_-3_-6/BuildingSolid
HELLAND note: base:wendwater_j1 has no flat roof 5 m across (0 drawn tops looked at)
HELLAND host ok: mrmc_a1 roof solid: 99 drawn tops looked at, every flat one has its solid
HELLAND note: base:mrmc_a1 has no flat roof 5 m across (99 drawn tops looked at)
```

Trial diff

```diff
--- a/tools/heli_land.gd
+++ b/tools/heli_land.gd
@@ -434,2 +434,4 @@
                 print("HELLAND say: drawn top %.2f by %s" % [_drawn_down(p + Vector3.UP * 2.0, 12.0).y, _last_mesh])
+        if absf(gs) > NEAR:
+            print("SKID ", c, " drawn ", gd, " solid ", gs, " pitch roll ", craft.rotation_degrees.x, " ", craft.rotation_degrees.z)
         solid.append("%+.2f" % gs)
```

Next — red_junctionsolid.md.
