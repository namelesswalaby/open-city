# `model_holes`

*Measured on Apple Silicon Mac (plain Python 3), at commit `f9f965854`.*

## The question

Which models fail `python3 tools/model_holes.py` (46 h red in `STATUS.md`), why do their faces point the wrong way, and what is the smallest fix in `art/`?

## Still red?

**Yes — red at `f9f965854`** (`1m20s` on Apple Silicon Mac):
```text
MODEL_HOLES: mods/base/models/branches_canopy.glb: WestCanopy (inside-out 8, turned in 1896)
MODEL_HOLES: mods/base/models/branches_path_w.glb: RiverWalkW (turned in 3)
MODEL_HOLES: mods/base/models/branches_reservoir.glb: ReservoirTurn (turned in 1)
MODEL_HOLES: mods/base/models/kit_shopfront_narrow_b.glb: kit_shopfront_narrow_b (flipped 15)
MODEL_HOLES: mods/base/models/kit_shopfront_narrow_c.glb: kit_shopfront_narrow_c (flipped 3)
MODEL_HOLES: mods/base/models/oxgate_coke_site.glb: oxgate_coke_site (turned in 2)
MODEL_HOLES: FAIL (6 of 648 models have faces that point the wrong way)
```

## Expected and actual

- **Expected**: `MODEL_HOLES: PASS` (0 of 648 models with `inside-out`, `flipped`, `turned in`, or bad `normals`).
- **Actual** (at `f9f965854`): `MODEL_HOLES: FAIL (6 of 648 models have faces that point the wrong way)` (6 lines listed verbatim above).

## Where it broke

