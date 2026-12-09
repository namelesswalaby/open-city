"""Writes Wyrlstone State Prison, the state's maximum-security prison, west of Megacorp's robot works,
one block scene a square (the PC's item 331; walaby, 2026-12-08: "if we want consequences, we will
need a prison. why dont we pit it here near the robot factory?"; "no we would have a county jail for
minor stuff. the prison is for capital crimes."):

  mods/base/blocks/prison_<col><row>.tscn   col a to f west to east (squares i -81 to -76),
                                            row 1 to 4 north to south (squares j 0 to 3)

    python tools/make_prison.py            then python tools/make_region.py puts them on the map
    python tools/make_prison.py --check    checks the plan and the map, writes nothing

Where: on open land north of the east-west motorway, near the map's west edge, just west of the
MRMC (tools/make_mrmc.py, x -7450 to -6450), with a square of field between them. The country road
col_-5_1 (x -8050) runs down between the staff houses (west of it) and the prison (east of it), and
has its own junction with the motorway at z 300 to 500: that is the road in off the motorway's slip.
row_0_1 (z -50) runs along the north edge, past the visitors' car park. The square [-80, 3] is left
out because the junction's north-east ramp runs through it.

Inside the wire (every square but H and K): a double fence, chain-link with razor wire, the outer
5 m in from the wire's edge and the inner 15 m in, a sterile strip of 10 m between; a watchtower
with a searchlight in the strip at each outer corner of the wire; a gatehouse with the sally port
in both fences on col_-5_1; the visitors' block in both fences on the car park. Outside the wire:
the staff houses (H) across the road, the visitors' car park and the prison bus's stop (K).

Climbable where an escape would climb (the climb's "most" is 2.4 m, mods/base/movement): bins stand
against the inner fence in the yard (1.5 m, then the fence's 3.8 m top is 2.3 m up), and a skip by
the laundry's lean-to (roof 2.3 m). The outer fence has nothing beside it: crossing the strip is a
job for a crew (cut, ram, a ladder), which is the police design's (the Mac's item 252). The drains
under the yard are grates only for now.

The models are art/prison.py's (python art/build.py prison), with Wendwater's car park (unbranded).
This only places them: change the plan or the numbers here and run it, do not hand-edit the scenes.
tools/make_region.py imports cells() from here, so the map and the scenes never disagree.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")

I0, J0 = -81, 0              # the north-west square
# The plan, north row first (j 0 to 3), west to east (i -81 to -76). "." is no square of the prison.
# Outside the wire: H staff houses, K the visitors' car park and the bus stop. Inside: G the
# gatehouse (its sally port on the west side), V the visitors' block (its door through the wire on the
# west side), C a cell block, A the governor's office and admin, M the canteen, W the workshop, Y the
# exercise yard (court, weights, drains, bins against the fence), I the infirmary, L the laundry, P the
# chapel.
PLAN = [
    "HKVCC.",
    "HGACC.",
    ".MWYYI",
    "..LYYP",
]
OUTSIDE = "HK"
KINDS = {"H": "staff houses", "K": "visitors' car park", "G": "gatehouse", "V": "visitors' block", "C": "cell block",
         "A": "the governor's office", "M": "canteen", "W": "workshop", "Y": "exercise yard", "I": "infirmary",
         "L": "laundry", "P": "chapel"}
GROUND = {"H": "Color(0.37, 0.47, 0.27, 1)", "Y": "Color(0.36, 0.37, 0.38, 1)", "default": "Color(0.52, 0.52, 0.50, 1)"}
FENCES = (5.0, 15.0)         # the outer and the inner fence stand this far in from the wire's edge
FENCE_LEN = 10.0
GATES = {"G": ("w", 30.0), "V": ("w", 30.0)}   # which side of the square has a gap in both fences, and how wide
WHERE = {"x": -7800.0, "z": 150.0, "reach": 500.0}   # just west of the MRMC, north of the motorway
TOWER_AT = 40.0              # a tower stands in the strip at (+-40, +-40) of an outer corner
TOWER_TOP = 12.0             # its searchlight's height

MODELS = {   # the name in a scene: the model's file
    "cellblock": "prison_cellblock", "gatehouse": "prison_gatehouse", "canteen": "prison_house_canteen",
    "workshop": "prison_house_workshop", "infirmary": "prison_house_infirmary", "governor": "prison_house_governor",
    "laundry": "prison_house_laundry", "visitors": "prison_house_visitors", "chapel": "prison_chapel",
    "tower": "prison_tower", "fence": "prison_fence", "court": "prison_court", "hoop": "prison_hoop",
    "weights": "prison_weights", "bin": "prison_bin", "grate": "prison_grate", "staff": "prison_staff",
    "stop": "prison_stop", "sign": "prison_sign", "car_park": "pharma_car_park",
}
HEIGHTS = {"cellblock": 11.6, "gatehouse": 8.4, "canteen": 4.8, "workshop": 4.8, "infirmary": 8.8, "governor": 12.8,
           "laundry": 10.6, "visitors": 4.8, "chapel": 12.3, "tower": 11.8, "staff": 5.2}
FLAT = ("court", "hoop", "weights", "bin", "grate", "stop", "sign", "car_park", "fence", "tower")   # no pad
LIT = {"cellblock": 0.5, "gatehouse": 0.8, "canteen": 0.6, "workshop": 0.5, "infirmary": 0.7, "governor": 0.6,
       "laundry": 0.5, "visitors": 0.7, "chapel": 0.4, "tower": 1.0, "staff": 0.6}

# What stands on each kind of square: (model, yaw in degrees, x, z). Yaw 90 turns a model's front
# (south) to face east, -90 west, 180 north.
STANDS = {
    "H": [("staff", 90, 28.0, z) for z in (-33.0, -11.0, 11.0, 33.0)],
    "K": [("car_park", 0, 8.0, -14.0), ("car_park", 0, 8.0, 22.0), ("stop", -90, -44.0, 18.0), ("sign", 90, -42.0, -28.0)],
    "G": [("gatehouse", 0, -38.0, 0.0)],
    "V": [("visitors", -90, -44.0, 0.0)],
    "C": [("cellblock", 0, 0.0, 15.0)],
    "A": [("governor", 0, 0.0, 12.0)],
    "M": [("canteen", 0, 0.0, 12.0)],
    "W": [("workshop", 0, 0.0, 14.0)],
    "I": [("infirmary", 0, 0.0, 9.0)],
    "L": [("laundry", 0, -6.0, 10.0), ("bin", 0, 12.0, 6.8)],
    "P": [("chapel", 0, 0.0, 6.0)],
    "Y": [],
}
# The yard's four squares, by where they are in it (the court and the weights north, the bins by the
# south fence); filled in by yard() from the plan.
YARD_NW = [("court", 0, 0.0, 0.0), ("hoop", 0, 0.0, -13.9), ("hoop", 180, 0.0, 13.9), ("grate", 0, 20.0, 20.0)]
YARD_NE = [("weights", 0, 0.0, 0.0), ("grate", 0, -20.0, 20.0)]
YARD_S = [("grate", 0, 0.0, -10.0), ("bin", 0, -20.0, 34.0), ("bin", 0, 20.0, 34.0)]
LAMPS = {    # lamp posts (core/blocks/lamp.gd), (x, z, yaw)
    "H": [(44.0, -22.0, 90), (44.0, 22.0, 90)], "K": [(-30.0, 0.0, 90), (30.0, 0.0, -90)],
    "G": [(-20.0, -12.0, 90), (-20.0, 12.0, 90)], "V": [(-24.0, 16.0, 90)],
    "C": [(-30.0, 28.0, 0), (30.0, 28.0, 0)], "A": [(25.0, 25.0, 0)], "M": [(25.0, 25.0, 0)], "W": [(28.0, 25.0, 0)],
    "I": [(-25.0, 25.0, 0)], "L": [(-25.0, 25.0, 0)], "P": [(20.0, 20.0, 0)],
    "Y": [(-25.0, -25.0, 45), (25.0, 25.0, 225), (-25.0, 25.0, 135), (25.0, -25.0, -45)],
}
WIRE_LAMPS = [(-30.0, -30.0, 45), (30.0, 30.0, 225), (30.0, -30.0, -45), (-30.0, 30.0, 135)]   # every square inside the wire but the yard, lit like a works
LIGHTS = {"C": [(-20.0, 8.0, 0.0), (0.0, 8.0, 0.0), (20.0, 8.0, 0.0)]}    # the cell block's hall (x, y, z), always on


def xf(yaw, x, z, y=0.0, sx=1.0):
    """A turn about the upright by `yaw`, the model first stretched `sx` times along its own x."""
    a = math.radians(yaw)
    c, s = round(math.cos(a), 6), round(math.sin(a), 6)
    return "Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (round(c * sx, 6), s, round(-s * sx, 6), c, x, y, z)


def squares():
    """[(i, j, letter)] for every square of the prison (not the "." ones)."""
    return [(I0 + c, J0 + r, ch) for r, row in enumerate(PLAN) for c, ch in enumerate(row) if ch != "."]


def name_of(i, j):
    return "prison_%s%d" % ("abcdef"[i - I0], j - J0 + 1)


def middle():
    """The middle of the wire in metres [x, z] (the squares inside it)."""
    inside = [(i, j) for i, j, ch in squares() if ch not in OUTSIDE]
    return [sum(i for i, _ in inside) * 100.0 / len(inside), sum(j for _, j in inside) * 100.0 / len(inside)]


def cells():
    """The map's "cells" for the prison (tools/make_region.py): each square whose scene is written."""
    return [{"at": [i, j], "block": "base:" + name_of(i, j)} for i, j, _ in squares()
            if os.path.exists(os.path.join(BLOCKS, name_of(i, j) + ".tscn"))]


