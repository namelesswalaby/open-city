"""Main Street's shops, not as deep: the kit's own fronts with a shorter building behind (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_shops_short
Writes mods/base/models/kit_shopfront_<front>_<depth>.glb and its record for each one tools/make_oxgate_main.py asks for
(SHORT). Every kit shop is 30 m deep, so a row of them ends in one straight line at the back, and the two sides of a
street mirror each other. Each kit script takes its depth from one number, WZ, with its front and back measured from it:
this sets that number and builds the same shop again. The front, the door and the rooms at the front do not change.
Zero on the ground at the middle of the shorter lot, the front to +Z.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import make_oxgate_main as M

for model, deep in M.SHORT:
    kit = importlib.import_module(model)
    name = "%s_%d" % (model, deep)
    kit.WZ, kit.N, kit.S = float(deep), -deep / 2.0, deep / 2.0
    make, export, preview = kit.Build, kit.oc.export, kit.oc.preview
    kit.Build = lambda _, name=name, make=make: make(name)
    kit.oc.export = lambda _, parts, name=name, export=export, **k: export(name, parts, **dict(k, notes="As %s, %d m deep in place of 30." % (model, deep)))
    kit.oc.preview = lambda _, *a, name=name, preview=preview, **k: preview(name, *a, **k)      # (or it is saved over the deep shop's)
    try:
        kit.build()
    finally:
        kit.Build, kit.oc.export, kit.oc.preview = make, export, preview
