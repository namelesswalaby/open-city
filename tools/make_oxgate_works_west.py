"""Oxgate's works, a signed piece at a time: the glass works' way out, two ends of the cereal works, and the dark mills.

What stands where is the signed drawings': tools/plan_oxgate_flats.py (the glass works) and tools/plan_oxgate_works.py (the old
mill wing). The lots are read from the drawings here, so the two cannot drift apart. One short table a piece, in PIECES below;
everything in a table is in the map's own metres. To add a piece: its table, and its number in BUILT.

  11  the glass works' way out: the warehouse of empties round its yard, the full-goods warehouse, the truck court with its gate on
      Viaduct Street, Second Street from Poplar to Viaduct, and First Street's stub to the fence, where people bring bottles back.
      The full-goods warehouse has the collar the bottles' conveyor will come in by, over Second Street at z 8590: LANDING stays bare.
  15  the cereal works' packing side: the packaging hall in the wedge between Market Road and Mill Street, its dock strip off Market Road, and Mill
      Street from Market Road down to Depot Street. Its bridge to the mills over Market Road comes with the mills, the steam pipe with the boilers.
  16  the cereal works' grain side: the truck court with its gate on Water Street, the finished-goods warehouse, the concrete bins and their
      headhouse. The receiving shed's lot is gravel until the siding comes (W.SPUR: nothing stands on it).
  22  the dark mills, south row, on the works' yard road: the works still stores cartons at the west end and keeps its repair shop at the
      east; the long middle is empty and stands open, and one mill is down to its floor slab.
  24  the dark mills, north row, on Oat Street: the oldest, at Water Street, has been made into apartments; the rest is dark. With it come Oat
      Street, the lane between the rows, and Mill Street from Oat Street down to Market Road.

    python tools/make_oxgate_works_west.py      writes the squares and their checks: OXGATE_WORKS_WEST: PASS or FAIL
    --break=lot | twin | overlap | lane | door | landing | rail | cars | street | cell | market | gate | siding      made faults: each must
                                                FAIL, and nothing is written (--piece=15: in that piece, not the first)

tools/make_region.py puts the squares, their streets and their level ground on the map. A model with no painting yet is named once,
in MODEL; tools/oxgate_painted.py puts its painting in when there is one and this is run again.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_oxgate_main as M                                # noqa: E402  (its colours, how a thing is put in a scene)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
import plan_oxgate_flats as F                               # noqa: E402
import plan_oxgate_works as W                               # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
FAULT_IN = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--piece=")), 11)
BUILT = (11, 15, 16)                                             # (22 and 24, the mills, have their tables here and are not built yet: add their numbers, and call ways() in tools/make_region.py)
# A model: its file, how tall its far stand-in is, from its middle to its front, to its back door (None: none), half its width, how deep to walk in.
MODEL = {"store": ("kit_warehouse_bay", 17.0, 20.0, 20.0, 9.0, 4.0), "goods": ("oxgate_glass_warehouse", 11.0, None, None, 79.0, 0),
         "mill": ("kit_mill_bay", 25.4, 20.0, 20.0, 9.0, 4.0), "lofts": ("oxgate_mill_flats", 17.0, 15.0, None, 34.0, 8.0),
         "packing": ("oxgate_beepis_packaging", 9.8, None, None, 100.0, 0), "finished": ("oxgate_beepis_warehouse", 10.2, 69.6, None, 61.0, 4.0),
         "bin": ("oxgate_silo", 24.0, None, None, 3.0, 0), "headhouse": ("kit_grain_elevator", 23.0, 9.4, None, 6.0, 1.5),
         "dark_store": ("kit_warehouse_bay_painted_empty", 17.0, 20.0, 20.0, 9.0, 4.0), "dark_mill": ("kit_mill_bay_painted_empty", 25.4, 20.0, 20.0, 9.0, 4.0),      # (long empty: a painting of its own, so nothing swaps it)
         "stone": ("oxgate_river_warehouse", 19.0, None, None, 19.0, 0), "shed": ("oxgate_shed_old", 3.0, None, None, 2.0, 0), "wreck": ("oxgate_shed_derelict", 3.0, None, None, 2.0, 0)}
LEFT = {"finished": 60.8}                                   # a door on its left side too: that far from its middle (the drivers' way into the dispatch office)
FENCE, TRUCK, CRATE, BAYS = "pharma_fence", "pharma_trailer", "crate", "kit_bay_row_single_12"
CONCRETE, GRAVEL, WEEDS = "Color(0.6, 0.59, 0.55, 1)", "Color(0.52, 0.5, 0.44, 1)", "Color(0.4, 0.42, 0.3, 1)"
CARS_MOST = 6
LANDING = (-7869.0, 8583.0, -7855.0, 8597.0)                # nothing stands here: the conveyor's end, a later piece's
LEVEL = 29.4                                                # m: the glass works stand on one level, for buildings longer than a square
LEVEL_CORNERS = [(i, j) for i in (-80, -79, -78) for j in (84, 85, 86, 87)]
WORKS_LEVEL = 29.2                                          # m: the cereal works', between Water Street and Mill Street (28.3 to 29.6 before)
WORKS_CORNERS = [(i, j) for i in range(-80, -73) for j in (73, 74, 75, 76)]
# The railway that comes later: 8 m each side is grass and gravel, and no building within 20 m.
RAIL = [[(-8230, 7500), (-7780, 7540), (-7270, 7540)], [(-7640, 8690), (-7450, 8300), (-7358, 7950), (-7300, 7700), (-7262, 7540)]]


def row(name, kind, x0, n, z, face, about, step=20.0):
    """Bays wall to wall: n of them from x0 east."""
    return [("%s%d" % (name, k + 1), kind, x0 + step / 2 + k * step, z, face, about) for k in range(n)]


def fence(x0, z0, x1, z1):
    """Fence along a line, in pieces of about 10 m."""
    n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 10.1))
    return [(FENCE, round(x0 + (x1 - x0) * (k + .5) / n, 2), round(z0 + (z1 - z0) * (k + .5) / n, 2), "s" if z0 == z1 else "e") for k in range(n)]


# A piece: its squares; the streets it adds (map corners); the sides a pavement runs along; the drawn lots it fills; buildings
# [(name, kind, x, z, faces, who is there)]; paint [(name, x0, z0, x1, z1, colour)]; props [(model, x, z, faces)]; cars [(what, x, z, faces, colour)];
# lamps [(x, z)]; trees [(x, z, height)]; brush [(x0, z0, x1, z1, how many)]; drives, the lines a pickup must be able to go.
PIECES = {
    11: {"title": "The glass works, Oxgate", "key": "glass", "cols": (-80, -79), "rows": (83, 84, 85, 86, 87), "ground": M.GRASS,
         "streets": [[[-78, 83], [-78, 88]]], "walks": {"n": 8250, "s": 8750, "w": -8050, "e": -7850},
         "lots": (F, ("empties", "warehouse")),
         "buildings": row("EmptiesNorth", "store", -8029.5, 4, 8352.0, "s", "bottles that came back, sorted by the crate")
         + row("Empties", "store", -8029.5, 8, 8408.0, "n", "bottles that came back, washed and waiting for the bottling hall")
         + [("FullGoods", "goods", -7949.5, 8540.0, "s", "full bottles, by the pallet, for the trucks")],
         "paint": [("Yard", -8030, 8372, -7861, 8388, M.ASPHALT), ("YardEast", -7949, 8331, -7869, 8372, CONCRETE), ("FireLane", -8043, 8430, -7857, 8441, M.ASPHALT),
                   ("Court", -8030, 8637, -7869, 8737, M.ASPHALT), ("GateWay", -7999, 8737, -7983, 8743, M.ASPHALT), ("YardWay", -7861, 8374, -7857, 8386, M.ASPHALT),
                   ("Stub", -7953.7, 8257, -7946.3, 8314, M.ASPHALT), ("StubWalk", -7956.2, 8261, -7953.7, 8331, M.WALK), ("Returns", -7946.3, 8296, -7908, 8314, M.ASPHALT),
                   ("ReturnsWalk", -8021, 8325, -7956.2, 8331, M.WALK)],
         "props": fence(-8031, 8318, -7958, 8318) + fence(-7946, 8318, -7867, 8318) + fence(-7867, 8318, -7867, 8372)
         + fence(-8031.5, 8648, -8031.5, 8738) + fence(-8031.5, 8738, -8000, 8738) + fence(-7982, 8738, -7867.5, 8738) + fence(-7867.5, 8648, -7867.5, 8738)
         + [(TRUCK, x, 8650.0, "s") for x in (-8010.0, -7966.0, -7943.5, -7887.0)] + [(TRUCK, -8021.5, 8712.0, "s"), (TRUCK, -7881.0, 8716.5, "n")]
         + [(CRATE, x, z, "s") for x, z in ((-7938, 8340), (-7936.9, 8340.2), (-7937.4, 8341.4), (-7921, 8347), (-7919.8, 8347), (-7903, 8338), (-7901.9, 8338.3), (-7902.5, 8339.5), (-7884, 8356), (-7882.8, 8356.2))]
         + [(BAYS, -7927.5, 8311.2, "s")],
         "cars": [("van", -7894.0, 8362.0, "e", 2), ("pickup", -7917.0, 8361.0, "e", 5), ("sedan", -7936.95, 8311.0, "s", 3), ("pickup", -7920.75, 8311.0, "n", 1), ("van", -8016.0, 8378.6, "e", 3),
                  ("sedan", -7912.65, 8311.0, "s", 0), ("van", -7905.0, 8728.5, "e", 2)],
         "lamps": [(-7942.0, 8293.5), (-7872.0, 8334.0), (-7948.0, 8369.5), (-8024.0, 8698.0), (-7955.0, 8734.0), (-7873.0, 8694.0)],
         "trees": [(-8036.5, 8273, 11), (-8021, 8296, 9.5), (-7999, 8278, 12), (-7974, 8301, 8), (-7966, 8270, 10), (-7926, 8276, 12.5), (-7899, 8287, 9), (-7879, 8269, 11), (-7872, 8305, 7.5),
                   (-8035.6, 8361, 8), (-8036, 8402, 10), (-8035, 8468, 9), (-8036, 8493, 11.5), (-8035.3, 8541, 8), (-8036, 8587, 10.5), (-8035.5, 8613, 9),
                   (-7864.8, 8462, 6), (-7864.8, 8494, 7.5), (-7864.8, 8547, 6.5), (-7864.8, 8621, 7)],
         "brush": [],
         "drives": [[(-7855, 8380), (-8010, 8382.5)], [(-7855, 8435.5), (-8045, 8435.5)], [(-7991, 8748), (-7991, 8700), (-7895, 8700)], [(-7950, 8255), (-7950, 8303), (-7911, 8303)]]},
}
BINS = [(-7976.0, 0), (-7969.2, 0), (-7972.6, 1)] + [(-7930.0 + 6.8 * k, 0) for k in (0, 1, 2, 3, 5)] + [(-7926.6 + 6.8 * k, 1) for k in (0, 1, 3)]      # (x, row): the old three, and the later eight
DOCK = lambda k: 7260.25 + 9 * k                            # the warehouse's twelve dock doors, north to south
PIECES[15] = {
    "title": "The cereal works' packing hall, Oxgate", "key": "packing", "at": [(-75, 73), (-75, 74), (-75, 75), (-76, 74), (-76, 75), (-77, 75)], "cols": (-77, -76, -75), "rows": (73, 74, 75),
    "ground": M.GRASS, "streets": [], "walks": {"e": -7450}, "lots": (W, ("packing",)),
    "buildings": [("Packing", "packing", -7569.0, 7388.4, "s", "Beepis: the cereal comes in loose and goes out in cartons, three shifts a day")],
    "paint": [("DockStrip", -7677, 7517.2, -7462, 7531.8, CONCRETE), ("DockWay", -7687, 7520, -7677, 7525, M.ASPHALT), ("DockWayWide", -7692, 7525, -7677, 7531.8, M.ASPHALT)],
    "props": fence(-7684, 7531.92, -7462.6, 7531.92) + fence(-7462.4, 7519.5, -7462.4, 7531.5)
    + [(TRUCK, -7482.0, 7519.2, "e")] + [(CRATE, x, z, "s") for x, z in ((-7600.4, 7518.4), (-7599.2, 7518.3), (-7599.7, 7519.5), (-7535.5, 7518.5), (-7534.2, 7518.7))],
    "cars": [("van", -7592.0, 7520.4, "s", 2), ("van", -7544.0, 7520.4, "s", 3), ("pickup", -7511.0, 7520.6, "n", 5), ("pickup", -7641.0, 7519.0, "e", 1)],
    "lamps": [(-7661.0, 7530.9), (-7607.0, 7530.9), (-7556.0, 7530.9), (-7498.0, 7530.9)],
    "trees": [(-7463.3, 7261.0, 6)], "brush": [],
    "drives": [[(-7695, 7528.4), (-7672, 7527)], [(-7672, 7527), (-7554, 7527)], [(-7554, 7527), (-7468, 7527)]] + [[(-7453.5, z), (-7453.5, z + 96)] for z in (7252, 7352, 7450)]}
PIECES[16] = {
    "title": "The cereal works' truck court and grain bins, Oxgate", "key": "cereal", "at": [(-80, 73), (-79, 73), (-80, 74), (-79, 74), (-80, 75)], "cols": (-80, -79), "rows": (73, 74, 75),
    "ground": M.GRASS, "streets": [], "walks": {"w": -8050}, "lots": (W, ("warehouse", "silos")),
    "buildings": [("Warehouse", "finished", -7922.5, 7320.25, "s", "Beepis: cereal by the pallet, and the dispatcher at the south-west corner")]
    + [("Bin%d" % (k + 1), "bin", x, 7420.2 if south else 7413.0, "e" if south else "w", "oats and corn") for k, (x, south) in enumerate(BINS)]
    + [("Headhouse", "headhouse", -7864.0, 7420.0, "e", "the weighman; farmers still bring a truckful to the dump shed")],
    "paint": [("Court", -8039, 7250, -7984, 7391.5, M.ASPHALT), ("GateWay", -8046, 7298, -8039, 7310, M.ASPHALT), ("CrossRoad", -8037, 7391.5, -7850, 7398.1, M.ASPHALT),
              ("EastLane", -7860.5, 7250, -7850, 7391.5, M.ASPHALT), ("Drivers", -8028.5, 7398.1, -7994.5, 7404.2, M.ASPHALT), ("BinsBed", -7985, 7400, -7880, 7440, GRAVEL),
              ("HeadhouseApron", -7872, 7398.1, -7850, 7447, CONCRETE), ("ReceivingWay", -8036.5, 7398.1, -8030, 7482, GRAVEL), ("ReceivingLot", -8030, 7458, -8000, 7482, GRAVEL)],
    "props": fence(-8037.6, 7252, -8037.6, 7297.5) + fence(-8037.6, 7310.5, -8037.6, 7391) + fence(-8037.6, 7391, -8037.6, 7484) + fence(-8037.4, 7484.2, -7957, 7484.2) + fence(-8037.2, 7251.8, -7988, 7251.8)
    + [(TRUCK, -7993.4, DOCK(k), "w") for k in (1, 2, 5, 6, 10)] + [(TRUCK, -8035.4, 7362.0, "s"), (BAYS, -8011.5, 7401.2, "s")]
    + [(CRATE, x, z, "s") for x, z in ((-7986.0, 7386.5), (-7985.9, 7385.2), (-7873.6, 7432.0))],
    "cars": [("pickup", -8023.65, 7401.0, "s", 1), ("sedan", -8020.95, 7401.0, "n", 4), ("sedan", -8012.85, 7401.0, "s", 2), ("van", -8002.05, 7401.0, "s", 5),
             ("pickup", -8035.2, 7268.0, "s", 0), ("sedan", -7859.1, 7336.0, "n", 3), ("pickup", -7859.1, 7349.5, "n", 2)],
    "lamps": [(-8036.3, 7285.0), (-8036.3, 7326.0), (-7992.0, 7400.2), (-7878.0, 7399.6), (-7860.9, 7290.0), (-8003.0, 7482.8)],
    "trees": [(-8004, 7428, 9), (-8019, 7441, 7), (-7994, 7451, 10), (-7966, 7449, 8), (-8008, 7412, 6.5)],
    "brush": [(-7984, 7431, -7952, 7439, 5), (-7948, 7431, -7884, 7439, 7)],
    "drives": [[(-8047, 7304), (-8016, 7304)], [(-8016, 7255), (-8016, 7346), (-8016, 7395)], [(-8016, 7395), (-7952, 7395)], [(-7952, 7395), (-7853, 7395)], [(-7854.4, 7394), (-7854.4, 7348), (-7854.4, 7254)],
               [(-8033.2, 7395), (-8033.2, 7470), (-8006, 7470)]]}
LONG = lambda z: [[(x, z), (x + 97, z)] for x in (-8045, -7948, -7851, -7754, -7657, -7560)]       # the length of the mills, a square at a time
PIECES[22] = {
    "title": "The old mills, Oxgate", "key": "mills", "cols": (-80, -79, -78, -77, -76, -75), "rows": (72,), "ground": WEEDS, "streets": [], "walks": {}, "lots": (W, ("oldmill",)),
    "buildings": row("Cartons", "store", -8032.0, 3, 7206.0, "s", "the works' cartons, a season ahead")
    + [("Patterns", "stone", -7956.0, 7209.0, "e", "the works' old patterns and dies, locked")]
    + row("Bagging", "dark_store", -7930.0, 3, 7181.0, "s", "nobody since the layoffs")
    + [("Seed", "stone", -7829.5, 7214.0, "s", "a mover's storehouse, let by the floor")]
    + row("Rolling", "dark_mill", -7800.0, 2, 7205.0, "s", "nobody since the layoffs; the hoppers were too big to sell") + row("Drying", "dark_store", -7738.0, 3, 7190.0, "n", "nobody since the layoffs")
    + [("DryingShed", "wreck", -7672.0, 7222.0, "w", "a watchman's, once")]
    + row("Sacks", "dark_store", -7646.0, 2, 7200.0, "n", "nobody since the layoffs") + row("Repairs", "store", -7546.0, 3, 7198.0, "s", "the works' own millwrights and electricians")
    + [("RepairsShed", "shed", -7474.0, 7186.0, "w", "the millwrights' oxygen and gas")],
    "paint": [("YardRoad", -8045.5, 7236.9, -7462, 7243.1, M.ASPHALT), ("CartonsApron", -8034, 7227, -7970, 7236.9, CONCRETE), ("SeedApron", -7850, 7228, -7809, 7236.9, CONCRETE),
              ("BaggingYard", -7931, 7203, -7869, 7236.9, GRAVEL), ("RollingYard", -7803, 7226, -7757, 7236.9, GRAVEL), ("DryingWay", -7756, 7168, -7748, 7236.9, GRAVEL), ("DryingYard", -7748, 7152, -7676, 7168, GRAVEL),
              ("SacksWay", -7604.5, 7158, -7598, 7236.9, GRAVEL), ("SacksYard", -7646, 7158, -7604.5, 7178, GRAVEL), ("FloorSlab", -7594, 7170, -7554, 7228, CONCRETE), ("RepairsYard", -7547, 7219, -7468, 7236.9, M.ASPHALT)],
    "props": [(BAYS, -7516.0, 7233.6, "s"), (TRUCK, -8012.0, 7232.4, "e"), (CRATE, -7975, 7233, "s"), (CRATE, -7973.8, 7233.2, "s"), (CRATE, -7587, 7181, "s"), (CRATE, -7575.6, 7203, "e")],
    "cars": [("van", -7986.5, 7232.0, "e", 2), ("pickup", -7844.0, 7233.0, "e", 4), ("pickup", -7528.2, 7233.4, "s", 1), ("van", -7517.4, 7233.4, "n", 2), ("sedan", -7506.6, 7233.4, "s", 5), ("pickup", -7476.0, 7206.0, "s", 0)],
    "lamps": [(-7968.0, 7234.5), (-7858.0, 7234.8), (-7552.0, 7234.8), (-7471.0, 7222.0)],
    "trees": [(-8036, 7163, 9), (-7941, 7228, 7), (-7862, 7172, 10.5), (-7806, 7219, 6), (-7664, 7181, 8.5), (-7655.5, 7204, 11), (-7549.5, 7190, 6.5), (-7473, 7163, 10)],
    "brush": [(-8030, 7154, -7976, 7178, 14), (-7945, 7160, -7934, 7196, 6), (-7848, 7153, -7808, 7192, 16), (-7800, 7153, -7760, 7180, 9), (-7592, 7172, -7558, 7226, 11), (-7540, 7153, -7488, 7172, 10)],
    "foot": {(-80, 72): [(-36, 35.2), (28, 35.2)], (-75, 72): [(-45, 35.2), (26, 35.2)]},      # (the only two squares anybody works in)
    "drives": LONG(7240)}
PIECES[24] = {
    "title": "Oat Street, Oxgate", "key": "mills", "cols": (-80, -79, -78, -77, -76, -75), "rows": (71,), "ground": WEEDS, "streets": [[[-80, 71], [-74, 71]]], "walks": {"n": 7050, "e": -7450},
    "homes": 24, "lots": (W, ("oldmill",)),
    "buildings": [("Lofts", "lofts", -7998.0, 7083.2, "n", "24 apartments: millwrights' widows on the ground floor, two nurses, a sign painter, a teacher")]
    + row("Malting", "dark_mill", -7938.0, 3, 7096.0, "n", "nobody since the layoffs") + [("MaltingShed", "wreck", -7867.0, 7084.0, "e", "pigeons")]
    + row("Oats", "dark_mill", -7850.0, 4, 7081.8, "n", "nobody since the layoffs: the longest of them, right at the pavement") + [("Counting", "stone", -7752.0, 7087.0, "w", "a church's rummage, let for a dollar a year")]
    + row("Milling", "store", -7732.0, 1, 7092.0, "n", "a band practices on the first floor") + row("MillingEast", "dark_store", -7712.0, 2, 7092.0, "n", "nobody since the layoffs") + row("Coopers", "dark_store", -7646.0, 2, 7086.0, "n", "nobody since the layoffs")
    + row("Corn", "dark_mill", -7580.0, 3, 7083.5, "n", "nobody since the layoffs"),
    "paint": [("Lane", -8045.5, 7141.9, -7457, 7148.1, M.ASPHALT), ("LoftsWalk", -8024, 7061, -8018, 7069, M.WALK), ("LoftsLot", -8017, 7102, -7973, 7121, M.ASPHALT), ("LoftsWay", -7980, 7121, -7973, 7141.9, M.ASPHALT),
              ("MaltingFront", -7939, 7061, -7877, 7075, GRAVEL), ("OatsBack", -7851, 7103, -7769, 7141.9, GRAVEL), ("MillingFront", -7733, 7061, -7671, 7071, CONCRETE), ("MillingBack", -7733, 7114, -7671, 7141.9, GRAVEL),
              ("CoopersFront", -7647, 7061, -7605, 7064, CONCRETE), ("CoopersBack", -7647, 7108, -7605, 7141.9, GRAVEL), ("CornBack", -7581, 7105, -7519, 7141.9, GRAVEL), ("CornerLot", -7508, 7072, -7461, 7112, GRAVEL), ("CornerWay", -7461, 7084, -7457, 7092, GRAVEL)],
    "props": [(BAYS, -7997.4, 7104.8, "n"), (BAYS, -7997.4, 7118.0, "s"), (CRATE, -7738, 7117, "s"), (CRATE, -7736.7, 7117.2, "s"), (CRATE, -7640, 7118, "s")],
    "cars": [("sedan", -8009.6, 7104.9, "n", 3), ("pickup", -7998.8, 7104.9, "s", 4), ("sedan", -7988.0, 7118.0, "s", 0), ("sedan", -8012.3, 7118.0, "n", 1), ("van", -7726.0, 7134.0, "e", 5), ("pickup", -7492.0, 7079.0, "s", 2), ("sedan", -7483.5, 7104.0, "n", 5)],
    "lamps": [(-8019.0, 7112.0), (-7971.5, 7125.0), (-7510.0, 7114.0)],
    "trees": [(-8036, 7071, 10), (-7953, 7070, 8.5), (-7945, 7112, 11), (-7861, 7067, 9), (-7857, 7121, 7), (-7663, 7074, 10), (-7596, 7070, 8), (-7589, 7092, 11.5), (-7514, 7067, 6.5), (-7466, 7066, 9), (-7465, 7126, 10)],
    "brush": [(-7936, 7120, -7880, 7139, 12), (-7848, 7108, -7815, 7138, 8), (-7603, 7074, -7584, 7136, 14), (-7506, 7117, -7470, 7139, 11)],
    "drives": LONG(7145) + [[(-7976.5, 7143), (-7976.5, 7111.5)], [(-7976.5, 7111.4), (-8014, 7111.4)], [(-7452, 7088), (-7500, 7088)]]}
MARKET_AT = [-7450.0, 7230.0]                               # where Mill Street meets Market Road, on the drawing
ON = [n for n in BUILT if n in PIECES]


def squares():
    """Every square built: name -> (its place, its piece)."""
    return {"oxgate_%s_%d_%d" % (PIECES[n]["key"], -i, j): ((i, j), n) for n in ON for i, j in PIECES[n].get("at") or [(i, j) for j in PIECES[n]["rows"] for i in PIECES[n]["cols"]]}


def cells():
    """The map's cells (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, (at, _) in squares().items()]


