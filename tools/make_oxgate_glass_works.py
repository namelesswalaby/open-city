"""The time office, bottling hall and works lane on Second Street (plan_oxgate_flats.py).

Run tools/make_region.py first, then this maker. It uses the western glass works' square writer
with its own table, as the freight row does. All places are in world metres.
--break=cell, lot, post, lane, paving, twice, gap or dark must fail without writing.
"""
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan_oxgate_flats as F  # noqa: E402
from make_oxgate_cereal import rounded  # noqa: E402

spec = importlib.util.spec_from_file_location("glassworks_hand", HERE / "make_oxgate_works_west.py")
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
M = W.M
BREAK = W.BREAK
BASE = HERE.parent / "mods" / "base"
ROUTES = HERE / "oxgate_glass_works_routes.json"
HALL = "oxgate_glass_bottling_hall_painted"
GATE = "oxgate_works_gate_painted"
BAYS = "kit_bay_row_single_12_painted"
RACK = "kit_bike_rack_painted"
FENCE = "kit_iron_fence_5_painted"
KERB = "Color(0.675, 0.675, 0.65, 1)"
W.MODEL.update({
    "bottling": (HALL, 12.5, None, None, 64, 0),
    "gate": (GATE, 6.04, 3.4, None, 12, 2.5),
})
# The hall's two service doors have solid backs. The clock room's door opens onto the shift walk.
PEOPLE = {
    "Second Street pavement": [(-7841, 8551), (-7841, 8749)],
    "time office": [(-7841, 8731), (-7820.8, 8731), (-7820.8, 8721)],
    "west service door": [(-7841, 8641), (-7797, 8641), (-7797, 8637.55)],
    "east service door": [(-7841, 8641), (-7733, 8641), (-7733, 8637.55)],
    "shift walk to the hall": [(-7825, 8711), (-7825, 8660), (-7825, 8641)],
    "staff walk": [(-7841, 8731), (-7677, 8731), (-7677, 8672), (-7749, 8672)],
}
# The lane meets the existing works drive at the north edge, and Second Street to the west.
# The staff spur ends at the lifting arm, with a separate entrance to the parking aisle.
DRIVES = [
    [(-7848, 8645), (-7751, 8645)], [(-7751, 8645), (-7651, 8645)],
    [(-7650, 8645), (-7650, 8551)], [(-7807.5, 8645), (-7807.5, 8716)],
    [(-7807.5, 8685), (-7700, 8685)],
]
CARS = {
    "from Second Street to the forming hall": [(-7845, 8645), (-7650, 8645), (-7650, 8541)],
    "from the gate to staff parking": [(-7807.5, 8716), (-7807.5, 8685), (-7700, 8685)],
}
PAINT = [
    ("Pavement", -7843, 8550, -7839, 8750, M.WALK),
    ("NorthKerb", -7843, 8550, -7842.7, 8641.9, KERB),
    ("SouthKerb", -7843, 8648.1, -7842.7, 8750, KERB),
    ("HedgeVerge", -7839, 8550, -7831, 8638, W.GRAVEL),
    ("LoadingApron", -7839, 8637, -7699, 8641.9, W.CONCRETE),
    ("WestMouth", -7843, 8641.9, -7839, 8648.1, M.WALK),
    ("BottlingLane", -7839, 8641.9, -7653.1, 8648.1, M.ASPHALT),
    ("WorksLane", -7653.1, 8550, -7646.9, 8648.1, M.ASPHALT),
    ("Bend", -7661, 8638, -7653.1, 8641.9, M.ASPHALT),
    ("Cullet", -7690, 8550, -7657, 8638, W.GRAVEL),
    ("CulletRoad", -7646.9, 8550, -7637, 8648.1, W.GRAVEL),
    ("CulletBed", -7637, 8550, -7614, 8642, W.GRAVEL),
    ("CulletEntry", -7684, 8638, -7676, 8641.9, W.GRAVEL),
    ("ShiftWalk", -7826.5, 8648.1, -7823.5, 8714, M.WALK),
    ("OfficeWalk", -7839, 8729.5, -7811, 8732.5, M.WALK),
    ("OfficeStep", -7822.3, 8726, -7819.3, 8729.5, M.WALK),
    ("GateDrive", -7811, 8648.1, -7804, 8738, M.ASPHALT),
    ("GateEnd", -7813, 8738, -7802, 8741, W.CONCRETE),
    ("GateApron", -7833, 8714, -7811, 8729.5, W.CONCRETE),
    ("OfficeYard", -7839, 8726, -7833, 8729.5, W.GRAVEL),
    ("GateGarden", -7837, 8654, -7829, 8694, M.GRASS),
    ("StaffLot", -7790, 8655, -7662, 8737, M.ASPHALT),
    ("StaffIsland", -7790, 8718, -7754, 8728, M.GRASS),
    ("EastIsland", -7690, 8718, -7662, 8728, M.GRASS),
    ("EastVerge", -7675, 8660, -7662, 8677, M.GRASS),
    ("WestIsland", -7789, 8669, -7755, 8676, M.GRASS),
    ("MiddleIsland", -7749, 8669, -7720, 8676, M.GRASS),
    ("EastScreen", -7713, 8669, -7680, 8676, M.GRASS),
    ("StaffEntry", -7804, 8680, -7790, 8690, M.ASPHALT),
    ("StaffWalk", -7790, 8729.5, -7675.5, 8732.5, M.WALK),
    ("StaffReturn", -7678.5, 8670.5, -7675.5, 8729.5, M.WALK),
    ("StaffNorth", -7804, 8670.5, -7678.5, 8673.5, M.WALK),
    ("ClockWalk", -7804, 8729.5, -7790, 8732.5, M.WALK),
    ("ClockYard", -7833, 8695, -7826.5, 8714, W.GRAVEL),
    ("BikeCourt", -7823.5, 8695, -7814, 8714, W.GRAVEL),
    ("GateStop", -7810.8, 8717.4, -7804.2, 8717.65, M.LINE),
    ("WestStop", -7836, 8642.1, -7835.8, 8647.9, M.LINE),
    ("EndStop", -7811, 8736, -7804, 8736.3, M.LINE),
]
for x in (-7797, -7733):
    PAINT.append(("Door%d" % -x, x - 2.1, 8637.2, x + 2.1, 8637.4, M.LINE))
