"""Oxgate's cereal works, a signed piece at a time (the glass works have their own maker, tools/make_oxgate_works_west.py).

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
  19  the cereal mills: 28 bays six floors high, two long ranges and a wing across the middle, wall to wall, with a court each side of the wing; the
      ovens' hall south of them with a lane to its loading doors; and the works' yard road from Water Street to Market Road ("yard" below: the
      squares are piece 22's, which takes them over whole). The mills' east end and the way out at Market Road stand in a square of piece 15.
  20  Mill Street's east side: the boiler house and stack, water tower, staff lots, church, used cars and Oat Street's east end.
      The gate joins the yard road to Mill Street in the adjoining square.
  22  the dark mills, south row, on the works' yard road: the works still stores cartons at the west end and keeps its repair shop at the
      east; the long middle is empty and stands open, and one mill is down to its floor slab.
  24  the dark mills, north row, on Oat Street: the oldest, at Water Street, has been made into apartments; the rest is dark. With it come Oat
      Street, the lane between the rows, and Mill Street from Oat Street down to Market Road.

    python tools/make_oxgate_cereal.py      writes the squares and their checks: OXGATE_CEREAL: PASS or FAIL
    --break=lamps | lot | twin | overlap | lane | door | landing | rail | cars | street | cell | market | gate | siding | walk | mouth | route | across      made faults: each must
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
FAULT_IN = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--piece=")), 20 if BREAK in ("lamps", "door", "overlap", "lane", "cars", "lot") else 15)
BUILT = (15, 16, 19, 20)                                              # (22 and 24, the mills, have their tables here and are not built yet: add their numbers, and call ways() in tools/make_region.py)
# (11, the glass works' way out, is left out on this branch: the glass works land on their own first, and their maker is merged with this one then)
# A model: its file, how tall its far stand-in is, from its middle to its front, to its back door (None: none), half its width, how deep to walk in.
MODEL = {"store": ("kit_warehouse_bay", 17.0, 20.0, 20.0, 9.0, 4.0), "goods": ("oxgate_glass_warehouse", 11.0, None, None, 79.0, 0),
         "mill": ("kit_mill_bay", 25.4, 20.0, 20.0, 9.0, 4.0), "lofts": ("oxgate_mill_flats", 17.0, 15.0, None, 34.0, 8.0),
         "packing": ("oxgate_beepis_packaging", 9.8, None, None, 100.0, 0), "finished": ("oxgate_beepis_warehouse", 10.2, 69.6, None, 61.0, 4.0),
         "works_mill": ("kit_mill_bay", 25.4, 20.0, 20.0, 9.0, 4.0), "works_mill_wing": ("kit_mill_bay", 25.4, 20.0, None, 9.0, 4.0),      # (_wing: the wing across the middle stands against its court door)
         "ovens": ("oxgate_beepis_ovens", 11.5, None, None, 105.0, 0),
         "bin": ("oxgate_silo", 24.0, None, None, 3.0, 0), "headhouse": ("kit_grain_elevator", 23.0, 9.4, None, 6.0, 1.5),
         "dark_store": ("kit_warehouse_bay_painted_empty", 17.0, 20.0, 20.0, 9.0, 4.0), "dark_mill": ("kit_mill_bay_painted_empty", 25.4, 20.0, 20.0, 9.0, 4.0),      # (long empty: a painting of its own, so nothing swaps it)
         "stone": ("oxgate_river_warehouse", 19.0, None, None, 19.0, 0), "shed": ("oxgate_shed_old", 3.0, None, None, 2.0, 0), "wreck": ("oxgate_shed_derelict", 3.0, None, None, 2.0, 0),
         "gate": ("oxgate_works_gate", 6.1, 3.4, None, 1.5, 3.0), "clapboard": ("oxgate_church_clapboard", 9.0, 11.35, None, 2.0, 4.0), "car_office": ("kit_used_car_office", 4.6, 5.0, None, 2.0, 4.0),
         "boilers": ("oxgate_beepis_boiler_house", 19.5, None, None, 49.0, 0), "tower": ("kit_water_tower", 28.9, None, None, 5.0, 0),
         "stack": ("kit_smokestack", 60.4, None, None, 5.0, 0)}
DOOR_X = {"works_mill": (-2.5, 2.5), "works_mill_wing": (-2.5, None), "gate": (-5.8, None), "clapboard": (-0.8, None)}      # where a bay's doorways are along it, front and back, for the ways people walk
LEFT = {"finished": 60.8}                                   # a door on its left side too: that far from its middle (the drivers' way into the dispatch office)
FENCE, TRUCK, CRATE, BAYS, ROWS, SHORT = "pharma_fence", "pharma_trailer", "crate", "kit_bay_row_single_12", "kit_bay_rows", "kit_bay_rows_6"
FLAT = {BAYS: 12, ROWS: 24, SHORT: 12}                                 # paint on the ground, and how many cars it marks out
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
# The yard road, Water Street to Market Road, and the pavement along the mills' north doors: piece 19 lays them, and piece 22 has them when it takes the squares over.
YARD = [("YardRoad", -8045.5, 7236.9, -7462, 7243.1, M.ASPHALT), ("YardCorner", -7850, 7243.1, -7846, 7247.1, M.ASPHALT), ("EastLaneTop", -7860.5, 7243.1, -7850, 7250, M.ASPHALT),
        ("MillWalk", -7830, 7243.9, -7550, 7249.6, CONCRETE), ("MillWalkEast", -7550, 7244.6, -7470, 7247.6, M.WALK),
        ("MillWalkEnd", -7470, 7244.6, -7469.2, 7246.6, M.WALK), ("MillWalkTip", -7469.2, 7244.6, -7468.3, 7245.6, M.WALK)]   # (stepped, to the edge of a road that passes slantwise)
YARD_PATHS = [[(-7470, 7246.1), (-7551, 7246.1)], [(-7551, 7246.1), (-7650, 7246.1)], [(-7650, 7246.1), (-7750, 7246.1)], [(-7750, 7246.1), (-7826, 7246.1)]]
YARD_FOOT = {(-78, 72): [(-28, 46.5), (49, 46.5)], (-77, 72): [(-49, 46.5), (49, 46.5)], (-76, 72): [(-49, 46.5), (49, 46.5)], (-75, 72): [(-49, 46.1), (-24, 46.1)]}
PIECES[22]["paint"] = YARD + PIECES[22]["paint"][1:]
PIECES[22]["foot"].update({k: v for k, v in YARD_FOOT.items() if k not in PIECES[22]["foot"]})
PIECES[22]["paths"] = YARD_PATHS
GATE_LAMPS = [(-7481.0, 7248.6), (-7478.0, 7234.8)] if 20 in BUILT else []      # (one each side of the way in to the works gate)
PIECES["yard"] = dict(PIECES[22], title="The works' yard road, Oxgate", lots=(W, ()), buildings=[], paint=YARD, props=[], cars=[], foot=YARD_FOOT,
                      lamps=[(-7985.0, 7234.6), (-7858.0, 7234.8), (-7757.0, 7234.7), (-7655.0, 7234.8), (-7552.0, 7234.8)] + GATE_LAMPS, drives=LONG(7240) + [[(-7854.4, 7240), (-7854.4, 7249)]])
# The works gate at the yard road's end, where Mill Street meets Market Road: the trucks' lane on the road, the turnstiles on the pavement and a fence along the entrance.
# Its arm stands up (ARM): nothing in the game lifts it, and down it would shut the road.
GATE = ("Gate", "gate", -7493.0, 7246.85, "e", "Beepis: the timekeeper, his cards and his coffee; the arm is up from the first shift to the last")
GATE_PATHS = [[(-7486.0, 7252.65), (-7486.0, 7246.1)]]
GATE_FENCE = fence(-7490.8, 7235.6, -7467.6, 7235.6)
ARM = 80.0                                                  # degrees
if 20 in BUILT:
    for P in (PIECES[22], PIECES["yard"]):
        P.update(buildings=P["buildings"] + [GATE], props=P["props"] + GATE_FENCE, paths=YARD_PATHS + GATE_PATHS)
PIECES[20] = {
    "title": "The cereal works' boiler house and Mill Street, Oxgate", "key": "boilers", "cols": (-74, -73), "rows": (71, 72, 73, 74), "ground": M.GRASS, "streets": [], "walks": {"w": -7450, "n": 7050},
    "lots": (W, ("church", "boiler", "tower")),
    "buildings": [("Church", "clapboard", -7423.6, 7270.5, "w", "the church that would not sell: older than the works, and its Wednesday pantry feeds half the second shift"),
                  ("CarOffice", "car_office", -7399.5, 7332.0, "w", "used cars, across from the gate: paydays are the busy weekends"),
                  ("Boilers", "boilers", -7389.5, 7400.75, "s", "Beepis: steam for the ovens; a fireman and an oiler, day and night"), ("Stack", "stack", -7335.9, 7401.5, "e", "the boilers' smokestack"),
                  ("WaterTower", "tower", -7420.0, 7443.5, "s", "the works' own water, and its name over the town")],
    "paint": [("CarLot", -7436, 7301, -7392, 7364.6, M.ASPHALT), ("NorthBed", -7405, 7311, -7395, 7321, WEEDS), ("SouthBed", -7405, 7343, -7395, 7353, WEEDS),
              ("FrontBed", -7436, 7310, -7431, 7316, WEEDS), ("RearBed", -7436, 7348, -7431, 7354, WEEDS),
              ("CarLotMouth", -7443, 7328, -7436, 7336, M.ASPHALT), ("StaffLot", -7390, 7245.4, -7309, 7342, M.ASPHALT), ("StaffEnd", -7348, 7342, -7316, 7366, M.ASPHALT), ("StaffWay", -7316, 7342, -7309, 7371.9, M.ASPHALT),
              ("BoilerLane", -7443, 7371.9, -7300, 7378.1, M.ASPHALT), ("BoilerDoor", -7439, 7388.05, -7433.2, 7392.45, CONCRETE), ("CoalYard", -7364, 7378.1, -7329, 7383.6, CONCRETE), ("StackYard", -7329, 7378.1, -7309, 7414, GRAVEL),
              ("TowerBed", -7427, 7437.5, -7413, 7449.5, GRAVEL), ("TowerPath", -7439, 7442, -7427, 7444.5, GRAVEL), ("ChurchWalk", -7439, 7268, -7434.7, 7271.4, M.WALK), ("ChurchRampWalk", -7439, 7274.2, -7433.4, 7276.6, M.WALK),
              ("CutThrough", -7439, 7294.6, -7390, 7296.6, M.WALK), ("ShiftWalk", -7439, 7238.4, -7386.2, 7240.6, M.WALK), ("ShiftWalkNorth", -7388.4, 7234, -7386.2, 7238.4, M.WALK), ("ShiftWalkSouth", -7388.4, 7240.6, -7386.2, 7245.4, M.WALK),
              ("TriangleLot", -7389.8, 7173.8, -7310, 7234, M.ASPHALT), ("TriangleCross", -7310, 7173.8, -7276.5, 7180.6, M.ASPHALT), ("TriangleWay", -7283.5, 7057, -7276.5, 7173.8, M.ASPHALT)]
    + [("Island%d" % z, -7352, z - 5, -7348, z + 5, WEEDS) for z in (7186, 7204, 7222, 7258, 7276, 7294, 7312, 7330, 7356)],
    "props": [(ROWS, x, z, "s") for x in (-7368.5, -7331.5) for z in (7258, 7276, 7294, 7312, 7330)]
    + [(ROWS, x, z, "s") for x in (-7368.5, -7331.5) for z in (7186, 7204, 7222)]
    + [(ROWS, -7331.5, 7356, "s"), (BAYS, -7419.0, 7304.2, "s"), (BAYS, -7419.0, 7361.4, "s"),
       (SHORT, -7417.5, 7319, "s"), (SHORT, -7424, 7345, "s"), ("kit_bus_stop_post_painted", -7437.9, 7096.0, "w")],
    "cars": [# The dealer's short rows flank the office drive. Its last rank is across the square line.
             ("sedan", -7431.15, 7304.4, "s", 1), ("pickup", -7425.75, 7304.4, "s", 4),
             ("sedan", -7413.45, 7321.6, "s", 2), ("van", -7425.35, 7342.4, "n", 3),
             ("sedan", -7422.65, 7347.6, "s", 5), ("pickup", -7428.45, 7361.2, "n", 2),
             ("sedan", -7423.05, 7361.2, "n", 3), ("sedan", -7417.65, 7361.2, "n", 0),
             ("van", -7412.25, 7361.2, "n", 4), ("sedan", -7406.85, 7361.2, "n", 1),
             ("pickup", -7409.55, 7361.2, "n", 0),
             # Staff, north of Market Road.
             ("sedan", -7332.85, 7188.6, "s", 2), ("pickup", -7367.15, 7224.6, "s", 1), ("sedan", -7380.65, 7201.4, "n", 5),
             ("sedan", -7372.55, 7183.4, "n", 4), ("pickup", -7340.95, 7206.6, "s", 0), ("sedan", -7322.05, 7219.4, "n", 1),
             ("pickup", -7375.25, 7188.6, "s", 0), ("sedan", -7361.75, 7201.4, "n", 2), ("sedan", -7377.95, 7224.6, "s", 4),
             ("sedan", -7343.65, 7183.4, "n", 3), ("pickup", -7327.45, 7201.4, "n", 5), ("sedan", -7335.55, 7224.6, "s", 3),
             # Staff, south of Market Road.
             ("sedan", -7375.25, 7273.4, "n", 2), ("sedan", -7340.95, 7255.4, "n", 4), ("sedan", -7327.45, 7260.6, "s", 1),
             ("pickup", -7335.55, 7291.4, "n", 5), ("sedan", -7322.05, 7309.4, "n", 3), ("pickup", -7338.25, 7314.6, "s", 0),
             ("sedan", -7324.75, 7332.6, "s", 2), ("sedan", -7335.55, 7353.4, "n", 4), ("pickup", -7327.45, 7358.6, "s", 3),
             ("sedan", -7340.95, 7358.6, "s", 1), ("sedan", -7322.05, 7353.4, "n", 0), ("pickup", -7332.85, 7358.6, "s", 2),
             ("van", -7345.0, 7381.0, "e", 0)],
    "lamps": [(-7349.75, 7258.0), (-7349.75, 7294.0), (-7349.75, 7330.0), (-7349.9, 7186.0), (-7349.9, 7222.0), (-7316.4, 7204.0), (-7286.0, 7119.0), (-7408.0, 7317.0), (-7409.0, 7346.0), (-7433.5, 7320.0), (-7434.0, 7346.0), (-7349.8, 7356.0), (-7380.0, 7379.6), (-7306.0, 7380.5)],
    "trees": [(-7428, 7074, 9.5), (-7402, 7069, 7), (-7371, 7083, 11), (-7413, 7097, 8), (-7392, 7118, 10), (-7430, 7131, 8.5), (-7430, 7160, 9), (-7418, 7176, 7), (-7298, 7078, 9), (-7304, 7118, 11), (-7330, 7131, 8), (-7268, 7101, 7), (-7264, 7144, 9.5),
              (-7362, 7162, 9), (-7322, 7165, 6.5), (-7294, 7203, 10), (-7272, 7232, 8), (-7290, 7268, 11), (-7270, 7301, 7.5), (-7296, 7333, 9), (-7280, 7349, 10.5), (-7406, 7256, 11), (-7429, 7286, 9), (-7402, 7284, 8),
              (-7401, 7316, 6.5), (-7401, 7348, 7), (-7433.5, 7313, 6), (-7433.5, 7351, 6.5),
              (-7349.8, 7276, 7), (-7349.8, 7312, 7.5), (-7349.8, 7204, 7), (-7404, 7431, 8), (-7371, 7437, 10), (-7344, 7429, 6.5), (-7295, 7402, 9), (-7271, 7424, 11), (-7279, 7441, 7)],
    "brush": [(-7404, 7312, -7396, 7319, 4), (-7404, 7344, -7396, 7350, 4),
              (-7351.5, 7272, -7348.5, 7280, 2), (-7351.5, 7308, -7348.5, 7316, 2), (-7351.5, 7200, -7348.5, 7208, 2),
              (-7398, 7064, -7366, 7076, 5), (-7403, 7424, -7356, 7446, 9), (-7304, 7384, -7262, 7446, 12)],
    "foot": {(-73, 71): [(-49, -41), (-22, -41)], (-74, 72): [(-41, -49), (-41, 2)]},
    "drives": [[(-7448, 7375), (-7352, 7375)], [(-7352, 7375), (-7303, 7375)], [(-7312.5, 7374), (-7312.5, 7340)], [(-7312.5, 7340), (-7312.5, 7249)], [(-7312.5, 7249), (-7386.5, 7249)], [(-7386.5, 7249), (-7386.5, 7338.7)], [(-7386, 7338.7), (-7313, 7338.7)],
               [(-7314, 7267), (-7385, 7267)], [(-7314, 7285), (-7385, 7285)], [(-7314, 7303), (-7385, 7303)], [(-7314, 7321), (-7385, 7321)], [(-7314, 7348), (-7346, 7348)], [(-7314, 7364), (-7346, 7364)], [(-7280, 7052), (-7280, 7177.2)], [(-7280, 7177.2), (-7313.4, 7177.2)], [(-7313.4, 7177.2), (-7313.4, 7230.7)],
               [(-7313.4, 7230.7), (-7386.4, 7230.7)], [(-7386.4, 7230.7), (-7386.4, 7177.2)], [(-7386.4, 7177.2), (-7313.4, 7177.2)], [(-7314, 7195), (-7385, 7195)], [(-7314, 7213), (-7385, 7213)], [(-7448, 7332), (-7409, 7332)], [(-7430, 7332), (-7430, 7311)], [(-7414, 7332), (-7414, 7354)]],
    "paths": [[(-7441, 7060), (-7441, 7100)], [(-7441, 7100), (-7441, 7201)], [(-7441, 7237), (-7441, 7249)], [(-7441, 7251), (-7441, 7349)], [(-7441, 7351), (-7441, 7448)], [(-7441, 7059), (-7351, 7059)], [(-7349, 7059), (-7323, 7059)], [(-7472, 7246.95), (-7441, 7246.95)],
              [(-7441, 7269.7), (-7436.4, 7269.7)], [(-7441, 7275.4), (-7435.7, 7275.4)], [(-7441, 7332), (-7406.5, 7332)], [(-7441, 7295.6), (-7387, 7295.6)], [(-7441, 7239.5), (-7387.3, 7239.5)], [(-7387.3, 7239.5), (-7387.3, 7231)], [(-7387.3, 7239.5), (-7387.3, 7248)], [(-7441, 7390.25), (-7433.1, 7390.25)]]}

PIECES[19] = {
    "title": "The cereal mills, Oxgate", "key": "mill", "at": [(-78, 73), (-77, 73), (-76, 73), (-78, 74), (-77, 74)], "cols": (-78, -77, -76), "rows": (73, 74), "ground": M.GRASS, "streets": [], "walks": {},
    "lots": (W, ("mills", "ovens")),
    "buildings": [(nm, "works_mill_wing" if x in (-7720.0, -7700.0) else k, x, z, f, a) for nm, k, x, z, f, a in row("MillNorth", "works_mill", -7830.0, 14, 7270.0, "n", "Beepis: oats and corn, milled three shifts a day")]
    + [("MillWing%d" % (k + 1), "works_mill", -7720.0, 7300.0 + 20 * k, "e", "Beepis: the sifters, and the time clock both ranges use") for k in range(3)]
    + [(nm, "works_mill_wing" if x in (-7740.0, -7720.0) else k, x, z, f, a) for nm, k, x, z, f, a in row("MillSouth", "works_mill", -7830.0, 9, 7370.0, "s", "Beepis: the rolls, and the chutes over to the ovens")]
    + [("Ovens", "ovens", -7709.3, 7418.9, "s", "Beepis: cooked, flaked and toasted; the whole north side smells of it at six in the morning")],
    "paint": [("WestCourt", -7850, 7294.5, -7744.5, 7345.5, M.ASPHALT), ("WestCourtNorth", -7830, 7290.4, -7740.4, 7294.5, CONCRETE), ("WestCourtSouth", -7830, 7345.5, -7740.4, 7349.6, CONCRETE), ("WestCourtWing", -7744.5, 7294.5, -7740.4, 7345.5, CONCRETE),
              ("EastCourt", -7695.5, 7294.5, -7601, 7345.5, M.ASPHALT), ("EastCourtNorth", -7699.6, 7290.4, -7552, 7294.5, CONCRETE), ("EastCourtSouth", -7699.6, 7345.5, -7610, 7349.6, CONCRETE), ("EastCourtWing", -7699.6, 7294.5, -7695.5, 7345.5, CONCRETE),
              ("EastCourtWay", -7610, 7345.5, -7601, 7350, M.ASPHALT), ("LunchPatch", -7594, 7308, -7575, 7319, CONCRETE), ("LunchPath", -7601, 7312.6, -7594, 7314.4, CONCRETE),
              ("CrossRoad", -7850, 7391.5, -7650, 7398.1, M.ASPHALT), ("CrossCorner", -7850, 7387.5, -7846, 7391.5, M.ASPHALT), ("OvensWay", -7835.1, 7398.1, -7828.9, 7446.6, M.ASPHALT), ("OvensWayCorner", -7828.9, 7398.1, -7824.9, 7402.1, M.ASPHALT),
              ("OvensLaneCorner", -7828.9, 7435.4, -7824.9, 7439.4, M.ASPHALT), ("OvensLane", -7828.9, 7439.4, -7650, 7446.6, M.ASPHALT), ("TurningPad", -7664, 7446.6, -7654, 7450, M.ASPHALT)],
    "props": [(BAYS, -7795.0, 7300.2, "s"), (TRUCK, -7787.4, 7336.8, "e"), (TRUCK, -7826.0, 7337.6, "e"), (BAYS, -7657.0, 7339.6, "s"), (TRUCK, -7663.0, 7301.4, "e")]
    + [(CRATE, x, z, "s") for x, z in ((-7752.2, 7341.8), (-7751.0, 7341.9), (-7751.7, 7340.6), (-7692.6, 7306.2), (-7692.5, 7307.4), (-7622.0, 7299.0), (-7620.8, 7298.8))]
    + [("oxgate_picnic_table", -7589.5, 7311.2, "s"), ("oxgate_picnic_table", -7584.3, 7315.6, "e"), ("oxgate_picnic_table", -7579.4, 7311.0, "s")]
    + fence(-7551.6, 7290.8, -7551.6, 7331) + fence(-7551.6, 7331.1, -7564, 7331.1) + fence(-7564.1, 7331.1, -7564.1, 7348.8) + fence(-7564.1, 7348.8, -7600.8, 7348.8),
    "cars": [("pickup", -7807.15, 7300.0, "s", 5), ("sedan", -7799.05, 7300.0, "n", 3), ("sedan", -7788.25, 7300.0, "s", 1), ("van", -7782.85, 7300.0, "s", 2),
             ("sedan", -7669.15, 7339.4, "n", 4), ("pickup", -7661.05, 7339.4, "s", 0), ("sedan", -7655.65, 7339.4, "s", 2), ("van", -7629.0, 7301.6, "e", 2)],
    "lamps": [(-7832.0, 7288.0), (-7771.0, 7296.0), (-7746.0, 7331.0), (-7693.5, 7332.0), (-7643.0, 7296.0), (-7599.0, 7326.0), (-7822.0, 7421.0), (-7738.0, 7447.4), (-7838.0, 7390.6)],
    "trees": [(-7841, 7264, 7), (-7843, 7281, 9), (-7840, 7360, 8.5), (-7842, 7374, 6.5), (-7590.5, 7302.5, 8), (-7573, 7323, 9.5), (-7588, 7336, 7), (-7567, 7302, 8.5), (-7571.5, 7341, 6), (-7819.5, 7409, 6)],
    "brush": [],
    "foot": {(-78, 73): [(-28, -7.8), (49, -7.8)], (-77, 73): [(4, -7.8), (49, -7.8)], (-76, 73): [(-49, -7.8), (40, -7.8)]},
    "drives": [[(-7854, 7319), (-7752, 7319)], [(-7603.8, 7349), (-7604, 7319)], [(-7604, 7319), (-7690, 7319)], [(-7853, 7395), (-7752, 7395)], [(-7752, 7395), (-7651, 7395)], [(-7832, 7395), (-7832, 7440)],
               [(-7827, 7443.2), (-7752, 7443.2)], [(-7752, 7443.2), (-7651, 7443.2)]],
    "paths": [[(-7855, 7293), (-7752, 7293)], [(-7752, 7293), (-7743, 7293), (-7743, 7346.5)], [(-7855, 7346.5), (-7752, 7346.5)],
              [(-7604, 7349), (-7604, 7293), (-7652, 7293)], [(-7604, 7293), (-7554, 7293)], [(-7652, 7293), (-7697, 7293), (-7697, 7346.5)], [(-7604, 7346.5), (-7649, 7346.5)], [(-7649, 7346.5), (-7697, 7346.5)],
              [(-7651, 7393.2), (-7749, 7393.2)], [(-7751, 7393.2), (-7827, 7393.2)]]}
if 19 in BUILT:                                             # the mills' east end, the way out at Market Road and the turning pad: in squares of piece 15
    P = PIECES[15]
    P["buildings"] = P["buildings"] + row("MillSouthEast", "works_mill", -7650.0, 2, 7370.0, "s", "Beepis: the rolls, and the chutes over to the ovens")
    P["paint"] = P["paint"] + [("CrossRoad", -7650, 7391.5, -7595, 7398.1, M.ASPHALT), ("CrossMouth", -7595, 7391.5, -7591.5, 7395, M.ASPHALT), ("CrossMouthEnd", -7595, 7395, -7592.8, 7397, M.ASPHALT), ("EastCourtWay", -7608, 7350, -7601, 7391.5, M.ASPHALT),
                               ("OvensLaneEnd", -7650, 7439.4, -7645, 7446.6, M.ASPHALT), ("TurningPad", -7664, 7450, -7654, 7460, M.ASPHALT)]
    P["props"] = P["props"] + fence(-7600.4, 7350.4, -7600.4, 7391)
    P["drives"] = P["drives"] + [[(-7604.2, 7394), (-7604.2, 7352)], [(-7651, 7395), (-7588, 7395)], [(-7659, 7444), (-7659, 7458.5)], [(-7657, 7443.2), (-7647.5, 7443.2)]]
    P["paths"] = [[(-7593, 7393.2), (-7649, 7393.2)], [(-7604, 7393.2), (-7604, 7351)]]
# What a long truck is driven along, by the game's own pedals: in at Market Road and Mill Street, along the yard road, the cross road and the ovens' lane to its turning pad; then
# from the pad back and out at Market Road. Its corners, rounded to 8 m by tools/oxgate_cereal.gd.
ROUTES = {"in": [(-7431, 7207.2), (-7458.3, 7240), (-7854.6, 7240), (-7854.6, 7395), (-7832, 7395), (-7832, 7443.2), (-7649, 7443.2)],
          "out": [(-7659, 7457), (-7659, 7443.2), (-7832, 7443.2), (-7832, 7395), (-7588, 7395), (-7572, 7376.4)]} if 19 in BUILT else {}
MARKET_AT = [-7450.0, 7230.0]                               # where Mill Street meets Market Road, on the drawing
ON = [n for n in BUILT if n in PIECES and n != 20] + (["yard"] if 19 in BUILT and 22 not in BUILT else [])
if 20 in BUILT:
    ON.append(20)  # Keep the existing squares' scatter seeds stable.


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
    if not {15, 20, 24} & set(ON):
        return
    run = next(w for w in out_ways if w["name"] == "farm_town_link")["run"]
    run.insert(next(k for k, p in enumerate(run) if p[1] > MARKET_AT[1]), list(MARKET_AT))
    street = {"kind": "main_street", "lanes": 2, "speed": 11, "rank": 1}
    if {20, 24} & set(ON):
        out_ways.append(dict(street, name="mill_street_north", run=[[-7450.0, 7050.0], [-7450.0, 7150.0], list(MARKET_AT)]))
    if 20 in ON:                                            # (over Market Road, at a place both have, to the way in to the staff's lot; a street of the grid can only meet a road at a corner)
        out_ways.append(dict(street, name="oat_street", run=[[-7450.0, 7050.0], [-7375.0, 7050.0], [-7300.0, 7050.0], [-7276.0, 7050.0]]))
    if 15 in ON:                                            # (to the corner where city hall's squares carry it on, by a street of the grid)
        out_ways.append(dict(street, name="mill_street", run=[list(MARKET_AT)] + [[-7450.0, z] for z in (7350.0, 7450.0, 7550.0, 7650.0)]))


def box(g, x, z, f):
    """A model's outline on the ground where it stands: (x0, z0, x1, z1)."""
    lo, hi = oxgate_painted.model(g)["box"]
    a, b = {"s": ((lo[0], hi[0]), (lo[2], hi[2])), "n": ((-hi[0], -lo[0]), (-hi[2], -lo[2])), "e": ((lo[2], hi[2]), (-hi[0], -lo[0])), "w": ((-hi[2], -lo[2]), (lo[0], hi[0]))}[f]
    return x + a[0], z + b[0], x + a[1], z + b[1]