def roads():
    """The map's own streets along them (tools/make_region.py)."""
    return [s for n in ON for s in PIECES[n]["streets"]]


def levels():
    """The corners the works stand on, and how high: buildings longer than a square."""
    return {c: y for c, y in [(c, LEVEL) for c in LEVEL_CORNERS if 11 in ON] + [(c, WORKS_LEVEL) for c in WORKS_CORNERS if 15 in ON or 16 in ON]}


def lower(H):
    """The map's corners under the works, on one level each (tools/make_region.py, once the roads are laid)."""
    for c, y in levels().items():
        H[c] = y
    return H


def ways(out_ways):
    """Mill Street, and the place where it meets Market Road between two of the map's corners (tools/make_region.py). It is a way, not a street of the
    grid, so that it can meet the diagonal there, and be cut down under the railway one day ("cut": core/ways.gd)."""
    if not {15, 24} & set(ON):
        return
    run = next(w for w in out_ways if w["name"] == "farm_town_link")["run"]
    run.insert(next(k for k, p in enumerate(run) if p[1] > MARKET_AT[1]), list(MARKET_AT))
    street = {"kind": "main_street", "lanes": 2, "speed": 11, "rank": 1}
    if 24 in ON:
        out_ways.append(dict(street, name="mill_street_north", run=[[-7450.0, 7050.0], [-7450.0, 7150.0], list(MARKET_AT)]))
    if 15 in ON:                                            # (to the corner where city hall's squares carry it on, by a street of the grid)
        out_ways.append(dict(street, name="mill_street", run=[list(MARKET_AT)] + [[-7450.0, z] for z in (7350.0, 7450.0, 7550.0, 7650.0)]))


