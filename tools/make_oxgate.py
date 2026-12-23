"""Writes Oxgate's block scenes (the PC's item 274: the towns outside the ring road built out, each
in the style of the people who settled it; Oxgate's settlers are in mods/base/districts/farm_town.json,
"settlers", and the wear of each building is chosen there, "buildings"):

  mods/base/blocks/oxgate_row_a.tscn, _b, _c   the Street: four houses facing the street past the
        block's north side, a wide yard gate east of each, the yards behind with a cart shed each
        and a post-and-rail fence onto the land; a lamp standard; things in the yards. The three
        differ only in the wear of their buildings (the district's "buildings"). On twelve squares,
        each turned to face a street (TOWN_PLANS' "turns" in tools/make_region.py).
  mods/base/blocks/oxgate_sale_yard.tscn       Yard End: the sale ring, the co-operative's silo,
        the pens, two co-op sheds.
  mods/base/blocks/oxgate_paddock.tscn         the plan's four corners: a railed paddock with a
        gateway to the north and a field barn.
  mods/base/blocks/oxgate_steves.tscn          a row with Steve's Food n Stuff in place of its first two
        houses (the PC's item 377; mods/base/brands/steves.json): the shop (art/steves.py), walked
        into, fronting the street where the houses' fronts stand; the third and fourth houses, their
        gates and sheds as on a row; the shop's yard behind it through the second gate.

    python tools/make_oxgate.py        ends MAKE_OXGATE: PASS, or FAIL with nothing written when the paint
        (tools/oxgate_painted.py, dress) lost, moved or doubled a building; --break=moved must FAIL

The models are art/oxgate.py's (python art/build.py oxgate). This only places them: change the
numbers here or the wear in the district's file and run it; do not hand-edit the scenes.
tools/oxgate.py checks them.

Block metres: x east, z south, the street past the block's north side (the square's edge at
z -50; the main_market_street's pavement ends 11 m from its middle, at z -39). The houses' fronts
stand at z -36, 8 m wide, their middles at HOUSE_X: four to a square, 10 m apart, which is the
town's being less dense than the city's rows (Stanehollow puts twelve on a square).
"""
import collections
import json
import math
import os
import re
import sys

import night_glass_tscn
import oxgate_painted

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
DISTRICT = os.path.join(ROOT, "mods", "base", "districts", "farm_town.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"
TURN = "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)"       # a quarter turn: a fence piece's length runs north-south
BACK = "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"      # a model's front (its +z) turned to face north

WEARS = ("new", "old", "derelict")
FRONT_Z = -36.0                        # the houses' fronts
HOUSE_X = (-27.0, -9.0, 9.0, 27.0)     # their middles
HOUSE_D = 7.0
GATE_DX = 9.0                          # a house's yard gate: this far east of its middle (between it and the next)
SHED_Z = -18.0                         # the cart sheds' open fronts (each faces its house across the yard)
FENCE_Z = -12.0                        # the yards' back fence onto the land
HOUSE_H = 9.5
LAMP = (18.0, -38.6, 180.0)            # one lamp standard on each square, before the second gate, its arm over the street
PAD = "oxgate"


def yaw(lamp):
    a = math.radians(lamp[2])
    c, n = round(math.cos(a), 6), round(math.sin(a), 6)
    return (c, n, -n, c, lamp[0], lamp[1])


def wears():
    """The district's "buildings": {scene name: [wear, ...]}, each wear checked."""
    with open(DISTRICT, encoding="utf-8") as f:
        out = json.load(f)["buildings"]
    for name, ws in out.items():
        for w in ws:
            if w not in WEARS:
                raise SystemExit("%s: %s's wear '%s' is not one of %s" % (DISTRICT, name, w, WEARS))
    return out


def header(w, models, scripts=("block", "spawn", "lamp"), glass=True):
    w('[gd_scene format=3]\n')
    paths = {"block": "res://core/blocks/block.gd", "spawn": "res://core/blocks/spawn.gd", "lamp": "res://core/blocks/lamp.gd"}
    for rid in scripts:
        w('[ext_resource type="Script" path="%s" id="%s"]' % (paths[rid], rid))
    if glass:
        w(night_glass_tscn.EXT)
    for model in models:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, model))
    w('')


