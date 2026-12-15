#!/usr/bin/env python3
"""Oxgate's hospital and its medical blocks, as Godot scenes, from detail drawing 6 (docs/towns/oxgate.md, items 27 and
9: "the hospital, at the crossroads on the east side, its emergency entrance off the cross street behind it, clear of
the shops' queue; medical offices round it, Beepis's name on a wing"; walaby, 2026-12-15: "The hospital").

    python tools/make_oxgate_hospital.py        writes mods/base/blocks/oxgate_hospital_<col><row>.tscn and checks them

The drawing makes the hospital one superblock, Thirteenth to Sixteenth Street and Station Street to University Avenue:
six of the game's squares (x -63 to -61, z 77 and 78). They say "roads": false, so no street runs between them, and the
streets round them are the map's own (ROADS, put into region.json's "roads" by tools/make_region.py): a street is drawn
along a square's side if either square there wants one, or if the map lists it. The land there is flat (31.5 to 31.6 m
at every corner), so a building may reach over its square's edge: the hospital is 160 m long. Each building is Gemini's
model for it, built to stand unturned on its drawing rectangle (art/oxgate_hospital.py, oxgate_emergency.py,
oxgate_hospital_wing.py), and is placed in the square that holds its middle. Do not edit a scene by hand: change this
and run it.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import plan_oxgate_crossroads as C                          # noqa: E402  (the drawing)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
CELL = 100.0
COLS, ROWS = (-63, -62, -61), (77, 78)                      # the superblock's squares
TITLE = "Oxgate County Hospital"
# Each building: the drawing's label, Gemini's model, its height (for the game's far view).
MODELS = {"hospital": ("oxgate_hospital", 26.0), "emergency": ("oxgate_emergency", 10.0), "wing": ("oxgate_hospital_wing", 18.3)}
ASPHALT, LINE = "Color(0.24, 0.24, 0.25, 1)", "Color(0.9, 0.9, 0.88, 1)"
STALL, STALL_W = 5.4, 2.7
CARS = ["base:sedan", "base:sedan", "base:pickup"]
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.1, 0.1, 0.11, 1)",
           "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
# The map's own streets round the superblock, as runs of the grid's corners (corner (i, j) is at ((i - 0.5) * 100,
# (j - 0.5) * 100)): Station Street (z 7650), University Avenue (z 7850), Sixteenth Street (x -6050).
ROADS = [[[-63, 77], [-60, 77]], [[-63, 79], [-60, 79]], [[-60, 77], [-60, 79]]]


def rect(label, use=None):
    """The drawing's rectangle with this label: (x0, z0, x1, z1), in metres."""
    L = C.layout()
    for r in L["buildings"] + L["lots"]:
        if r["label"] == label and (use is None or r["use"] == use):
            xs, zs = [q[0] for q in r["poly"]], [q[1] for q in r["poly"]]
            return min(xs), min(zs), max(xs), max(zs)
    raise KeyError(label)


def square_of(x, z):
    return int((x + CELL / 2) // CELL), int((z + CELL / 2) // CELL)


def name_of(i, j):
    return "oxgate_hospital_%s%d" % ("abc"[COLS.index(i)], ROWS.index(j) + 1)


def drive():
    """The hospital's drive, the drawing's fire lane along z 7775 from Thirteenth to Sixteenth Street: (x0, z0, x1, z1)."""
    for s in C.layout()["streets"]:
        if s["kind"] == "works" and len(s["line"]) == 2 and s["line"][0][1] == s["line"][1][1] == 7775:
            (x0, z), (x1, _) = s["line"]
            return x0, z - s["w"] / 2, x1, z + s["w"] / 2
    raise KeyError("the hospital's drive")


def apron():
    """The ambulances' way from Station Street's kerb to the emergency canopy: the width of the canopy's lane and more."""
    ex0, ez0, ex1, ez1 = rect("emergency")
    return ex0 + 10.0, C.ER_DOOR[1], ex1 - 10.0, ez0


def plan():
    """Everything in the superblock, in world metres: buildings [(label, model, x, z, rect)], paint [(name, rect, colour)],
    bay lines [(x, z, length along z)] and cars [(x, z, kind, colour)]."""
    builds = [(lab, MODELS[lab], (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, r) for lab in MODELS for r in [rect(lab)]]
    paint = [("Drive", drive(), ASPHALT), ("Apron", apron(), ASPHALT)]
    lines, cars = [], []
    rnd = random.Random(27)
    for lab in ("visitors", "staff"):
        r = rect(lab)
        paint.append((lab.title() + "Lot", r, ASPHALT))
        zc = (r[1] + r[3]) / 2                              # one double row of bays down its middle, its lines shared
        n = int((r[2] - r[0] - 2.0) // STALL_W)
        x0 = (r[0] + r[2]) / 2 - n * STALL_W / 2
        lines += [(x0 + i * STALL_W, zc, 2 * STALL) for i in range(n + 1)]
        for i in range(n):
            for s in (-1, 1):
                if rnd.random() < (0.55 if lab == "staff" else 0.4):
                    cars.append((x0 + (i + 0.5) * STALL_W, zc + s * STALL / 2, rnd.choice(CARS), rnd.choice(COLOURS)))
    return builds, paint, lines, cars


def write_square(i, j, builds, paint, lines, cars):
    nm = name_of(i, j)
    mx, mz = i * CELL, j * CELL
    mine = lambda x, z: square_of(x, z) == (i, j)
    here_b = [b for b in builds if mine(b[2], b[3])]
    here_l = [l for l in lines if mine(l[0], l[1])]
    here_c = [c for c in cars if mine(c[0], c[1])]
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (b[1][0], b[1][0]) for b in here_b]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % TITLE,
            'ground_color = Color(0.36, 0.42, 0.27, 1)', 'more = {"roads": false, "paint_reach": 50}',
            'metadata/_about = "A square of Oxgate County Hospital\'s superblock (docs/towns/oxgate.md, detail drawing 6): no streets of its own '
            'inside the superblock, the map\'s round it. Written by tools/make_oxgate_hospital.py: do not edit by hand."', '',
            '[node name="Paint" type="Node3D" parent="."]', '']
    k = 0
    for pname, (x0, z0, x1, z1), colour in paint:              # each rectangle's part in this square
        a0, b0 = max(x0, mx - CELL / 2), max(z0, mz - CELL / 2)
        a1, b1 = min(x1, mx + CELL / 2), min(z1, mz + CELL / 2)
        if a1 - a0 < 0.05 or b1 - b0 < 0.05:
            continue
        k += 1
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % pname,
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round((a0 + a1) / 2 - mx, 2), round((b0 + b1) / 2 - mz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(a1 - a0, 2), round(b1 - b0, 2)), 'color = %s' % colour, '']
    for n, (x, z, length) in enumerate(here_l):
        out += ['[node name="Bay%d" type="Node3D" parent="Paint"]' % (n + 1),
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round(x - mx, 2), round(z - mz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(0.12, %s)' % length, 'color = %s' % LINE, '']
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for lab, model, x, z, r in here_b:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (lab.title(), model[0]),
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round(x - mx, 2), round(z - mz, 2)),
                'metadata/pad = false', 'metadata/height = %s' % model[1], 'metadata/walk_in = true', '']
    if here_c:
        out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (x, z, kind, colour) in enumerate(here_c):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1),
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0.3, %s)' % (round(x - mx, 2), round(z - mz, 2)),
                'script = ExtResource("spawn")', 'thing = "%s"' % kind, 'use_color = true', 'color = %s' % colour, '']
    path = os.path.join(OUT, nm + ".tscn")
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return nm, len(here_b), k + len(here_l), len(here_c)


