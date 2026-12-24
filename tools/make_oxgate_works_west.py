"""Oxgate's glass works, a signed piece at a time.

What stands where is the signed drawings': tools/plan_oxgate_flats.py. The lots are read from the drawings here, so the two cannot drift apart. One short table a piece, in PIECES below;
everything in a table is in the map's own metres. To add a piece: its table, and its number in BUILT.

  11  the glass works' way out: the warehouse of empties round its yard, the full-goods warehouse, the truck court with its gate on
      Viaduct Street, Second Street from Poplar to Viaduct, and First Street's stub to the fence, where people bring bottles back.
      The full-goods warehouse has the collar the bottles' conveyor will come in by, over Second Street at z 8590: LANDING stays bare.
  12  the hot end: the furnace hall and the forming hall, joined by the forming hall's own bridge 8.4 m over the yard, the batch house with
      its sand shed and the half-length conveyor from its collar to the forming hall, the works lane from Fourth Street's stub, the south lane
      to Second Street. Until the railroad's siding comes the sand trucks drive through the shed's open ends and round it on gravel (TRUCKS).
      The bottling hall (a later piece) starts at z 8543: BOTTLING stays bare. The works lane goes on south from z 8550 with it.

    python tools/make_oxgate_works_west.py      writes the squares and their checks: OXGATE_WORKS_WEST: PASS or FAIL
    --break=lot | overlap | lane | door | landing | rail | cars | street | cell | bridge | truck | conveyor | level | post | dark |
            fence (two panels in one place) | panel (one gone) | gate (one too wide) | end (a run too short)      made faults: each must
                                                  FAIL, and nothing is written

tools/make_region.py puts the squares, their streets and their level ground on the map. A model with no painting yet is named once,
in MODEL; tools/oxgate_painted.py puts its painting in when there is one and this is run again.
"""
import functools
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_oxgate_main as M                                # noqa: E402  (its colours, how a thing is put in a scene)
import all_or_nothing  # noqa: E402
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
import plan_oxgate_flats as F                               # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
BUILT = (11, 12)
# A model: its file, how tall its far stand-in is, from its middle to its front, to its back door (None: none), half its width, how deep to walk in.
MODEL = {"store": ("kit_warehouse_bay", 17.0, 20.0, 20.0, 9.0, 4.0), "goods": ("oxgate_glass_warehouse", 11.0, None, None, 79.0, 0),
         "furnace": ("oxgate_glass_furnace_hall", 20.6, None, None, 84.0, 0), "forming": ("oxgate_glass_forming_hall_painted", 16.5, None, None, 83.0, 0),
         "batch": ("oxgate_glass_batch_house", 28.0, None, None, 18.0, 0), "conveyor": ("oxgate_conveyor_half_painted", 8.6, None, None, 11.0, 0)}
# A building with several ways in: each one's middle in the model's own metres, the side it is on, how wide and how high.
DOORS = {"furnace": [(x, 42.0, "s", 8.4, 6.1) for x in (-60, -24, 24, 60)], "forming": [(83.0, z, "e", 5.5, 5.5) for z in (-20, 0, 20)] + [(60.0, 45.0, "s", 1.8, 2.8)],
         "batch": [(-18.0, 18.0, "w", 7.6, 6.8), (18.0, 18.0, "e", 7.6, 6.8)]}
FENCE, TRUCK, CRATE, BAYS = "pharma_fence", "pharma_trailer", "crate", "kit_bay_row_single_12"
CONCRETE, GRAVEL, WEEDS = "Color(0.6, 0.59, 0.55, 1)", "Color(0.52, 0.5, 0.44, 1)", "Color(0.4, 0.42, 0.3, 1)"
# Where the fences are open (which way a run faces and where it lies, from and to), and where a run ends at no corner.
GATES = {11: [(("s", 8318.0), (-7958.21, -7946.06)), (("s", 8738.0), (-8000.25, -7981.8))],
         12: [(("s", 8318.0), (-7658.05, -7645.04)), (("e", -7833.0), (8530.05, 8539.9))]}
FENCE_ENDS = {11: [(-8030.79, 8318.0), (-7867.0, 8368.45), (-8031.5, 8648.0), (-7867.5, 8648.0)], 12: [(-7552.46, 8318.0), (-7833.0, 8549.9)]}
SAND = "Color(0.71, 0.63, 0.47, 1)"
CARS_MOST = 6
# The trucks that call, measured off the game's own models: (wide, high, long, from its tail to its back axle).
TRUCKS = {"sand": ("quarry_lorry", 2.54, 2.9, 8.32, 2.0), "delivery": ("mrmc_lorry", 2.74, 4.0, 16.5, 3.0)}     # (the larger of what is drawn and what is solid)
OPENINGS = {"store": [2, 1]}                                # how many doors stand open in a building's front and in its back
LANDING = (-7869.0, 8583.0, -7855.0, 8597.0)                # nothing stands here: the conveyor's end, a later piece's
LEVEL = 29.4                                                # m: the glass works stand on one level, for buildings longer than a square
LEVEL_CORNERS = {11: [(i, j) for i in (-80, -79, -78) for j in (84, 85, 86, 87)], 12: [(i, j) for i in (-77, -76, -75) for j in (84, 85, 86)]}
BOTTLING = (-7830.0, 8540.0, -7700.0, 8550.0)              # nothing stands here: the bottling hall's north end, a later piece's
# The railway that comes later: 8 m each side is grass and gravel, and no building within 20 m.
RAIL = [[(-8230, 7500), (-7780, 7540), (-7270, 7540)], [(-7640, 8690), (-7450, 8300), (-7358, 7950), (-7300, 7700), (-7262, 7540)]]


