#!/usr/bin/env python3
"""Oxgate's crossroads strip, a pad at a time, as Godot scenes (docs/towns/oxgate.md, detail drawing 6; walaby,
2026-12-15: "Yes, start Crossroads").

    python tools/make_oxgate_crossroads.py      writes mods/base/blocks/oxgate_strip_<row><w|e>.tscn and checks them

The strip lines the highway (col_-4_2, x -6450) from Rail Street to Maple Street: a row every 100 m, one business
each side, each on its own pad with a forecourt to the highway (tools/plan_oxgate_crossroads.py STRIP: its name,
width along the highway, depth and forecourt). The rows are the game's squares: west of the highway square -65,
east of it -64, so a pad is a block, and the game draws the side streets round it. Each building is Gemini's model
for it (staging/gemini/models.md), turned to face the highway, its front where the drawing has it: the forecourt's
depth back from the highway's edge in the drawing (x -6470 west, -6430 east, the highway at its planned 40 m; it is
two lanes on the map today, so the forecourt is 9 m deeper until it is widened). Do not edit a scene by hand:
change this and run it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_crossroads as C                          # noqa: E402  (the drawing: STRIP, HWY_X, W_HWY)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
LOT = 39.0                  # the lot's edge from the block's middle (core/square.gd LOT; the kerb is at 43)
CELL = 100.0
# A business's model: (its file, its footprint along its own x (the front's width) and z (its depth), its height[, zero's offset]).
MODELS = {"tire shop": ("kit_tire_shop", 24.0, 18.0, 6.8), "medical supply": ("kit_medical_supply", 30.0, 16.0, 6.4),
          "motel": ("kit_motor_court", 60.0, 12.0, 8.5), "pharmacy": ("kit_roadside_pharmacy", 30.0, 24.0, 7.9),
          "car dealer": ("kit_showroom", 34.0, 20.0, 8.7), "fast food": ("kit_drive_in_cafe", 12.0, 20.0, 5.7),
          "gas station": ("kit_gas_station", 18.0, 17.0, 6.1, 0.3), "bank": ("kit_branch_bank", 20.0, 18.0, 6.7),
          "drugstore": ("kit_drugstore", 30.0, 22.0, 7.4),
          "diner": ("kit_roadside_diner", 9.0, 18.0, 5.2),
          "strip mall": ("kit_strip_mall_unit", 36.0, 14.2, 5.4, 0.6, 6), "muffler shop": ("kit_muffler_shop", 22.0, 16.0, 6.3),
          "car wash": ("kit_tunnel_wash", 10.0, 26.0, 6.4), "shoe outlet": ("kit_shoe_outlet", 30.0, 20.0, 7.8),
          "used cars": ("kit_used_car_office", 14.0, 10.0, 5.0)}
# (A sixth: how many of the model stand side by side, every BAY metres, to make the drawing's building. A strip mall is
# six of Gemini's 6 m bays, each a 6 by 11 m shop with a 2.2 m covered walk in front: its front 7.7 m before its zero;
# the drawing's 14.2 m depth takes a metre of stoop at the back doors, so its zero is 0.6 m behind the middle.)
BAY = 6.0
# The forecourt's parking (walaby, 2026-12-15, to bays and cars on the lots: "you pretty much nailed it"): two rows of
# bays square to the highway, one against the building's front and one across a 7 m aisle, painted as the old city's
# car dealer has them (white lines 0.12 by 5.4 m every 2.7 m, core/blocks/paint.gd), each row at most ROW_MOST long so a
# block keeps under the game's 40 painted rectangles. Some bays hold a parked car (core/blocks/spawn.gd); a dealer's
# lot is full of its stock. A gas station's forecourt is its pumps and a car wash's its queue: no bays there.
STALL, STALL_W, AISLE, ROW_MOST = 5.4, 2.7, 7.0, 32.0
LINE = "Color(0.9, 0.9, 0.88, 1)"
NO_BAYS = ("gas station", "car wash")
STOCK = ("car dealer", "used cars")
CARS = ["base:sedan", "base:sedan", "base:pickup"]
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.1, 0.1, 0.11, 1)",
           "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
# (A fifth number: how far the model's zero lies behind its footprint's middle. The gas station's zero is its forecourt's
# middle, its pad running from 8.2 m behind it to 8.8 m in front: art/kit_gas_station.py.)
ASPHALT = "Color(0.24, 0.24, 0.25, 1)"
BEHIND = 6.0                # the pad's asphalt reaches this far behind the building (a way round it to its back door)
# The pads in the order they are built: (the row's north street, z; the side of the highway). BUILT says how many stand.
ORDER = [(7550, "west"), (7550, "east"), (7650, "west"), (7650, "east"), (7750, "west"), (7750, "east"), (7850, "west"), (7850, "east"), (7950, "west"), (7950, "east"), (8050, "west"), (8050, "east"), (8150, "west"), (8150, "east"), (8250, "west"), (8250, "east"), (8350, "west"), (8350, "east")]
BUILT = 18

FACE_E = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, 0, %s)"      # the kit's +Z front turned to face east (+x)
FACE_W = "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, 0, %s)"      # and west (-x)
FACE_S = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)"


def block_name(row, side):
    return "oxgate_strip_%d%s" % ((row - C.ROWS[0]) // 100 + 1, side[0])


def square(row, side):
    return [int((C.HWY_X - CELL / 2) // CELL) if side == "west" else int((C.HWY_X + CELL / 2) // CELL), (row + 50) // 100]


def plan(row, side):
    """The building: (name, model, x, z, facing), its front's x, and the asphalt pad (x0, x1), in the block's own metres."""
    name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
    model = MODELS[name]
    off = model[4] if len(model) > 4 else 0.0
    sq = square(row, side)
    mid_x = sq[0] * CELL
    if side == "west":                                      # faces east, to the highway
        edge = C.HWY_X - C.W_HWY / 2 - mid_x                # the drawing's highway edge, from the block's middle
        front = edge - fore
        x = front - d / 2 - off
        pad = (front - d - BEHIND, LOT)
        face = FACE_E
    else:
        edge = C.HWY_X + C.W_HWY / 2 - mid_x
        front = edge + fore
        x = front + d / 2 + off
        pad = (-LOT, front + d + BEHIND)
        face = FACE_W
    return (name, model, x, 0.0, face), front, pad


def bays(row, side):
    """The forecourt's bay lines [(x, z)] (each 0.12 by STALL, along x) and its parked cars [(x, z, kind, colour)]."""
    import random
    name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
    if name in NO_BAYS:
        return [], []
    (_, _, _, _, _), front, _pad = plan(row, side)
    sgn = 1 if side == "west" else -1                       # the forecourt lies this way of the front, along x
    n = int(min(w + 6.0, ROW_MOST) // STALL_W)              # stalls a row: the front's width and a little, at most ROW_MOST
    z0 = -n * STALL_W / 2
    rows = [front + sgn * (0.5 + STALL / 2), front + sgn * (0.5 + STALL + AISLE + STALL / 2)]
    rows = [r for r in rows if abs(r) + STALL / 2 <= LOT]   # (a row that would leave the lot is left out)
    lines = [(r, z0 + i * STALL_W) for r in rows for i in range(n + 1)]
    rnd = random.Random(row * 2 + (0 if side == "west" else 1))
    stalls = [(r, z0 + (i + 0.5) * STALL_W) for r in rows for i in range(n)]
    full = 0.8 if name in STOCK else 0.25
    cars = [(x, z, rnd.choice(CARS), rnd.choice(COLOURS)) for x, z in stalls if rnd.random() < full]
    return lines, cars


def write(row, side):
    nm = block_name(row, side)
    (name, model, x, z, face), front, pad = plan(row, side)
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]',
           '[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model[0], model[0]), '',
           '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")',
           'title = "The %s, the highway strip, Oxgate"' % name, 'ground_color = Color(0.36, 0.4, 0.26, 1)', 'street_fill = 0.3',
           'metadata/_about = "A pad of Oxgate\'s highway strip (docs/towns/oxgate.md, detail drawing 6): the %s on its own lot, its forecourt '
           'to the highway. Written by tools/make_oxgate_crossroads.py: do not edit by hand."' % name, '',
           '[node name="Pad" type="Node3D" parent="."]', 'transform = ' + FACE_S % (round((pad[0] + pad[1]) / 2, 2), 0.0),
           'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(pad[1] - pad[0], 2), 2 * LOT), 'color = %s' % ASPHALT, '',
           '[node name="Buildings" type="Node3D" parent="."]', '']
    units = model[5] if len(model) > 5 else 1
    for k in range(units):                                  # a strip mall's bays along the front, every BAY metres
        along = (k - (units - 1) / 2) * BAY
        out += ['[node name="%s%s" parent="Buildings" instance=ExtResource("%s")]' % (name.title().replace(" ", ""), k + 1 if units > 1 else "", model[0]),
                'transform = ' + face % (round(x, 2), round(z + along, 2)), 'metadata/pad = "%s"' % name.replace(" ", "_"),
                'metadata/height = %s' % model[3], 'metadata/walk_in = true', '']
    lines, cars = bays(row, side)
    if lines:
        out += ['[node name="Bays" type="Node3D" parent="."]', '']
    for i, (bx, bz) in enumerate(lines):
        out += ['[node name="Bay%d" type="Node3D" parent="Bays"]' % (i + 1), 'transform = ' + FACE_S % (round(bx, 2), round(bz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, 0.12)' % STALL, 'color = %s' % LINE, '']
    if cars:
        out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for i, (cx, cz, kind, colour) in enumerate(cars):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (i + 1),
                'transform = ' + (FACE_E if (i + row // 100) % 2 else FACE_W).replace(", 0, %s)", ", 0.3, %s)") % (round(cx, 2), round(cz, 2)),
                'script = ExtResource("spawn")', 'thing = "%s"' % kind, 'use_color = true', 'color = %s' % colour, '']
    path = os.path.join(OUT, nm + ".tscn")
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("OXGATE_STRIP: wrote %s (the %s)" % (os.path.relpath(path, os.path.join(HERE, "..")), name))


def cells():
    """The map's cells for the pads built so far (tools/make_region.py)."""
    return [{"at": square(r, s), "block": "base:" + block_name(r, s)} for r, s in ORDER[:BUILT]]


def check():
    """Each building in its lot, facing the highway with the drawing's forecourt before it, the pad's asphalt from
    behind it to the highway, the model as wide and deep as the drawing's building."""
    ok = True
    for row, side in ORDER[:BUILT]:
        name, w, d, fore = C.STRIP[row][0 if side == "west" else 1]
        (nm, model, x, z, face), front, pad = plan(row, side)
        sgn = 1 if side == "west" else -1                   # which way the front faces, along x
        off = model[4] if len(model) > 4 else 0.0
        x0, x1 = sorted((x + sgn * off - d / 2, x + sgn * off + d / 2))
        inside = -LOT <= x0 and x1 <= LOT and w / 2 <= LOT
        facing = (face is FACE_E) == (side == "west") and abs(x + sgn * (d / 2 + off) - front) < 0.01
        sized = abs(model[1] - w) < 0.01 and abs(model[2] - d) < 0.01
        edge = (C.HWY_X - sgn * C.W_HWY / 2) - square(row, side)[0] * CELL
        forecourt = sgn * (edge - front)
        paved = pad[0] <= min(x0, x1) and pad[1] >= max(x0, x1) and (pad[1] >= LOT if side == "west" else pad[0] <= -LOT)
        lines, cars = bays(row, side)
        bx0 = min(front, LOT if side == "west" else -LOT)
        bx1 = max(front, LOT if side == "west" else -LOT)
        in_fore = all(bx0 <= bx - STALL / 2 and bx + STALL / 2 <= bx1 and abs(bz) <= LOT for bx, bz in lines)
        parked = all(any(abs(cx - bx) < 0.01 for bx, _ in lines) for cx, _, _, _ in cars)
        painted = 1 + len(lines) <= 40
        if name not in NO_BAYS:
            print("  %s: %d bay lines in %d rows in the forecourt%s, %d cars parked in them; %d of 40 painted rectangles"
                  % (block_name(row, side), len(lines), len(set(x for x, _ in lines)), "" if in_fore else " (OUTSIDE IT)", len(cars), 1 + len(lines)))
        good = inside and facing and sized and abs(forecourt - fore) < 0.01 and paved and in_fore and parked and painted and (bool(lines) or name in NO_BAYS)
        ok = ok and good
        print("  %s: the %s, %.0f by %.0f m, %s, %s the highway, a %.0f m forecourt in the drawing (%.0f wanted) and %.0f m to the kerb today; the pad %s"
              % (block_name(row, side), name, w, d, "in its lot" if inside else "OUTSIDE ITS LOT", "facing" if facing else "NOT FACING",
                 forecourt, fore, LOT - front if side == "west" else front + LOT, "from behind it to the highway" if paved else "WRONG"))
    print("OXGATE_STRIP: %s (%d of %d pads)" % ("PASS" if ok else "FAIL", BUILT, len(ORDER)))
    return ok


def last_view():
    """A view of the newest pad for the picture tool."""
    import json
    row, side = ORDER[BUILT - 1]
    sq = square(row, side)
    cx, cz = sq[0] * CELL, sq[1] * CELL
    sgn = 1 if side == "west" else -1
    path = os.path.join(HERE, "..", ".test", "oxgate_strip_last_view.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump([{"name": "s_" + block_name(row, side), "from": [cx + sgn * 120, 60, cz + 90], "at": [cx, 3, cz], "hour": 15.0, "settle": 8.0},
               {"name": "s_" + block_name(row, side) + "_road", "from": [C.HWY_X + sgn * 6, 1.7, cz + 40], "at": [cx, 3, cz], "hour": 15.0, "settle": 8.0}],
              open(path, "w"))


if __name__ == "__main__":
    for r, s in ORDER[:BUILT]:
        write(r, s)
    last_view()
    sys.exit(0 if check() else 1)