def outlines(b, walking=False):
    """A building's outline, or of one that people go through or under (the gate, the boilers' pipe) each of its solid parts at a person's height."""
    if b[1] not in ("gate", "boilers"):
        return [box(MODEL[b[1]][0], b[2], b[3], b[4])]
    parts = [((-11.4, -3.4), (-3.4, 3.4))] if b[1] == "gate" else []
    for lo, hi in oxgate_painted.lumps(oxgate_painted.model(MODEL[b[1]][0])["solid"]):
        if hi[1] <= .3 or lo[1] >= 1.8:
            continue
        # The boiler plinth projects beyond the brickwork at the service door.
        # Count it for clearance, but only count the hall once for roof area.
        if lo[1] < -.1 and hi[0] - lo[0] > 6 and not (walking and b[1] == "boilers"):
            continue
        parts.append(((lo[0], hi[0]), (lo[2], hi[2])))
    out = []
    for (x0, x1), (z0, z1) in parts:
        c, s = {"s": (1, 0), "n": (-1, 0), "e": (0, 1), "w": (0, -1)}[b[4]]
        q = [(b[2] + x * c + z * s, b[3] - x * s + z * c) for x, z in ((x0, z0), (x1, z1))]
        out.append((min(q[0][0], q[1][0]), min(q[0][1], q[1][1]), max(q[0][0], q[1][0]), max(q[0][1], q[1][1])))
    return out