def row(name, kind, x0, n, z, face, about, step=20.0):
    """Bays wall to wall: n of them from x0 east."""
    return [("%s%d" % (name, k + 1), kind, x0 + step / 2 + k * step, z, face, about) for k in range(n)]


def fence(x0, z0, x1, z1):
    """Fence along a line, in pieces of about 10 m."""
    n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 10.1))
    return [(FENCE, round(x0 + (x1 - x0) * (k + .5) / n, 2), round(z0 + (z1 - z0) * (k + .5) / n, 2), "s" if z0 == z1 else "e") for k in range(n)]


def bend(x, z, r, a0, a1, step=1.0):
    """Part of a circle, for a truck's back axle: degrees from east, clockwise as seen from above (z is south)."""
    n = max(2, math.ceil(abs(math.radians(a1 - a0)) * r / step))
    return [(round(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 2), round(z + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 2)) for k in range(n + 1)]


# A piece: its squares; the streets it adds (map corners); the sides a pavement runs along; the drawn lots it fills; buildings
# [(name, kind, x, z, faces, who is there)]; paint [(name, x0, z0, x1, z1, colour)]; props [(model, x, z, faces)]; cars [(what, x, z, faces, colour)];
# lamps [(x, z)]; trees [(x, z, height)]; brush [(x0, z0, x1, z1, how many)]; drives, the lines a pickup must be able to go;
# things [(what the game sets down there, x, z, faces)]; trucks [(which of TRUCKS, its back axle's line)]; joined, two buildings that touch on purpose.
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
         "props": fence(-8031, 8318, -7958, 8318) + fence(-7946, 8318, -7867, 8318) + fence(-7867, 8318, -7867, 8368.5)
         + fence(-8031.5, 8648, -8031.5, 8738) + fence(-8031.5, 8738, -8000, 8738) + fence(-7982, 8738, -7867.5, 8738) + fence(-7867.5, 8648, -7867.5, 8738)
         + [(TRUCK, x, 8650.0, "s") for x in (-8010.0, -7966.0, -7943.5, -7887.0)] + [(TRUCK, -8021.5, 8712.0, "s"), (TRUCK, -7881.0, 8716.5, "n")]
         + [(BAYS, -7927.5, 8311.2, "s")],
         "things": [("base:crate", x, z, "s") for x, z in ((-7938, 8340), (-7936.9, 8340.2), (-7937.4, 8341.4), (-7921, 8347), (-7919.8, 8347), (-7903, 8338), (-7901.9, 8338.3), (-7902.5, 8339.5), (-7884, 8356), (-7882.8, 8356.2))],
         "cars": [("van", -7894.0, 8362.0, "e", 2), ("pickup", -7917.0, 8361.0, "e", 5), ("sedan", -7936.95, 8311.0, "s", 3), ("pickup", -7920.75, 8311.0, "n", 1), ("van", -8016.0, 8378.6, "e", 3),
                  ("sedan", -7912.65, 8311.0, "s", 0), ("van", -7905.0, 8728.5, "e", 2)],
         "lamps": [(-7942.0, 8293.5), (-7872.0, 8334.0), (-7948.0, 8369.5), (-8024.0, 8698.0), (-7955.0, 8734.0), (-7873.0, 8694.0)],
         "trees": [(-8036.5, 8273, 11), (-8021, 8296, 9.5), (-7999, 8278, 12), (-7974, 8301, 8), (-7966, 8270, 10), (-7926, 8276, 12.5), (-7899, 8287, 9), (-7879, 8269, 11), (-7872, 8305, 7.5),
                   (-8035.6, 8361, 8), (-8036, 8402, 10), (-8035, 8468, 9), (-8036, 8493, 11.5), (-8035.3, 8541, 8), (-8036, 8587, 10.5), (-8035.5, 8613, 9),
                   (-7864.8, 8462, 6), (-7864.8, 8494, 7.5), (-7864.8, 8547, 6.5), (-7864.8, 8621, 7)],
         "brush": [],
         "drives": [[(-7855, 8380), (-8010, 8382.5)], [(-7855, 8435.5), (-8045, 8435.5)], [(-7991, 8748), (-7991, 8700), (-7895, 8700)], [(-7950, 8255), (-7950, 8303), (-7911, 8303)]]},
    12: {"title": "The glass works, Oxgate", "key": "glass", "cols": (-78, -77, -76), "rows": (83, 84, 85), "ground": M.GRASS,
         "streets": [], "walks": {"n": 8250, "w": -7850}, "lots": (F, ("furnace", "forming", "batch")),
         "buildings": [("FurnaceHall", "furnace", -7745.0, 8382.0, "s", "the furnace crew: the tanks never go out, so there is always a shift"),
                       ("FormingHall", "forming", -7745.0, 8481.35, "s", "the machine crews, making bottles of what comes over the bridge"),       # (at 8481.5 its bridge stops 10 cm short of the furnace hall's wall)
                       ("BatchHouse", "batch", -7621.1, 8461.0, "s", "the batch man, who weighs out sand, soda ash and lime"),       # (at -7621.0 its collar stops 5 cm short of the conveyor)
                       ("BatchConveyor", "conveyor", -7651.0, 8450.0, "s", "the mixed batch, on its way to the forming hall's end and the tanks")],
         "joined": [("FurnaceHall", "FormingHall")],
         "paint": [("Stub", -7753.7, 8257, -7746.3, 8314, M.ASPHALT), ("StubWalk", -7756.2, 8261, -7753.7, 8314, M.WALK), ("StubTurn", -7746.3, 8301.5, -7735.5, 8314, M.ASPHALT),
                   ("GateStub", -7653.7, 8257, -7646.3, 8320, M.ASPHALT), ("GateWalk", -7656.2, 8261, -7653.7, 8424.6, M.WALK), ("CrewLot", -7646.3, 8295.5, -7612, 8314.5, GRAVEL),
                   ("WorksLane", -7653.1, 8320, -7646.9, 8550, M.ASPHALT), ("HotYard", -7829, 8424, -7653.1, 8440.4, CONCRETE), ("Docks", -7662, 8440.4, -7653.1, 8526, CONCRETE),
                   ("SouthLane", -7843, 8531.9, -7653.1, 8538.1, M.ASPHALT), ("CrewWalk", -7686.4, 8526.3, -7683.6, 8531.9, M.WALK),
                   ("ShedIn", -7646.9, 8473.5, -7640, 8484, GRAVEL), ("Shed", -7640, 8468, -7602, 8492, GRAVEL), ("LoopOut", -7602, 8474, -7577, 8508, GRAVEL), ("LoopBack", -7646.9, 8498.5, -7602, 8508, GRAVEL),
                   ("SandWest", -7643.6, 8480.9, -7638.6, 8483.3, SAND), ("SandWestTrail", -7646.4, 8481.6, -7643.6, 8482.7, SAND), ("SandWestFoot", -7641.4, 8483.3, -7639.2, 8484.6, SAND),
                   ("SandEast", -7603.4, 8474.7, -7597.9, 8476.4, SAND), ("SandEastTrail", -7597.9, 8475.2, -7594.6, 8476.0, SAND)],
         "props": [q for q in fence(-7833, 8318, -7657.9, 8318) + fence(-7645.2, 8318, -7552.3, 8318) + fence(-7833, 8318, -7833, 8530.1) + fence(-7833, 8539.85, -7833, 8549.95)],
         "things": [("base:bench", -7672.6, 8425.3, "s"), ("base:crate", -7670.9, 8425.4, "s"), ("base:crate", -7660.9, 8470.2, "s"), ("base:crate", -7659.7, 8470.7, "s"), ("base:crate", -7660.7, 8472.0, "s")],
         "cars": [("sedan", -7641.3, 8310.2, "s", 3), ("pickup", -7637.6, 8309.7, "n", 1), ("sedan", -7629.1, 8310.4, "s", 5), ("pickup", -7617.2, 8310.0, "s", 0), ("van", -7702.0, 8438.4, "e", 2)],
         "lamps": [(-7658.9, 8316.4), (-7623.5, 8316.6), (-7644.9, 8371.0), (-7790.0, 8439.4), (-7711.5, 8439.4), (-7661.1, 8491.4), (-7644.6, 8489.6), (-7574.8, 8493.0), (-7680.9, 8528.0), (-7764.0, 8529.6), (-7644.8, 8529.0)],
         "trees": [(-7826, 8274, 10), (-7811, 8299, 8.5), (-7797, 8268, 12), (-7779, 8290, 9.5), (-7764, 8272, 7.5), (-7727, 8281, 11.5), (-7709, 8303, 8), (-7698, 8269, 10.5), (-7671, 8287, 9),
                   (-7634, 8275, 12), (-7611, 8268, 8), (-7596, 8292, 10), (-7571, 8279, 11), (-7806, 8328, 7), (-7741, 8330, 6), (-7689, 8327.5, 7.5),
                   (-7627, 8352, 9), (-7604, 8391, 11), (-7582, 8367, 8), (-7618, 8415, 7.5), (-7568, 8424, 10)],
         "brush": [(-7598, 8330, -7560, 8362, 5), (-7588, 8388, -7558, 8446, 7)],
         "foot": {(-77, 83): [(-49, -41), (45, -41), (45, 49), (45, -41), (49, -41)],       # (its pavement, and the gate's own walk in to the yard)
                  (-77, 84): [(45, -49), (45, 30.5), (-46, 30.5)]},
         "drives": [[(-7650, 8252), (-7650, 8345)], [(-7650, 8345), (-7650, 8445)], [(-7650, 8445), (-7650, 8547)], [(-7750, 8254), (-7750, 8311)], [(-7650, 8255), (-7650, 8301.5), (-7615, 8301.5)],
                    [(-7852, 8535), (-7755, 8535)], [(-7755, 8535), (-7652, 8535)], [(-7652, 8432.3), (-7745, 8432.3)], [(-7745, 8432.3), (-7825, 8432.3)]]
         + [[(x, 8433), (x, 8419)] for x in (-7805, -7769, -7721, -7685)] + [[(-7652, z), (-7669, z)] for z in (8461.35, 8481.35, 8501.35)],
         "trucks": [("sand", [(-7650.0, 8300.0), (-7650.0, 8469.0)] + bend(-7640, 8469, 10, 180, 90)[1:] + [(-7592.0, 8479.0)] + bend(-7592, 8491, 12, -90, 90)[1:] + [(-7640.0, 8503.0)]
                     + bend(-7640, 8493, 10, 90, 180)[1:] + [(-7650.0, 8330.0)]),
                    ("delivery", [(-7650.0, 8300.0), (-7650.0, 8420.4)] + bend(-7662, 8420.4, 12, 0, 90)[1:] + [(-7810.0, 8432.4)])]},
}
ON = [n for n in BUILT if n in PIECES]


