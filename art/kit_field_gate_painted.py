"""The field gate, painted: two timber posts, a five-bar galvanized tube gate chained shut, and the gravel apron.

Run with:  python3 art/build.py kit_field_gate_painted
Today's size, parts and solid (art/kit_field_gate.py): `gate` turns on its hinge post and carries `gate-colonly`, so this
one is built here and not by oc_trade.build. Under 120 triangles, so no far copy. The bottom bar is bent where a truck
met it and the chain has worn the latch post.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd
import importlib

import oc_build as oc
import oc_painter as op

HINGE = (-2.45, 0.80, 0.0)


def paint(s, st):
    p = {}
    p["post"] = r = ot.block(s, "gatepost", 0.22, 1.65, 140)
    r.fill("#66503a")
    r.mottle(0.1, 0.5, 0.2)
    for k in range(26):
        x, y = float(r.rng.uniform(0.01, 0.21)), float(r.rng.uniform(0.05, 1.4))
        r.shade(r.line(x, y, x + 0.006, y + float(r.rng.uniform(0.1, 0.3)), 0.012), "#2c2014", 0.6)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.4), "#2c2418", 0.6)
    r.fill("#56703a", r.oval(0.06, 0.12, 0.06, 0.1, 0.9), 0.55)
    for y in (0.36, 1.24):
        r.fill("#2d3136", r.box(0, y - 0.035, 0.22, y + 0.035))                      # the hinge straps
        r.drip(0.11, y - 0.03, 0.2, 0.05, "#6a3414", 0.6)
    p["cap"] = yd.plain(s, "post cap", "#4a3826", 0.3, metres=(0.24, 0.24))
    p["tube"] = r = ot.block(s, "galvanized tube", 4.9, 0.05, 100, wide=490)
    r.fill("#a2a9ae")
    r.mottle(0.3, 0.05, 0.22)
    r.light(r.box(0, 0.028, 4.9, 0.042), alpha=0.45)
    for k in range(18):
        r.fill("#8a5228", r.oval(float(r.rng.uniform(0, 4.9)), 0.02, 0.05, 0.02, 0.8), 0.75)
    p["chain"] = r = ot.block(s, "chain and padlock", 0.3, 0.26, 220)
    r.fill("#2d3136")
    for k in range(6):
        r.light(r.oval(0.025 + k * 0.05, 0.215, 0.02, 0.012), alpha=0.45)
    r.fill("#c9a03c", r.box(0.09, 0.03, 0.21, 0.15))
    r.raised(0.09, 0.03, 0.21, 0.15, 0.012)
    r.fill("#2d2210", r.oval(0.15, 0.08, 0.012, 0.022))
    p["gravel"] = r = ot.block(s, "gravel apron", 5.6, 2.7, 70, wide=392)
    r.fill("#989386")
    r.mottle(0.8, 0.6, 0.16)
    for k in range(600):
        x, y = float(r.rng.uniform(0, 5.6)), float(r.rng.uniform(0, 2.7))
        r.fill(("#cac4b4", "#6c675a", "#827a68")[k % 3], r.oval(x, y, 0.026, 0.018), 0.85)
    for x in (1.9, 3.7):
        r.shade(r.box(x - 0.24, 0, x + 0.24, 2.7, 0.18), "#4a3c28", 0.45)            # tractor ruts
    r.fill("#56703a", r.box(2.6, 0, 3.0, 2.7, 0.2), 0.6)                             # grass up the middle
    for x in (0.0, 5.45):
        r.fill("#6c7048", r.box(x, 0, x + 0.15, 2.7, 0.08), 0.7)
    return p


def model(t, p):
    for x in (-2.56, 2.56):
        t.box((x, 0.845, 0.0), (0.22, 1.69, 0.22), p["post"], sides="SNEWU", per={"U": p["cap"]})
    yd.ground(t, p["gravel"], -2.8, 2.8, -0.25, 2.8, 0.03)


def gate(t, p):
    def bar(a, b, w):
        yd.beam(t, p["tube"], a, b, w)
    for y in (0.52, 0.80, 1.08, 1.38):
        bar((-2.45, y, 0.0), (2.45, y, 0.0), 0.048)
    bar((-2.45, 0.24, 0.0), (0.6, 0.24, 0.0), 0.048)                                 # bent where a truck met it
    bar((0.6, 0.24, 0.0), (2.45, 0.24, 0.0), 0.048)
    for x in (-2.425, 2.425):
        bar((x, 0.22, 0.0), (x, 1.40, 0.0), 0.05)
    for x in (-0.82, 0.82):
        yd.quad(t, p["tube"], [(x - 0.025, 0.22, 0.026), (x + 0.025, 0.22, 0.026), (x + 0.025, 1.4, 0.026), (x - 0.025, 1.4, 0.026)],
                [(0, 0), (0, 0.05), (1.18, 0.05), (1.18, 0)], both=True)
    bar((-2.40, 0.26, 0.0), (0.80, 1.36, 0.0), 0.045)
    yd.quad(t, p["chain"], [(2.36, 0.72, 0.14), (2.66, 0.72, 0.14), (2.66, 0.98, 0.14), (2.36, 0.98, 0.14)], both=True)


def borrow(name):
    """Today's gate script, run as far as its export: keep its two solid parts."""
    import bpy

    class Done(Exception):
        pass
    kept = {}

    def catch(_name, parts, **_):
        kept["parts"] = parts
        raise Done
    was, oc.export = oc.export, catch
    try:
        importlib.import_module("kit_field_gate").build()
    except Done:
        pass
    finally:
        oc.export = was
    seen, solid, old_gate, gate_col = kept["parts"]
    for part in kept["parts"]:
        part.finish()
    for o in (solid.obj, gate_col.obj):
        o.data.materials.clear()
    gate_col.obj.parent = None
    for part in (seen, old_gate):
        bpy.data.objects.remove(part.obj)
    return solid.obj, gate_col.obj


def build():
    import bpy
    import mathutils
    here = os.path.dirname(os.path.abspath(__file__))
    name = "kit_field_gate_painted"
    png = os.path.join(here, "data", name + "_sheet.png")
    oc.reset()
    solid, gate_col = borrow(name)
    s = op.Sheet(ot.WIDE, 4096, ss=2, seed=661)
    p = paint(s, {})
    ot.pack(s)
    s.save(png)
    t = ot.T(s, False)
    model(t, p)
    seen = t.k.make(name, png)
    g = ot.T(s, False)
    model_gate = gate
    model_gate(g, p)
    leaf = g.k.make("gate", png)
    at = mathutils.Vector((HINGE[0], -HINGE[2], HINGE[1]))
    leaf.data.transform(mathutils.Matrix.Translation(-at))
    leaf.location = at
    leaf.parent = seen
    solid.name = "solid-colonly"
    gate_col.name = "gate-colonly"
    gate_col.parent = leaf
    op.export_painted(name, os.path.dirname(here), "The field gate: two timber posts, a five-bar galvanized tube gate chained "
                      "shut (`gate`, turning on its hinge post, with `gate-colonly`) and a gravel apron (+Z to road). One "
                      "role, `painted`. Same solid shape as kit_field_gate.")


if __name__ == "__main__":
    build()