def letter(i, j):
    c, r = i - I0, j - J0
    return PLAN[r][c] if 0 <= r < len(PLAN) and 0 <= c < len(PLAN[0]) else "."


def inside(i, j):
    return letter(i, j) not in "." + OUTSIDE


STEP = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}


def side_ends(i, j, side, inset):
    """Where one ring of the wire along this square's outer side begins and ends (along it)."""
    di, dj = STEP[side]
    along = (1, 0) if side in ("n", "s") else (0, 1)
    ends = []
    for sgn in (-1, 1):
        ni, nj = i + along[0] * sgn, j + along[1] * sgn
        if not inside(ni, nj):
            ends.append(sgn * (50.0 - inset))          # an outer corner
        elif inside(ni + di, nj + dj):
            ends.append(sgn * (50.0 + inset))          # an inner corner
        else:
            ends.append(sgn * 50.0)                    # straight on
    return ends


def fence_pieces(i, j, ch, inset):
    """[(yaw, x, z)] for one ring of the wire on this square's outer sides, `inset` m in from the edge.
    At each end a side stops `inset` short (an outer corner), meets the next square's (straight on) or
    runs `inset` into the next square (an inner corner), so the lengths are all whole pieces."""
    out = []
    if not inside(i, j):
        return out
    edge = 50.0 - inset
    for side, (di, dj) in STEP.items():
        if inside(i + di, j + dj):
            continue
        ends = side_ends(i, j, side, inset)
        gate = GATES.get(ch)
        runs = [(ends[0], -gate[1] / 2), (gate[1] / 2, ends[1])] if gate and gate[0] == side else [ends]
        at = (50.0 - inset) * (dj if side in ("n", "s") else di)
        for a, b in runs:              # each run in whole pieces, stretched alike to fill it exactly
            n = max(1, int(math.ceil((b - a) / FENCE_LEN - 0.01)))
            step = (b - a) / n
            for q in range(n):
                k = a + step * (q + 0.5)
                out.append((0, k, at, step / FENCE_LEN) if side in ("n", "s") else (90, at, k, step / FENCE_LEN))
    return out