def squares():
    """Every square built: name -> (its place, its piece)."""
    return {"oxgate_%s_%d_%d" % (PIECES[n]["key"], -i, j): ((i, j), n) for n in ON for j in PIECES[n]["rows"] for i in PIECES[n]["cols"]}


def cells():
    """The map's cells (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, (at, _) in squares().items()]


def roads():
    """The map's own streets along them (tools/make_region.py)."""
    return [s for n in ON for s in PIECES[n]["streets"]]


def lower(H):
    """The map's corners under the glass works, on one level (tools/make_region.py, once the roads are laid)."""
    for c in [c for n in ON for c in LEVEL_CORNERS.get(n, [])]:
        H[c] = LEVEL
    return H


def box(g, x, z, f):
    """A model's outline on the ground where it stands: (x0, z0, x1, z1)."""
    lo, hi = oxgate_painted.model(g)["box"]
    a, b = {"s": ((lo[0], hi[0]), (lo[2], hi[2])), "n": ((-hi[0], -lo[0]), (-hi[2], -lo[2])), "e": ((lo[2], hi[2]), (-hi[0], -lo[0])), "w": ((-hi[2], -lo[2]), (lo[0], hi[0]))}[f]
    return x + a[0], z + b[0], x + a[1], z + b[1]


@functools.lru_cache(None)
def outlines(kind, x, z, f, low, high):
    """What of a building is solid between two heights, as outlines on the ground where it stands."""
    turn = {"s": lambda p: (p[0], p[1]), "n": lambda p: (-p[0], -p[1]), "e": lambda p: (p[1], -p[0]), "w": lambda p: (-p[1], p[0])}[f]
    g = MODEL[kind][0]
    return [tuple((x + turn(p)[0], z + turn(p)[1]) for p in s) for s in oxgate_painted.shadow(oxgate_painted.model(g)["solid"], low, high)]


