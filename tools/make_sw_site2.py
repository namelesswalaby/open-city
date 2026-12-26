#!/usr/bin/env python3
"""Outer south-west, Site 2: the theme park that was never finished, a yard to drive and break things in
(docs/towns/sw_site2_blocks.md).

    python3 tools/make_sw_site2.py              writes mods/base/blocks/sw_t_*.tscn, then checks: SW_SITE2: PASS or FAIL
    python3 tools/make_sw_site2.py --check      the checks only, nothing written
    python3 tools/make_sw_site2.py --break=overlap | words | outside        made faults: each must FAIL

tools/make_region.py lists the squares (cells()). No square has streets: the four mile roads frame the park, and a
gravel haul road painted down column -50 comes in from row_1_1 at z = 1550.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sw_common as C                                       # noqa: E402

BOX = (-64, 16, -33, 47)
MUD = (0.45, 0.39, 0.27)
LAND = (0.373, 0.431, 0.282)    # the open country's own green, so the squares do not read as a grid of lots
RUST = (0.52, 0.27, 0.17)
PRIMER = (0.55, 0.52, 0.46)
POUR = (0.64, 0.63, 0.59)
WHITE = (0.85, 0.84, 0.8)
PLY = (0.66, 0.5, 0.31)
TIN = (0.62, 0.66, 0.68)
BOXES = [(0.62, 0.2, 0.16), (0.17, 0.33, 0.52), (0.18, 0.42, 0.3), (0.77, 0.55, 0.14)]
OPEN = {"roads": False, "pavement_ring": False}


# ---- what the park is made of --------------------------------------------------------------------------------------------
def ramp(q, name, x, z, length, width, deg, low=0.0, axis="x", up=1, thick=0.4, columns=True, colour=PRIMER):
    """A deck climbing `deg` degrees along +x (up=1) or -x, from `low` metres at its low end; (x, z) its middle."""
    rise, run = length * math.sin(math.radians(deg)), length * math.cos(math.radians(deg))
    mid = low + rise / 2 - thick / 2 * math.cos(math.radians(deg))
    yaw = 90.0 if axis == "x" else 0.0                      # local +z then points to +x (axis x) or +z (axis z)
    q.box(name + "_deck", x, mid, z, (width, thick, length), colour, yaw=yaw, pitch=-deg * up, pad=name.lower())
    if not columns:
        return
    for k, f in enumerate((0.45, 0.72, 0.96)):              # steel columns under the high half
        along = (f - 0.5) * run * up
        h = low + rise * f - thick - 0.3
        if h < 0.8:
            continue
        for s, off in enumerate((-width / 2 + 0.5, width / 2 - 0.5)):
            cx, cz = (x + along, z + off) if axis == "x" else (x + off, z + along)
            q.box("%s_col%d%d" % (name, k, s), cx, h / 2, cz, (0.5, h, 0.5), RUST)


def container(q, name, x, z, yaw=0.0, colour=0, level=0):
    q.box(name, x, 1.3 + 2.6 * level, z, (6.1, 2.6, 2.44), BOXES[colour % len(BOXES)], yaw=yaw)


def footers(q, name, x0, z0, nx, nz, step, h=0.7):
    """Poured footers with their bolt stubs, waiting for columns that never came."""
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + i * step, z0 + j * step
            tall = h if (i + j) % 3 else h * 0.4
            q.box("%s_f%d-%d" % (name, i, j), x, tall / 2, z, (2.0, tall, 2.0), POUR)
            q.box("%s_b%d-%d" % (name, i, j), x, tall + 0.25, z, (0.12, 0.5, 0.12), RUST, solid=False)


def trailer(q, name, x, z, text):
    """A site office you can walk into: a tin box with a doorway on its south side, a table, a chair, the plans."""
    w, d, h, t = 9.0, 3.6, 2.7, 0.14
    q.box(name + "_floor", x, 0.06, z, (w, 0.12, d), PLY)
    q.box(name + "_back", x, h / 2, z - d / 2 + t / 2, (w, h, t), TIN)
    q.box(name + "_west", x - w / 2 + t / 2, h / 2, z, (t, h, d), TIN)
    q.box(name + "_east", x + w / 2 - t / 2, h / 2, z, (t, h, d), TIN)
    door, side = 1.6, (w - 1.6) / 2
    for s, dx in (("l", -(door + side) / 2), ("r", (door + side) / 2)):
        q.box("%s_front%s" % (name, s), x + dx, h / 2, z + d / 2 - t / 2, (side, h, t), TIN)
    q.box(name + "_lintel", x, h - 0.25, z + d / 2 - t / 2, (door, 0.5, t), TIN, solid=False)
    q.box(name + "_roof", x, h + 0.1, z, (w + 0.4, 0.2, d + 0.4), PRIMER)
    q.thing("base:table", x - 2.2, z - 0.6, y=0.5)
    q.thing("base:chair", x - 2.2, z + 0.4, yaw=180, y=0.58)
    q.thing("base:cabinet", x + 3.4, z - 1.0, y=1.05)
    q.box(name + "_plans", x - 2.2, 0.925, z - 0.6, (1.0, 0.02, 0.6), (0.62, 0.75, 0.86), solid=False)
    q.box(name + "_hat", x - 1.7, 1.0, z - 0.45, (0.28, 0.16, 0.3), C.YELLOW, solid=False)
    q.label(name + "Note", x + 0.5, 1.7, z - d / 2 + 0.22, text, size=0.5)
    q.label(name + "Sign", x, h + 0.55, z + d / 2 + 0.25, "Site Office", size=1.0)


def cones(q, points):
    for x, z in points:
        q.thing("base:cone", x, z)


def scatter_props(q, thing, points, yaw=0):
    for x, z in points:
        q.thing(thing, x, z, yaw=yaw)


def build():
    out = []

    def sq(i, j, title, ground=LAND):
        q = C.Square("sw_t", i, j, title, ground)
        q.more = dict(OPEN)
        out.append(q)
        return q

    # ---- the way in ---------------------------------------------------------------------------------------------------
    q = sq(-50, 16, "Unfinished Park, the Main Gate")
    q.rect("Road", -5.0, -50.0, 5.0, 50.0, C.GRAVEL)
    q.rect("Lot", 9.0, -36.0, 38.0, 4.0, C.ASPHALT)
    q.rect("LotUnpaved", 9.0, 4.0, 38.0, 36.0, C.DIRT)
    for k, z in enumerate((-28.0, -18.0, -8.0)):
        q.rect("Stripe%d" % k, 12.0, z - 0.1, 34.0, z + 0.1, WHITE)
    for s, x in enumerate((-9.0, 9.0)):                     # the gate arch: two legs and half a beam
        q.box("Gate_leg%d" % s, x * 0.8, 3.5, -34.0, (0.9, 7.0, 0.9), RUST)
    q.box("Gate_beam", -2.0, 7.3, -34.0, (11.0, 0.6, 0.9), RUST)
    q.label("GateSign", -2.0, 6.2, -33.4, "THUNDER MESA - Opening Soon", size=2.6)
    scatter_props(q, "base:barrier", [(-14.0, -34.0), (-17.0, -34.0), (-20.0, -34.0)])
    cones(q, [(8.0, 8.0), (8.0, 12.0), (8.0, 16.0)])
    q.thing("base:pickup", 22.0, -23.0, yaw=90, colour=(0.68, 0.66, 0.6))
    q.trees(10, -38.0, -28.0, -14.0, 34.0, 201, kind="pine")

    q = sq(-50, 17, "Unfinished Park, the Ticket Plaza")
    q.rect("Road", -5.0, -50.0, 5.0, 50.0, C.GRAVEL)
    q.rect("Plaza", -32.0, -18.0, -7.0, 18.0, POUR)
    q.rect("PlazaHalf", 7.0, -18.0, 32.0, 2.0, POUR)
    for k, x in enumerate((-28.0, -20.0, -12.0)):           # ticket booths: two built, one a frame
        if k < 2:
            q.box("Booth%d_walls" % k, x, 1.3, -6.0, (3.0, 2.6, 3.0), (0.7, 0.36, 0.22))
            q.box("Booth%d_roof" % k, x, 2.75, -6.0, (3.8, 0.3, 3.8), C.YELLOW)
        else:
            for c, (dx, dz) in enumerate(((-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4))):
                q.box("Booth%d_p%d" % (k, c), x + dx, 1.3, -6.0 + dz, (0.2, 2.6, 0.2), PLY)
    q.label("PlazaSign", -20.0, 3.6, -4.4, "Tickets", size=1.6)
    scatter_props(q, "base:plank", [(14.0, 10.0), (14.0, 10.6), (14.0, 11.2)])
    scatter_props(q, "base:crate", [(22.0, 8.0), (23.3, 8.0), (22.6, 9.3)])
    scatter_props(q, "base:barrel", [(28.0, 12.0), (29.0, 12.6), (28.4, 13.6)])
    cones(q, [(-9.0, 14.0), (-13.0, 14.0), (-17.0, 14.0)])
    q.thing("base:dumpster", 30.0, -24.0)
    q.trees(8, 10.0, 22.0, 36.0, 36.0, 202)

    for n, j in enumerate(range(18, 26)):                   # the haul road on to the core
        q = sq(-50, j, "Unfinished Park, the Haul Road")
        q.rect("Road", -5.0, -50.0, 5.0, 50.0, C.GRAVEL)
        side = -1 if n % 2 else 1
        cones(q, [(side * 7.0, -30.0), (side * 7.0, -15.0), (side * 7.0, 0.0)])
        if n % 3 == 0:
            container(q, "Stored_a", side * 22.0, 10.0, yaw=20, colour=n)
            container(q, "Stored_b", side * 24.0, -18.0, yaw=75, colour=n + 1)
        if n % 3 == 1:
            footers(q, "Pad", side * 16.0 - 4.0, -8.0, 2, 3, 8.0)
        if n % 3 == 2:
            scatter_props(q, "base:tire", [(side * 12.0, 8.0), (side * 13.0, 8.4), (side * 12.4, 9.3)])
            scatter_props(q, "base:barrel", [(side * 18.0, -6.0), (side * 19.0, -6.4)])
        q.trees(7, -38.0 if side > 0 else 12.0, -36.0, -12.0 if side > 0 else 38.0, 36.0, 210 + n, kind="pine")

    # ---- the core, five squares by five -------------------------------------------------------------------------------
    core = {}
    names = {(-50, 26): "the Gantry Yard", (-49, 26): "the Trailer Camp", (-50, 27): "the Big Lift", (-49, 27): "the Broken Drop",
             (-48, 27): "the Runoff", (-50, 28): "the Lazy River Bowl", (-49, 28): "the Footer Field", (-48, 28): "the Container Maze",
             (-49, 29): "the Half Wheel", (-48, 29): "the Crane Yard"}
    for i in range(-51, -46):
        for j in range(26, 31):
            core[(i, j)] = sq(i, j, "Unfinished Park, %s" % names.get((i, j), "Back Lots"))
    for (i, j), q in core.items():                          # the outer ring: berms, stacked stock and trees to weave through
        if (i, j) in names:
            continue
        k = (i + 51) * 5 + (j - 26)
        q.box("Berm_a", -14.0, 0.0, -10.0, (16.0, 2.6, 7.0), MUD, yaw=(k * 37) % 180, pitch=12)
        q.box("Berm_b", 16.0, 0.0, 14.0, (12.0, 2.2, 8.0), MUD, yaw=(k * 71) % 180, pitch=-12)
        scatter_props(q, "base:barrel", [(2.0, -26.0), (3.2, -26.0)])
        cones(q, [(-30.0, 30.0), (30.0, -30.0)])
        q.trees(6, -38.0, -38.0, 38.0, -28.0, 300 + k, kind="pine")

    q = core[(-50, 27)]                                     # the lift hill: flat out up it and off the top
    q.rect("RunUp", -39.0, -7.0, -8.0, 7.0, C.ASPHALT)
    ramp(q, "Lift", 12.0, 0.0, 34.0, 9.0, 17.0, up=1)
    cones(q, [(-30.0, -8.0), (-30.0, 8.0), (-18.0, -8.0), (-18.0, 8.0)])
    q.thing("base:dirtbike", -34.0, 0.0, yaw=90)
    q.thing("base:switchback", -34.0, 4.0, yaw=90)
    q.label("LiftSign", -24.0, 3.0, -12.0, "Ride Height Not Yet Determined", yaw=-90, size=1.6)

    q = core[(-49, 27)]                                     # the landing: the drop track that stops short
    ramp(q, "Drop", -6.0, 0.0, 30.0, 10.0, 13.0, up=-1)
    for k, x in enumerate((18.0, 25.0, 32.0)):
        q.box("Stub%d" % k, x, 1.5 - k * 0.4, -14.0, (0.6, 3.0 - k * 0.8, 0.6), RUST)
    scatter_props(q, "base:tire", [(24.0, 10.0), (24.8, 10.6), (23.4, 10.8), (24.2, 11.6)])

    q = core[(-48, 27)]                                     # runoff, a second kicker back the other way
    q.rect("Runoff", -39.0, -9.0, 20.0, 9.0, C.DIRT)
    ramp(q, "Kicker", -8.0, 22.0, 10.0, 6.0, 15.0, up=-1, columns=False, colour=PLY)
    scatter_props(q, "base:crate", [(28.0, -3.0), (28.0, -1.7), (28.0, -0.4), (28.0, 0.9), (29.3, -2.4), (29.3, -1.1), (29.3, 0.2)])

    q = core[(-50, 28)]                                     # the dry lazy river: a ring of banked concrete
    q.rect("Trough", -26.0, -26.0, 26.0, 26.0, POUR)
    q.rect("Island", -10.0, -10.0, 10.0, 10.0, C.GRASS)
    for k in range(12):
        if k == 3:                                          # the way in, on the south side
            continue
        a = math.radians(k * 30.0 - 15.0 + 15.0)
        x, z = 29.0 * math.cos(a), 29.0 * math.sin(a)
        yaw = 90.0 - math.degrees(a)                        # local z points outward
        q.box("Bank%d" % k, x, 1.35, z, (14.0, 0.35, 7.0), POUR, yaw=yaw, pitch=-24, pad="bowl")
    q.thing("base:skateboard", -18.0, 0.0, y=0.12)
    q.thing("base:dirtbike", 18.0, -4.0)
    q.thing("base:grind_rail", -18.0, 8.0, y=0.21)

    q = core[(-49, 28)]                                     # footers for a ride that was never set on them
    q.rect("Pour", -34.0, -34.0, 34.0, 8.0, C.DIRT)
    footers(q, "Grid", -28.0, -28.0, 6, 4, 11.2)
    for k, x in enumerate((-22.0, -8.0, 6.0, 20.0)):
        q.thing("base:barrier", x, 20.0)
    ramp(q, "Kicker", 26.0, 28.0, 9.0, 5.0, 14.0, up=-1, columns=False, colour=PLY)

    q = core[(-48, 28)]                                     # a maze of shipping containers, some stacked two high
    n = 0
    for r, z in enumerate((-24.0, -8.0, 8.0, 24.0)):
        for c, x in enumerate((-26.0, -13.0, 0.0, 13.0, 26.0)):
            if (r * 3 + c * 5) % 7 < 3:
                continue
            n += 1
            turn = 0.0 if (r + c) % 2 else 90.0
            container(q, "Maze%d" % n, x, z, yaw=turn, colour=n)
            if n % 4 == 0:
                q.box("Maze%d" % n + "_top", x, 3.9, z, (6.1, 2.6, 2.44), BOXES[(n + 2) % 4], yaw=turn + 12)

    q = core[(-50, 26)]                                     # gantry cranes over stacked stock
    for g, z in enumerate((-18.0, 16.0)):
        for s, x in enumerate((-20.0, 20.0)):
            q.box("Gantry%d_leg%d" % (g, s), x, 5.0, z, (1.0, 10.0, 1.0), C.YELLOW)
        q.box("Gantry%d_beam" % g, 0.0, 10.4, z, (43.0, 0.8, 1.2), C.YELLOW, solid=False)
        q.box("Gantry%d_hook" % g, -6.0 + g * 12, 7.0, z, (0.12, 6.0, 0.12), (0.2, 0.2, 0.2), solid=False)
    for k in range(6):
        q.box("Steel%d" % k, -12.0 + k * 4.5, 0.3, -18.0, (0.4, 0.6, 12.0), RUST)
    scatter_props(q, "base:crate", [(-6.0, 16.0), (-4.6, 16.0), (-3.2, 16.0), (-5.3, 17.4), (-3.9, 17.4)])
    scatter_props(q, "base:plank", [(8.0, 16.0), (8.0, 16.6), (8.0, 17.2), (8.0, 17.8)])
    q.thing("base:pickup", 28.0, 0.0, yaw=0, colour=(0.77, 0.55, 0.14))

    q = core[(-49, 26)]                                     # the camp the crews left from
    q.rect("Yard", -30.0, -22.0, 30.0, 14.0, C.GRAVEL)
    trailer(q, "OfficeA", -18.0, -14.0, "Payroll stopped Friday.\nThe developer says Monday.")
    trailer(q, "OfficeB", 0.0, -14.0, "Steel order canceled.\nRide 3 is a hole in the ground.")
    trailer(q, "OfficeC", 18.0, -14.0, "Lenders walked. Lock up\nthe generator. - R.")
    for k, x in enumerate((-22.0, -16.0, -10.0)):
        q.thing("base:barrel", x, 6.0)
    q.thing("base:dumpster", 24.0, 6.0)
    q.thing("base:van", 8.0, 6.0, yaw=90, colour=(0.85, 0.84, 0.8))
    q.trees(8, -36.0, 24.0, 36.0, 36.0, 250)

    q = core[(-49, 29)]                                     # half a Ferris wheel: the lower half hung, the rest in the grass
    q.rect("Base", -26.0, -14.0, 26.0, 14.0, POUR)
    hub_y, radius = 17.0, 15.0
    for s, z in enumerate((-3.0, 3.0)):
        for b, x in enumerate((-6.0, 6.0)):
            q.box("Wheel_leg%d%d" % (s, b), x, hub_y / 2, z * 2.2, (0.8, hub_y, 0.8), PRIMER)
        for k, deg in enumerate((-160, -135, -110, -90, -70, -45, -20)):
            a = math.radians(deg)
            q.box("Wheel_spoke%d-%d" % (s, k), radius / 2 * math.cos(a), hub_y + radius / 2 * math.sin(a), z,
                  (0.25, 0.25, radius), WHITE, yaw=90, pitch=-deg, solid=False)
        for k, deg in enumerate((-147.5, -122.5, -100, -80, -57.5, -32.5)):
            a = math.radians(deg)
            q.box("Wheel_rim%d-%d" % (s, k), radius * math.cos(a), hub_y + radius * math.sin(a), z,
                  (0.35, 0.35, 7.0), RUST, yaw=90, pitch=-(deg + 90), solid=False)
    q.box("Wheel_axle", 0.0, hub_y, 0.0, (1.2, 1.2, 8.0), RUST, solid=False)
    for k in range(4):
        q.box("Rim%d" % k, -18.0 + k * 12.0, 0.2, 26.0, (8.0, 0.4, 0.5), RUST, yaw=15 * k)
    scatter_props(q, "base:cone", [(-10.0, 20.0), (0.0, 20.0), (10.0, 20.0)])

    q = core[(-48, 29)]                                     # a tower crane, its jib left pointing at the wheel
    q.rect("Base", -18.0, -18.0, 18.0, 18.0, C.GRAVEL)
    q.box("Crane_footing", 0.0, 0.5, 0.0, (6.0, 1.0, 6.0), POUR)
    q.box("Crane_mast", 0.0, 16.0, 0.0, (1.6, 30.0, 1.6), C.YELLOW)
    q.box("Crane_jib", -16.0, 31.4, 0.0, (34.0, 0.9, 1.0), C.YELLOW, solid=False)
    q.box("Crane_counter", 7.0, 31.4, 0.0, (9.0, 1.4, 2.0), PRIMER, solid=False)
    q.box("Crane_cable", -28.0, 24.0, 0.0, (0.1, 14.0, 0.1), (0.2, 0.2, 0.2), solid=False)
    container(q, "Hoisted", -28.0, 0.0, colour=2, level=6)
    scatter_props(q, "base:barrier", [(14.0, 24.0), (17.0, 24.0), (20.0, 24.0)])
    return out


SQUARES = build()
for _q in SQUARES:                                          # each piece stands on the land under its own middle, so a ramp or
    _q.level = "Haul Road" not in _q.title                  # trailer of many boxes needs its square level (core/city_shape.gd)


def cells():
    """The map's cells for Site 2 (tools/make_region.py)."""
    return [{"at": [q.i, q.j], "block": "base:" + q.name} for q in SQUARES]


if __name__ == "__main__":
    def extra(ok):
        ok("every square of built structures is level", all(q.level for q in SQUARES if any("_" in b["node"] for b in q.boxes) and "Haul Road" not in q.title))
        ok("no square has a street", all(q.more.get("roads") is False for q in SQUARES))
        # the outcrop at [-49..-48, 15..16] (spec 2.3) keeps its ground
        ok("the north crossroads squares are left free", not any(q.i in (-49, -48) and q.j <= 16 for q in SQUARES))
    raise SystemExit(C.run("SW_SITE2", "tools/make_sw_site2.py", SQUARES, BOX, [], extra))
