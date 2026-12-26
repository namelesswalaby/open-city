#!/usr/bin/env python3
"""Outer south-west, the country between the sites: Old Wyrlstone's open ground and the two mile-road crossroads
(docs/towns/sw_rural_blocks.md).

    python3 tools/make_sw_rural.py              writes mods/base/blocks/sw_r_*.tscn, then checks: SW_RURAL: PASS or FAIL
    python3 tools/make_sw_rural.py --check      the checks only, nothing written
    python3 tools/make_sw_rural.py --break=overlap | words | outside        made faults: each must FAIL

tools/make_region.py lists the squares (cells()). No square has streets: the mile roads are already there. The wild
South Wend bluffs (i = -16..-2, j = 82..95) get nothing, and the checks hold that.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sw_common as C                                       # noqa: E402

# (name, i0, j0, i1, j1): the spec's Old Wyrlstone (rows 0 to 2 only, so no corner comes within 120 m of the motorway at
# z = 500) and its two outcroppings (2.3).
AREAS = [("wyrlstone", -82, 0, -76, 2), ("outcrop A", -49, 15, -48, 16), ("outcrop B", -33, 55, -32, 56)]
BOX = (-82, 0, -32, 56)
BLUFFS = (-16, 82, -2, 95)
LAND = (0.373, 0.431, 0.282)
PASTURE = (0.42, 0.45, 0.28)
SOIL = (0.34, 0.26, 0.18)
OLD = (0.53, 0.52, 0.47)
OPEN = {"roads": False, "pavement_ring": False}


def build():
    out = []

    def sq(i, j, title, ground=LAND):
        q = C.Square("sw_r", i, j, title, ground)
        q.more = dict(OPEN)
        out.append(q)
        return q

    # ---- Old Wyrlstone: what was pulled down is grass now; a farm has taken the road side ------------------------------
    q = sq(-80, 0, "Old Wyrlstone, the Orchard")
    for k, x in enumerate((-28.0, -14.0, 0.0, 14.0, 28.0)):
        q.trees(5, x - 2.0, -30.0, x + 2.0, 34.0, 400 + k, kind="oak", height=(4.0, 5.5))
    q.model("Stand", "kit_farm_stand_painted", 8.0, -33.0, yaw=180, pad="none")
    q.thing("base:crate", 11.5, -33.0)
    q.thing("base:crate", 12.8, -33.0)

    q = sq(-79, 0, "Old Wyrlstone, the Farmstead", C.GRASS)
    q.rect("Drive", -3.0, -39.0, 3.0, 6.0, C.GRAVEL)
    q.rect("Yard", -24.0, 6.0, 24.0, 24.0, C.DIRT)
    q.model("House", "kit_farmhouse_painted", -14.0, -10.0, yaw=180, walk=True)
    q.model("Barn", "kit_grain_elevator_painted", 4.0, 30.0, yaw=180)
    q.model("Shed", "kit_carriage_house_painted", 18.0, -8.0, yaw=-90)
    q.model("Mail", "kit_mailbox_cluster_painted", 5.0, -37.0, pad="none")
    q.thing("base:pickup", 10.0, 14.0, yaw=90, colour=(0.2, 0.36, 0.22))
    for x, z in ((-18.0, 14.0), (-16.8, 14.0), (-17.4, 15.4)):
        q.thing("base:barrel", x, z)
    q.trees(8, -37.0, -36.0, -26.0, 36.0, 410)

    q = sq(-78, 0, "Old Wyrlstone, the Seed Plots", PASTURE)
    for k, z in enumerate((-28.0, -18.0, -8.0, 2.0, 12.0, 22.0)):
        q.rect("Row%d" % k, -32.0, z, 32.0, z + 4.0, SOIL)
    q.model("Stand", "kit_park_shelter_painted", 24.0, 33.0, pad="stand")
    q.thing("base:plank", -28.0, 30.0)

    q = sq(-77, 0, "Old Wyrlstone, the Trailer Row", C.GRAVEL)
    q.model("Home1", "kit_mobile_home_painted", -12.0, -22.0, walk=True)
    q.model("Home2", "kit_mobile_home_painted", 14.0, -6.0, yaw=180, walk=True)
    q.model("Home3", "kit_mobile_home_painted", -10.0, 12.0, walk=True)
    q.model("Mail", "kit_mailbox_cluster_painted", -30.0, -36.0, pad="none")
    q.thing("base:sedan", -28.0, -20.0, yaw=0, colour=(0.55, 0.57, 0.6))
    q.thing("base:pickup", 30.0, -8.0, yaw=0, colour=(0.62, 0.5, 0.3))
    q.thing("base:trash_can", 5.0, -18.0)
    q.trees(8, -36.0, 24.0, 36.0, 36.0, 411)

    q = sq(-76, 0, "Old Wyrlstone, the Robot Works Buffer")
    for k, z in enumerate((-28.0, -8.0, 12.0, 32.0)):
        q.model("Fence%d" % k, "kit_fencerow_20_painted", 36.0, z, yaw=90, pad="none")
    q.trees(22, -36.0, -34.0, 28.0, 36.0, 412, kind="pine")

    for i, seed in ((-80, 420), (-77, 421), (-76, 422)):    # row 1: woods and pasture
        q = sq(i, 1, "Old Wyrlstone, the Back Pasture", PASTURE)
        q.trees(14, -36.0, -36.0, 36.0, 36.0, seed, clear=[(-10.0, -10.0, 10.0, 10.0)])
        q.thing("base:plank", 0.0, 0.0, yaw=30)

    q = sq(-79, 1, "Old Wyrlstone, the Old Footings", PASTURE)       # concrete the grass has not covered yet
    n = 0
    for z in (-22.0, 0.0, 22.0):
        for x in (-24.0, -8.0, 8.0, 24.0):
            n += 1
            q.box("Slab%d" % n, x, 0.05, z, (12.0, 0.2, 16.0), OLD, solid=False)
    q.box("Chimney", 30.0, 4.0, -34.0, (2.4, 8.0, 2.4), (0.52, 0.33, 0.27))
    q.trees(8, -36.0, -36.0, -32.0, 36.0, 423)

    q = sq(-78, 1, "Old Wyrlstone, the Stock Pond", PASTURE)
    q.rect("Mud", -20.0, -16.0, 20.0, 16.0, C.DIRT)
    q.rect("Pond", -15.0, -11.0, 15.0, 11.0, (0.24, 0.34, 0.38))
    q.model("Tank", "kit_water_tower_painted", -30.0, -26.0)
    q.trees(10, 24.0, -36.0, 36.0, 36.0, 424)

    for i in range(-80, -75):                               # row 2: the trees between the farm and the motorway
        q = sq(i, 2, "Old Wyrlstone, the Motorway Trees")
        q.trees(18, -38.0, -38.0, 38.0, 38.0, 430 + i + 80, kind="pine" if i % 2 else "mixed")

    # ---- Outcrop A: where row_1_1 meets col_-3_1, the park's north door: a store, a bus stop, a gravel pull-off ------
    q = sq(-49, 15, "Park Road Crossing, the Omni Mart", C.GRAVEL)
    for n_, g in (("OmniShop", "omni_mart_shop_painted"), ("OmniCanopy", "omni_mart_canopy_painted"), ("OmniSign", "omni_mart_sign_painted")):
        q.model(n_, g, 16.0, 20.0, walk=n_ == "OmniShop", pad="omni")
    q.rect("Apron", -2.0, -4.0, 34.0, 36.0, C.CONCRETE)
    q.thing("base:sedan", 13.0, 25.0, yaw=90, colour=(0.15, 0.2, 0.38))
    q.thing("base:dumpster", -6.0, -8.0)
    q.trees(6, -36.0, -36.0, -10.0, 36.0, 440)

    q = sq(-48, 15, "Park Road Crossing, the Bus Stop")
    q.rect("Stop", -34.0, 22.0, -10.0, 37.0, C.CONCRETE)
    q.model("Shelter", "kit_park_shelter_painted", -22.0, 29.0, yaw=180, pad="busstop")
    q.label("StopSign", -22.0, 4.4, 33.8, "Park Road - Regional Bus", size=1.2)
    q.thing("base:bench", -28.0, 35.5, yaw=180)
    q.thing("base:trash_can", -14.0, 34.0)
    q.trees(8, -4.0, -36.0, 36.0, 36.0, 441)

    q = sq(-49, 16, "Park Road Crossing, the Gravel Pull-Off", C.DIRT)
    q.rect("PullOff", -36.0, -36.0, 36.0, -12.0, C.GRAVEL)
    q.thing("base:pickup", -18.0, -24.0, yaw=90, colour=(0.68, 0.66, 0.6))
    for k, x in enumerate((8.0, 11.0, 14.0)):
        q.thing("base:barrel", x, -18.0)
    for k, x in enumerate((-30.0, -27.0, -24.0)):
        q.thing("base:cone", x, -13.0)
    q.trees(10, -36.0, 6.0, 36.0, 36.0, 442)

    q = sq(-48, 16, "Park Road Crossing, the Back Field", PASTURE)
    q.model("Stand", "kit_farm_stand_painted", -30.0, -32.0, yaw=180, pad="none")
    q.trees(9, -30.0, -10.0, 36.0, 36.0, 443)

    # ---- Outcrop B: the grain co-op, the greenhouses and the charging stop on col_-2_2 ---------------------------------
    q = sq(-33, 55, "Co-op Corner, the Elevator", C.GRAVEL)
    q.model("Elevator", "kit_grain_elevator_painted", -4.0, 0.0, walk=True)
    q.model("Silo", "oxgate_silo_painted", -26.0, -20.0)
    q.thing("base:pickup", 18.0, 16.0, yaw=0, colour=(0.55, 0.17, 0.13))
    for x, z in ((14.0, -14.0), (15.3, -14.0), (16.6, -14.0), (14.6, -15.6)):
        q.thing("base:crate", x, z)
    q.trees(5, -36.0, 26.0, 36.0, 36.0, 450)

    q = sq(-32, 55, "Co-op Corner, the Charging Stop", C.GRAVEL)
    q.model("Station", "kit_gas_station_painted", -12.0, 0.0, yaw=-90, walk=True)
    q.rect("Charging", -30.0, 14.0, -4.0, 30.0, C.ASPHALT)
    for k, x in enumerate((-26.0, -18.0, -10.0)):
        q.box("Charger%d" % k, x, 0.8, 31.5, (0.5, 1.6, 0.35), (0.2, 0.55, 0.4))
    q.thing("base:sedan", -18.0, 23.0, yaw=0, colour=(0.85, 0.84, 0.8))
    q.label("ChargeSign", -18.0, 2.4, 31.9, "Charging - Ask Inside", size=1.0)
    q.trees(7, 14.0, -36.0, 36.0, 36.0, 451)

    for i, side in ((-33, 0), (-32, 1)):                    # the greenhouse cluster: white frames, beds inside, no one in them
        q = sq(i, 56, "Co-op Corner, the Greenhouses", C.DIRT)
        for g, z in enumerate((-22.0, 0.0, 22.0)):
            name = "House%d" % g
            for k, x in enumerate(range(-24, 25, 8)):
                for s, dz in enumerate((-5.0, 5.0)):
                    q.box("%s_post%d-%d" % (name, k, s), float(x), 1.3, z + dz, (0.14, 2.6, 0.14), (0.86, 0.88, 0.86))
                q.box("%s_tie%d" % (name, k), float(x), 2.65, z, (0.14, 0.12, 10.2), (0.86, 0.88, 0.86), solid=False)
            for s, dz in enumerate((-5.0, 0.0, 5.0)):
                q.box("%s_beam%d" % (name, s), 0.0, 2.72 if dz else 3.3, z + dz, (48.2, 0.12, 0.14), (0.86, 0.88, 0.86), solid=False)
            q.rect("Bed%d" % g, -23.0, z - 3.0, 23.0, z + 3.0, (0.22, 0.36, 0.18))
        q.level = True                                      # posts and beams stay together
        q.label("Sign", -26.0 if side == 0 else 26.0, 1.8, -34.0, "Greenhouse %d - Automated" % (side + 1), size=1.0)
    return out


SQUARES = build()


def cells():
    """The map's cells for the country squares (tools/make_region.py)."""
    return [{"at": [q.i, q.j], "block": "base:" + q.name} for q in SQUARES]


if __name__ == "__main__":
    def extra(ok):
        inside = lambda q, a: a[1] <= q.i <= a[3] and a[2] <= q.j <= a[4]
        ok("every square is in one of the three areas", all(any(inside(q, a) for a in AREAS) for q in SQUARES))
        ok("the wild river bluffs have nothing", not any(BLUFFS[0] <= q.i <= BLUFFS[2] and BLUFFS[1] <= q.j <= BLUFFS[3] for q in SQUARES))
        ok("no square has a street", all(q.more.get("roads") is False for q in SQUARES))
    raise SystemExit(C.run("SW_RURAL", "tools/make_sw_rural.py", SQUARES, BOX, [], extra))
