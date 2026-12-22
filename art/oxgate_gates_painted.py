"""Oxgate's wide yard gate between two houses, painted: new, old and derelict.

Run with:  python3 art/build.py oxgate_gates_painted
Writes oxgate_gate_<wear>_painted, today's shape and solid (art/oxgate.py): brick piers 4.6 m apart, two plank leaves
standing open into the yard. New: fresh green paint. Old: faded, a plank gone, moss. Derelict: one
leaf hangs askew, the other lies in the yard, weeds. Every way through stays open.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import oc_shape as sh
import oc_trade as ot
import oc_wear as ow
import oc_yard as yd

GATE_W, PIER, GATE_H = 4.6, 0.6, 1.8
LEAF, PX = GATE_W / 2 - 0.05, GATE_W / 2 + PIER / 2
HANG = ((-GATE_W / 2 + 0.1, 1.9, -0.1), (-GATE_W / 2 + 0.6, 0.3, -LEAF + 0.2))
DOWN = (0.9, 0.04, -2.6)


def paint(s, st):
    p, wear = {}, st["wear"]
    old, gone = wear != "new", wear == "derelict"
    p["brick"] = r = ot.block(s, "pier", 0.6, 2.6, 130)
    r.blocks(ow.grime("#8f4e38", wear), 0.24, 0.085, 0.012, "#b4a690", vary=0.1, tints=("#7a3c2c", "#a05c3e"), chance=0.3, lip=0.06)
    r.mottle(0.3, 0.6, 0.16)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.55), "#4a3a2a", 0.75)
    if old:
        for y in (0.2, 0.34):
            r.fill("#5f7038", r.box(0, 0, 0.6, y) * r.noise(0.07, 0.06) ** 2, 0.9)
        r.drip(0.42, 2.55, 0.9, 0.08, "#3a3428", 0.55)
    if gone:
        for x, y in ((0.14, 1.6), (0.4, 0.7), (0.3, 2.2)):
            r.fill("#3a2620", r.box(x - 0.11, y - 0.04, x + 0.11, y + 0.04))
    p["stone"] = r = yd.plain(s, "cap", "#a29c8e", 0.25, metres=(0.72, 0.2))
    if old:
        r.fill("#66744a", r.noise(0.1, 0.06) ** 2, 0.8)
    p["leaf"] = r = yd.planks(s, "leaf", ow.paint("#3a6b4a", wear), 0.205, LEAF, GATE_H, 100, up=True)
    for y in (0.25, 0.9, 1.55):
        r.shade(r.box(0, y - 0.09, LEAF, y - 0.06), "#0c140e", 0.55)
        r.fill(ow.mix("#4a6a50", "#7a6448", {"new": 0.0, "old": 0.5, "derelict": 0.85}[wear]), r.box(0, y - 0.06, LEAF, y + 0.06))
        r.fill("#222624", r.box(0, y - 0.025, 0.34, y + 0.025))                   # the strap hinges
    r.fill("#5a4a36", r.line(0.12, 0.25, LEAF - 0.12, 1.55, 0.1), 0.9)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.4), "#3a2c1c", 0.65)
    if old:
        r.fill("#7a6a52", r.noise(0.04, 0.4) ** 3, 0.8 if gone else 0.55)
    if wear == "old":
        r.fill("#14100c", r.box(1.03, 0.78, 1.22, 1.35))                          # a plank gone
        r.fill("#3a2c20", r.box(1.02, 0.78, 1.04, 1.35))
    p["weeds"] = r = ot.block(s, "weeds", 1.0, 0.5, 96)
    r.fill("#56703a")
    r.mottle(0.2, 0.2, 0.3)
    for k in range(34):
        x = float(r.rng.uniform(0.0, 1.0))
        r.fill(("#7d9048", "#3c5228", "#a89a5c")[k % 3], r.line(x, 0.0, x + float(r.rng.uniform(-0.15, 0.15)),
                                                                float(r.rng.uniform(0.2, 0.5)), 0.02))
    return p


def model(t, p, st, far):
    wear = st["wear"]
    for sx in (-1, 1):
        t.box((sx * PX, 1.3, 0), (PIER, 2.6, PIER), p["brick"], sides="SNEW")
        t.box((sx * PX, 2.66, 0), (PIER + 0.12, 0.12, PIER + 0.12), p["stone"], sides="SNEWU")
    leaf = p["leaf"]
    if wear == "derelict":
        (x0, y0, z0), (x1, y1, z1) = HANG
        yd.quad(t, leaf, [(x0, y0 - 0.55, z0), (x1, y1 - 0.3, z1), (x1, y1 + 0.55, z1), (x0, y0 + 0.4, z0)], both=True)
        x, y, z = DOWN
        yd.quad(t, leaf, [(x - LEAF / 2, 0.07, z + GATE_H / 2), (x + LEAF / 2, 0.07, z + GATE_H / 2),
                          (x + LEAF / 2, 0.07, z - GATE_H / 2), (x - LEAF / 2, 0.07, z - GATE_H / 2)])
        for x, z, w, h in ((-1.5, -0.3, 0.9, 0.42), (1.6, 0.4, 1.0, 0.5), (0.2, -1.2, 0.7, 0.34), (2.3, 0.35, 0.6, 0.3)):
            for dx, dz in ((w / 2, w / 6), (-w / 6, w / 2)):
                yd.quad(t, p["weeds"], [(x - dx, 0.0, z - dz), (x + dx, 0.0, z + dz), (x + dx * 0.8, h, z + dz * 0.8),
                                        (x - dx * 0.8, h, z - dz * 0.8)], both=True)
        return
    for sx in (-1, 1):
        x = sx * (GATE_W / 2 - 0.05)
        yd.quad(t, leaf, [(x, 0.2, -0.05), (x, 0.2, -LEAF - 0.05), (x, 2.0, -LEAF - 0.05), (x, 2.0, -0.05)], both=True)


def extra(wear):
    def build(b):
        m = b.first
        if wear == "derelict":
            b.beam(HANG[0], HANG[1], 0.06, 1.0, m, solid=True)
            b.box(DOWN, (LEAF, 0.06, GATE_H), m, solid=True)
        else:
            for sx in (-1, 1):
                b.box((sx * (GATE_W / 2 - 0.05), 0.2 + GATE_H / 2, -LEAF / 2 - 0.05), (0.05, GATE_H, LEAF), m, solid=True)
    return build


NOTES = {"new": "new: fresh paint, two leaves standing open", "old": "old: faded, a plank gone, moss",
         "derelict": "derelict: one leaf askew, one down in the yard, weeds"}
for wear in ow.WEARS:
    name = "oxgate_gate_%s_painted" % wear
    piers = [(sx * PX - PIER / 2, sx * PX + PIER / 2, 0.0, 2.6, -PIER / 2, PIER / 2) for sx in (-1, 1)]
    sys.modules["oxgate_gate_" + wear] = sh.own_solid(name, piers, extra(wear))
    made = os.path.join(HERE, name + ".py")                                        # only its name is read
    ot.build(made, "oxgate_gate_" + wear, {"": dict(seed=700 + len(wear), wear=wear)}, paint, model,
             "Oxgate's yard gate, painted, brick piers 4.6 m apart, %s." % NOTES[wear])
    yd.no_far(made)