def box(g, x, z, f):
    """A model's outline on the ground where it stands: (x0, z0, x1, z1)."""
    lo, hi = oxgate_painted.model(g)["box"]
    a, b = {"s": ((lo[0], hi[0]), (lo[2], hi[2])), "n": ((-hi[0], -lo[0]), (-hi[2], -lo[2])), "e": ((lo[2], hi[2]), (-hi[0], -lo[0])), "w": ((-hi[2], -lo[2]), (lo[0], hi[0]))}[f]
    return x + a[0], z + b[0], x + a[1], z + b[1]


def paint_of(P):
    """A piece's paint: the pavement along its streets first, then its own, so a way in lies over the pavement."""
    x0, x1 = min(P["cols"]) * 100 - 50, max(P["cols"]) * 100 + 50
    z0, z1 = min(P["rows"]) * 100 - 50, max(P["rows"]) * 100 + 50
    band = {"n": (x0 + 7, z0 + 7, x1 - 7, z0 + 11), "s": (x0 + 7, z1 - 11, x1 - 7, z1 - 7), "w": (x0 + 7, z0 + 7, x0 + 11, z1 - 7), "e": (x1 - 11, z0 + 7, x1 - 7, z1 - 7)}
    return [("Pavement" + s.upper(), *band[s], M.WALK) for s in P["walks"]] + list(P["paint"])


