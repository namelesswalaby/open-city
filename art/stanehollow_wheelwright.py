"""Standing List Round 22 (3/4, Stanehollow): 1852 Quarry Wagon & Wheelwright's Shop (`stanehollow_wheelwright`).

Design sheet: `staging/gemini/design_stanehollow_wheelwright.md`.
Canonical lore (`mods/base/lore/city.md:647-664`): Coursed grey quarry-limestone wainwright &
wheelwright's workshop with alternating dressed-limestone quoins, wide open drive-in wagon bay
with swung-open X-braced green doors, open walk-in craft doorway & rear drive-through portal,
open east timber lean-to wheel-tyring shed housing a circular iron hooping plate, brick forge
hearth & quench trough beneath a 7.75 m brick chimney, 8-spoke wooden quarry-wagon wheels,
interior wagon frame on oak saw-horses, workbench & blank bay/hanging `sign_panel`s.

Key dimensions:
  - Overall: ~15.20 m wide (x = -7.50..+7.70 m) x 10.60 m deep (z = -4.60..+6.00 m)
    x 7.75 m tall to brick tyre-forge chimney cap.
  - Main limestone shop: 11.40 x 8.40 m (x = -7.20..+4.20 m, z = -4.20..+4.20 m), eaves y = 3.85 m,
    Welsh-slate ridge y = 6.55 m.
  - East open timber tyring shed: x = +4.20..+7.40 m, z = -3.80..+3.80 m, lean-to slate roof.
  - Step-free access: open 3.60 x 3.20 m +Z wagon bay, 1.12 x 2.18 m +Z shop door, 2.60 x 2.60 m -Z exit.
  - Two parts: `stanehollow_wheelwright` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_wheelwright
Writes mods/base/models/stanehollow_wheelwright.glb and art/data/stanehollow_wheelwright.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#878175",          # coursed grey Stanehollow quarry limestone walls
    "stone_dark": "#635e55",     # recessed plinth & hearth stone shadow
    "stone_dressed": "#b9b3a4",  # pale dressed-limestone quoins, lintels & window sills
    "flags": "#928d82",          # worn quarry-stone flagstone workshop & tyring apron floor
    "brick": "#8d493a",          # red-brick wheel-tyre heating forge hearth & chimney stack
    "slate": "#3c4249",          # heavy Welsh-slate pitched main & lean-to shed roofs
    "oak": "#7e5a39",            # spoked wooden wagon wheels, timber posts, saw-horses & lumber
    "oak_dark": "#523923",       # aged workbench, quench trough planks & roof beams
    "green": "#2a4e3b",          # heritage forest-green X-braced wagon doors & sign frames
    "iron": "#2b2f34",           # iron wheel tyres, circular tyring plate, hinges & sign bracket
    "water": "#4e7c85",          # quench-trough cooling water for hot iron wheel tyres
    "glass": "#84a4ae",          # 12-pane craft workshop sash windows
    "lamp": "#f8e8ad",           # warm hanging enamel workshop lamps
    "sign_panel": "#f2ede0",     # blank wagon-bay lintel & hanging shop signboards
}

X0, X1 = -7.20, 4.20             # 11.40 m wide main stone workshop
XC = (X0 + X1) * 0.5             # -1.50 m
Z0, Z1 = -4.20, 4.20             # 8.40 m deep workshop
WT = 0.36                        # heavy quarry-limestone wall thickness
Y_EAVE = 3.85                    # stone wall eave height
Y_RIDGE = 6.55                   # Welsh-slate gable ridge height
SHED_X1 = 7.40                   # east open timber wheel-tyring lean-to outer post line


def add_prism_yz_x(b, pts_zy, x0, x1, mat):
    """Extrude a 2D (z, y) polygon along X from x0 to x1."""
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts_zy]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts_zy]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
    b.seen.bm.faces.new(r1).material_index = slot
    n = len(pts_zy)
    for i in range(n):
        j = (i + 1) % n
        b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot


def add_prism_xy_z(b, pts_xy, z0, z1, mat):
    """Extrude a 2D (x, y) polygon along Z from z0 to z1."""
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts_xy]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts_xy]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
    b.seen.bm.faces.new(r1).material_index = slot
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot


def add_roof_slope_x(b, x0, x1, z_a, y_a, z_b, y_b, thick, mat):
    """Sloped slate roof slab spanning Z from (z_a, y_a) to (z_b, y_b), extruded along X."""
    dz = z_b - z_a
    dy = y_b - y_a
    L = math.hypot(dz, dy)
    nz = -dy / L * thick
    ny = dz / L * thick
    if ny < 0:
        nz, ny = -nz, -ny
    pts = [(z_a, y_a), (z_b, y_b), (z_b + nz, y_b + ny), (z_a + nz, y_a + ny)]
    add_prism_yz_x(b, pts, x0, x1, mat)


def add_roof_slope_z(b, z0, z1, x_a, y_a, x_b, y_b, thick, mat):
    """Sloped slate roof slab spanning X from (x_a, y_a) to (x_b, y_b), extruded along Z."""
    dx = x_b - x_a
    dy = y_b - y_a
    L = math.hypot(dx, dy)
    nx = -dy / L * thick
    ny = dx / L * thick
    if ny < 0:
        nx, ny = -nx, -ny
    pts = [(x_a, y_a), (x_b, y_b), (x_b + nx, y_b + ny), (x_a + nx, y_a + ny)]
    add_prism_xy_z(b, pts, z0, z1, mat)


def add_wagon_wheel(b, cx, cy, cz, radius, axis, m):
    """Chunky 8-spoke wooden quarry-wagon wheel with iron tyre rim (axis='z' upright, or 'y' flat)."""
    rim_w = 0.09
    rim_t = 0.08
    n_seg = 8
    # Build 8 wooden felloe rim segments + iron outer tyre + 4 crossing spokes + heavy oak hub
    for i in range(n_seg):
        a0 = (i / n_seg) * math.tau
        a1 = ((i + 1) / n_seg) * math.tau
        am = (a0 + a1) * 0.5
        seg_len = 2.0 * radius * math.sin(math.pi / n_seg) + 0.03
        if axis == "z":
            # Upright wheel in XY plane at fixed Z
            p0 = (cx + math.cos(a0) * (radius - rim_t), cy + math.sin(a0) * (radius - rim_t))
            p1 = (cx + math.cos(a1) * (radius - rim_t), cy + math.sin(a1) * (radius - rim_t))
            p2 = (cx + math.cos(a1) * radius, cy + math.sin(a1) * radius)
            p3 = (cx + math.cos(a0) * radius, cy + math.sin(a0) * radius)
            add_prism_xy_z(b, [p0, p1, p2, p3], cz - rim_w * 0.5, cz + rim_w * 0.5, m["oak"])
            # Outer iron tyre band
            q0 = p3
            q1 = p2
            q2 = (cx + math.cos(a1) * (radius + 0.035), cy + math.sin(a1) * (radius + 0.035))
            q3 = (cx + math.cos(a0) * (radius + 0.035), cy + math.sin(a0) * (radius + 0.035))
            add_prism_xy_z(b, [q0, q1, q2, q3], cz - rim_w * 0.52, cz + rim_w * 0.52, m["iron"])
        else:
            # Flat horizontal wheel in XZ plane at fixed Y (sitting on tyring plate!)
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            pts_xz = [
                (cx + c0 * (radius - rim_t), cz + s0 * (radius - rim_t)),
                (cx + c1 * (radius - rim_t), cz + s1 * (radius - rim_t)),
                (cx + c1 * radius, cz + s1 * radius),
                (cx + c0 * radius, cz + s0 * radius),
            ]
            rb = [b.seen._v(*bl((px, cy - rim_w * 0.5, pz))) for px, pz in pts_xz]
            rt = [b.seen._v(*bl((px, cy + rim_w * 0.5, pz))) for px, pz in pts_xz]
            slot_oak = b.seen._slot(m["oak"])
            b.seen.bm.faces.new(list(reversed(rb))).material_index = slot_oak
            b.seen.bm.faces.new(rt).material_index = slot_oak
            for k in range(4):
                kn = (k + 1) % 4
                b.seen.bm.faces.new([rb[k], rb[kn], rt[kn], rt[k]]).material_index = slot_oak
            # Outer iron tyre ring
            tyre_xz = [
                (cx + c0 * radius, cz + s0 * radius),
                (cx + c1 * radius, cz + s1 * radius),
                (cx + c1 * (radius + 0.035), cz + s1 * (radius + 0.035)),
                (cx + c0 * (radius + 0.035), cz + s0 * (radius + 0.035)),
            ]
            rb2 = [b.seen._v(*bl((px, cy - rim_w * 0.52, pz))) for px, pz in tyre_xz]
            rt2 = [b.seen._v(*bl((px, cy + rim_w * 0.52, pz))) for px, pz in tyre_xz]
            slot_ir = b.seen._slot(m["iron"])
            b.seen.bm.faces.new(list(reversed(rb2))).material_index = slot_ir
            b.seen.bm.faces.new(rt2).material_index = slot_ir
            for k in range(4):
                kn = (k + 1) % 4
                b.seen.bm.faces.new([rb2[k], rb2[kn], rt2[kn], rt2[k]]).material_index = slot_ir

    # Central heavy oak nave hub + 4 crossing diameter spokes (8 spokes total)
    if axis == "z":
        b.box((cx, cy, cz), (0.24, 0.24, 0.24), m["oak_dark"])
        b.box((cx, cy, cz), (0.12, 0.12, 0.28), m["iron"])
        b.box((cx, cy, cz), (radius * 1.88, 0.055, 0.055), m["oak"])
        b.box((cx, cy, cz), (0.055, radius * 1.88, 0.055), m["oak"])
        # 45-degree diagonal spokes
        for sgn in (-1.0, 1.0):
            dx = (radius - 0.06) * 0.707
            dy = sgn * dx
            nx, ny = -sgn * 0.025, 0.025
            pts = [(cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny),
                   (cx + dx + nx, cy + dy + ny), (cx - dx + nx, cy - dy + ny)]
            add_prism_xy_z(b, pts, cz - 0.025, cz + 0.025, m["oak"])
    else:
        b.box((cx, cy, cz), (0.24, 0.24, 0.24), m["oak_dark"])
        b.box((cx, cy, cz), (0.12, 0.28, 0.12), m["iron"])
        b.box((cx, cy, cz), (radius * 1.88, 0.055, 0.055), m["oak"])
        b.box((cx, cy, cz), (0.055, 0.055, radius * 1.88), m["oak"])


def add_shop_window(b, cx, cy, z_face, nz, w, h, m):
    """Multi-pane stone workshop window with dressed-limestone lintel & sill."""
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    b.box((cx, cy + h * 0.5 + 0.12, z_face + nz * 0.05), (w + 0.36, 0.24, 0.14), m["stone_dressed"])
    b.box((cx, cy - h * 0.5 - 0.08, z_face + nz * 0.07), (w + 0.26, 0.14, 0.16), m["stone_dressed"])
    for sx in (-1.0, 1.0):
        b.box((cx + sx * (w * 0.5 + 0.03), cy, z_face + nz * 0.04), (0.07, h + 0.04, 0.08), m["green"])
    for mx in (-w * 0.18, w * 0.18):
        b.box((cx + mx, cy, z_face + nz * 0.055), (0.045, h, 0.04), m["green"])
    for my in (-h * 0.16, h * 0.16):
        b.box((cx, cy + my, z_face + nz * 0.055), (w, 0.045, 0.04), m["green"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp", "water"):
            rough = 0.18
        elif role in ("green", "iron", "sign_panel"):
            rough = 0.48
        else:
            rough = 0.88
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_wheelwright", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Step-Free Flagstone Workshop Floor & East Wheel-Tyring Apron ---
    b.box((0.10, 0.03, 0.15), (15.00, 0.06, 9.50), m["flags"])
    b.hit((0.10, 0.03, 0.15), (15.00, 0.06, 9.50))

    # --- 2. Main Coursed Quarry-Limestone Workshop Shell (x = -7.20..+4.20 m, z = -4.20..+4.20 m) ---
    # Front (+Z) wall with TWO open portals:
    #   - Drive-in wagon bay: x = -5.40..-1.80 m (3.60 m wide x 3.15 m tall)
    #   - Walk-in craft door: x = +1.34..+2.46 m (1.12 m wide x 2.18 m tall)
    FZ = Z1 - WT * 0.5
    BAY_X0, BAY_X1, BAY_H = -5.40, -1.80, 3.15
    SD_X0, SD_X1, SD_H = 1.34, 2.46, 2.18
    # Solid piers along +Z front wall
    for px0, px1 in ((X0, BAY_X0), (BAY_X1, SD_X0), (SD_X1, X1)):
        b.box(((px0 + px1) * 0.5, Y_EAVE * 0.5, FZ), (px1 - px0, Y_EAVE, WT), m["stone"])
        b.hit(((px0 + px1) * 0.5, Y_EAVE * 0.5, FZ), (px1 - px0, Y_EAVE, WT + 0.06))
    # Stone headers above open wagon bay & open shop door
    b.box(((BAY_X0 + BAY_X1) * 0.5, BAY_H + (Y_EAVE - BAY_H) * 0.5, FZ), (BAY_X1 - BAY_X0 + 0.04, Y_EAVE - BAY_H, WT), m["stone"])
    b.box(((SD_X0 + SD_X1) * 0.5, SD_H + (Y_EAVE - SD_H) * 0.5, FZ), (SD_X1 - SD_X0 + 0.04, Y_EAVE - SD_H, WT), m["stone"])
    # Heavy dressed-limestone lintels & jamb blocks framing wagon bay & shop door
    b.box(((BAY_X0 + BAY_X1) * 0.5, BAY_H + 0.14, Z1 + 0.04), (BAY_X1 - BAY_X0 + 0.44, 0.28, 0.14), m["oak_dark"])
    b.box(((SD_X0 + SD_X1) * 0.5, SD_H + 0.12, Z1 + 0.04), (SD_X1 - SD_X0 + 0.36, 0.24, 0.14), m["stone_dressed"])
    # Paired swung-open X-braced forest-green wagon-bay barn doors pinned outward against +Z stone piers
    for dx_s, anchor_x in ((-1.0, BAY_X0 - 0.06), (1.0, BAY_X1 + 0.06)):
        b.box((anchor_x + dx_s * 0.04, BAY_H * 0.5, Z1 + 0.88), (0.09, BAY_H - 0.08, 1.66), m["green"])
        # Iron strap hinges on open barn doors
        for hy in (0.75, 2.35):
            b.box((anchor_x + dx_s * 0.09, hy, Z1 + 0.45), (0.04, 0.08, 0.78), m["iron"])
        b.hit((anchor_x + dx_s * 0.04, BAY_H * 0.5, Z1 + 0.88), (0.14, BAY_H, 1.70))
    # Swung-open craft shop door pinned inside
    b.box((SD_X1 - 0.08, SD_H * 0.5, Z1 - 0.64), (0.06, SD_H - 0.06, 0.96), m["green"])
    # Broad 12-pane craft workshop window between wagon bay and shop door (x = -0.22 m)
    add_shop_window(b, -0.22, 1.72, Z1, 1.0, 1.92, 1.38, m)

    # Rear (-Z) stone wall with open drive-through cart portal (x = -4.90..-2.30 m, 2.60 x 2.60 m)
    RZ = Z0 + WT * 0.5
    RB_X0, RB_X1, RB_H = -4.90, -2.30, 2.62
    b.box(((X0 + RB_X0) * 0.5, Y_EAVE * 0.5, RZ), (RB_X0 - X0, Y_EAVE, WT), m["stone"])
    b.box(((RB_X1 + X1) * 0.5, Y_EAVE * 0.5, RZ), (X1 - RB_X1, Y_EAVE, WT), m["stone"])
    b.box(((RB_X0 + RB_X1) * 0.5, RB_H + (Y_EAVE - RB_H) * 0.5, RZ), (RB_X1 - RB_X0 + 0.04, Y_EAVE - RB_H, WT), m["stone"])
    b.box(((RB_X0 + RB_X1) * 0.5, RB_H + 0.12, Z0 - 0.04), (RB_X1 - RB_X0 + 0.40, 0.24, 0.14), m["oak_dark"])
    add_shop_window(b, 0.90, 1.72, Z0, -1.0, 1.92, 1.38, m)
    b.hit(((X0 + RB_X0) * 0.5, Y_EAVE * 0.5, RZ), (RB_X0 - X0, Y_EAVE, WT + 0.06))
    b.hit(((RB_X1 + X1) * 0.5, Y_EAVE * 0.5, RZ), (X1 - RB_X1, Y_EAVE, WT + 0.06))

    # West (-X = -7.20) & East (+X = +4.20) solid quarry-stone gable walls + airtight gable triangles
    for wx in (X0 + WT * 0.5, X1 - WT * 0.5):
        b.box((wx, Y_EAVE * 0.5, 0.0), (WT, Y_EAVE, Z1 - Z0), m["stone"])
        b.hit((wx, Y_EAVE * 0.5, 0.0), (WT + 0.06, Y_EAVE, Z1 - Z0))
        gable_pts = [(Z0, Y_EAVE), (Z1, Y_EAVE), (0.0, Y_RIDGE)]
        add_prism_yz_x(b, gable_pts, wx - WT * 0.5, wx + WT * 0.5, m["stone"])
    # Alternating dressed-limestone corner quoins on all 4 main shop corners
    for cx, sx in ((X0, -1.0), (X1, 1.0)):
        for cz, sz in ((Z0, -1.0), (Z1, 1.0)):
            for k in range(8):
                qy = 0.26 + k * 0.46
                lx = 0.46 if (k % 2 == 0) else 0.26
                lz = 0.26 if (k % 2 == 0) else 0.46
                b.box((cx - sx * (lx * 0.5 - 0.03), qy, cz - sz * (lz * 0.5 - 0.03)),
                      (lx, 0.34, lz), m["stone_dressed"])
    # West gable loft hay/lumber loading shutter door (y = 4.55 m) & small lower window
    b.box((X0 - 0.04, 4.75, 0.0), (0.10, 1.24, 1.04), m["green"])
    b.box((X0 - 0.04, 5.44, 0.0), (0.14, 0.18, 1.28), m["stone_dressed"])
    b.box((X0 - 0.03, 1.72, 0.0), (0.06, 1.22, 1.38), m["glass"])
    b.box((X0 - 0.05, 2.42, 0.0), (0.14, 0.20, 1.62), m["stone_dressed"])
    b.box((X0 - 0.06, 1.04, 0.0), (0.16, 0.14, 1.54), m["stone_dressed"])

    # --- 3. Welsh-Slate Main Gable Roof & Tapered Red-Brick Wheel-Tyre Forge Chimney ---
    OVER_X = 0.30
    OVER_Z = 0.42
    slope_dy = (Y_RIDGE - Y_EAVE) / Z1
    y_eave_out = Y_EAVE - slope_dy * OVER_Z
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, 0.0, Y_RIDGE, Z1 + OVER_Z, y_eave_out, 0.16, m["slate"])
    add_roof_slope_x(b, X0 - OVER_X, X1 + OVER_X, -(Z1 + OVER_Z), y_eave_out, 0.0, Y_RIDGE, 0.16, m["slate"])
    b.box((XC, Y_RIDGE + 0.15, 0.0), (X1 - X0 + OVER_X * 2.0 + 0.04, 0.12, 0.24), m["stone_dressed"])

    # Tapered Red-Brick Wheel-Tyre Heating Forge Chimney on East Gable Wall (x = +4.54, z = -1.60, top y = 7.75 m)
    CH_X, CH_Z = X1 + 0.34, -1.60
    b.box((CH_X, 1.55, CH_Z), (0.96, 3.10, 1.56), m["brick"])       # broad lower forge hearth hood base
    b.box((CH_X, 5.25, CH_Z), (0.68, 4.40, 1.04), m["brick"])       # tall tapered chimney stack
    b.box((CH_X, 7.52, CH_Z), (0.82, 0.16, 1.18), m["brick"])       # corbelled brick crown
    b.box((CH_X, 7.66, CH_Z), (0.86, 0.10, 1.22), m["stone_dressed"])
    b.hit((CH_X, 1.55, CH_Z), (1.00, 3.10, 1.60))

    # --- 4. East Open Timber-Framed Wheel-Tyring Lean-To Shed (x = +4.20..+7.40 m, z = -3.80..+3.80 m) ---
    SH_Z0, SH_Z1 = -3.80, 3.80
    # Four heavy chamfered oak outer posts on stone shoe plinths along x = +7.26 m
    for pz in (-3.64, -1.20, 1.24, 3.64):
        b.box((SHED_X1 - 0.14, 0.26, pz), (0.38, 0.48, 0.38), m["stone"])
        b.box((SHED_X1 - 0.14, 0.50 + 2.34 * 0.5, pz), (0.20, 2.34, 0.20), m["oak"])
        b.hit((SHED_X1 - 0.14, 1.45, pz), (0.38, 2.90, 0.38))
    b.box((SHED_X1 - 0.14, 2.92, 0.0), (0.22, 0.22, SH_Z1 - SH_Z0), m["oak"])
    # Sloped Welsh-slate lean-to roof spanning from east stone wall (y = 3.72) down to outer beam (y = 2.92)
    add_roof_slope_z(b, SH_Z0 - 0.24, SH_Z1 + 0.24, X1 - 0.06, 3.74, SHED_X1 + 0.28, 2.86, 0.12, m["slate"])

    # Exterior Circular Iron Wheel-Tyring Plate (x = +5.75, z = +1.70 m) with a Horizontal Spoked Wagon Wheel on top!
    b.box((5.75, 0.18, 1.70), (1.68, 0.24, 1.68), m["stone_dark"])
    b.box((5.75, 0.34, 1.70), (1.56, 0.10, 1.56), m["iron"])        # heavy cast-iron wheel hooping plate
    add_wagon_wheel(b, 5.75, 0.44, 1.70, 0.62, "y", m)              # freshly banded oak wagon wheel resting flat!
    b.hit((5.75, 0.26, 1.70), (1.72, 0.52, 1.72))

    # Brick Tyre-Heating Forge Hearth Table & Timber Water Quench Trough under east lean-to (z = -1.60..-0.20 m)
    b.box((5.45, 0.44, -1.60), (1.10, 0.82, 1.38), m["brick"])      # brick tyre-heating forge table
    b.box((5.45, 0.88, -1.60), (0.86, 0.06, 1.06), m["iron"])       # iron hearth bed
    b.box((5.95, 0.36, -3.05), (1.54, 0.64, 0.72), m["oak_dark"])   # timber wheel-cooling quench trough
    b.box((5.95, 0.62, -3.05), (1.36, 0.08, 0.54), m["water"])      # cooling quench water surface
    b.hit((5.45, 0.46, -1.60), (1.14, 0.92, 1.42))
    b.hit((5.95, 0.36, -3.05), (1.58, 0.72, 0.76))

    # --- 5. Iconic Leaning Spoked Wooden Quarry-Wagon Wheels Outside Front Stone Wall (+Z) ---
    add_wagon_wheel(b, -6.55, 0.72, Z1 + 0.16, 0.64, "z", m)
    add_wagon_wheel(b, 3.32, 0.66, Z1 + 0.16, 0.58, "z", m)

    # --- 6. Blank Signboards (`sign_panel`): Shop Fascia Above Window/Door & Hanging Corner Bracket Sign ---
    # Blank stone-wall shop signboard (`sign_panel`, 3.10 x 0.48 m) mounted cleanly below eaves above window & door
    b.box((0.85, 3.06, Z1 + 0.04), (3.26, 0.58, 0.08), m["green"])
    b.box((0.85, 3.06, Z1 + 0.085), (3.10, 0.48, 0.04), m["sign_panel"])
    # Hanging double-sided iron-bracketed shop signboard (`sign_panel`, 1.06 x 0.66 m) at front-east shop corner
    HS_X, HS_Z = 3.85, Z1 + 0.72
    b.box((HS_X, 3.22, Z1 + 0.66), (0.06, 0.06, 1.32), m["iron"])
    b.box((HS_X, 2.74, HS_Z), (0.09, 0.78, 1.18), m["green"])
    b.box((HS_X + 0.05, 2.74, HS_Z), (0.04, 0.66, 1.06), m["sign_panel"])
    b.box((HS_X - 0.05, 2.74, HS_Z), (0.04, 0.66, 1.06), m["sign_panel"])

    # --- 7. Walkable Workshop Interior (Wagon Undercarriage on Saw-Horses, Workbench, Lumber & Lamps) ---
    # Heavy oak quarry-wagon axle & bed frame resting on twin saw-horses in center-west bay (clear walk aisle around!)
    for sz_sh in (-0.95, 1.15):
        b.box((-3.85, 0.44, sz_sh), (1.36, 0.80, 0.16), m["oak_dark"])
    b.box((-3.85, 0.92, 0.10), (1.28, 0.16, 2.50), m["oak"])        # heavy oak wagon bed frame
    b.box((-3.85, 0.76, 0.10), (1.76, 0.12, 0.14), m["iron"])       # iron wagon axle beam
    b.hit((-3.85, 0.52, 0.10), (1.50, 1.04, 2.60))

    # East interior wall long oak wheelwright's workbench (x = +3.25 m, z = -2.80..+1.80 m) & seasoned ash lumber stack
    b.box((3.32, 0.86, -0.50), (0.96, 0.10, 4.60), m["oak_dark"])
    for lz in (-2.55, -0.50, 1.55):
        b.box((3.32, 0.44, lz), (0.86, 0.82, 0.10), m["oak_dark"])
    b.hit((3.32, 0.48, -0.50), (1.02, 0.96, 4.64))
    # Stacked seasoned ash wheel-felloe planks against west interior wall (x = -6.45 m)
    b.box((-6.45, 0.42, -0.80), (0.66, 0.72, 3.60), m["oak"])
    b.hit((-6.45, 0.42, -0.80), (0.72, 0.78, 3.64))
    # Warm hanging enamel workshop lamps
    for lx in (-3.60, 1.20):
        for lz in (-1.40, 1.60):
            b.box((lx, 3.55, lz), (0.05, 0.60, 0.05), m["iron"])
            b.box((lx, 3.18, lz), (0.36, 0.16, 0.36), m["lamp"])

    # --- 8. Export & Previews ---
    notes = (
        "Standing List Round 22 (3/4): 1852 Stanehollow Quarry Wagon & Wheelwright's Shop "
        "(`stanehollow_wheelwright`, ~15.20 x 10.60 x 7.75 m, +Z wagon-bay front, 2 parts "
        "`stanehollow_wheelwright` + `solid-colonly`, role `sign_panel`). Coursed grey quarry-limestone "
        "wainwright shop with alternating dressed-limestone quoins, Welsh-slate gable roof & 7.75 m "
        "tapered brick tyre-forge chimney; wide open 3.60 x 3.15 m drive-in wagon bay with swung-open "
        "X-braced green doors, open +Z craft doorway & -Z drive-through exit; open east timber lean-to "
        "wheel-tyring shed housing a circular iron hooping plate with horizontal spoked wheel, brick "
        "forge hearth & water quench trough; leaning spoked oak wagon wheels outside, interior wagon "
        "frame on saw-horses, workbench & blank bay/hanging `sign_panel`s."
    )
    record = oc.export("stanehollow_wheelwright", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_wheelwright", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.10, 3.10, 0.0)))
    print(f"Built stanehollow_wheelwright: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