def towers(i, j):
    """[(x, z)] of the watchtowers on this square: one in the strip at each outer corner of the wire."""
    out = []
    if not inside(i, j):
        return out
    for sx in (-1, 1):
        for sz in (-1, 1):
            if not inside(i + sx, j) and not inside(i, j + sz):
                out.append((sx * TOWER_AT, sz * TOWER_AT))
    return out


def stands(i, j, ch):
    if ch != "Y":
        return STANDS[ch]
    if letter(i, j + 1) == "Y":
        return YARD_NW if letter(i - 1, j) != "Y" else YARD_NE
    return YARD_S


def scene(i, j, ch):
    name = name_of(i, j)
    out = []
    w = out.append
    fence = fence_pieces(i, j, ch, FENCES[0]) + fence_pieces(i, j, ch, FENCES[1])
    tw = towers(i, j)
    here = stands(i, j, ch)
    used = sorted({s[0] for s in here} | ({"fence"} if fence else set()) | ({"tower"} if tw else set()))
    w("[gd_scene format=3]\n")
    w('[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]')
    w('[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]')
    w('[ext_resource type="Script" path="res://core/blocks/lamp.gd" id="lamp"]')
    if tw:
        w('[ext_resource type="Script" path="res://core/blocks/night_light.gd" id="night_light"]')
        w('[ext_resource type="Script" path="res://core/blocks/turn.gd" id="turn"]')
    for m in used:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (MODELS[m], m))
    if tw:
        w('\n[sub_resource type="CylinderMesh" id="lens"]\ntop_radius = 0.45\nbottom_radius = 0.45\nheight = 0.3')
    w("")
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "Wyrlstone State Prison: %s"' % KINDS[ch])
    w("ground_color = %s" % GROUND.get(ch, GROUND["default"]))
    if ch != "H":
        w("level = true")
    w('more = {"pavement_ring": false, "roads": false}')
    w('metadata/_about = "Wyrlstone State Prison, [%d, %d]: %s (the PC\'s item 331). Written by tools/make_prison.py: do not edit by hand."\n'
      % (i, j, KINDS[ch]))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    n = {}
    for s in here + [("tower", 0, x, z) for x, z in tw]:
        m, yaw, x, z = s[:4]
        n[m] = n.get(m, 0) + 1
        node = "%s%d" % (m.title().replace("_", ""), n[m])
        w('[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (node, m))
        w("transform = " + xf(yaw, x, z))
        if m in FLAT:
            w("metadata/pad = false")
        else:
            w('metadata/pad = "works"')
            w("metadata/height = %s" % HEIGHTS[m])
        if m == "cellblock":
            w("metadata/walk_in = true")
        w("")
        if m in LIT:
            w('[node name="NightGlass" type="Node3D" parent="Buildings/%s"]' % node)
            w('script = ExtResource("night_glass")')
            w('target = NodePath("..")')
            w("share = %s" % LIT[m])
            w("by_world = true\n")
    for k, (x, z) in enumerate(tw):        # the searchlights: lit at night, sweeping round (turn.gd reads the clock)
        out_yaw = math.degrees(math.atan2(x, z))
        sl = "Searchlight%d" % (k + 1)
        w('[node name="%s" type="Node3D" parent="."]' % sl)
        w("transform = " + xf(out_yaw, x, z, TOWER_TOP))
        w('script = ExtResource("night_light")')
        w("glow = Color(1, 0.96, 0.85, 1)")
        w("power = 6.0")
        w("metadata/pad = false\n")
        w('[node name="Turn" type="Node3D" parent="%s"]' % sl)
        w('script = ExtResource("turn")')
        w("axis = Vector3(0, 1, 0)")
        w("rpm = %s\n" % (2.0 + 0.3 * k))
        w('[node name="Head" type="Node3D" parent="%s/Turn"]\n' % sl)
        w('[node name="Aim" type="Node3D" parent="%s/Turn/Head"]' % sl)
        w("transform = Transform3D(1, 0, 0, 0, 0.819152, 0.573576, 0, -0.573576, 0.819152, 0, 0, 0)\n")
        w('[node name="Beam" type="SpotLight3D" parent="%s/Turn/Head/Aim"]' % sl)
        w("light_color = Color(1, 0.96, 0.85, 1)")
        w("light_energy = 24.0")
        w("spot_range = 110.0")
        w("spot_angle = 11.0\n")
        w('[node name="Lens" type="MeshInstance3D" parent="%s/Turn/Head/Aim"]' % sl)
        w("transform = Transform3D(1, 0, 0, 0, 0, -1, 0, 1, 0, 0, 0, 0)")
        w('mesh = SubResource("lens")\n')
    lamps = LAMPS.get(ch, []) + (WIRE_LAMPS if inside(i, j) and ch != "Y" else [])
    if lamps:
        w('[node name="Lamps" type="Node3D" parent="."]\n')
        for k, (x, z, yaw) in enumerate(lamps):
            w('[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1))
            w("transform = " + xf(yaw, x, z))
            w('script = ExtResource("lamp")\n')
    if ch in LIGHTS:
        w('[node name="Lights" type="Node3D" parent="."]\n')
        for k, (x, y, z) in enumerate(LIGHTS[ch]):
            w('[node name="Hall%d" type="OmniLight3D" parent="Lights"]' % (k + 1))
            w("transform = " + xf(0, x, z, y))
            w("light_color = Color(0.95, 0.97, 1, 1)")
            w("light_energy = 1.2")
            w("omni_range = 22.0\n")
    if fence:
        w('[node name="Fence" type="Node3D" parent="."]\n')
        for k, (yaw, x, z, sx) in enumerate(fence):
            w('[node name="Fence%d" parent="Fence" instance=ExtResource("fence")]' % (k + 1))
            w("transform = " + xf(yaw, x, z, 0.0, sx))
            w("metadata/pad = false\n")
    return "\n".join(out).rstrip() + "\n"


def check(on_map=False):
    """The plan's own rules; on_map: also what tools/make_region.py wrote. Each break turns it red, in
    memory: --break=gate (the gatehouse left out), --break=road (a way laid through the prison),
    --break=cell (one square left off the map), --break=fence (one piece of the inner fence left out),
    --break=tower (one corner's tower left out), --break=climb (the yard's bins left out)."""
    import json
    global PLAN, YARD_S
    fails = []
    if "--break=gate" in sys.argv:
        PLAN = [r.replace("G", "A") for r in PLAN]
    if "--break=climb" in sys.argv:
        YARD_S = [s for s in YARD_S if s[0] != "bin"]
    rows = {len(r) for r in PLAN}
    if len(rows) != 1:
        fails.append("the plan's rows differ in length: %s" % sorted(rows))
    for i, j, ch in squares():
        if ch not in STANDS:
            fails.append("[%d, %d]: no kind %r" % (i, j, ch))
    west = [r[1] for r in PLAN]
    if "G" not in west:
        fails.append("no gatehouse on the west edge of the wire (onto col_-5_1)")
    for ch, want in (("C", 4), ("Y", 2), ("H", 2), ("K", 1), ("V", 1), ("A", 1), ("M", 1), ("W", 1), ("I", 1), ("L", 1), ("P", 1)):
        got = sum(r.count(ch) for r in PLAN)
        if got < want:
            fails.append("%d %s squares, %d wanted" % (got, KINDS[ch], want))
    mx, mz = middle()
    if math.hypot(mx - WHERE["x"], mz - WHERE["z"]) > WHERE["reach"]:
        fails.append("the wire's middle (%d, %d) is more than %d m from where walaby circled it (%d, %d)" % (mx, mz, WHERE["reach"], WHERE["x"], WHERE["z"]))
    for m in set(s[0] for v in list(STANDS.values()) + [YARD_NW, YARD_NE, YARD_S] for s in v) | {"fence", "tower"}:
        if not os.path.exists(os.path.join(ROOT, "mods", "base", "models", MODELS[m] + ".glb")):
            fails.append("model %s.glb is not built (python art/build.py prison)" % MODELS[m])
    # both rings of the wire close: every outer side has fence along all of it but its gate
    for inset in FENCES:
        for i, j, ch in squares():
            pieces = fence_pieces(i, j, ch, inset)
            if "--break=fence" in sys.argv and inset == FENCES[1] and ch == "C" and pieces:
                pieces = pieces[1:]
            edge = 50.0 - inset
            for side, (di, dj) in STEP.items():
                if not inside(i, j) or inside(i + di, j + dj):
                    continue
                if side in ("n", "s"):
                    run = sorted((x - sx * FENCE_LEN / 2, x + sx * FENCE_LEN / 2) for yaw, x, z, sx in pieces if yaw == 0 and abs(z - edge * dj) < 0.1)
                else:
                    run = sorted((z - sx * FENCE_LEN / 2, z + sx * FENCE_LEN / 2) for yaw, x, z, sx in pieces if yaw == 90 and abs(x - edge * di) < 0.1)
                gate = GATES.get(ch)
                holes = [(-gate[1] / 2, gate[1] / 2)] if gate and gate[0] == side else []
                ends = side_ends(i, j, side, inset)
                reach, bad = ends[0], False      # walk the run from one end to the other: each piece starts where the last ended, or at the gate's far post
                for a, b in run:
                    if abs(a - reach) > 0.05 and not any(abs(reach - h0) < 0.05 and abs(a - h1) < 0.05 for h0, h1 in holes):
                        bad = True
                    reach = b
                if bad or abs(reach - ends[1]) > 0.05 or not run:
                    fails.append("%s: the %s fence on its %s side has a hole" % (name_of(i, j), "inner" if inset == FENCES[1] else "outer", side))
    # a tower at every outer corner of the wire, and the sterile strip clear between the rings
    corners = 0
    for i, j, ch in squares():
        t = towers(i, j)
        if "--break=tower" in sys.argv and (i, j) == (I0 + 2, J0):
            t = t[1:]
        for sx in (-1, 1):
            for sz in (-1, 1):
                if inside(i, j) and not inside(i + sx, j) and not inside(i, j + sz):
                    corners += 1
                    if (sx * TOWER_AT, sz * TOWER_AT) not in t:
                        fails.append("%s: no watchtower at its outer corner (%d, %d)" % (name_of(i, j), sx, sz))
    # climbable: the yard has bins against its inner fence, close enough to climb from
    yard_bins = [s for s in YARD_S if s[0] == "bin" and abs(s[3] - (50.0 - FENCES[1])) < 1.2]
    if not yard_bins:
        fails.append("no bin stands against the yard's inner fence to climb it from")
    motorway_z = None
    if on_map:
        m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
        cells_ = {tuple(c["at"]): c["block"] for c in m["cells"]}
        if "--break=cell" in sys.argv:
            cells_.pop((I0 + 2, J0), None)
        for i, j, ch in squares():
            want = "base:" + name_of(i, j)
            if cells_.get((i, j)) != want:
                fails.append("[%d, %d] holds %s on the map, not %s (run tools/make_region.py)" % (i, j, cells_.get((i, j)), want))
            if not os.path.exists(os.path.join(BLOCKS, name_of(i, j) + ".tscn")):
                fails.append("%s.tscn is not written" % name_of(i, j))
        ways = m["ways"]
        if "--break=road" in sys.argv:
            ways = ways + [{"name": "broken", "run": [[mx + 30.0, -400.0], [mx + 30.0, 600.0]]}]
        boxes = [((i - 0.5) * 100.0 + 2.0, (i + 0.5) * 100.0 - 2.0, (j - 0.5) * 100.0 + 2.0, (j + 0.5) * 100.0 - 2.0) for i, j, _ in squares()]
        for w in ways:
            r = w["run"]
            done = False
            for a, b in zip(r, r[1:]):
                n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 10.0))
                for k in range(n + 1):
                    x, z = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                    if any(x0 < x < x1 and z0 < z < z1 for x0, x1, z0, z1 in boxes):
                        fails.append("the way %s crosses the prison at (%d, %d)" % (w["name"], x, z))
                        done = True
                        break
                if done:
                    break
        by = {w["name"]: w for w in ways}
        gate_x = (I0 + 1 - 0.5) * 100.0
        gate_z = [(J0 + r) * 100.0 for r, row_ in enumerate(PLAN) if row_[1] == "G"]
        col = by.get("col_-5_1")
        if not col or not gate_z or not any(abs(p[0] - gate_x) < 1 and abs(p[1] - gate_z[0]) <= 60 for p in col["run"]):
            fails.append("col_-5_1 no longer runs past the gatehouse (x %d)" % gate_x)
        slips = [n_ for n_ in by if n_.startswith("col_-5_1_to_east_west_") or n_.startswith("east_west_to_col_-5_1_")]
        if len(slips) < 2:
            fails.append("col_-5_1 has %d slip roads to the motorway, the road in wants them" % len(slips))
        row = by.get("row_0_1")
        north_z = (J0 - 0.5) * 100.0
        if not row or not any(abs(p[1] - north_z) < 1 and abs(p[0] - (I0 + 1) * 100.0) <= 60 for p in row["run"]):
            fails.append("row_0_1 no longer runs past the visitors' car park (z %d)" % north_z)
        mw = by.get("east_west")
        if mw:
            near = [p for p in mw["run"] if (I0 - 0.5) * 100.0 <= p[0] <= (I0 + len(PLAN[0]) - 0.5) * 100.0]
            motorway_z = min(p[1] for p in near) if near else None
            south = (J0 + len(PLAN) - 0.5) * 100.0 - FENCES[0]
            if motorway_z is None or motorway_z - south < 60.0:
                fails.append("the prison is not north of the motorway with room to spare (fence z %d, motorway z %s)" % (south, motorway_z))
        import make_mrmc
        if (I0 + len(PLAN[0]) - 0.5) * 100.0 > (make_mrmc.I0 - 0.5) * 100.0 - 50.0:
            fails.append("the prison's east edge meets the MRMC's west fence")
    for f in fails:
        print("  FAIL", f)
    print("PRISON: %s (%d squares, middle %d, %d, %d towers%s)" % ("FAIL" if fails else "PASS", len(squares()), mx, mz, corners,
                                                                 ", motorway at z %d" % motorway_z if motorway_z is not None else ""))
    return not fails


def main():
    ok = check(on_map="--check" in sys.argv)
    if "--check" in sys.argv or not ok:
        sys.exit(0 if ok else 1)
    for i, j, ch in squares():
        with open(os.path.join(BLOCKS, name_of(i, j) + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
            f.write(scene(i, j, ch))
    print("wrote %d block scenes" % len(squares()))


if __name__ == "__main__":
    main()