Three separate art commits introduced the 6 failing GLBs:
- **`cefa4f19b`** (Main chat, 2026-12-16 11:38 — *"The Branches, playable Grand Hall walkthrough (544)"*, matching `STATUS.md`'s 46 h red age): built `branches_canopy.glb`, `branches_path_w.glb`, and `branches_reservoir.glb`.
- **`7f34d11e6`** & **`bf9fa28da`**: `kit_shopfront_narrow_b.glb` and `kit_shopfront_narrow_c.glb`.
- **`018758b2d`**: `oxgate_coke_site.glb`.

## The smallest way to see it

```sh
python3 tools/model_holes.py branches_canopy branches_path_w branches_reservoir kit_shopfront_narrow_b kit_shopfront_narrow_c oxgate_coke_site
```
Full scan (`python3 tools/model_holes.py`) takes ~80 s on Apple Silicon Mac; the 6-model subset takes < 5 s.

## The cause (**shown**)

### 1. `branches_canopy.glb`, `branches_path_w.glb`, `branches_reservoir.glb` — `art/branches_canopy.py:46-48, 102-105`

All three scripts call `tree()` from `art/branches_canopy.py` (`branches_canopy.py:66`, `branches_paths.py:66`, `branches_shore.py:69`):
- **`art/branches_canopy.py:36, 46-48` (`tree()`)**: `tip[1]` ranges down to `y + 2.55`, while `end = rng.uniform(2.15, 2.49)` puts the middle ring at `y + end + 0.25` (up to `y + 2.74 > tip[1]`), **folding the lathe cone back down through itself** (`turned in 3` in `RiverWalkW`, `turned in 1` in `ReservoirTurn`, plus shoots in `WestCanopy`).
- **`art/branches_canopy.py:102-105` (`trailing()`)**: Two bugs in `WestCanopy`'s hanging vines cause `inside-out 8, turned in 1896`:
  1. `h = 3.32 - rng.uniform(.06, .7) * (.71 + .29 * math.cos(...))` reaches `3.295`, so `h + 0.24 = 3.535 > 3.53`, folding ring 1 above ring 2.
  2. `turn = i * 7` passes an unbounded per-ring rotation (`oc_build.py:264`: `a0 = math.radians(turn) * n`). With `count` up to ~50, `turn` passes `180°`, twisting adjacent rings half a turn around each other so the lathe shell pinches through its axis and turns inside out.

### 2. `kit_shopfront_narrow_b.glb` & `kit_shopfront_narrow_c.glb` — `art/kit_shopfront_narrow_b.py:118-124`, `art/kit_shopfront_narrow_c.py:121-127`

Both scripts create raw single-sided arch spandrel triangles via `b.seen.bm.faces.new(...)` directly on the exact front/back planes (`z = S` and `z = S - T`) of the closed `b.wall(...)` boxes. When `model_holes.py` welds vertices within `0.1 mm`, those open triangle edges weld onto the wall's closed box edges with opposite edge direction (`flipped 15` across 3 windows in `narrow_b`, `flipped 3` on 1 window in `narrow_c`).

### 3. `oxgate_coke_site.glb` — `art/oxgate_coke_site.py:96`

Line `96` passes a 5-point closed loop whose last point repeats the first (`(-FX, FZ)`) to `b.extrude()`:
```python
b.extrude([(-FX, FZ), (FX, FZ), (FX, -FZ), (-FX, -FZ), (-FX, FZ)], berm_sec, m["road_berm"])
```
`b.extrude()` caps both ends of an open polyline, placing two overlapping end-caps and a self-crossing miter right at `(-FX, FZ)` (`turned in 2`).

## A fix (diff, not applied)

Rebuild the 6 GLBs (and their preview PNGs) after applying the script fixes below.

```diff
--- a/art/branches_canopy.py
+++ b/art/branches_canopy.py
@@ -44,8 +44,9 @@ def tree(s, x, z, y, radius, seed):
             for j in range(2):
                 u,v = tip[0]+c*.29-d*j*.16,tip[2]+d*.29+c*j*.16
                 end = rng.uniform(2.15,2.49)
-                mesh.lathe((u,-v),[(y+end,0),(y+end+.25,.14),(tip[1],.18)],5,
-                           [m["bud"],m["leaf"]],turn=17,lean=(.06,-.05))
+                mid_y = min(y+end+.25, (y+end+tip[1])*.5)
+                mesh.lathe((u,-v),[(y+end,0),(mid_y,.14),(tip[1],.18)],5,
+                           [m["bud"],m["leaf"]],turn=17,lean=(.06,-.05))
     leaves(x+.17,z-.16,y+3.18,radius,.63,("holly","leaf","bud"))
 
 
@@ -100,9 +101,10 @@ def trailing(s, a, b, seed):
         lean = rng.uniform(-.12,.12)
         for side in (-1,1):
             h = 3.32-rng.uniform(.06,.7)*(.71+.29*math.cos(t*16+seed+side))
-            s.b.seen.lathe((x,-z+side*.36),[(h,0),(h+.24,.18),(3.53,.34),(3.72,.14)],5,
+            mid_h = min(h+.24, (h+3.53)*.5)
+            s.b.seen.lathe((x,-z+side*.36),[(h,0),(mid_h,.18),(3.53,.34),(3.72,.14)],5,
                            [m["leaf" if i%3 else "bud"],m["holly"],m["sage"]],
-                           turn=i*7,lean=(lean,-side*.15))
+                           turn=14,lean=(lean,-side*.15))
 
 
 def hall():
--- a/art/kit_shopfront_narrow_b.py
+++ b/art/kit_shopfront_narrow_b.py
@@ -114,14 +114,11 @@ def build():
                 y0 = y_sp + math.sin(a0) * r_in
                 x1 = wx + side_s * math.cos(a1) * r_in
                 y1 = y_sp + math.sin(a1) * r_in
-                # Front & back brick spandrel triangles filling corner (cx_corner, y_sp + r_in)
-                for zf, rev in ((S, side_s < 0), (S - T, side_s > 0)):
-                    va = b.seen._v(*bl((cx_corner, y_sp + r_in, zf)))
-                    vb = b.seen._v(*bl((x0, y0, zf)))
-                    vc = b.seen._v(*bl((x1, y1, zf)))
-                    f = b.seen.bm.faces.new((va, vc, vb) if rev else (va, vb, vc))
-                    f.material_index = b.seen._slot(m["brick"])
-                    f.smooth = False
+                # Closed solid brick spandrel block filling the corner (inset 2 mm from wall seams)
+                w_seg = abs(cx_corner - (x0 + x1) * 0.5)
+                h_seg = abs(y1 - y0)
+                if w_seg > 0.02 and h_seg > 0.02:
+                    b.box(((cx_corner + (x0 + x1) * 0.5) * 0.5, (y0 + y1) * 0.5, S - T * 0.5), (w_seg, h_seg, T - 0.004), m["brick"])
         # True curved semicircular limestone Italianate hood moulding + keystone
         for k in range(segs):
             a0 = math.pi * k / segs
--- a/art/kit_shopfront_narrow_c.py
+++ b/art/kit_shopfront_narrow_c.py
@@ -118,13 +118,10 @@ def build():
             y0 = y_sp + math.sin(a0) * r_in
             x1 = 2.20 + side_s * math.cos(a1) * r_in
             y1 = y_sp + math.sin(a1) * r_in
-            for zf, rev in ((S, side_s < 0), (S - T, side_s > 0)):
-                va = b.seen._v(*bl((cx_corner, y_sp + r_in, zf)))
-                vb = b.seen._v(*bl((x0, y0, zf)))
-                vc = b.seen._v(*bl((x1, y1, zf)))
-                f = b.seen.bm.faces.new((va, vc, vb) if rev else (va, vb, vc))
-                f.material_index = b.seen._slot(m["brick"])
-                f.smooth = False
+            w_seg = abs(cx_corner - (x0 + x1) * 0.5)
+            h_seg = abs(y1 - y0)
+            if w_seg > 0.02 and h_seg > 0.02:
+                b.box(((cx_corner + (x0 + x1) * 0.5) * 0.5, (y0 + y1) * 0.5, S - T * 0.5), (w_seg, h_seg, T - 0.004), m["brick"])
     for k in range(segs):
         a0 = math.pi * k / segs
         a1 = math.pi * (k + 1) / segs
--- a/art/oxgate_coke_site.py
+++ b/art/oxgate_coke_site.py
@@ -93,7 +93,10 @@ def build():
 
     # Sloped 0.50 m perimeter road-grade embankment rim around all four edges (X: +-74.5, Z: +-44.5)
     berm_sec = [(-2.6, 0.0), (2.6, 0.0), (1.1, RIM_Y), (-1.1, RIM_Y)]
-    b.extrude([(-FX, FZ), (FX, FZ), (FX, -FZ), (-FX, -FZ), (-FX, FZ)], berm_sec, m["road_berm"])
+    b.extrude([(-FX, FZ), (FX, FZ)], berm_sec, m["road_berm"])
+    b.extrude([(FX, -FZ), (-FX, -FZ)], berm_sec, m["road_berm"])
+    b.extrude([(FX, FZ - 2.6), (FX, -FZ + 2.6)], berm_sec, m["road_berm"])
+    b.extrude([(-FX, -FZ + 2.6), (-FX, FZ - 2.6)], berm_sec, m["road_berm"])
 
     # Compacted gravel access track descending smoothly from +Z gate (y = +0.50) to middle (y = 0.00)
     track_ramp = [(-2.2, 44.8), (2.2, 44.8), (2.2, 37.5), (-2.2, 37.5)]
```

## What you did not check

- Did not rebuild the 6 GLBs (per diagnosis rules: write only inside `staging/gemini/`) to re-run `python3 tools/model_holes.py` and confirm `0` faults on all 6. (In `branches_path_w` and `branches_reservoir`, if any `turned in` face also comes from a warped `strip()` quad in `branches_paths.py:46` or `branches_shore.py:42`, inspect after rebuilding with the `branches_canopy.py` fix.)