def paint_of(P):
    """A piece's paint: the pavement along its streets first, then its own, so a way in lies over the pavement."""
    if P["key"] == "boilers":  # Both ways already draw their own kerbs and sidewalks.
        return list(P["paint"])
    x0, x1 = min(P["cols"]) * 100 - 50, max(P["cols"]) * 100 + 50
    z0, z1 = min(P["rows"]) * 100 - 50, max(P["rows"]) * 100 + 50
    band = {"n": (x0 + 7, z0 + 7, x1 - 7, z0 + 11), "s": (x0 + 7, z1 - 11, x1 - 7, z1 - 7), "w": (x0 + 7, z0 + 7, x0 + 11, z1 - 7), "e": (x1 - 11, z0 + 7, x1 - 7, z1 - 7)}
    out = []
    for s in P["walks"]:
        a, b, c, d = band[s]
        along = s in "ns"
        ends = [(a if along else b)] + [v for cut in P.get("cuts", {}).get(s, []) for v in cut] + [(c if along else d)]
        for k, (u, v) in enumerate(zip(ends[::2], ends[1::2])):      # (in stretches where a road crosses it)
            if v - u > .05:
                out.append(("Pavement%s%s" % (s.upper(), k or ""), *((u, b, v, d) if along else (a, u, c, v)), M.WALK))
    return out + list(P["paint"])