def meets(b, shape):
    """Whether a box on the ground and an outline touch: no line lies between them."""
    q = [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]
    return touch(q, shape)


def touch(q, shape):
    """Whether two outlines (a line, or a polygon with no hollow side) touch."""
    for one in (q, shape):
        for (ax, az), (bx, bz) in zip(one, one[1:] + one[:1]):
            nx, nz = bz - az, ax - bx
            if abs(nx) + abs(nz) > 1e-9:
                a, c = [nx * p[0] + nz * p[1] for p in q], [nx * p[0] + nz * p[1] for p in shape]
                if max(a) <= min(c) + 1e-6 or max(c) <= min(a) + 1e-6:
                    return False
    return True


def feet(b):
    """The boxes a building stands on the ground with, its joined pieces each on their own: a bridge overhead is not one."""
    x, z, f = b[2], b[3], b[4]
    out = []
    for lo, hi in oxgate_painted.lumps(oxgate_painted.model(MODEL[b[1]][0])["solid"]):
        if lo[1] < 3.0:
            p, q = ({"s": (c[0], c[2]), "n": (-c[0], -c[2]), "e": (c[2], -c[0]), "w": (-c[2], c[0])}[f] for c in (lo, hi))
            out.append((x + min(p[0], q[0]), z + min(p[1], q[1]), x + max(p[0], q[0]), z + max(p[1], q[1])))
    return [b for b in out if not any(o != b and o[0] <= b[0] and o[1] <= b[1] and o[2] >= b[2] and o[3] >= b[3] for o in out)]


