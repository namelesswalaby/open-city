"""Main Street's shops, not as deep: the kit's own fronts with a shorter building behind (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_shops_short
Writes mods/base/models/kit_shopfront_<front>_<depth>.glb and its record for each one tools/make_oxgate_main.py asks for
(SHORT). Every kit shop is 30 m deep, so a row of them ends in one straight line at the back, and the two sides of a
street mirror each other. Each kit script takes its depth from one number, WZ, with its front and back measured from it:
this sets that number and builds the same shop again. The front, the door and the rooms at the front do not change.
A corner shop whose side street is on its other side ("_k") is the same shop the other way round.
Zero on the ground at the middle of the lot, the front to +Z.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import mathutils
import make_oxgate_main as M



def turned(parts):
    """The other way round: every corner's x changed over, and every face turned back out."""
    for p in parts:
        p.finish()
        p.finish = lambda: None                              # (done: the export would do it again)
        p.mesh.transform(mathutils.Matrix.Scale(-1, 4, (1, 0, 0)))
        p.mesh.flip_normals()


for model, deep in M.short():
    flip = model.endswith("_k")
    base = model[:-2] if flip else model
    kit = importlib.import_module(base)
    name = model if deep == M.DEEP else "%s_%d" % (model, deep)
    kit.WZ, kit.N, kit.S = float(deep), -deep / 2.0, deep / 2.0
    make, export, preview = kit.Build, kit.oc.export, kit.oc.preview
    say = "As %s, %s." % (base, "the other way round, its side street on its left" if flip else "%d m deep in place of 30" % deep)

    def out(_, parts, **k):
        if flip:
            turned(parts)
        return export(name, parts, **dict(k, notes=say))
    kit.Build = lambda _: make(name)
    kit.oc.export = out
    kit.oc.preview = lambda _, *a, **k: preview(name, *a, **k)      # (or it is saved over the deep shop's)
    try:
        kit.build()
    finally:
        kit.Build, kit.oc.export, kit.oc.preview = make, export, preview