for j in range(6):
    z = 8642.2 + j
    PAINT.append(("Crossing%d" % j, -7842.6, z, -7839.4, z + .4, M.LINE))

PROPS = [(BAYS, x, z, "s") for x in (-7771, -7735, -7695) for z in (8663, 8701, 8706.5)]
PROPS += [(RACK, -7820, 8705, "s"), (RACK, -7820, 8708, "s")]
PROPS += [(FENCE, -7833, z, "e") for z in range(8553, 8634, 5)]
PROPS += [(FENCE, x, 8655, "s") for x in range(-7787, -7666, 5)]
PROPS += [(FENCE, -7690, z, "e") for z in range(8556, 8632, 5)]
PROPS += [(FENCE, x, 8738, "s") for x in (-7810, -7805)]
PROPS += [(FENCE, -7637, z, "e") for z in range(8553, 8644, 5)]
PARKED = [
    ("sedan", -7780.45, 8663, "s", 1), ("pickup", -7766.95, 8663, "n", 4),
    ("van", -7758.85, 8701, "s", 2), ("sedan", -7744.45, 8706.5, "n", 5),
    ("sedan", -7730.95, 8701, "s", 3), ("pickup", -7704.45, 8663, "n", 0),
    ("sedan", -7775.05, 8701, "s", 5), ("pickup", -7761.55, 8706.5, "n", 0),
    ("sedan", -7772.35, 8663, "n", 3), ("sedan", -7736.35, 8663, "s", 1),
    ("van", -7699.05, 8706.5, "n", 4), ("sedan", -7688.25, 8701, "s", 2),
]
TREES = [
    (-7836, 8569, 6), (-7836, 8602, 6), (-7836, 8627, 6),
    (-7834, 8662, 9), (-7832, 8698, 7), (-7836, 8708, 8),
    (-7797, 8664, 7), (-7797, 8713, 7),
    (-7670, 8724, 8), (-7680, 8721, 6), (-7667, 8670, 7),
    (-7784, 8723, 8), (-7772, 8722, 7),
    (-7627, 8563, 8), (-7612, 8585, 10), (-7606, 8569, 8), (-7626, 8614, 8),
    (-7602, 8627, 9), (-7607, 8603, 11), (-7613, 8639, 7), (-7594, 8559, 9),
]
LAMPS = [
    (-7829, 8649), (-7802, 8639), (-7768, 8639), (-7738, 8639),
    (-7705, 8639), (-7672, 8639), (-7656, 8623), (-7656, 8591), (-7656, 8558),
    (-7818, 8670), (-7818, 8697), (-7813, 8728), (-7801, 8735),
    (-7788, 8675), (-7758, 8675), (-7722, 8675), (-7691, 8675), (-7665, 8678),
    (-7786, 8694), (-7753, 8694), (-7718, 8694), (-7680, 8694),
    (-7785, 8726), (-7755, 8726), (-7720, 8726), (-7685, 8726),
]
# The walk meets the hot end to the north and the flats to the south.
STREET = [(-7838.2, z, "w") for z in (8576, 8613, 8633, 8667, 8700, 8741)]
W.street_lamps = lambda piece: STREET
P = {
    "title": "The glass works, Oxgate", "key": "glassworks", "ground": M.GRASS,
    "cols": (-78, -77, -76), "rows": (86, 87),
    "at": [(-78, 86), (-77, 86), (-76, 86), (-78, 87), (-77, 87)],
    "walks": {},
    "buildings": [
        ("BottlingHall", "bottling", -7765, 8590, "s", "the fillers and the case crew, taking bottles off the line"),
        ("TimeOffice", "gate", -7815, 8720, "s", "the timekeeper has the cards ready for the seven o'clock shift"),
    ],
    "paint": PAINT, "props": PROPS, "cars": PARKED, "lamps": LAMPS, "trees": TREES,
    "brush": [], "drives": DRIVES,
    "foot": {
        (-78, 86): [(-41, -49), (-41, 41), (49, 41)],
        (-77, 86): [(-49, 41), (-2, 41)],
        (-78, 87): [(-41, -49), (-41, 31), (49, 31)],
        (-77, 87): [(-49, 31), (23, 31), (23, -28), (-49, -28)],
    },
}
W.PIECES, W.ON = {13: P}, [13]
SQUARES = {"oxgate_glassworks_%d_%d" % (-i, j): ((i, j), 13) for i, j in P["at"]}
W.squares = lambda: SQUARES
cells = W.cells


