"""Stands furniture on the floor.

A thing's "pos" in a block file is where its middle goes. For a plain box that is half its
height off the floor, which the block generators used to write by hand. A thing with a
model (mods/base/props/<name>.json has "model") is as tall as the model turned out, which
only the build knows (art/data/<model>.json), so the generators call settle(block) as they
save: every modelled thing whose "pos" puts it on the floor (a height of 0 will do) is
stood at half its real height. Things placed higher (a crate on a crate) are left alone.
A plain shape (a barrel, a tyre) given a height of exactly 0 is stood on the floor too.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROPS = os.path.join(HERE, "..", "mods", "base", "props")
DATA = os.path.join(HERE, "..", "art", "data")
_known = {}


def heights(prop_id):
    """(half the thing's real height, half the height its prop file gives; -1 for a plain shape), or None for a thing that is not a prop."""
    if prop_id not in _known:
        _known[prop_id] = None
        path = os.path.join(PROPS, prop_id.split(":")[-1] + ".json")
        if prop_id.startswith("base:") and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                prop = json.load(f)
            if "model" in prop:
                model = os.path.splitext(os.path.basename(prop["model"]))[0]
                with open(os.path.join(DATA, model + ".json"), encoding="utf-8") as f:
                    real = json.load(f)["size_m"][2] / 2.0
                _known[prop_id] = (round(real, 3), float(prop.get("size", [1, real * 2, 1])[1]) / 2.0)
            elif prop.get("shape", "box") in ("box", "cylinder"):
                # A plain shape: its height is in its own file. Only a height of 0 is settled (see settle).
                tall = float(prop["height"]) if prop.get("shape") == "cylinder" else float(prop.get("size", [1, 1, 1])[1])
                _known[prop_id] = (round(tall / 2.0, 3), -1.0)
    return _known[prop_id]


def settle(block):
    """Stand every modelled thing that is on the floor at half its model's height. Returns how many were moved."""
    moved = 0
    lists = [block.get("entities", [])] + [b.get("interior", []) for b in block.get("buildings", [])]
    for things in lists:
        for thing in things:
            known = heights(str(thing.get("id", "")))
            if known is None or "pos" not in thing:
                continue
            real, nominal = known
            if nominal < 0.0 and thing["pos"][1] != 0:      # a plain shape whose height was written by hand: leave it
                continue
            if thing["pos"][1] <= max(real, nominal) + 0.06:
                stand = round(real + 0.01, 3)
                if thing["pos"][1] != stand:
                    thing["pos"] = [thing["pos"][0], stand, thing["pos"][2]]
                    moved += 1
    return moved


# --- What stands in each room -------------------------------------------------------------
#
# ROOMS[(block, building)] is a room's whole "interior", in place of the one its generator
# wrote, so the furnishing of every room is in this one file. Positions are metres from the
# building's middle (x east, z south); a thing's front faces south at yaw 0, east at 90,
# north at 180, west at -90. Heights are left to settle().

import math


def T(kind, x, z, yaw=0, up=0, **more):
    """One thing: T("chair", 2, -1.5, 90). 'up' is its height for a thing stood on another."""
    thing = {"id": "base:" + kind, "pos": [round(x, 2), up, round(z, 2)]}
    if yaw:
        thing["yaw"] = yaw
    thing.update(more)
    return thing


def _turn(dx, dz, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return dx * c + dz * s, -dx * s + dz * c


def dining(x, z, yaw=0):
    """A table (its length along x at yaw 0) with four chairs drawn up to it."""
    out = [T("table", x, z, yaw)]
    for dx in (-0.35, 0.35):
        for dz, face in ((-0.66, 0), (0.66, 180)):
            ox, oz = _turn(dx, dz, yaw)
            out.append(T("chair", x + ox, z + oz, (yaw + face) % 360))
    return out


def desk(x, z, yaw=0):
    """A desk and the chair at it. The sitter is on the desk's front side."""
    ox, oz = _turn(-0.2, 0.62, yaw)
    return [T("desk", x, z, yaw), T("chair", x + ox, z + oz, (yaw + 180) % 360)]


def mirrored(things):
    """The same room the other way round, east for west."""
    out = []
    for t in things:
        m = dict(t)
        m["pos"] = [-t["pos"][0], t["pos"][1], t["pos"][2]]
        if t.get("yaw"):
            m["yaw"] = (-t["yaw"]) % 360
        out.append(m)
    return out


def _treatment(cx):
    return [T("trolley", cx - 2.2, -7.7), T("cabinet", cx + 3.0, -8.4), T("chair", cx + 2.1, -8.45)]


_hangar = (
    [T("crate", -16.8, -17.0), T("crate", -15.7, -17.1), T("crate", -16.2, -17.0, up=1.5), T("shelf", -11.45, -14.5, 90)]      # the store
    + [T("shelf", -17.4, z, 90) for z in (-6, -1, 4)]
    + [T("table", 14.0, -17.2), T("table", 15.5, -17.2), T("chair", 14.0, -16.5, 180)]                                          # the workbench
    + [T("locker", 17.4, -12.0, -90), T("locker", 17.4, -11.05, -90)]
    + [T("barrel", 16, -15), T("barrel", 16.9, -14.2), T("tire", 15, -9), T("crate", 16, 8)]
)

ROOMS = {
    ("police_station", "front_office"):
        [T("counter", 2, -1.2), T("counter", 5.2, -1.2)]
        + desk(1.5, -3.85) + desk(4.5, -3.85)
        + [T("cabinet", 6.6, -3.9), T("cabinet", 7.2, -3.9), T("locker", 7.44, 0.5, -90)]
        + [T("seats", -7.4, 1.6, 90), T("seats", -7.4, 3.35, 90)]                              # the waiting bench by the door
        + [T("bunk", -5.8, -3.8, 90), T("toilet", -7.35, -2.9, 90)]                            # the west cell
        + [T("bunk", -2.4, -3.8, 90), T("toilet", -3.95, -2.9, 90)],                           # the east cell
    ("fire_station", "engine_house"):
        [T("shelf", -15.6, -3, 90), T("shelf", -15.6, 1, 90), T("tire", -14, 8), T("crate", 15.6, -3.6), T("barrel", 15.5, -5), T("barrel", 14.6, -5.4)]
        + dining(-13.5, -9.3) + dining(-6.5, -8.5)                                             # the mess room
        + [T("counter", -13, -11.3), T("sofa", -9.5, -11.27), T("fridge", -3.9, -11.35), T("stove", -3.0, -11.38)]
        + [T("locker", x, -11.45) for x in (-1.2, -0.25, 0.7, 1.65, 2.6, 3.55)]                # the kit room
        + [T("bed", x, -10.7) for x in (8.5, 10.5, 12.5)],
    ("hospital", "emergency"):
        [T("counter", -5.5, -1.0), T("counter", -3.1, -1.0), T("chair", -5.5, -2.2), T("chair", -3.1, -2.2)]
        + [T("seats", x, z) for x in (4.2, 6.1) for z in (-0.5, 1.5)]
        + [T("trolley", 9.9, -1.0)]
        + _treatment(-7.2) + _treatment(0) + _treatment(7.2),
    ("air_terminal", "hall"):
        [T("seats", x + dx - 0.875, z, yaw) for x in (-27, -20, -6, 6, 20, 27) for dx in (0, 1.75) for z, yaw in ((5.6, 180), (6.25, 0))]
        + [T("counter", x, -9) for x in (-29, -25, -21, -17, 17, 21, 25, 29)]
        + [T("shelf", -3, -11), T("shelf", 0, -11), T("shelf", 3, -11), T("counter", 0, -7.5), T("trash_can", -15, -12), T("trash_can", 15, -12)]
        + desk(-35.5, -13) + [T("cabinet", -37.4, -13.9, 90), T("cabinet", -37.4, -13.25, 90), T("sofa", -37.27, -3, 90)]      # the north-west office
        + dining(-35.2, 4) + desk(-35.5, 14.3, 180) + [T("cabinet", -37.4, 9, 90)]                                              # the south-west office
        + [T("crate", 35.6, 11), T("crate", 35.6, 9.6), T("crate", 35.8, 4), T("shelf", 37.45, 12.5, 90)]                       # the baggage room
        + [T("shelf", 37.45, -7, 90), T("barrel", 34, -13.5), T("locker", 37.4, -11, -90), T("locker", 37.4, -11.95, -90)],     # the store
    ("hangars", "hangar_w"): _hangar,
    ("hangars", "hangar_e"): mirrored(_hangar),
    ("shops", "shop_n3"):
        [T("counter", -3.6, 4.2, 180), T("shelf", 1, -6.8), T("shelf", -3, -6.8), T("shelf", 5.2, -2, 90), T("shelf", 0, -1.5),
         T("fridge", 4.6, -6.85), T("crate", 3.8, 4)],
    ("shops", "shop_s4"):
        [T("counter", 3, 4.5, 180), T("stove", 0, 6.9, 180), T("fridge", -1.2, 6.85, 180), T("barrel", 5, 6.4)]
        + dining(-3, -3) + dining(-3, 0.5) + dining(1.5, -3) + dining(1.5, 0.5),
    ("terrace", "diner"):
        [T("counter", -1, -2.8), T("counter", 1.6, -2.8), T("stove", -3.5, -3.9), T("fridge", -4.5, -3.85), T("trash_can", -7, 3.5)]
        + dining(0, 2.4, 90) + dining(3, 2.4, 90) + dining(6, 2.4, 90),
    ("village_green", "bar"):
        [T("counter", -2, -2.4), T("counter", 2.4, -2.4), T("shelf", 0, -3), T("sofa", -5.27, 0.6, 90)]
        + dining(0.2, 1.6) + dining(3.4, 1.6),
    ("town_hall", "lobby"):
        [T("counter", -5, -2.2), T("counter", 5, -2.2), T("chair", -5, -3.1), T("chair", 5, -3.1)]
        + [T("cabinet", x, -3.9) for x in (-0.6, 0, 0.6)]
        + [T("seats", -8.4, 1.5, 90), T("seats", 8.4, 1.5, -90)],
    ("school", "entrance"):
        [T("seats", -4.4, -2.9), T("seats", 4.4, -2.9)] + [T("locker", x, -2.97) for x in (-1.9, -0.95, 0, 0.95, 1.9)]
        + desk(-4.4, 0.8, 90),
    ("sports_ground", "clubhouse"):
        [T("locker", x, 2.97, 180) for x in (-6, -5.05, -4.1)]
        + [T("bench", -2.5, 1.5, 180), T("counter", 5, 1.8), T("shelf", 6.4, -1, 90)] + dining(1.5, 0.6),
    ("depot", "office"):
        desk(-2, -3.85) + desk(1, -3.85)
        + [T("cabinet", -5.4, -3.0, 90), T("cabinet", -5.4, -2.35, 90), T("shelf", -5.2, 1.5, 90)] + dining(2.5, 1),
    ("estate", "lobby"):
        [T("sofa", 1.5, -2.8), T("locker", 3.95, 0.5, -90), T("locker", 3.95, 1.45, -90)],
    ("filling_station", "shop"):
        [T("counter", 6.5, -3.4), T("shelf", -6, -1, 90), T("shelf", -2.5, -1, 90), T("shelf", 1, -4.6), T("crate", -8.6, -4.4),
         T("fridge", 3.9, -4.85), T("fridge", 4.65, -4.85)],
    ("block_one", "corner_shop"):
        [T("counter", -3.5, -2.5), T("shelf", 1, -4.3), T("shelf", 4.6, -1, 90), T("crate", 1.5, 1), T("crate", 2.6, 1.2), T("fridge", -5.3, -4.35)],
    ("block_one", "garage"):
        [T("tire", 4.8, -3.5, up=0.11), T("tire", 4.8, -3.5, up=0.33), T("barrel", -5, -4), T("table", 3, -4.3), T("cabinet", 1.6, -4.4)],
    ("offices", "gatehouse"): desk(-0.9, -1.35),
    ("works", "gatehouse"): desk(0.6, -1.8) + [T("cabinet", 1.9, -1.9)],
    ("park", "kiosk"): [T("crate", 2.6, -1.8), T("barrel", -2.6, -1.8), T("fridge", 0, -2.35), T("counter", 0, 1.8)],
}


def fit(name, block):
    """Give a block's rooms their furniture from ROOMS, then stand everything on the floor."""
    for building in block.get("buildings", []):
        room = ROOMS.get((name, str(building.get("id", ""))))
        if room is not None and building.get("enterable"):
            building["interior"] = [dict(t, pos=list(t["pos"])) for t in room]
    settle(block)
    for line in problems(name, block):
        print("FURNITURE:", line)


def _footprint(thing):
    """(x0, x1, z0, z1, y0, y1) of a prop as placed, or None for something that is not a plain prop."""
    path = os.path.join(PROPS, str(thing.get("id", "")).split(":")[-1] + ".json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        prop = json.load(f)
    if prop.get("shape") == "cylinder":
        w, h, d = prop["radius"] * 2, prop["height"], prop["radius"] * 2
    else:
        w, h, d = prop.get("size", [1, 1, 1])
    if abs(thing.get("yaw", 0) % 180 - 90) < 1:
        w, d = d, w
    x, y, z = thing["pos"]
    return (x - w / 2, x + w / 2, z - d / 2, z + d / 2, y - h / 2, y + h / 2)


def problems(name, block):
    """What is wrong with the furniture of a block's rooms: a thing through an outer wall,
    through an inner wall or standing in its doorway, or two things in the same place.
    (Things are taken as boxes square to the room, which is how they are solid in the game.)"""
    out = []
    for building in block.get("buildings", []):
        if not building.get("enterable"):
            continue
        hx, hz = building["size"][0] / 2 - 0.25, building["size"][2] / 2 - 0.25
        placed = []
        for thing in building.get("interior", []):
            r = _footprint(thing)
            if r is None:
                continue
            what = "%s in %s/%s at (%g, %g)" % (thing["id"], name, building["id"], thing["pos"][0], thing["pos"][2])
            if r[0] < -hx - 0.001 or r[1] > hx + 0.001 or r[2] < -hz - 0.001 or r[3] > hz + 0.001:
                out.append(what + " is through an outer wall")
            for wall in building.get("walls", []):
                (ax, az), (bx, bz) = wall["from"], wall["to"]
                if r[0] < max(ax, bx) + 0.08 and r[1] > min(ax, bx) - 0.08 and r[2] < max(az, bz) + 0.08 and r[3] > min(az, bz) - 0.08:
                    out.append(what + " is in an inner wall or its doorway")
            for q, other in placed:
                if r[0] < q[1] - 0.01 and r[1] > q[0] + 0.01 and r[2] < q[3] - 0.01 and r[3] > q[2] + 0.01 and r[4] < q[5] - 0.01 and r[5] > q[4] + 0.01:
                    out.append(what + " is in the same place as " + other)
            placed.append((r, what))
    return out


# Blocks written by hand have no generator to call fit(). Run this file on them instead:
#     python tools/furnish.py block_one depot park terrace
# It rewrites each named block file with its rooms furnished and everything stood on the floor.
HAND_WRITTEN = ["block_one", "depot", "park", "terrace"]

if __name__ == "__main__":
    import re
    import sys
    for name in sys.argv[1:] or HAND_WRITTEN:
        path = os.path.join(HERE, "..", "mods", "base", "blocks", name + ".json")
        with open(path, encoding="utf-8") as f:
            block = json.load(f)
        fit(name, block)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            text = json.dumps(block, indent=1).replace("\n   ", " ").replace("\n  ]", " ]").replace("\n  }", " }")
            f.write(re.sub(r"(?<=\S) +", " ", text) + "\n")
        print(name, sum(len(b.get("interior", [])) for b in block.get("buildings", [])), "things in rooms,", len(block.get("entities", [])), "outside")
