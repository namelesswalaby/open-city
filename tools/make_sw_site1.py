#!/usr/bin/env python3
"""Outer south-west, Site 1: the converted-housing quarter and its social services (docs/towns/sw_site1_blocks.md).

    python3 tools/make_sw_site1.py              writes mods/base/blocks/sw_h_*.tscn, then checks: SW_SITE1: PASS or FAIL
    python3 tools/make_sw_site1.py --check      the checks only, nothing written
    python3 tools/make_sw_site1.py --break=overlap | words | outside        made faults: each must FAIL

tools/make_region.py lists the squares (cells()), the one street (main_roads()) and the mile road's extension to it (join()).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sw_common as C                                       # noqa: E402

BOX = (-41, 6, -26, 14)                                     # the spec's locked footprint; row j = 5 is the ring ramp's
BRICK = (0.52, 0.33, 0.27)
MURALS = [(0.18, 0.45, 0.55), (0.82, 0.55, 0.18), (0.38, 0.52, 0.30), (0.62, 0.28, 0.36)]
WOOD = (0.45, 0.32, 0.2)
# The quarter is four squares wide and three deep, its front to the south, towards the mile road at z = 1550.
# The street from the mile road comes up the corner line x = -3350, between columns -34 and -33.
ACCESS = [((-33, 15), (-33, 16))]                            # grid corners: (-3350, 1450) to (-3350, 1550)


def wall(q, side, name, gaps=(), murals=True):
    """A run of the old perimeter masonry along one edge of the lot, partly taken down: 11 m lengths with ways through."""
    for k, at in enumerate((-30.0, -15.0, 0.0, 15.0, 30.0)):
        if k in gaps:
            continue
        h = 3.2 if k % 2 == 0 else 2.2                      # some lengths taken down to a garden wall's height
        x, z, yaw = {"n": (at, -37.6, 0), "s": (at, 37.6, 0), "w": (-37.6, at, 90), "e": (37.6, at, 90)}[side]
        q.box("%s%s_%d" % (name, side.upper(), k), x, h / 2, z, (11.0, h, 0.6), BRICK, yaw=yaw)
        if murals and h > 3.0 and k % 4 == 0:
            inward = {"n": (0, 0.34), "s": (0, -0.34), "w": (0.34, 0), "e": (-0.34, 0)}[side]
            q.box("Mural%s%s%d" % (name, side.upper(), k), x + inward[0], 1.7, z + inward[1], (8.0, 2.4, 0.05),
                  MURALS[(k + ord(side)) % 4], yaw=yaw, solid=False)


def paths(q, *runs):
    for k, r in enumerate(runs):
        q.rect("Path%d" % (k + 1), *r, C.CONCRETE)


def build():
    out = []

    def sq(i, j, title, ground=C.GRASS):
        q = C.Square("sw_h", i, j, title, ground)
        out.append(q)
        return q

    # ---- the west wings: the old cell blocks' brick, now flats --------------------------------------------------------
    q = sq(-35, 12, "West Court")
    q.model("FlatsNorth", "kit_garden_flats_painted", 0.0, -22.0, walk=True, pad="west12")
    q.model("FlatsSouth", "kit_garden_flats_b_painted", 0.0, 14.0, yaw=180, walk=True, pad="west12")
    q.model("Mail", "kit_mailbox_cluster_painted", -26.0, -8.0, pad="none")
    q.model("Bikes", "kit_bike_rack_painted", 22.0, -8.0, pad="none")
    paths(q, (-36.0, -7.0, 36.0, -3.0), (-2.0, -13.0, 2.0, 7.0))
    wall(q, "n", "Wall", gaps=(2,))
    wall(q, "w", "Wall", gaps=(1, 3))
    for x in (-18.0, 8.0):
        q.thing("base:bench", x, -9.5, yaw=0)
    q.thing("base:trash_can", 32.0, -10.0)
    q.trees(6, -34.0, 24.0, 34.0, 34.0, 101)

    q = sq(-35, 13, "West Wing")
    q.model("Flats", "oxgate_mill_flats_painted", 1.7, -13.0, walk=True, pad="west13")
    paths(q, (-36.0, 11.0, 36.0, 15.0), (-2.0, 8.0, 2.0, 11.0))
    q.rect("Lawn", -34.0, 17.0, 34.0, 35.0, C.GRASS)
    wall(q, "w", "Wall", gaps=(2,))
    for x in (-20.0, -4.0, 12.0):
        q.model("Yard%d" % int(x + 40), "kit_backyard_a_painted", x, 24.0, pad="none")
    q.thing("base:bench", 26.0, 17.5)
    q.trees(8, -34.0, 30.0, 34.0, 36.0, 102)

    q = sq(-35, 14, "South Wing", C.GRAVEL)
    q.model("Flats", "oxgate_school_flats_painted", -4.0, -12.0, walk=True, pad="west14")
    q.rect("Lot", -34.0, 15.0, 30.0, 30.0, C.ASPHALT)
    for k, x in enumerate((-22.0, -5.0, 12.0)):
        q.model("Bays%d" % k, "kit_bay_rows_6_painted", x, 22.5, pad="none")
    for k, (x, col) in enumerate(((-27.0, (0.55, 0.17, 0.13)), (-7.0, (0.24, 0.33, 0.42)), (14.0, (0.68, 0.66, 0.6)))):
        q.thing("base:sedan" if k < 2 else "base:pickup", x, 22.0, yaw=0, colour=col)
    wall(q, "w", "Wall", gaps=(3,))
    wall(q, "s", "Wall", gaps=(1, 2))
    q.trees(5, 30.0, -30.0, 36.0, 12.0, 103)

    # ---- the middle: the old exercise yard, now gardens, courts and a playground -------------------------------------
    q = sq(-34, 12, "North Walk")
    q.model("Homes1", "oxgate_fourplex_painted", -22.0, -6.0, walk=True)
    q.model("Homes2", "oxgate_fourplex_painted", 0.0, -6.0, walk=True)
    q.model("Homes3", "oxgate_fourplex_painted", 22.0, -6.0, walk=True)
    paths(q, (-36.0, 6.0, 36.0, 9.0), (-12.0, -14.0, -10.0, 6.0), (10.0, -14.0, 12.0, 6.0))
    wall(q, "n", "Wall", gaps=(1, 3))
    q.trees(10, -34.0, 14.0, 34.0, 34.0, 104)
    for x in (-24.0, 2.0, 25.0):
        q.thing("base:bench", x, 11.0)

    q = sq(-34, 13, "Garden Yard")
    q.rect("Soil", -30.0, -30.0, 2.0, -4.0, (0.3, 0.235, 0.17))
    paths(q, (-36.0, -1.5, 36.0, 1.5), (6.0, -36.0, 9.0, 36.0))
    n = 0
    for r, z in enumerate((-26.0, -20.0, -14.0, -8.0)):
        for x in (-25.0, -17.0, -9.0, -3.0):
            n += 1
            q.model("Bed%d" % n, "kit_raised_bed_painted", x, z, pad="none")
    q.model("Compost", "kit_compost_bins_painted", -33.0, -8.0, yaw=90, pad="none")
    q.model("Shelter", "kit_park_shelter_painted", 22.0, -18.0, pad="garden")
    q.model("Table1", "oxgate_picnic_table_painted", 20.0, 14.0, pad="none")
    q.model("Table2", "oxgate_picnic_table_painted", 28.0, 18.0, pad="none")
    q.model("Play", "oxgate_playground_painted", -16.0, 16.0, pad="none")
    q.rect("PlayPad", -26.0, 8.0, -6.0, 26.0, (0.56, 0.41, 0.3))
    q.label("GardenSign", 2.0, 2.2, -33.0, "Community Garden")
    q.box("GardenPost", 2.0, 0.9, -33.3, (0.2, 1.8, 0.2), WOOD)
    q.trees(8, -35.0, 28.0, 4.0, 36.0, 105)

    q = sq(-34, 14, "Courts")
    q.rect("Court1", -32.0, -20.0, -4.0, -4.0, C.ASPHALT)
    q.rect("Court2", -32.0, 2.0, -4.0, 18.0, C.ASPHALT)
    n = 0
    for cz in (-12.0, 10.0):
        q.rect("Line%d" % int(cz + 20), -18.2, cz - 8.0, -17.8, cz + 8.0, (0.85, 0.85, 0.82))
        for x, face in ((-31.0, 1), (-5.0, -1)):
            n += 1
            q.box("Hoop%d_post" % n, x, 1.6, cz, (0.18, 3.2, 0.18), C.STEEL)
            q.box("Hoop%d_board" % n, x + face * 0.25, 3.35, cz, (0.1, 1.05, 1.8), (0.88, 0.88, 0.86), solid=False)
    q.thing("base:ball", -14.0, -10.0, y=0.4)
    q.thing("base:ball", -22.0, 12.0, y=0.4)
    for z in (-24.0, 22.0):
        for x in (-26.0, -12.0):
            q.thing("base:bench", x, z, yaw=0 if z > 0 else 180)
    paths(q, (-36.0, 26.0, 36.0, 29.0))
    q.model("Homes", "oxgate_fourplex_painted", 18.0, -2.0, yaw=90, walk=True)
    wall(q, "s", "Wall", gaps=(3,))
    q.trees(6, -35.0, 31.0, 34.0, 36.0, 106)

    # ---- the east wings: flats, the job center, the clinic and the pantry ---------------------------------------------
    q = sq(-33, 12, "North Row")
    q.model("Homes1", "oxgate_fourplex_painted", -18.0, -10.0, walk=True)
    q.model("Homes2", "oxgate_fourplex_painted", 6.0, -10.0, walk=True)
    paths(q, (-36.0, 0.0, 36.0, 4.0))
    wall(q, "n", "Wall", gaps=(0, 4))
    q.model("Dumpsters", "kit_dumpster_pen_painted", 28.0, -12.0, pad="none")
    q.trees(12, -35.0, 12.0, 35.0, 35.0, 107)

    q = sq(-33, 13, "Family Flats", C.GRAVEL)
    q.model("Flats", "oxgate_county_home_flats_painted", -0.5, -2.0, walk=True, pad="family")
    paths(q, (-36.0, 25.0, 36.0, 29.0))
    q.thing("base:bench", -12.0, 27.0)
    q.thing("base:bench", 14.0, 27.0)
    q.trees(5, -35.0, 31.0, 35.0, 36.0, 108)

    q = sq(-32, 12, "Social Services and Job Center")
    q.model("Center", "oxgate_old_hospital_flats_painted", 0.0, -12.0, walk=True, pad="services")
    q.label("Sign", 0.0, 6.0, 8.6, "Social Services and Job Center", size=2.0)
    paths(q, (-36.0, 12.0, 36.0, 17.0), (-3.0, 8.0, 3.0, 12.0))
    q.rect("Lot", -30.0, 20.0, 28.0, 34.0, C.ASPHALT)
    for k, x in enumerate((-20.0, -2.0, 16.0)):
        q.model("Bays%d" % k, "kit_bay_rows_6_painted", x, 27.0, pad="none")
    q.thing("base:sedan", -22.0, 27.0, colour=(0.2, 0.36, 0.22))
    q.thing("base:pickup", 18.0, 27.0, colour=(0.62, 0.5, 0.3))
    q.thing("base:bench", -8.0, 10.5)
    wall(q, "e", "Wall", gaps=(2, 3))

    q = sq(-32, 13, "Community Clinic")
    q.model("Clinic", "oxgate_clinic_painted", 0.0, -6.0, walk=True, pad="clinic")
    q.label("Sign", 0.0, 4.5, 12.9, "Community Clinic", size=2.0)
    paths(q, (-36.0, 16.0, 36.0, 21.0), (-3.0, 12.0, 3.0, 16.0))
    q.thing("base:bench", -10.0, 18.5)
    q.thing("base:bench", 10.0, 18.5)
    q.thing("base:trash_can", 18.0, 18.5)
    wall(q, "e", "Wall", gaps=(1,))
    q.trees(8, -34.0, 25.0, 34.0, 35.0, 109)

    q = sq(-32, 14, "Food Pantry")
    q.model("Pantry", "kit_grocery_painted", 0.0, -12.0, walk=True, pad="pantry")
    q.label("Sign", 0.0, 7.2, 4.0, "Community Food Pantry", size=2.0)
    q.rect("Forecourt", -18.0, 3.0, 18.0, 12.0, C.CONCRETE)
    q.rect("Lot", -22.0, 12.0, 22.0, 28.0, C.ASPHALT)
    q.model("Bays", "kit_bay_rows_6_painted", -10.0, 20.0, pad="none")
    q.thing("base:pickup", -10.0, 20.0, colour=(0.15, 0.2, 0.38))
    for k, x in enumerate((20.0, 22.5, 25.0)):
        q.thing("base:shopping_trolley", x, 4.0)
    for x, z in ((24.0, -12.0), (25.4, -12.0), (24.7, -13.4)):
        q.thing("base:crate", x, z)
    wall(q, "e", "Wall", gaps=(3,))
    wall(q, "s", "Wall", gaps=(0, 2))

    # ---- the front: the gatehouse is now the bus loop and welcome kiosk; the corner Omni Mart is on its east apron -------
    q = sq(-33, 14, "Front Gate Bus Loop", C.GRAVEL)
    q.rect("Loop", -34.0, -4.0, 2.0, 34.0, C.ASPHALT)
    q.rect("LoopIsland", -24.0, 6.0, -8.0, 24.0, C.GRASS)
    q.model("BusShelter", "kit_park_shelter_painted", -16.0, -11.0, pad="loop")
    q.label("LoopSign", -16.0, 4.6, -6.0, "Port Accord Bus Loop", size=1.4)
    # the welcome kiosk: two posts and a board where the old gatehouse stood
    for k, x in enumerate((-30.0, -27.0)):
        q.box("Kiosk_%d" % k, x, 1.2, -14.0, (0.3, 2.4, 0.3), WOOD)
    q.box("Kiosk_top", -28.5, 2.55, -14.0, (4.2, 0.2, 1.8), C.STEEL, solid=False)
    q.label("KioskSign", -28.5, 1.8, -13.7, "Welcome Home", size=1.2)
    q.thing("base:bus", -29.0, 14.0, yaw=0, y=0.3)
    q.thing("base:bench", -16.0, -5.5)
    q.thing("base:trash_can", -9.0, -8.0)
    for n, g in (("OmniShop", "omni_mart_shop_painted"), ("OmniCanopy", "omni_mart_canopy_painted"), ("OmniSign", "omni_mart_sign_painted")):
        q.model(n, g, 22.0, 13.0, walk=n == "OmniShop", pad="omni")
    q.rect("Apron", 6.0, -12.0, 38.0, 34.0, C.CONCRETE)
    q.thing("base:sedan", 19.0, 18.0, yaw=90, colour=(0.75, 0.08, 0.1))
    wall(q, "s", "Wall", gaps=(0, 1, 2, 3), murals=False)
    return out


SQUARES = build()


def cells():
    """The map's cells for Site 1 (tools/make_region.py)."""
    return [{"at": [q.i, q.j], "block": "base:" + q.name} for q in SQUARES]