def street_lamps(P):
    """The lamps along its pavements, about every 50 m, each looking at its street and clear of every way in: [(x, z, faces)]. The game's own ring
    of lamps and walkers would run through buildings longer than a square, so these squares have no ring ("pavement_ring")."""
    if P["key"] == "boilers":
        # The main street pavement ends 11 m from its centre. The city keeps
        # block fixtures another half metre back (core/square.gd, lamp_spots).
        return [(-7438.2, z, "w") for z in (7074, 7124, 7173, 7259, 7301, 7355, 7410, 7440)] + [
            (x, 7061.8, "n") for x in (-7417, -7371, -7332, -7291)]
    out = []
    for name, x0, z0, x1, z1, _ in paint_of(P)[:-len(P["paint"])]:
        f, along = name.rstrip("0123456789")[-1].lower(), x1 - x0 > z1 - z0
        n = max(1, round((x1 - x0 if along else z1 - z0) / 50))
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
    line = P.get("foot", {}).get((i, j)) or {"": [], "n": [(-49, -41), (49, -41)], "s": [(-49, 41), (49, 41)], "w": [(-41, -49), (-41, 49)], "e": [(41, -49), (41, 49)], "nw": [(-41, 49), (-41, -41), (49, -41)],
            "en": [(-49, -41), (41, -41), (41, 49)], "sw": [(-41, -49), (-41, 41), (49, 41)], "es": [(-49, 41), (41, 41), (41, -49)]}["".join(sorted(on))]
    return [[x, 0, z] for x, z in line + line[-2:0:-1]]