def street_lamps(P):
    """The lamps along its pavements, about every 50 m, each looking at its street and clear of every way in: [(x, z, faces)]. The game's own ring
    of lamps and walkers would run through buildings longer than a square, so these squares have no ring ("pavement_ring")."""
    out = []
    for name, x0, z0, x1, z1, _ in paint_of(P)[:len(P["walks"])]:
        f, along = name[-1].lower(), x1 - x0 > z1 - z0
        n = round((x1 - x0 if along else z1 - z0) / 50)
        for k in range(n + 1):
            for d in (0, 4, -4, 8, -8, 12, -12, 16, -16):
                a = min(max((x0 if along else z0) + k * ((x1 - x0) if along else (z1 - z0)) / n + d, (x0 if along else z0) + .5), (x1 if along else z1) - .5)
                x, z = (a, {"n": z0, "s": z1}[f] + (.4 if f == "n" else -.4)) if along else ({"w": x0, "e": x1}[f] + (.4 if f == "w" else -.4), a)
                b = (x - 2.2, z - 2.2, x + 2.2, z + 2.2)
                if not any(min(b[2], q[3]) > max(b[0], q[1]) and min(b[3], q[4]) > max(b[1], q[2]) for q in P["paint"] + [("", *LANDING)]) and not any(math.hypot(x - q[0], z - q[1]) < 14 for q in out):
                    out.append((x, z, f))
                    break
    return out