def main_roads():
    """The one street that comes in from the mile road: a main road of the map's, since a plain grid road between
    corners no square lists is not a street to the checks (tools/make_region.py)."""
    return [{"run": [list(a), list(b)], "speed": 11} for a, b in ACCESS]


def join(ways):
    """Carries the mile road row_1_1 on from col_-3_1 (x = -4850, where the carved map ends it) to the quarter's street
    at x = -3350, with a place every 100 m, so the street comes out on a road and the streets and the ways are one net
    (tools/make_region.py; tools/check_ways.py). The ground there falls 2.3 m in 1.5 km."""
    z, last = (16 - 0.5) * 100.0, (-33 - 0.5) * 100.0
    run = next(w for w in ways if w["name"] == "row_1_1")["run"]
    end = run[-1]
    assert abs(end[0] + 4850.0) < 1.0 and abs(end[1] - z) < 1.0, ("row_1_1 no longer ends at col_-3_1", end)
    run += [[x * 1.0, z] for x in range(-4750, int(last), 100)] + [[last, z]]


if __name__ == "__main__":
    def extra(ok):
        ok("no square sits in the ring ramp's row (j = 5)", all(q.j != 5 for q in SQUARES))
        ok("the west wings, east wings and yard all stand", {q.name for q in SQUARES} >= {"sw_h_35_13", "sw_h_34_13", "sw_h_32_13"})
    raise SystemExit(C.run("SW_SITE1", "tools/make_sw_site1.py", SQUARES, BOX, main_roads(), extra))