def square(nm):
    """What lies in one square, in its own metres. A thing is the square's that holds its middle."""
    (i, j), n = squares()[nm]
    P, mx, mz = PIECES[n], i * 100, j * 100
    mine = lambda x, z: math.floor((x + 50) / 100) == i and math.floor((z + 50) / 100) == j
    q = {k: [] for k in ("paint", "buildings", "props", "cars", "lamps", "trees", "brush", "drives", "paths")}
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
    for k in ("drives", "paths"):
        q[k] = [[[round(x - mx, 2), round(z - mz, 2)] for x, z in line] for line in P.get(k, []) if mine(*line[1])]
    return q


def write(nm):
    (at, n), q = squares()[nm], square(nm)
    P, no = PIECES[n], list(squares()).index(nm)
    one = lambda v: ("%.2f" % v).rstrip("0").rstrip(".")
    put = lambda f, x, z, y=0: M.put(f, round(x, 2), round(z, 2), *([y] if y else []))
    grow = [dict(M.TREES, kind="tree", count=1, height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5, seed=3100 + 40 * no + k, clear=[], anywhere=True) for k, (x, z, h) in enumerate(q["trees"])]
    grow += [dict(M.TREES, kind="tree", count=k, height=[2.2, 5.5], area=[a, b, c, d], gap=2.6, seed=3900 + 10 * no + m, clear=[], anywhere=True) for m, (a, b, c, d, k) in enumerate(q["brush"])]
    glbs = sorted({MODEL[b[1]][0] for b in q["buildings"]} | {p[0] for p in q["props"]})
    more = {"roads": False, "pavement_ring": False, "paint_reach": 50, "scatter": grow}
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn", "lamp")]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % P["title"], 'ground_color = %s' % P["ground"],
          'more = ' + json.dumps(dict(more, **({"paths": {"pavement": walk(P, *at)}} if walk(P, *at) else {}))),
          'metadata/_about = "A square of Oxgate\'s works (docs/towns/oxgate.md). Written by tools/make_oxgate_cereal.py: do not edit by hand."',
          'metadata/holds = %d' % len(q["buildings"]), 'metadata/drives = %s' % json.dumps(q["drives"])] + (['metadata/paths = %s' % json.dumps(q["paths"])] if q["paths"] else []) + ['', '[node name="Paint" type="Node3D" parent="."]', '']
    for name, a, b, c, d, colour in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % name, put("s", (a + c) / 2, (b + d) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (one(c - a), one(d - b)), 'color = %s' % colour, '']
    if q["buildings"] or q["props"]:
        o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for name, kind, x, z, f, about in q["buildings"]:
        g, tall, front, back, half, deep = MODEL[kind]
        # The sloping lot stands 45 cm higher at the hall's centre than at the west landing.
        lift = -0.45 if kind == "boilers" else 0
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (name, g), put(f, x, z, lift), 'metadata/pad = %s' % ("false" if n in (11, 15, 16, 19, 20, "yard") else '"%s"' % name.rstrip("0123456789").lower()),
              'metadata/height = %s' % tall, 'metadata/walk_in = %s' % str(front is not None).lower(), 'metadata/about = "%s"' % about]
        if front is not None:
            o += ['metadata/front = %s' % front, 'metadata/half = %s' % half, 'metadata/deep = %s' % deep] + (['metadata/back = %s' % back] if back else []) + (['metadata/left = %s' % LEFT[kind]] if kind in LEFT else []) + (['metadata/door_x = %s' % DOOR_X[kind][0]] if kind in ("gate", "clapboard") else [])
        if kind == "gate":                                  # (its arm up: a part of the model by itself, turned on its post)
            a, b = math.cos(math.radians(ARM)), math.sin(math.radians(ARM))
            o += ['[node name="boom" parent="Buildings/%s" index="0"]' % name, 'transform = Transform3D(%.4f, %.4f, 0, %.4f, %.4f, 0, 0, 0, 1, 4.2, 1.12, 1.4)' % (a, -b, b, a), '']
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