def walk(P, i, j):
    """The way people walk in a square, along its pavements, out and back: the points in its own metres, or none."""
    i0, i1, j0, j1 = min(P["cols"]), max(P["cols"]), min(P["rows"]), max(P["rows"])
    on = {f for f, here in (("n", j == j0), ("s", j == j1), ("w", i == i0), ("e", i == i1)) if here and f in P["walks"]}
    line = {"": [], "n": [(-49, -41), (49, -41)], "s": [(-49, 41), (49, 41)], "w": [(-41, -49), (-41, 49)], "e": [(41, -49), (41, 49)], "nw": [(-41, 49), (-41, -41), (49, -41)],
            "en": [(-49, -41), (41, -41), (41, 49)], "sw": [(-41, -49), (-41, 41), (49, 41)], "es": [(-49, 41), (41, 41), (41, -49)]}["".join(sorted(on))] or P.get("foot", {}).get((i, j), [])
    return [[x, 0, z] for x, z in line + line[-2:0:-1]]


def square(nm):
    """What lies in one square, in its own metres. A thing is the square's that holds its middle."""
    (i, j), n = squares()[nm]
    P, mx, mz = PIECES[n], i * 100, j * 100
    mine = lambda x, z: math.floor((x + 50) / 100) == i and math.floor((z + 50) / 100) == j
    q = {k: [] for k in ("paint", "buildings", "props", "cars", "lamps", "trees", "brush", "drives")}
    for name, a, b, c, d, colour in paint_of(P):
        a, b, c, d = max(a, mx - 50) - mx, max(b, mz - 50) - mz, min(c, mx + 50) - mx, min(d, mz + 50) - mz
        if c - a > .05 and d - b > .05:
            q["paint"].append((name, a, b, c, d, colour))
    q["buildings"] = [(b[0], b[1], b[2] - mx, b[3] - mz, b[4], b[5]) for b in P["buildings"] if mine(b[2], b[3])]
    q["props"] = [(g, x - mx, z - mz, f) for g, x, z, f in P["props"] if mine(x, z)]
    q["cars"] = [(w, x - mx, z - mz, f, c) for w, x, z, f, c in P["cars"] if mine(x, z)]
    q["lamps"] = [(x - mx, z - mz, "s") for x, z in P["lamps"] if mine(x, z)] + [(x - mx, z - mz, f) for x, z, f in street_lamps(P) if mine(x, z)]
    q["trees"] = [(x - mx, z - mz, h) for x, z, h in P["trees"] if mine(x, z)]
    q["brush"] = [(a - mx, b - mz, c - mx, d - mz, k) for a, b, c, d, k in P["brush"] if mine((a + c) / 2, (b + d) / 2)]
    q["drives"] = [[[x - mx, z - mz] for x, z in line] for line in P["drives"] if mine(*line[1])]
    return q