def poses(kind, line):
    """A truck along its back axle's line, every half metre: each place it is in, as four corners."""
    _, wide, _, long, tail = TRUCKS[kind]
    out = []
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        d = math.hypot(bx - ax, bz - az)
        dx, dz = (bx - ax) / d, (bz - az) / d
        for k in range(max(1, math.ceil(d / .5))):
            x, z = ax + dx * min(k * .5, d), az + dz * min(k * .5, d)
            out.append([(x + dx * u - dz * v, z + dz * u + dx * v) for u, v in ((-tail, -wide / 2), (long - tail, -wide / 2), (long - tail, wide / 2), (-tail, wide / 2))])
    return out


def paint_of(P):
    """A piece's paint: the pavement along its streets first, then its own, so a way in lies over the pavement."""
    x0, x1 = min(P["cols"]) * 100 - 50, max(P["cols"]) * 100 + 50
    z0, z1 = min(P["rows"]) * 100 - 50, max(P["rows"]) * 100 + 50
    a, b, c, d = (v + s * 7 * (f in P["walks"]) for v, s, f in ((x0, 1, "w"), (z0, 1, "n"), (x1, -1, "e"), (z1, -1, "s")))     # (it stops short only where another street crosses)
    band = {"n": (a, z0 + 7, c, z0 + 11), "s": (a, z1 - 11, c, z1 - 7), "w": (x0 + 7, b, x0 + 11, d), "e": (x1 - 11, b, x1 - 7, d)}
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
    line = P.get("foot", {}).get((i, j)) or {"": [], "n": [(-49, -41), (49, -41)], "s": [(-49, 41), (49, 41)], "w": [(-41, -49), (-41, 49)], "e": [(41, -49), (41, 49)], "nw": [(-41, 49), (-41, -41), (49, -41)],
            "en": [(-49, -41), (41, -41), (41, 49)], "sw": [(-41, -49), (-41, 41), (49, 41)], "es": [(-49, 41), (41, 41), (41, -49)]}["".join(sorted(on))]
    return [[x, 0, z] for x, z in line + line[-2:0:-1]]