def rounded(line, r=8.0):
    """A route with its corners rounded, a point about every half metre: as tools/oxgate_cereal.gd drives it."""
    out = [line[0]]
    for a, b, c in zip(line, line[1:], line[2:]):
        u, v = [(p - q) / math.dist(a, b) for p, q in zip(a, b)], [(p - q) / math.dist(b, c) for p, q in zip(c, b)]
        half = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2
        t = min(r / math.tan(half), math.dist(a, b) / 2, math.dist(b, c) / 2)
        p, q = [b[i] + u[i] * t for i in (0, 1)], [b[i] + v[i] * t for i in (0, 1)]
        out += [tuple((1 - k) ** 2 * p[i] + 2 * k * (1 - k) * b[i] + k * k * q[i] for i in (0, 1)) for k in [n / 12 for n in range(13)]]
    fine = []
    for a, b in zip(out + [line[-1]], (out + [line[-1]])[1:]):
        n = max(1, round(math.dist(a, b) * 2))
        fine += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return fine + [line[-1]]


def posts_of(region):
    """The marker posts the game stands beside country roads here: every 50 m, counted afresh from each place on the line, 4.5 m each side."""
    out = []
    for w in region["ways"]:
        if w["kind"] == "country":
            for a, b in zip(w["run"], w["run"][1:]):
                long = math.dist(a, b)
                if long and -8200 < a[0] < -7200 and 6950 < a[1] < 7750:
                    ux, uz = (b[0] - a[0]) / long, (b[1] - a[1]) / long
                    out += [(a[0] + ux * d + s * uz * 4.5, a[1] + uz * d - s * ux * 4.5) for d in range(0, int(long) + 1, 50) for s in (1, -1)]
    return out


def doors_of(B):
    """Every doorway: (its building, where it is, a metre and a half out from the wall)."""
    out = []
    for b in B:
        g, _, front, back, _, _ = MODEL[b[1]]
        dx = DOOR_X.get(b[1], (0, 0))
        c, s = {"s": (1, 0), "n": (-1, 0), "e": (0, 1), "w": (0, -1)}[b[4]]
        for x, z in ((dx[0], front and front + 1.5), (dx[1], back and -back - 1.5)):
            if z:
                out.append((b[0], b[2] + x * c + z * s, b[3] - x * s + z * c))
    return out