def root(w, name, title, about, ground="Color(0.42, 0.44, 0.3, 1)"):
    w('[node name="%s" type="Node3D"]' % name)
    w('script = ExtResource("block")')
    w('title = "%s"' % title)
    w('ground_color = %s' % ground)
    w('more = {"pavement_ring": false, "roads": false}')
    w('metadata/_about = "%s Written by tools/make_oxgate.py: do not edit by hand."\n' % about)


def thing(w, node, kind, x, y, z, parent="Things"):
    w('[node name="%s" type="Node3D" parent="%s"]' % (node, parent))
    w('transform = ' + ID % (x, y, z))
    w('script = ExtResource("spawn")')
    w('thing = "%s"\n' % kind)


def fence(w, prefix, x0, x1, z, along="x", gap=None):
    """Rails (10 m pieces) from x0 to x1 at z (along x), or from z0=x0 to z1=x1 at x=z (along z); gap: a middle left open."""
    n = int(round((x1 - x0) / 10.0))
    out = 0
    for k in range(n):
        m = x0 + 10.0 * (k + 0.5)
        if gap is not None and abs(m - gap) < 5.0:
            continue
        w('[node name="%s%d" parent="Fences" instance=ExtResource("oxgate_rails")]' % (prefix, k + 1))
        w('transform = ' + (ID % (m, 0, z) if along == "x" else TURN % (z, 0, m)) + '\n')
        out += 1
    return out