def make_scene(name):
    text, _ = W.scene(name)
    text = text.replace("make_oxgate_works_west.py", "make_oxgate_glass_works.py")
    if "TimeOffice" in text:
        text += """
[node name="Lights" type="Node3D" parent="."]

[node name="RoomLightTimeOffice" type="OmniLight3D" parent="Lights"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -22.4, 3.2, 20)
light_color = Color(1, 0.93, 0.8, 1)
light_energy = 1.8
omni_range = 5.0
"""
    return text


def lower(heights):
    """Continue the hot end's level under the whole hall. These corners touch open ground only."""
    for i in (-77, -76):
        heights[i, 87] = W.LEVEL


def write_routes(paving):
    routes = {
        "_about": "Written by tools/make_oxgate_glass_works.py for tools/oxgate_glass_works.gd.",
        "squares": {name: list(at) for name, (at, _) in SQUARES.items()},
        "people": PEOPLE, "drives": DRIVES, "cars": {},
        "paving": paving,
    }
    for name, line in CARS.items():
        routes["cars"][name] = [[round(x, 2), round(z, 2)] for x, z in rounded(line)]
    ROUTES.write_text(json.dumps(routes, separators=(",", ":")).replace('],"', '],\n"') + "\n", encoding="utf-8")


def check():
    region = json.loads((BASE / "maps" / "region.json").read_text(encoding="utf-8"))
    bad = []

    def ok(name, good):
        print("  %s %s" % ("pass" if good else "FAIL", name))
        if not good:
            bad.append(name)

    expected = {tuple(c["at"]): c["block"] for c in cells()}
    actual = [c for c in region["cells"] if tuple(c["at"]) in expected or c["block"].startswith("base:oxgate_glassworks_")]
    if BREAK == "cell" and actual:
        actual.pop()
    ok("five squares at their own addresses", len(actual) == 5 and {tuple(c["at"]): c["block"] for c in actual} == expected)
    ok("Second Street reaches the gate", [[-78, 83], [-78, 88]] in region["roads"])
    h = region["heights"]
    oi, oj = h["origin"]
    ok("the hall stands on the hot end's level", all(h["rows"][j - oj][i - oi] == W.LEVEL for i in (-78, -77, -76) for j in (86, 87)))
    lots = {b["label"]: b["poly"] for b in F.layout()["buildings"]}
    for name, kind, x, z, face, _ in P["buildings"]:
        if BREAK == "lot" and kind == "gate":
            x += 20
        a, b, c, d = W.box(W.MODEL[kind][0], x, z, face)
        xs, zs = zip(*lots[kind])
        ok(name + " on its drawn lot", min(xs) <= a and c <= max(xs) and min(zs) <= b and d <= max(zs))
    models = {HALL, GATE, RACK, FENCE, BAYS}
    ok("finished models only", all(g.endswith("_painted") and W.oxgate_painted.has(g) for g in models))
    lit = json.loads((BASE / "painted.json").read_text(encoding="utf-8"))["models"]
    ok("both buildings lit, near and far", all(lit[g]["lit"]["windows"] for g in (GATE, HALL, GATE + "_far", HALL + "_far")))
    # The old mills have their own gate of the same make. A second one at
    # the glass works, or another bottling hall anywhere, is a duplicate.
    repeated = []
    for cell in region["cells"]:
        i, j = cell["at"]
        if (i, j) in expected:
            continue
        name = cell["block"][5:]
        path = BASE / "blocks" / (name + ".tscn")
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if HALL in text or (GATE in text and -80 <= i <= -76 and 83 <= j <= 87):
            repeated.append(name)
    if BREAK == "twice":
        repeated.append("TimeOffice")
    ok("each building stands once", not repeated)
    paving = [q[1:5] for q in PAINT if (q[5] == M.ASPHALT or q[0] == "WestMouth")
              and not (BREAK == "paving" and q[0] == "BottlingLane")]
    paving += [(-7857, 8550, -7843, 8750), (-7653.1, 8538, -7646.9, 8550)]
    ok("both drives paved throughout", all(any(a <= x <= c and b <= z <= d for a, b, c, d in paving)
                                            for line in CARS.values() for x, z in rounded(line)))
    if BREAK == "post":
        P["trees"] = TREES + [(-7820.8, 8731, 7)]
    if BREAK == "lane":
        P["trees"] = TREES + [(-7740, 8645, 7)]
    # The gate's arm spans its drive. Check the actual ground solids, not a box around the arm.
    buildings = [(b[0], rect) for b in P["buildings"] for rect in W.feet(b)]
    objects = [(g, W.box(g, x, z, f)) for g, x, z, f in PROPS if g != BAYS]
    objects += [("tree", (x - .4, z - .4, x + .4, z + .4)) for x, z, _ in P["trees"]]
    objects += [("lamp", (x - .25, z - .25, x + .25, z + .25)) for x, z in LAMPS + [p[:2] for p in STREET]]
    objects += [(w, (x - 1.1, z - 2.6, x + 1.1, z + 2.6)) for w, x, z, _, _ in PARKED]
    all_objects = buildings + objects
    hits = [(n, m) for k, (n, (a, b, c, d)) in enumerate(all_objects)
            for m, (e, f, g, h) in all_objects[k + 1:] if n != m or n != "TimeOffice"
            if min(c, g) - max(a, e) > .01 and min(d, h) - max(b, f) > .01]
    ok("clear ground for each object " + str(hits), not hits)
    ok("railway clear", all(W.from_line(box, F.RAIL) >= 20 for _, box in buildings)
       and all(W.from_line(box, F.RAIL) >= 8 for _, box in objects))
    ok("six parked cars per staff square", all(len(W.square(name)["cars"]) == (6 if at[1] == 87 else 0)
                                              for name, (at, _) in SQUARES.items()))
    frontage = [p for p in STREET if BREAK != "dark"]
    ok("street lamps on both squares", all(sum(100 * j - 50 <= z < 100 * j + 50 for _, z, _ in frontage) >= 2
                                          for j in (86, 87)))
    walk = [p[1:5] for p in PAINT if p[5] == M.WALK and not (BREAK == "gap" and p[0] == "Pavement")]
    ok("continuous pavement to the corner", all(any(a <= -7841 <= c and b <= z <= d for a, b, c, d in walk)
                                               for z in range(8550, 8751)))
    ok("light kerb to the street, clear at the mouth", all(
        any(a == -7843 and b <= z <= d and colour == KERB for _, a, b, c, d, colour in PAINT)
        for z in range(8550, 8750) if not 8641.9 < z < 8648.1))
    rounds = [W.walk(P, *at) for at in P["foot"]]
    ok("no walker side under 30 m", all(math.dist(a, b) >= 30 for line in rounds
                                         for a, b in zip(line, line[1:] + line[:1])))
    ok("no post in a lane", all(W.from_line(box, line) >= 3.1 for line in DRIVES
                                for n, box in objects if n in ("tree", "lamp")))
    ok("at most 40 paint rectangles per square", all(len(W.square(name)["paint"]) <= 40 for name in SQUARES))
    for name, line in PEOPLE.items():
        obstacles = [(n, box) for n, box in all_objects if n != "TimeOffice" or name != "time office"]
        ok(name + " clear", all(W.from_line(box, line) >= .4 for _, box in obstacles))
    for name, line in CARS.items():
        points = rounded(line)
        ok(name + " clear", all(not (a - 1.3 < x < c + 1.3 and b - 1.3 < z < d + 1.3)
                                for _, (a, b, c, d) in all_objects for x, z in points))
    if not bad and not BREAK:
        scenes = {name: make_scene(name) for name in SQUARES}
        ok("one lamp in the time office", sum(text.count('name="RoomLightTimeOffice"') for text in scenes.values()) == 1)
        ok("all scene models painted", all(g.endswith("_painted") for scene in scenes.values()
                                           for _, g, _, _ in W.oxgate_painted.buildings(scene)))
        if not bad:
            for name, scene in scenes.items():
                (BASE / "blocks" / (name + ".tscn")).write_text(scene, encoding="utf-8")
            write_routes(paving)
    print("OXGATE_GLASS_WORKS: " + ("FAIL" if bad or BREAK else "PASS"))
    return not bad and not BREAK


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
