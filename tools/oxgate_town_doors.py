"""The doors of the painted buildings in Oxgate's strip, mall, hospital, medical offices and clinic: where a person walks in.

    python3 tools/oxgate_town_doors.py            writes tools/oxgate_town_doors.json (what tools/oxgate_town_guest.gd walks through)
    python3 tools/oxgate_town_doors.py --check    says whether the file in the repository is what the blocks and models give now

Read from the blocks' scenes (which painted model stands where, under which node name) and from each painted model's own solid
shape (the openings under a wall at a floor, `doorways()` of tools/oxgate_painted.py). A door is its two ends, one step out and one
step in, in the model's own frame: the game turns them into the world by the node that wears the model. Ends `OXGATE_TOWN_DOORS: PASS`.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oxgate_painted as P

OUT = os.path.join(HERE, "oxgate_town_doors.json")
NAMES = re.compile(r"^oxgate_strip_\d[we]$")
# the 21 blocks Windows 731 dressed (the strip, 18 more, was Windows 727):
CHANGED = {"oxgate_clinic_a1", "oxgate_clinic_a2", "oxgate_hospital_a2", "oxgate_hospital_b1", "oxgate_hospital_b2", "oxgate_hospital_c2",
           "oxgate_medical_a1", "oxgate_medical_b1", "oxgate_medical_c1"} | {"oxgate_mall_%s%d" % (c, n) for c in "abcd" for n in (1, 3, 4)}
STEP_OUT = 1.2          # m either side of the door's middle
SHUT_BEHIND = 0.05      # m: a door whose step out or step in is inside a wall (or this near its face) is a shut one; 0 turns the rule off
LOW = 1.0               # m: only a door at the foot of the building


def doors_of(g):
    solid = P.model(g)["solid"]
    if not solid:
        return []
    floors = sorted({t[0][1] for t in solid if len({p[1] for p in t}) == 1 and P.doorways(solid, t[0][1])})
    floors = [f for f in floors if f < LOW]
    out = []
    for f in floors[:1]:
        body = P.shadow(solid, f + 0.25, f + 1.75)
        for x0, z0, x1, z1 in P.doorways(solid, f):
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            if x1 - x0 > z1 - z0:        # the opening runs along x: walked through along z
                a, b = (mx, f, mz - STEP_OUT), (mx, f, mz + STEP_OUT)
            else:
                a, b = (mx - STEP_OUT, f, mz), (mx + STEP_OUT, f, mz)
            if SHUT_BEHIND and any(P.apart((c[0], c[2]), sh) < SHUT_BEHIND for c in (a, b) for sh in body):
                continue                 # a body-height solid stands right at an end: a painted door on a wall (the motor court's shut rooms), not a way in
            out.append([[round(c, 3) for c in a], [round(c, 3) for c in b]])
    return out


def build():
    table = {}
    for fn in sorted(os.listdir(P.BLOCKS)):
        name = fn[:-5]
        if not fn.endswith(".tscn") or not (NAMES.match(name) or name in CHANGED):
            continue
        text = P.read(name)
        found = []
        for path, g, _, _ in P.buildings(text):
            if "painted" not in g:
                continue
            d = doors_of(g)
            m = P.model(g)
            found.append({"node": path.split("/")[-1], "model": g, "tris": m["tris"], "surfaces": m["surfaces"], "doors": d})
        table[name] = found
    return table


def main():
    global SHUT_BEHIND
    if "--keep-shut" in sys.argv:        # a made fault: the old finder, which lists shut painted doors (--check must FAIL)
        SHUT_BEHIND = 0.0
    table = build()
    painted = sum(len(v) for v in table.values())
    doors = sum(len(b["doors"]) for v in table.values() for b in v)
    blocks_with = sum(1 for v in table.values() if any(b["doors"] for b in v))
    text = json.dumps(table, indent=0, sort_keys=True) + "\n"
    if "--check" in sys.argv:
        same = os.path.isfile(OUT) and open(OUT, encoding="utf-8").read() == text
        print("OXGATE_TOWN_DOORS: %s (the file %s the blocks and models)" % ("PASS" if same else "FAIL", "is" if same else "is not"))
        sys.exit(0 if same else 1)
    open(OUT, "w", encoding="utf-8", newline="\n").write(text)
    print("%d blocks, %d painted buildings, %d doors, %d blocks with a door" % (len(table), painted, doors, blocks_with))
    ok = len(table) == 39 and doors > 0
    print("OXGATE_TOWN_DOORS: %s" % ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


main()