def square(nm):
    """What lies in one square, in its own metres. A thing is the square's that holds its middle."""
    (i, j), n = squares()[nm]
    P, mx, mz = PIECES[n], i * 100, j * 100
    mine = lambda x, z: math.floor((x + 50) / 100) == i and math.floor((z + 50) / 100) == j
    q = {k: [] for k in ("paint", "buildings", "props", "cars", "lamps", "trees", "brush", "drives", "things", "trucks")}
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
    q["things"] = [(g, x - mx, z - mz, f) for g, x, z, f in P.get("things", []) if mine(x, z)]
    q["trucks"] = [dict(zip(("model", "wide", "high", "long", "tail"), TRUCKS[t]), line=[[round(x - mx, 2), round(z - mz, 2)] for x, z in line]) for t, line in P.get("trucks", []) if mine(*line[len(line) // 2])]
    return q


def scene(nm):
    """A square as text, dressed in its paintings, and what it costs as first made and painted. Nothing is written here."""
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
          'metadata/holds = %d' % len(q["buildings"]), 'metadata/drives = %s' % json.dumps(q["drives"])] + (['metadata/trucks = %s' % json.dumps(q["trucks"])] if q["trucks"] else []) + ['', '[node name="Paint" type="Node3D" parent="."]', '']
    for name, a, b, c, d, colour in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % name, put("s", (a + c) / 2, (b + d) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (one(c - a), one(d - b)), 'color = %s' % colour, '']
    if q["buildings"] or q["props"]:
        o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for name, kind, x, z, f, about in q["buildings"]:
        g, tall, front, back, half, deep = MODEL[kind]
        # On the level ground all of them share one level, and are on the city's list of buildings: a teleport ends outside a closed one, and far off
        # each is a box. (The conveyor is not: people walk under it, and the list would have it solid down to the ground.)
        pad = "false" if kind == "conveyor" else '"works"' if n in LEVEL_CORNERS else '"%s"' % name.rstrip("0123456789").lower()
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (name, g), put(f, x, z), 'metadata/pad = %s' % pad,
              'metadata/height = %s' % tall, 'metadata/walk_in = %s' % str(front is not None or kind in DOORS).lower(), 'metadata/about = "%s"' % about]
        if kind in DOORS:
            o += ['metadata/doors = %s' % json.dumps(DOORS[kind])]
        if front is not None:
            o += ['metadata/front = %s' % front, 'metadata/half = %s' % half, 'metadata/deep = %s' % deep] + (['metadata/back = %s' % back] if back else [])
        if kind in OPENINGS:
            o += ['metadata/openings = %s' % json.dumps(OPENINGS[kind])]
        o += ['']
    for k, (g, x, z, f) in enumerate(q["props"]):
        o += ['[node name="Prop%d" parent="Buildings" instance=ExtResource("%s")]' % (k + 1, g), put(f, x, z), 'metadata/pad = false', '']
    if q["lamps"]:
        o += ['[node name="Lamps" type="Node3D" parent="."]', '']
    for k, (x, z, f) in enumerate(q["lamps"]):
        o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), put(f, x, z), 'script = ExtResource("lamp")', '']
    if q["cars"] or q["things"]:
        o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for k, (w, x, z, f, c) in enumerate(q["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), put(f, x, z, 0.3), 'script = ExtResource("spawn")', 'thing = "base:%s"' % w, 'use_color = true', 'color = %s' % M.COLOURS[c], '']
    for k, (g, x, z, f) in enumerate(q["things"]):
        o += ['[node name="Thing%d" type="Node3D" parent="Vehicles"]' % (k + 1), put(f, x, z, 0.1), 'script = ExtResource("spawn")', 'thing = "%s"' % g, '']
    text = oxgate_painted.dress(nm, "\n".join(o))
    return text, [oxgate_painted.cost(b[1] for b in oxgate_painted.buildings(t)) for t in ("\n".join(o), text)]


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
    (oi, oj), rows = region["heights"]["origin"], region["heights"]["rows"]
    level = [c for n in ON for c in LEVEL_CORNERS.get(n, [])]
    off = [c for c in level if abs(rows[c[1] - oj][c[0] - oi] - (LEVEL if BREAK != "level" else LEVEL + .5)) > .01]
    ok("the glass works' ground is level", not off, "%d corners at %.1f m" % (len(level), LEVEL) if not off else "%s" % off)
    marks = [(p[0], p[1]) for w in region["ways"] if w.get("kind") == "country" for p in w["run"]]      # (the game stands a marker post 4.5 m each side of a country road's places)
    if BREAK == "post":
        marks.append((-7650.0, 8300.0))
    shut = [q for n in ON for line in PIECES[n]["drives"] for q in marks if from_line((q[0], q[1], q[0], q[1]), line) < 4.5 + 1.6]
    ok("no country road's marker post in a way in", not shut, "%d places looked at" % len(marks) if not shut else "%s" % shut[:4])
    for n in ON:
        P = PIECES[n]
        print("piece %d: %s" % (n, P["title"]))
        B, props, cars, trees = list(P["buildings"]), list(P["props"]), list(P["cars"]), list(P["trees"])
        if n == ON[0]:                                      # the made faults
            b0, d0 = B[0], P["drives"][0][1]
            if BREAK == "lot":
                B = B[:-1]
            if BREAK == "rail":
                B.append(("Made", "store", -7460.0, 7560.0, "s", ""))
            if BREAK == "overlap":
                props.append((CRATE, b0[2], b0[3], "s"))
            if BREAK == "landing":
                props.append((CRATE, -7862.0, 8590.0, "s"))
            if BREAK == "lane":
                cars.append(("van", d0[0] + 14, d0[1], "e", 1))
            if BREAK == "cars":
                cars += [("van", d0[0] + 7 * k, d0[1], "e", 1) for k in range(7)]
            if BREAK == "door":
                trees.append((b0[2], b0[3] + (22.5 if b0[4] == "s" else -22.5), 6))
        trucks = list(P.get("trucks", []))
        if n == 12:                                         # the made faults that are this piece's
            if BREAK == "bridge":
                B[1] = B[1][:3] + (8481.5,) + B[1][4:]
            if BREAK == "conveyor":
                B[3] = B[3][:2] + (B[3][2] + 1.0,) + B[3][3:]
            if BREAK == "truck":
                props.append((CRATE, -7580.0, 8491.0, "s"))
        gone = sorted({g for g in {MODEL[b[1]][0] for b in B} | {p[0] for p in props} if not oxgate_painted.has(g)})
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        houses = [(b[0], box(MODEL[b[1]][0], b[2], b[3], b[4])) for b in B]      # (as drawn, all of it; and what of it stands on the ground)
        ground = [(b[0], q) for b in B for q in feet(b)]
        parked = [("a " + w, (x - (1.05 if f in "ns" else 2.6), z - (2.6 if f in "ns" else 1.05), x + (1.05 if f in "ns" else 2.6), z + (2.6 if f in "ns" else 1.05))) for w, x, z, f, _ in cars]
        stood = [("a " + g, box(g, x, z, f)) for g, x, z, f in props if g not in (BAYS, FENCE)]
        posts = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in trees] + [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z in P["lamps"]]
        kerb = [("a street lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in street_lamps(P)]
        rails = [("the fence", box(g, x, z, f)) for g, x, z, f in props if g == FENCE]
        parked += [("a " + g[5:], (x - w, z - .45, x + w, z + .45)) for g, x, z, _ in P.get("things", []) for w in [.86 if g == "base:bench" else .5]]
        loose = parked + stood + posts + rails
        all_ = ground + loose
        into = [(a[0], b[0]) for k, a in enumerate(all_) for b in all_[k + 1:] if hit(a[1], b[1]) and not a[0] == b[0]]
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        runs = {}                                           # the panels of each straight run of fence, by their middles along it
        for g, x, z, f in props:
            if g == FENCE:
                runs.setdefault((f, z if f in "ns" else x), []).append(x if f in "ns" else z)
        if BREAK == "fence":
            next(iter(runs.values()))[0] -= .8
        if BREAK == "panel" and runs:                       # (a whole panel gone from the middle of the longest run)
            r = max(runs.values(), key=len)
            r.remove(sorted(r)[-3])
        if BREAK == "gate" and runs:                        # (a gate a panel too wide)
            (f, at), (_, b) = GATES[n][0]
            runs[(f, at)] = [q for q in runs[(f, at)] if abs(q - 5 - b) > .2]
        if BREAK == "end" and runs:                         # (the last panel of a run gone)
            r = max(runs.values(), key=len)
            r.remove(max(r))
        between = [(run, a + 5, b - 5) for run, at in runs.items() for a, b in zip(sorted(at), sorted(at)[1:]) if b - a - 10 > .6]      # (10.0 m of a panel is solid; two in one place are caught above)
        gates = [(run, a, b) for run, (a, b) in GATES.get(n, [])]
        same = lambda p, q: p[0] == q[0] and abs(p[1] - q[1]) < .2 and abs(p[2] - q[2]) < .2
        wrong = [q for q in between if not any(same(q, g) for g in gates)] + ["no gate at %s" % (g,) for g in gates if not any(same(q, g) for q in between)]
        ok("the fence is open at its gates and nowhere else", not wrong, "%d panels, %d gates" % (sum(map(len, runs.values())), len(gates)) if not wrong else "%s" % wrong[:4])
        tips = [(run, (v, run[1]) if run[0] in "ns" else (run[1], v)) for run, at in runs.items() for v in (min(at) - 5, max(at) + 5)]
        ends = [q for run, q in tips if not any(r != run and math.dist(q, w) < .4 for r, w in tips) and not any(math.dist(q, e) < .2 for e in FENCE_ENDS.get(n, []))]
        ok("a fence ends at a corner or where it is meant to", not ends, "%d ends" % len(tips) if not ends else "%s" % ends[:4])
        x0, x1 = min(P["cols"]) * 100 - 39 - 11 * ("w" not in P["walks"]), max(P["cols"]) * 100 + 39.05 + 11 * ("e" not in P["walks"])
        z0, z1 = min(P["rows"]) * 100 - 39 - 11 * ("n" not in P["walks"]), max(P["rows"]) * 100 + 39 + 11 * ("s" not in P["walks"])
        out = [a for a, b in houses + loose if b[0] < x0 or b[2] > x1 or b[1] < z0 or b[3] > z1] if BREAK != "rail" else []
        ok("all of it back from the streets", not out, "%s" % (out[:4] or "yes"))
        T, labels = P["lots"]
        for r in T.layout()["buildings"]:
            xs, zs = [p[0] for p in r["poly"]], [p[1] for p in r["poly"]]
            lot = (min(xs), min(zs), max(xs), max(zs))
            if r["label"] in labels and z0 - 11 <= (lot[1] + lot[3]) / 2 <= z1 + 11:
                roof = sum(max(0, min(b[2], lot[2]) - max(b[0], lot[0])) * max(0, min(b[3], lot[3]) - max(b[1], lot[1])) for _, b in houses)
                share = roof / ((lot[2] - lot[0]) * (lot[3] - lot[1]))
                ok("the drawn lot at %d, %d is built" % lot[:2], share >= .25, "%s, %d%% of it under roof" % (r["label"], round(share * 100)))
        solid = [(b[0], s) for b in B for s in outlines(b[1], b[2], b[3], b[4], .4, 1.8)]
        met = set()
        for line in P["drives"]:
            for (ax, az), (bx, bz) in zip(line, line[1:]):
                for k in range(101):
                    x, z = ax + (bx - ax) * k / 100, az + (bz - az) * k / 100
                    me = (x - 1.2, z - 1.2, x + 1.2, z + 1.2)
                    met |= {a for a, b in loose + kerb if hit(b, me)} | {a for a, s in solid if meets(me, s)}
        ok("the ways for trucks and cars are clear", not met, "%d of them" % len(P["drives"]) if not met else "%s" % sorted(met)[:4])
        for t, line in trucks:
            tall = [(b[0], s) for b in B for s in outlines(b[1], b[2], b[3], b[4], .3, TRUCKS[t][2])]
            corners = lambda b: [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]
            seen = poses(t, line)
            met = {a for q in seen for a, s in tall + [(a, corners(b)) for a, b in loose + kerb] if touch(q, s)}
            ok("a %s truck goes its whole way" % t, not met, "%.1f by %.1f m, %d m of it" % (TRUCKS[t][3], TRUCKS[t][1], sum(math.dist(a, b) for a, b in zip(line, line[1:]))) if not met else "%s" % sorted(met)[:4])
        if n == 12:                                         # what joins on to what, off the models' own solid shapes
            ends = {b[0]: [(b[2] + lo[0], b[3] + lo[2], b[2] + hi[0], b[3] + hi[2], lo[1], hi[1]) for lo, hi in oxgate_painted.lumps(oxgate_painted.model(MODEL[b[1]][0])["solid"])] for b in B}
            bridge = min((q[1] for q in ends["FormingHall"] if q[4] > 8), default=0)
            wall = max((q[3] for q in ends["FurnaceHall"] if q[5] > 8), default=0)                  # (the wall up where the bridge meets it: the hoods over the doors below stand out from it)
            ok("the bridge goes into the furnace hall's wall", 0 < wall - bridge < .3, "%.2f m" % (wall - bridge))
            belt = [q for q in ends["BatchConveyor"] if q[2] - q[0] > 20][0]
            west, east = max(q[2] for q in ends["FormingHall"]), min(q[0] for q in ends["BatchHouse"] if q[4] >= 4)
            ok("the conveyor joins the batch house and the hall", abs(belt[0] - west) < .06 and 0 <= belt[2] - east < .15, "%.2f m off the hall, %.2f m into the collar" % (belt[0] - west, belt[2] - east))
            under = [a for a, b in ground + loose + kerb if hit(b, BOTTLING)]
            ok("the bottling hall's ground is bare", not under, "from z %d" % BOTTLING[1] if not under else "%s" % under[:4])
        doors = [(b[0], b[2], b[3] + s * (d + 1.5) * (1 if b[4] == "s" else -1)) for b in B for s, d in ((1, MODEL[b[1]][2]), (-1, MODEL[b[1]][3])) if d]
        doors += [(b[0], b[2] + x + {"e": 1.5, "w": -1.5}.get(f, 0), b[3] + z + {"s": 1.5}.get(f, 0)) for b in B for x, z, f, _, _ in DOORS.get(b[1], [])]
        near = [(a, w) for a, x, z in doors for w, b in stood + parked + posts + rails if b[0] - 3 < x < b[2] + 3 and b[1] - 2.5 < z < b[3] + 2.5]
        ok("nothing stands before a door", not near, "%d doorways" % len(doors) if not near else "%s" % near[:4])
        if n == 11:
            under = [a for a, b in all_ + kerb if hit(b, LANDING) and a != "FullGoods"]
            ok("the conveyor's landing is bare", not under, "z 8590" if not under else "%s" % under)
        close = [(a, round(from_line(b, line), 1)) for k, (a, b) in enumerate(houses + loose) for line in RAIL if from_line(b, line) < (20 if k < len(houses) else 8)]
        ok("clear of the railway to come", not close, "yes" if not close else "%s" % close[:4])
        many = {}
        for _, x, z, _, _ in cars:
            k = (round(x / 100), round(z / 100))
            many[k] = many.get(k, 0) + 1
        ok("at most %d parked cars a square" % CARS_MOST, max(many.values(), default=0) <= CARS_MOST, "%d in all" % len(cars))
        most = max(len(square(nm)["paint"]) for nm, (_, k) in squares().items() if k == n)
        ok("at most 40 painted rectangles a square", most <= 40, "%d" % most)
        bare = [g for g in {p[0] for p in props} if not oxgate_painted.model(g)["solid"] and oxgate_painted.model(g)["box"][1][1] > .5]
        ok("everything set down is solid", not bare, "%s" % (bare or "yes"))
    if not bad:                                             # every painting's windows light at night, near and far: asked of the scenes before one is put in place
        made = {nm: scene(nm) for nm in squares()}
        placed = {b[1] for text, _ in made.values() for b in oxgate_painted.buildings(text) if "_painted" in b[1] and not any(d in b[1] for d in ("shed", "bay_row", "glass_warehouse"))}
        listed = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"] if BREAK != "dark" else {}
        dark = sorted(g for p in placed for g in (p, p + "_far") if not listed.get(g, {}).get("lit", {}).get("windows"))
        ok("every painting's windows are listed", not dark, "%d paintings, near and far" % len(placed) if not dark else "%s: run tools/make_painted_json.py --add" % dark)
    if not bad and not BREAK:
        bad += all_or_nothing.put({os.path.join(OUT, nm + ".tscn"): text for nm, (text, _) in made.items()})
        for n in ON:
            cost = [made[nm][1] for nm, (_, k) in squares().items() if k == n]
            P = PIECES[n]
            print("piece %d: %d squares, %d buildings, %d homes, %d marked spaces, %d vehicles; %d triangles in %d surfaces as first made, %d in %d painted" % (
                n, len(cost), len(P["buildings"]), P.get("homes", 0), 12 * sum(p[0] == BAYS for p in P["props"]), len(P["cars"]),
                sum(c[0][0] for c in cost), sum(c[0][1] for c in cost), sum(c[1][0] for c in cost), sum(c[1][1] for c in cost)))
    print("OXGATE_WORKS_WEST: %s" % ("PASS (%d squares)" % len(ours) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
