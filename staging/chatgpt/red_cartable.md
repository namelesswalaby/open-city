# cartable | Should the SPI Borg drive differently?

## Sweep evidence · 48416465

Expected `^CARTABLE: PASS` (sweep pattern). First failure or timeout below. Recorded duration 153 s.

```text
CARTABLE FAIL: C2 no two cars feel the same (within 6% on top speed, 0 to 20, braking, grip and lap): borg_220 and spi_car
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --fixed-fps 60 --path "$PWD" -- --port=24777 --host --cartable
```

Last earlier green sweep f79cf0db, first red 7e6dd5e1.

Changes to tools/cartable.gd in that interval — none.

SPI vehicle data changed in 2bc0f567.

## Diagnosis

Shown. mods/base/vehicles/spi_car.json:2 explicitly describes an unmarked Borg 220. Both rows give 50.1 m/s, 5.1 s, 29.5 m, 1.68 g and 68.1 s. Test exact parity for the declared variant and keep the six-percent rule for every other pair at tools/cartable.gd:456–470.

## Builder proposal

```diff
--- a/tools/cartable.gd
+++ b/tools/cartable.gd
@@
+            if [a["car"], b["car"]].has("spi_car") and [a["car"], b["car"]].has("borg_220"):
+                _verdict("SPI shares Borg figures", keys.all(func(k): return is_equal_approx(a[k], b[k])))
+                continue
             if alike:
                 out.append("%s and %s" % [a["car"], b["car"]])
```

Unrounded parity and repeated lap variation not measured.

## Proved

Tested at `89184a29` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Raw figure equality is a stronger requirement than matching the five displayed figures. Compare the underlying data fields and retain the 6% guard on unrelated models.

Untested follow-up sketch

```diff
--- a/tools/cartable.gd
+++ b/tools/cartable.gd
@@
+    for k in ["engine_force", "brake", "grip", "mass", "wheel_radius"]:
+        _verdict("Borg family " + k, Mods.defs["base:borg_220"].get(k) == Mods.defs["base:spi_car"].get(k))
```

**candidate · FAIL · 125.79 s**

```text
$ godot --headless --fixed-fps 60 --path "$PWD" -- --port=26861 --host --cartable
CARTABLE FAIL: SPI shares Borg figures
CARTABLE ok: C2 no two cars feel the same (within 6% on top speed, 0 to 20, braking, grip and lap): none
CARTABLE: FAIL (1): SPI
```

**negative control · FAIL · 124.46 s**

```text
$ godot --headless --fixed-fps 60 --path "$PWD" -- --port=26861 --host --cartable --cartable-break=same
CARTABLE FAIL: SPI shares Borg figures
CARTABLE FAIL: C2 no two cars feel the same (within 6% on top speed, 0 to 20, braking, grip and lap): sedan and van
CARTABLE: FAIL (2): SPI, C2
```

Trial diff

```diff
--- a/tools/cartable.gd
+++ b/tools/cartable.gd
@@ -467,2 +467,5 @@
                 alike = alike and absf(x - y) <= SAME * maxf(absf(x), absf(y))
+            if [a["car"], b["car"]].has("spi_car") and [a["car"], b["car"]].has("borg_220"):
+                _verdict("SPI shares Borg figures", keys.all(func(k): return is_equal_approx(a[k], b[k])))
+                continue
             if alike:
```

Next — red_check_earth.md.