def cells():
    """The map's cells for the superblock (tools/make_region.py)."""
    return [{"at": [i, j], "block": "base:" + name_of(i, j)} for j in ROWS for i in COLS
            if os.path.exists(os.path.join(OUT, name_of(i, j) + ".tscn"))]


def roads():
    """The map's own streets round it (tools/make_region.py, region.json "roads")."""
    return ROADS if cells() else []


def check():
    """The buildings inside the superblock and clear of each other and of the drive and the car parks; the emergency
    door on Station Street's kerb with its apron to the canopy; both car parks on the drive; each square under 40
    painted rectangles; the streets round it run the superblock's whole outline but the west, which the strip draws."""
    ok = True
    builds, paint, lines, cars = plan()
    sx0, sz0 = min(COLS) * CELL - CELL / 2, min(ROWS) * CELL - CELL / 2
    sx1, sz1 = max(COLS) * CELL + CELL / 2, max(ROWS) * CELL + CELL / 2
    hit = lambda a, b: a[0] < b[2] - 0.05 and b[0] < a[2] - 0.05 and a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05
    rects = [(b[0], b[4]) for b in builds]
    outside = [n for n, r in rects if r[0] < sx0 or r[1] < sz0 or r[2] > sx1 or r[3] > sz1]
    over = [(a[0], b[0]) for x, a in enumerate(rects) for b in rects[x + 1:] if hit(a[1], b[1])]
    on_paint = [(n, p[0]) for n, r in rects for p in paint if p[0] != "Apron" and hit(r, p[1])]
    er = rect("emergency")
    ap = apron()
    door = abs(ap[1] - C.ER_DOOR[1]) < 0.01 and abs(ap[3] - er[1]) < 0.01 and er[0] < C.ER_DOOR[0] < er[2]
    dv = drive()
    lots = [rect(l) for l in ("visitors", "staff")]
    reached = all(l[1] <= dv[3] + 7.0 and l[0] < dv[2] and dv[0] < l[2] for l in lots)
    counts = [write_square(i, j, builds, paint, lines, cars) for j in ROWS for i in COLS]
    heavy = [c[0] for c in counts if c[2] > 40]
    good = not outside and not over and not on_paint and door and reached and not heavy
    print("  %s: %d buildings in %d squares, outside %s, overlapping %s, on the drive or a car park %s" % (TITLE, len(rects), len(counts), outside or "none", over or "none", on_paint or "none"))
    print("  the emergency door on Station Street's kerb, its apron to the canopy: %s; both car parks on the drive: %s; %d stalls, %d cars" % (door, reached, 2 * (len(lines) - 2), len(cars)))
    for nm, nb, np_, nc in counts:
        print("  %s: %d buildings, %d painted rectangles of 40, %d cars" % (nm, nb, np_, nc))
    ok = ok and good
    print("OXGATE_HOSPITAL: %s" % ("PASS" if ok else "FAIL"))
    return ok


if __name__ == "__main__":
    sys.exit(0 if check() else 1)