def write(nm):
    (at, n), q = squares()[nm], square(nm)
    P, no = PIECES[n], list(squares()).index(nm)
    one = lambda v: ("%.2f" % v).rstrip("0").rstrip(".")
    put = lambda f, x, z, y=0: M.put(f, round(x, 2), round(z, 2), *([y] if y else []))
    grow = [dict(M.TREES, kind="tree", count=1, height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5, seed=3100 + 40 * no + k, clear=[], anywhere=True) for k, (x, z, h) in enumerate(q["trees"])]
    grow += [dict(M.TREES, kind="tree", count=k, height=[2.2, 5.5], area=[a, b, c, d], gap=2.6, seed=3900 + 10 * no + m, clear=[], anywhere=True) for m, (a, b, c, d, k) in enumerate(q["brush"])]
    glbs = sorted({MODEL[b[1]][0] for b in q["buildings"]} | {p[0] for p in q["props"]})
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn", "lamp")]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % P["title"], 'ground_color = %s' % P["ground"],
          'more = ' + json.dumps(dict({"roads": False, "pavement_ring": False, "paint_reach": 50, "scatter": grow}, **({"paths": {"pavement": walk(P, *at)}} if walk(P, *at) else {}))),
          'metadata/_about = "A square of Oxgate\'s works (docs/towns/oxgate.md). Written by tools/make_oxgate_works_west.py: do not edit by hand."',
          'metadata/holds = %d' % len(q["buildings"]), 'metadata/drives = %s' % json.dumps(q["drives"]), '', '[node name="Paint" type="Node3D" parent="."]', '']
    for name, a, b, c, d, colour in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % name, put("s", (a + c) / 2, (b + d) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (one(c - a), one(d - b)), 'color = %s' % colour, '']
    if q["buildings"] or q["props"]:
        o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for name, kind, x, z, f, about in q["buildings"]:
        g, tall, front, back, half, deep = MODEL[kind]
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (name, g), put(f, x, z), 'metadata/pad = %s' % ("false" if n in (11, 15, 16) else '"%s"' % name.rstrip("0123456789").lower()),
              'metadata/height = %s' % tall, 'metadata/walk_in = %s' % str(front is not None).lower(), 'metadata/about = "%s"' % about]
        if front is not None:
            o += ['metadata/front = %s' % front, 'metadata/half = %s' % half, 'metadata/deep = %s' % deep] + (['metadata/back = %s' % back] if back else []) + (['metadata/left = %s' % LEFT[kind]] if kind in LEFT else [])
        o += ['']
    for k, (g, x, z, f) in enumerate(q["props"]):
        o += ['[node name="Prop%d" parent="Buildings" instance=ExtResource("%s")]' % (k + 1, g), put(f, x, z), 'metadata/pad = false', '']
    if q["lamps"]:
        o += ['[node name="Lamps" type="Node3D" parent="."]', '']
    for k, (x, z, f) in enumerate(q["lamps"]):
        o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), put(f, x, z), 'script = ExtResource("lamp")', '']
    if q["cars"]:
        o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for k, (w, x, z, f, c) in enumerate(q["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), put(f, x, z, 0.3), 'script = ExtResource("spawn")', 'thing = "base:%s"' % w, 'use_color = true', 'color = %s' % M.COLOURS[c], '']
    text = oxgate_painted.dress(nm, "\n".join(o))
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)
    return [oxgate_painted.cost(b[1] for b in oxgate_painted.buildings(t)) for t in ("\n".join(o), text)]


def from_line(b, line):
    """How near a box comes to a line, in metres."""
    best = 1e9
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        for k in range(101):
            x, z = ax + (bx - ax) * k / 100, az + (bz - az) * k / 100
            best = min(best, math.hypot(max(b[0] - x, 0, x - b[2]), max(b[1] - z, 0, z - b[3])))
    return best


def check():
    bad = []
    hit = lambda a, b, by=.05: min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ours = {nm: at for nm, (at, _) in squares().items()}
    if BREAK == "cell":
        ours.pop(next(iter(ours)))
    print("the map")
    keys = tuple("base:oxgate_%s_" % P["key"] for P in PIECES.values())
    there = {str(c["block"])[5:]: tuple(c["at"]) for c in region["cells"] if str(c.get("block", "")).startswith(keys)}
    ok("these squares and the map's are the same", there == ours, "%d" % len(ours) if there == ours else "run tools/make_region.py")
    other = [c["at"] for c in region["cells"] if tuple(c.get("at", ())) in ours.values() and str(c.get("block"))[5:] not in ours]
    ok("nobody else's block on one of them", not other, "%s" % (other or "none"))
    streets = region["roads"] if BREAK != "street" else []
    lost = [s for s in roads() if s not in streets]
    ok("their streets are on the map", not lost, "%d" % len(roads()) if not lost else "%s" % lost)
    if levels():
        (oi, oj), rows = region["heights"]["origin"], region["heights"]["rows"]
        off = [c for c, y in levels().items() if abs(rows[c[1] - oj][c[0] - oi] - y) > .01]
        ok("the works' ground is level", not off, "%d corners" % len(levels()) if not off else "%s" % off)
    for n in ON:
        P = PIECES[n]
        print("piece %d: %s" % (n, P["title"]))
        B, props, cars, trees = list(P["buildings"]), list(P["props"]), list(P["cars"]), list(P["trees"])
        if n == FAULT_IN:                                   # the made faults
            b0, d0 = B[0], P["drives"][0][1]
            if BREAK == "lot":
                lot = next(q["poly"] for q in P["lots"][0].layout()["buildings"] if q["label"] == P["lots"][1][-1] and round(sum(z for _, z in q["poly"]) / len(q["poly"]) / 100) in P["rows"])
                B = [b for b in B if not (min(q[0] for q in lot) - 5 < b[2] < max(q[0] for q in lot) + 5 and min(q[1] for q in lot) - 20 < b[3] < max(q[1] for q in lot) + 20)]
            if BREAK == "rail":
                B.append(("Made", "stone", -7460.0, 7560.0, "s", ""))
            if BREAK == "overlap":
                props.append((CRATE, b0[2], b0[3], "s"))
            if BREAK == "market":
                cars.append(("van", W.market_x(7480) + 6, 7480.0, "s", 1))
            if BREAK == "gate":
                P = dict(P, paint=P["paint"] + [("Made", -7470, 7522, -7457, 7530, M.ASPHALT)])
            if BREAK == "siding":
                props.append((CRATE, -7990.0, 7470.0, "s"))
            if BREAK == "landing":
                props.append((CRATE, -7862.0, 8590.0, "s"))
            if BREAK == "lane":
                cars.append(("van", d0[0] + 14, d0[1], "e", 1))
            if BREAK == "cars":
                cars += [("van", d0[0] + 7 * k, d0[1], "e", 1) for k in range(7)]
            if BREAK == "door":
                trees.append((b0[2], b0[3] + (22.5 if b0[4] == "s" else -22.5), 6))
        gone = sorted({g for g in {MODEL[b[1]][0] for b in B} | {p[0] for p in props} if not oxgate_painted.has(g)})
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        houses = [(b[0], box(MODEL[b[1]][0], b[2], b[3], b[4])) for b in B]
        parked = [("a " + w, (x - (1.05 if f in "ns" else 2.6), z - (2.6 if f in "ns" else 1.05), x + (1.05 if f in "ns" else 2.6), z + (2.6 if f in "ns" else 1.05))) for w, x, z, f, _ in cars]
        stood = [("a " + g, box(g, x, z, f)) for g, x, z, f in props if g not in (BAYS, FENCE)]
        posts = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in trees] + [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z in P["lamps"]]
        kerb = [("a street lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in street_lamps(P)]
        rails = [("the fence", box(g, x, z, f)) for g, x, z, f in props if g == FENCE]
        all_ = houses + parked + stood + posts + rails
        into = [(a[0], b[0]) for k, a in enumerate(all_) for b in all_[k + 1:] if hit(a[1], b[1]) and not a[0] == b[0] == "the fence"]
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        x0, x1 = min(P["cols"]) * 100 - 39, max(P["cols"]) * 100 + 39.05
        if "at" in P:                                       # (a piece that is not a whole rectangle of squares: free up to the squares it leaves to others)
            x0, x1 = x0 - 11 * ("w" not in P["walks"]), x1 + 11 * ("e" not in P["walks"])
        z0, z1 = min(P["rows"]) * 100 - 39 - 11 * ("n" not in P["walks"]), max(P["rows"]) * 100 + 39 + 11 * ("s" not in P["walks"])
        out = [a for a, b in all_ if b[0] < x0 or b[2] > x1 or b[1] < z0 or b[3] > z1] if BREAK != "rail" else []
        ok("all of it back from the streets", not out, "%s" % (out[:4] or "yes"))
        T, labels = P["lots"]
        for r in T.layout()["buildings"]:
            xs, zs = [p[0] for p in r["poly"]], [p[1] for p in r["poly"]]
            lot = (min(xs), min(zs), max(xs), max(zs))
            if r["label"] in labels and z0 - 11 <= (lot[1] + lot[3]) / 2 <= z1 + 11:
                roof = sum(max(0, min(b[2], lot[2]) - max(b[0], lot[0])) * max(0, min(b[3], lot[3]) - max(b[1], lot[1])) for _, b in houses)
                share = roof / ((lot[2] - lot[0]) * (lot[3] - lot[1]))
                ok("the drawn lot at %d, %d is built" % lot[:2], share >= (.15 if r["label"] == "silos" else .25), "%s, %d%% of it under roof" % (r["label"], round(share * 100)))
        if n in (22, 24):                                          # no two rows of bays side by side made alike: how long, how tall, how far back
            runs = {}
            for b in B:
                if b[1].split("_")[-1] in ("mill", "store"):
                    runs.setdefault(b[0].rstrip("0123456789"), []).append(b)
            made = [(len(v), v[0][1].split("_")[-1], round(v[0][3])) for v in runs.values()]
            made[1:2] = made[:1] if BREAK == "twin" else made[1:2]
            alike = [k for k in range(len(made) - 1) if made[k] == made[k + 1]]
            ok("no mill is its neighbour over again", not alike and len({m[1] for m in made}) > 1, "%d rows of bays, each its own" % len(made) if not alike else "rows %s" % alike)
        met = set()
        for line in P["drives"]:
            for (ax, az), (bx, bz) in zip(line, line[1:]):
                for k in range(101):
                    x, z = ax + (bx - ax) * k / 100, az + (bz - az) * k / 100
                    met |= {a for a, b in all_ + kerb if hit(b, (x - 1.2, z - 1.2, x + 1.2, z + 1.2))}
        ok("the ways for trucks and cars are clear", not met, "%d of them" % len(P["drives"]) if not met else "%s" % sorted(met)[:4])
        doors = [(b[0], b[2], b[3] + s * (d + 1.5) * (1 if b[4] == "s" else -1)) for b in B for s, d in ((1, MODEL[b[1]][2]), (-1, MODEL[b[1]][3])) if d]
        near = [(a, w) for a, x, z in doors for w, b in stood + parked + posts + rails if b[0] - 3 < x < b[2] + 3 and b[1] - 2.5 < z < b[3] + 2.5]
        ok("nothing stands before a door", not near, "%d doorways" % len(doors) if not near else "%s" % near[:4])
        if n in (15, 16):
            near = [a for a, b in all_ + kerb if a != "Packing" and from_line(b, [(W.market_x(z), z) for z in (7050, 7575)]) < W.D.W_MARKET / 2]
            ok("clear of Market Road", not near, "yes" if not near else "%s" % near[:4])
            gate = [q[0] for q in P["paint"] if q[3] > -7461 and q[4] > 7430 and q[2] < 7650]
            ok("no way in off Mill Street by the railway", not gate, "yes" if not gate else "%s" % gate)
            laid = [a for a, b in all_ if from_line(b, W.SPUR) < W.SPUR_HALF]
            ok("the siding's bed is bare", not laid, "yes" if not laid else "%s" % laid[:4])
        if n == 11:
            under = [a for a, b in all_ + kerb if hit(b, LANDING) and a != "FullGoods"]
            ok("the conveyor's landing is bare", not under, "z 8590" if not under else "%s" % under)
        close = [(a, round(from_line(b, line), 1)) for k, (a, b) in enumerate(all_) for line in RAIL if from_line(b, line) < (20 if k < len(houses) else 8)]
        ok("clear of the railway to come", not close, "yes" if not close else "%s" % close[:4])
        many = {}
        for _, x, z, _, _ in cars:
            k = (round(x / 100), round(z / 100))
            many[k] = many.get(k, 0) + 1
        ok("at most %d parked cars a square" % CARS_MOST, max(many.values(), default=0) <= CARS_MOST, "%d in all" % len(cars))
        most = max(len(square(nm)["paint"]) for nm, (_, k) in squares().items() if k == n)
        ok("at most 40 painted rectangles a square", most <= 40, "%d" % most)
    if not bad and not BREAK:
        for n in ON:
            cost = [write(nm) for nm, (_, k) in squares().items() if k == n]
            P = PIECES[n]
            print("piece %d: %d squares, %d buildings, %d homes, %d marked spaces, %d vehicles; %d triangles in %d surfaces as first made, %d in %d painted" % (
                n, len(cost), len(P["buildings"]), P.get("homes", 0), 12 * sum(p[0] == BAYS for p in P["props"]), len(P["cars"]),
                sum(c[0][0] for c in cost), sum(c[0][1] for c in cost), sum(c[1][0] for c in cost), sum(c[1][1] for c in cost)))
    if not bad:                                             # as the scenes are on disk: every painting's windows light at night, near and far
        placed = {b[1] for nm in squares() for b in oxgate_painted.buildings(oxgate_painted.read(nm)) if "_painted" in b[1] and not any(d in b[1] for d in ("shed", "bay_row", "glass_warehouse", "oxgate_silo", "_empty"))}
        listed = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
        dark = sorted(g for p in placed for g in (p, p + "_far") if not listed.get(g, {}).get("lit", {}).get("windows"))
        ok("every painting's windows are listed", not dark, "%d paintings, near and far" % len(placed) if not dark else "%s: run tools/make_painted_json.py --add" % dark)
    print("OXGATE_WORKS_WEST: %s" % ("PASS (%d squares)" % len(ours) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