def works(ok, region):
    """What only shows with every piece on the ground together: nothing of one in another's, the ways people walk and trucks drive, the road's posts, the squares a road runs through."""
    hit = lambda a, b, by=.05: min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by
    print("the pieces together")
    region = dict(region, ways=[dict(w, run=[p[:2] for p in w["run"]]) for w in region["ways"] if any(-8300 < p[0] < -7100 and 6900 < p[1] < 7800 for p in w["run"])])
    stood = []
    for n in ON:
        P = PIECES[n]
        stood += [(n, b[0], o) for b in P["buildings"] for o in outlines(b, walking=True)] + [(n, "a " + g, box(g, x, z, f)) for g, x, z, f in P["props"] if g not in FLAT]
        stood += [(n, "a " + w, (x - (1.05 if f in "ns" else 2.6), z - (2.6 if f in "ns" else 1.05), x + (1.05 if f in "ns" else 2.6), z + (2.6 if f in "ns" else 1.05))) for w, x, z, f, _ in P["cars"]]
        stood += [(n, "a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in P["trees"]] + [(n, "a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z in P["lamps"]]
        stood += [(n, "a street lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in street_lamps(P)]
    if BREAK == "across":
        stood.append((ON[-1], "a made crate", (stood[-1][2][0] - 1, stood[-1][2][1] - 1, stood[-1][2][2] + 1, stood[-1][2][3] + 1)))
        stood.append((ON[0], "another", stood[-1][2]))
    wedge = {{"packing": "Packing", "ovens": "Ovens"}.get(b["label"]): b["poly"] for b in W.layout()["buildings"]}      # (the two that are no rectangles: their drawn outlines)
    shape = lambda name, b: wedge.get(name) or [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]
    in_ = lambda name, b, c, by=.05, other="": hit(b, c, by) and (not {name, other} & set(wedge) or W.D.overlap(shape(name, b), shape(other, c)))
    into = [(a[1], b[1]) for k, a in enumerate(stood) for b in stood[k + 1:] if a[0] != b[0] and in_(a[1], a[2], b[2], .6 if a[1][:4] == b[1][:4] == "Mill" else .05, b[1])]
    ok("nothing of one piece stands in another's", not into, "%d things" % len(stood) if not into else "%s" % into[:4])
    if BREAK == "walk":
        q = next(p for n in ON for p in PIECES[n].get("paths", []))
        stood.append((0, "a made post", (q[0][0] + (q[1][0] - q[0][0]) / 2 - .1, q[0][1] - .1, q[0][0] + (q[1][0] - q[0][0]) / 2 + .1, q[0][1] + .1)))
    paths = [p for n in ON for p in PIECES[n].get("paths", [])]
    met = set()
    for line in paths:
        for a, b in zip(line, line[1:]):
            m = int(math.dist(a, b) * 2) + 1
            for k in range(m + 1):
                x, z = a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m
                met |= {(q[1], round(x), round(z)) for q in stood if in_(q[1], q[2], (x - .35, z - .35, x + .35, z + .35), 0)}
    ok("the ways people walk are clear", not met, "%d of them" % len(paths) if not met else "%s" % sorted(met)[:4])
    far = [(d[0], round(min(from_line((d[1], d[2], d[1], d[2]), p) for p in paths), 1)) for n in ON if PIECES[n].get("paths") and n not in (22, 24) for d in doors_of(PIECES[n]["buildings"]) if min(from_line((d[1], d[2], d[1], d[2]), p) for p in paths) > 3.2]
    ok("every door of the new pieces is on one", not far, "yes" if not far else "%s" % far[:4])
    posts = posts_of(region) + ([(PIECES[15]["drives"][0][0][0] + 5, PIECES[15]["drives"][0][0][1])] if BREAK == "mouth" else [])
    hurt = [(round(x, 1), round(z, 1)) for x, z in posts for n in ON if n != 11 for k, wide in (("drives", 1.5), ("paths", .5)) for line in PIECES[n].get(k, []) if from_line((x, z, x, z), line) < wide]
    hurt += [(round(x, 1), round(z, 1)) for x, z in posts for line in ROUTES.values() for p in rounded(line) if math.dist(p, (x, z)) < 1.4]
    ok("no post of Market Road stands in a way in", not hurt, "%d posts" % len(posts) if not hurt else "%s" % sorted(set(hurt))[:4])
    laid = [q[1:5] for n in ON for q in PIECES[n]["paint"] if q[5] in (M.ASPHALT, CONCRETE) and not (BREAK == "route" and q[0] == "OvensLane")]
    runs = [(w["run"], 5.0 if w["kind"] == "main_street" else 3.8) for w in region["ways"] if w["name"] in ("farm_town_link", "mill_street", "mill_street_north", "oat_street")]
    if not BREAK and __name__ == "__main__":                # (for tools/oxgate_cereal.gd: the routes rounded, what is paved, and the roads as stretches with half their width; only this maker's own run writes it, not the freight row's copy)
        near = [[round(v, 2) for v in (*a, *b)] + [wide] for r, wide in runs for a, b in zip(r, r[1:]) if -7800 < a[0] < -7200 and 6950 < a[1] < 7600]
        json.dump({"_about": "Written by tools/make_oxgate_cereal.py: do not edit by hand.", "routes": {k: [[round(x, 2), round(z, 2)] for x, z in rounded(v)] for k, v in ROUTES.items()},
                   "paving": [list(q) for q in laid] + near}, open(os.path.join(HERE, "oxgate_cereal_routes.json"), "w", encoding="utf-8"), separators=(",", ":"))
    off = []
    for name, line in ROUTES.items():
        fine = rounded(line)
        for a, b in zip(fine, fine[2:]):
            long = math.dist(a, b)
            ux, uz = (b[0] - a[0]) / long, (b[1] - a[1]) / long
            for side in (-1.0, 1.0):
                x, z = a[0] - uz * side, a[1] + ux * side
                if not any(q[0] - .2 <= x <= q[2] + .2 and q[1] - .2 <= z <= q[3] + .2 for q in laid) and not any(from_line((x, z, x, z), r[max(0, k - 1):k + 2]) < wide for r, wide in runs for k in [min(range(len(r)), key=lambda i: math.dist(r[i], (x, z)))]):
                    off.append((name, round(x, 1), round(z, 1)))
    ok("a truck's wheels stay on the paving", not off, "%d routes" % len(ROUTES) if not off else "%s" % off[:4])
    into = {(q[1], name) for name, line in ROUTES.items() for p in rounded(line) for q in stood if in_(q[1], q[2], (p[0] - 1.1, p[1] - 1.1, p[0] + 1.1, p[1] + 1.1))}
    ok("and it meets nothing", not into, "yes" if not into else "%s" % sorted(into)[:4])
    carry = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]
    need = sorted({nm for nm, ((i, j), n) in squares().items() if n != 11 for w in region["ways"] for a, b in zip(w["run"], w["run"][1:]) for k in range(21) for x, z in [(a[0] + (b[0] - a[0]) * k / 20, a[1] + (b[1] - a[1]) * k / 20)]
                   if math.hypot(max(i * 100 - 39 - x, 0, x - i * 100 - 39), max(j * 100 - 39 - z, 0, z - j * 100 - 39)) < 3.8})
    gone = [nm for nm in need if "base:" + nm not in carry]
    ok("the squares a road runs through say so", not gone, "%s" % ", ".join(nm[7:] for nm in need) if not gone else "carry_ways in tools/map_sections.json lacks %s" % gone)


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
    keys = tuple("base:oxgate_%s_" % P["key"] for P in PIECES.values() if P["key"] != "glass")      # (the glass squares on the map are tools/make_oxgate_works_west.py's)
    there = {str(c["block"])[5:]: tuple(c["at"]) for c in region["cells"] if str(c.get("block", "")).startswith(keys)}
    ok("these squares and the map's are the same", there == ours, "%d" % len(ours) if there == ours else "run tools/make_region.py")
    other = [c["at"] for c in region["cells"] if tuple(c.get("at", ())) in ours.values() and str(c.get("block"))[5:] not in ours]
    ok("nobody else's block on one of them", not other, "%s" % (other or "none"))
    streets = region["roads"] if BREAK != "street" else []
    lost = [s for s in roads() if s not in streets]
    ok("their streets are on the map", not lost, "%d" % len(roads()) if not lost else "%s" % lost)
    if 20 in ON:
        expected = [{"name": "farm_town_link", "run": [[-7487.5, 7275.0]]}]
        ways(expected)
        actual = {w["name"]: w for w in region["ways"]} if BREAK != "street" else {}
        missing = [w["name"] for w in expected[1:] if actual.get(w["name"]) != w]
        ok("Mill Street and Oat Street meet the works", not missing, "%s" % (missing or "yes"))
    if levels():
        (oi, oj), rows = region["heights"]["origin"], region["heights"]["rows"]
        off = [c for c, y in levels().items() if abs(rows[c[1] - oj][c[0] - oi] - y) > .01]
        ok("the works' ground is level", not off, "%d corners" % len(levels()) if not off else "%s" % off)
    # Exercise the checks for the two unbuilt tables without adding them to the map.
    checked = list(ON)
    if BREAK == "twin" and 22 not in ON:
        checked.append(22)
    if BREAK == "landing" and 11 not in ON:
        checked.append(11)
    for n in checked:
        P = PIECES[n]
        print("piece %s: %s" % (n, P["title"]))
        B, props, cars, trees = list(P["buildings"]), list(P["props"]), list(P["cars"]), list(P["trees"])
        if n == FAULT_IN or (n == 11 and BREAK == "landing"):                                   # the made faults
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
            if BREAK == "landing" and n == 11:
                props.append((CRATE, -7862.0, 8590.0, "s"))
            if BREAK == "lane":
                cars.append(("van", d0[0] + 14, d0[1], "e", 1))
            if BREAK == "cars":
                cars += [("van", d0[0] + 7 * k, d0[1], "e", 1) for k in range(7)]
            if BREAK == "door":
                trees.append((*doors_of(B)[0][1:], 6))
        gone = sorted({g for g in {MODEL[b[1]][0] for b in B} | {p[0] for p in props} if not oxgate_painted.has(g)})
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        houses = [(b[0], o) for b in B for o in outlines(b)]
        parked = [("a " + w, (x - (1.05 if f in "ns" else 2.6), z - (2.6 if f in "ns" else 1.05), x + (1.05 if f in "ns" else 2.6), z + (2.6 if f in "ns" else 1.05))) for w, x, z, f, _ in cars]
        stood = [("a " + g, box(g, x, z, f)) for g, x, z, f in props if g not in FLAT and g != FENCE]
        posts = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in trees] + [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z in P["lamps"]]
        kerb = [("a street lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in street_lamps(P)]
        rails = [("the fence", box(g, x, z, f)) for g, x, z, f in props if g == FENCE]
        all_ = houses + parked + stood + posts + rails
        into = [(a[0], b[0]) for k, a in enumerate(all_) for b in all_[k + 1:] if hit(a[1], b[1], .6 if a[0][:4] == b[0][:4] == "Mill" else .05) and not "Packing" in (a[0], b[0]) and not a[0] == b[0] in ("the fence", "Gate") and (a[0], b[0]) != ("Boilers", "Stack")]      # (the boilers' flue runs into the stack)
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        x0, x1 = min(P["cols"]) * 100 - 39, max(P["cols"]) * 100 + 39.05
        if "at" in P:                                       # (a piece that is not a whole rectangle of squares: free up to the squares it leaves to others)
            x0, x1 = x0 - 11 * ("w" not in P["walks"]), x1 + 11 * ("e" not in P["walks"])
        lee = .6 if "at" in P else 0                        # (a mill bay's cornice, over the works' own pavement)
        z0, z1 = min(P["rows"]) * 100 - 39 - 11 * ("n" not in P["walks"]), max(P["rows"]) * 100 + 39 + 11 * ("s" not in P["walks"])
        # The time office extends past the yard road into the works' own forecourt.
        out = [a for a, b in all_ if b[0] < x0 - lee or b[2] > x1 + lee or b[1] < z0 - lee or b[3] > (7260 if a == "Gate" else z1 + lee)]
        ok("all of it back from the streets", not out, "%s" % (out[:4] or "yes"))
        T, labels = P["lots"]
        for r in T.layout()["buildings"]:
            xs, zs = [p[0] for p in r["poly"]], [p[1] for p in r["poly"]]
            lot = (min(xs), min(zs), max(xs), max(zs))
            if r["label"] in labels and z0 - 11 <= (lot[1] + lot[3]) / 2 <= z1 + 11:
                roof = sum(max(0, min(b[2], lot[2]) - max(b[0], lot[0])) * max(0, min(b[3], lot[3]) - max(b[1], lot[1])) for _, b in houses)
                share = roof / ((lot[2] - lot[0]) * (lot[3] - lot[1]))
                if r["label"] == "church":                  # (15% of its lot could be anything's roof: the church itself must stand there)
                    it = [b for n_, b in houses if n_ == "Church" and BREAK != "nochurch"]
                    ok("the church stands on its lot", bool(it) and it[0][0] < lot[2] and it[0][2] > lot[0] and it[0][1] < lot[3] and it[0][3] > lot[1], "yes" if it else "gone")
                ok("the drawn lot at %d, %d is built" % lot[:2], share >= (.15 if r["label"] in ("silos", "church") else .25), "%s, %d%% of it under roof" % (r["label"], round(share * 100)))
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
                    met |= {a for a, b in all_ + kerb if a != "Packing" and hit(b, (x - 1.2, z - 1.2, x + 1.2, z + 1.2))}
        ok("the ways for trucks and cars are clear", not met, "%d of them" % len(P["drives"]) if not met else "%s" % sorted(met)[:4])
        doors = doors_of(B)
        near = [(a, w) for a, x, z in doors for w, b in stood + parked + posts + rails if b[0] - 3 < x < b[2] + 3 and b[1] - 2.5 < z < b[3] + 2.5]
        ok("nothing stands before a door", not near, "%d doorways" % len(doors) if not near else "%s" % near[:4])
        if n in (15, 16):
            near = [a for a, b in all_ + kerb if a != "Packing" and from_line(b, [(W.market_x(z), z) for z in (7050, 7575)]) < W.D.W_MARKET / 2]
            ok("clear of Market Road", not near, "yes" if not near else "%s" % near[:4])
            gate = [q[0] for q in P["paint"] if q[3] > -7461 and q[4] > 7430 and q[2] < 7650]
            ok("no way in off Mill Street by the railway", not gate, "yes" if not gate else "%s" % gate)
            laid = [a for a, b in all_ if from_line(b, W.SPUR) < W.SPUR_HALF]
            ok("the siding's bed is bare", not laid, "yes" if not laid else "%s" % laid[:4])
        if n == 20:
            frontage = street_lamps(P)
            if BREAK == "lamps" and n == FAULT_IN:
                frontage = []
            for face, street, squares_along in (("w", "Mill Street", P["rows"]), ("n", "Oat Street", P["cols"])):
                posts_along = [round((z if face == "w" else x) / 100) for x, z, f in frontage
                               if f == face and 11.5 < (x + 7450 if face == "w" else z - 7050) <= 14]
                at_ = sorted(z if face == "w" else x for x, z, f in frontage if f == face)[:: 2 if BREAK == "halflamps" else 1]
                far = max([b_ - a_ for a_, b_ in zip(at_, at_[1:])], default=999)
                ok("no more than 90 m between lamps along " + street, far <= 90, "%d m" % far)
                ok("lamps beside every square along " + street, set(squares_along) <= set(posts_along), "%d posts" % len(posts_along))
            near = [(a, round(q, 1)) for a, b in all_ + kerb for q in [from_line(b, [(W.market_x(z), z) for z in (7000, 7300)])] if q < W.D.W_MARKET / 2]
            ok("clear of Market Road", not near, "yes" if not near else "%s" % near[:4])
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
        if n in ON:
            most = max(len(square(nm)["paint"]) for nm, (_, k) in squares().items() if k == n)
            ok("at most 40 painted rectangles a square", most <= 40, "%d" % most)
    works(ok, region)
    if not bad and not BREAK:
        for n in ON:
            cost = [write(nm) for nm, (_, k) in squares().items() if k == n]
            P = PIECES[n]
            print("piece %s: %d squares, %d buildings, %d homes, %d marked spaces, %d vehicles; %d triangles in %d surfaces as first made, %d in %d painted" % (
                n, len(cost), len(P["buildings"]), P.get("homes", 0), sum(FLAT.get(p[0], 0) for p in P["props"]), len(P["cars"]),
                sum(c[0][0] for c in cost), sum(c[0][1] for c in cost), sum(c[1][0] for c in cost), sum(c[1][1] for c in cost)))
    if not bad:                                             # as the scenes are on disk: every painting's windows light at night, near and far
        placed = {b[1] for nm in squares() for b in oxgate_painted.buildings(oxgate_painted.read(nm)) if "_painted" in b[1] and not any(d in b[1] for d in ("shed", "bay_row", "glass_warehouse", "oxgate_silo", "_empty", "oxgate_picnic_table", "kit_bus_stop_post"))}
        listed = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
        dark = sorted(g for p in placed for g in (p, p + "_far") if not listed.get(g, {}).get("lit", {}).get("windows"))
        ok("every painting's windows are listed", not dark, "%d paintings, near and far" % len(placed) if not dark else "%s: run tools/make_painted_json.py --add" % dark)
    print("OXGATE_CEREAL: %s" % ("PASS (%d squares)" % len(ours) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