def row(name, ws):
    models = sorted({"oxgate_house_" + x for x in ws} | {"oxgate_gate_" + x for x in ws} | {"oxgate_shed_" + x for x in ws} | {"oxgate_rails"})
    s = []
    w = s.append
    header(w, models)
    root(w, name, "The Street, Oxgate",
         "Oxgate's Street: four houses of brick and weatherboard facing the market street, a wide yard gate east of each, "
         "yards with cart sheds behind, a post-and-rail fence onto the land (DEVLOG, the PC's item 274). Wears %s." % ", ".join(ws))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    for i, (x, wear) in enumerate(zip(HOUSE_X, ws)):
        node = "House%d" % (i + 1)
        w('[node name="%s" parent="Buildings" instance=ExtResource("oxgate_house_%s")]' % (node, wear))
        w('transform = ' + BACK % (x, 0, FRONT_Z))
        w('metadata/pad = "%s"' % PAD)
        if wear == "derelict":
            w('metadata/walk_in = true')
        w('metadata/height = %s\n' % HOUSE_H)
        if wear != "derelict":
            night_glass_tscn.child(w, "Buildings/" + node, share=0.4)
    w('[node name="Yards" type="Node3D" parent="."]\n')
    for i, (x, wear) in enumerate(zip(HOUSE_X, ws)):
        if i < len(HOUSE_X) - 1:
            w('[node name="Gate%d" parent="Yards" instance=ExtResource("oxgate_gate_%s")]' % (i + 1, wear))
            w('transform = ' + BACK % (x + GATE_DX, 0, FRONT_Z) + '\n')
        w('[node name="Shed%d" parent="Yards" instance=ExtResource("oxgate_shed_%s")]' % (i + 1, wear))
        w('transform = ' + BACK % (x, 0, SHED_Z) + '\n')        # its open front to the north, facing the house
    w('[node name="Fences" type="Node3D" parent="."]\n')
    fence(w, "Back", -35.0, 35.0, FENCE_Z)
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    w('[node name="LampStreet" type="Node3D" parent="Lamps"]')
    w('transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % yaw(LAMP))
    w('script = ExtResource("lamp")\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    thing(w, "FrontBench", "base:bench", -18.0, 0.45, -37.6)
    thing(w, "YardBarrel", "base:barrel", -22.0, 0.5, -25.0)
    thing(w, "YardCrate", "base:crate", 13.0, 0.4, -24.0)
    thing(w, "Pickup", "base:pickup", 9.0 + GATE_DX, 0.4, -24.0)      # through the second gate (pick-ups outnumber cars)
    return s


def sale_yard(ws):
    s = []
    w = s.append
    header(w, ["oxgate_sale_ring", "oxgate_silo", "oxgate_rails"] + sorted({"oxgate_shed_" + x for x in ws}), glass=False)
    root(w, "oxgate_sale_yard", "Yard End, Oxgate",
         "Oxgate's Yard End (1921): the sale ring, the co-operative's silo (1924), the pens, two co-op sheds (DEVLOG, the PC's item 274).",
         ground="Color(0.45, 0.42, 0.34, 1)")
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="SaleRing" parent="Buildings" instance=ExtResource("oxgate_sale_ring")]')
    w('transform = ' + BACK % (-14.0, 0, -22.0))
    w('metadata/pad = "%s"' % PAD)
    w('metadata/height = 7.0\n')
    w('[node name="Silo" parent="Buildings" instance=ExtResource("oxgate_silo")]')
    w('transform = ' + ID % (24.0, 0, 18.0))
    w('metadata/pad = "%s"' % PAD)
    w('metadata/height = 28.0\n')
    for i, (x, wear) in enumerate(zip((14.0, 22.0), ws)):
        w('[node name="CoopShed%d" parent="Buildings" instance=ExtResource("oxgate_shed_%s")]' % (i + 1, wear))
        w('transform = ' + BACK % (x, 0, -30.0) + '\n')
    w('[node name="Fences" type="Node3D" parent="."]\n')
    for k, z in enumerate((0.0, 10.0, 20.0, 30.0)):
        fence(w, "PenRow%d_" % (k + 1), -35.0, -5.0, z, gap=-20.0 if k == 0 else None)
    for k, x in enumerate((-35.0, -25.0, -15.0, -5.0)):
        fence(w, "PenSide%d_" % (k + 1), 0.0, 30.0, x, along="z")
    w('[node name="Things" type="Node3D" parent="."]\n')
    thing(w, "Trough", "base:barrel", -20.0, 0.5, 5.0)
    thing(w, "Crate1", "base:crate", 10.0, 0.4, -26.0)
    thing(w, "Crate2", "base:crate", 11.0, 0.4, -24.5)
    thing(w, "Bench", "base:bench", -14.0, 0.45, -31.5)
    return s


def paddock(ws):
    s = []
    w = s.append
    wear = ws[0]
    header(w, ["oxgate_rails", "oxgate_shed_" + wear], scripts=("block",), glass=False)
    root(w, "oxgate_paddock", "A paddock, Oxgate",
         "An Oxgate paddock: post-and-rail all round, a gateway to the north, a field barn (wear %s) (DEVLOG, the PC's item 274)." % wear,
         ground="Color(0.4, 0.5, 0.28, 1)")
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Barn" parent="Buildings" instance=ExtResource("oxgate_shed_%s")]' % wear)
    w('transform = ' + ID % (18.0, 0, 26.0))
    w('metadata/pad = "%s"' % PAD)
    w('metadata/height = 3.5\n')
    w('[node name="Fences" type="Node3D" parent="."]\n')
    fence(w, "North", -30.0, 30.0, -30.0, gap=0.0)
    fence(w, "South", -30.0, 30.0, 30.0)
    fence(w, "West", -30.0, 30.0, -30.0, along="z")
    fence(w, "East", -30.0, 30.0, 30.0, along="z")
    return s


# Steve's (item 377): the shop's middle in the block, its front (the model's +z, 7 m from its middle) turned to the
# street at FRONT_Z like the houses'. Its 20 m take the first two houses' places and the first gate's.
SHOP_X = -18.0
SHOP_Z = FRONT_Z + 7.0
SHOP_H = 7.4


def steves(ws):
    """The row with Steve's: ws is the wear of the third and fourth houses (the district's "oxgate_steves")."""
    if len(ws) != 2:
        raise SystemExit("%s: oxgate_steves wants two wears (the third and fourth houses), has %s" % (DISTRICT, ws))
    models = sorted({"oxgate_house_" + x for x in ws} | {"oxgate_gate_" + x for x in ws} | {"oxgate_shed_" + x for x in ws} |
                    {"oxgate_rails", "steves_store"})
    s = []
    w = s.append
    header(w, models)
    root(w, "oxgate_steves", "Steve's Food n Stuff, Oxgate",
         "Oxgate's Street with Steve's Food n Stuff (1978), the country towns' grocer, in place of two houses: the shop walked into, "
         "its yard behind through a gate; two houses of brick and weatherboard east of it with their gates and cart sheds (DEVLOG, the PC's "
         "item 377; mods/base/brands/steves.json). Wears %s." % ", ".join(ws))
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Steves" parent="Buildings" instance=ExtResource("steves_store")]')
    w('transform = ' + BACK % (SHOP_X, 0, SHOP_Z))
    w('metadata/pad = "%s"' % PAD)
    w('metadata/walk_in = true')
    w('metadata/height = %s\n' % SHOP_H)
    night_glass_tscn.child(w, "Buildings/Steves", share=0.9)
    for i, wear in ((2, ws[0]), (3, ws[1])):
        node = "House%d" % (i + 1)
        w('[node name="%s" parent="Buildings" instance=ExtResource("oxgate_house_%s")]' % (node, wear))
        w('transform = ' + BACK % (HOUSE_X[i], 0, FRONT_Z))
        w('metadata/pad = "%s"' % PAD)
        if wear == "derelict":
            w('metadata/walk_in = true')
        w('metadata/height = %s\n' % HOUSE_H)
        if wear != "derelict":
            night_glass_tscn.child(w, "Buildings/" + node, share=0.4)
    w('[node name="Yards" type="Node3D" parent="."]\n')
    for i, wear in ((1, ws[0]), (2, ws[0])):                    # the shop's yard gate, then the third house's
        w('[node name="Gate%d" parent="Yards" instance=ExtResource("oxgate_gate_%s")]' % (i + 1, wear))
        w('transform = ' + BACK % (HOUSE_X[i] + GATE_DX, 0, FRONT_Z) + '\n')
    for i, wear in ((2, ws[0]), (3, ws[1])):
        w('[node name="Shed%d" parent="Yards" instance=ExtResource("oxgate_shed_%s")]' % (i + 1, wear))
        w('transform = ' + BACK % (HOUSE_X[i], 0, SHED_Z) + '\n')
    w('[node name="Fences" type="Node3D" parent="."]\n')
    fence(w, "Back", -35.0, 35.0, FENCE_Z)
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    w('[node name="LampStreet" type="Node3D" parent="Lamps"]')
    w('transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % yaw(LAMP))
    w('script = ExtResource("lamp")\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    thing(w, "FrontBench", "base:bench", -5.0, 0.45, -37.6)
    thing(w, "YardCrate1", "base:crate", -6.0, 0.4, -19.5)
    thing(w, "YardCrate2", "base:crate", -4.8, 0.4, -18.0)
    thing(w, "YardBarrel", "base:barrel", 13.0, 0.5, -24.0)
    thing(w, "Pickup", "base:pickup", -14.0, 0.4, -17.0)       # Steve's own, in the yard behind the shop
    return s


def placed(text):
    """Each building a scene places, as oxgate_painted.check counts them: its node, the model it is a painting of, where it stands."""
    return collections.Counter((q[0], oxgate_painted.kit_of(q[1]), tuple(q[2])) for q in oxgate_painted.buildings(text))


def write():
    """Every scene is made and dressed first; if dressing lost, moved or doubled a building, nothing is written (exit 1).
    --break=moved moves one building of the first block after dressing, and must FAIL."""
    ws = wears()
    staged = []
    for name, lines in [(n, row(n, ws[n])) for n in ("oxgate_row_a", "oxgate_row_b", "oxgate_row_c")] + \
                       [("oxgate_sale_yard", sale_yard(ws["oxgate_sale_yard"])), ("oxgate_paddock", paddock(ws["oxgate_paddock"])),
                        ("oxgate_steves", steves(ws["oxgate_steves"]))]:
        bare = "\n".join(lines).rstrip() + "\n"
        staged.append((name, bare, oxgate_painted.dress(name, bare)))
    if BREAK == "moved":                                        # a made fault: the first building of the first block 0.5 m off where it was written
        name, bare, dressed = staged[0]
        at = oxgate_painted.buildings(dressed)[0][3]
        staged[0] = (name, bare, dressed[:at] + re.sub(r"[-\d.]+\)", "0.5)", dressed[at:], count=1))
    bad = []
    for name, bare, dressed in staged:
        a, b = placed(bare), placed(dressed)
        if a != b or any(v > 1 for v in b.values()):
            bad.append("%s: %d buildings lost or moved, %d new or doubled" % (name, sum((a - b).values()), sum((b - a).values()) + sum(v - 1 for v in b.values() if v > 1)))
    if bad:
        print("MAKE_OXGATE: FAIL, nothing written: " + "; ".join(bad) + (" (broken on purpose: %s)" % BREAK if BREAK else ""))
        sys.exit(1)
    for name, _, dressed in staged:
        with open(os.path.join(BLOCKS, name + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
            f.write(dressed)
    print("wrote %s (wears from %s)" % (", ".join("mods/base/blocks/%s.tscn" % n for n, _, _ in staged), "mods/base/districts/farm_town.json"))
    print("MAKE_OXGATE: PASS (%d blocks, every building where it was written)" % len(staged))


if __name__ == "__main__":
    write()
