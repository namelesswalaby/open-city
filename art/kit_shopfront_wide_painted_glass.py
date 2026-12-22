"""`kit_shopfront_wide_painted` with shop windows you can see through (walaby, 2026-12-22: "how much does it cost to make
the glass parts of the window transparent so we can actually see inside"). A trial: the painted one stays as it is.

Everything but the shop windows is the same shape from the same script (art/kit_shopfront_wide_painted.py, glass=True). The
painted window comes out; the foot, the small panes over it, the posts and the bar stay painted and solid. Then:
    glass             four thin panes, one mesh, one surface, material "glass_clear": a small see-through picture of the
                      reflections and the dirt (alpha 0.12 to 0.32), art/data/kit_shopfront_wide_painted_glass_pane.png
    pane_left, pane_right, pane_door_left, pane_door_right
                      an empty at each pane's middle, its scale the pane's width and height, facing out: to find and break it
    inside            the room, run on to the glass: a sill with a few boxes on it, lamps on the ceiling, a full back wall
Upstairs stays painted, and so does the whole _far version, so past the switch the glass costs nothing.
While this near model is drawn its `inside` must be drawn too, or the street looks into an empty shell.

Run with:  python3 art/build.py kit_shopfront_wide_painted_glass
Then the picture beside the painted one:  python3 art/build.py see_through_shop
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import kit_shopfront_wide as old
import kit_shopfront_wide_painted as W
import oc_painter as op
import oc_painter_main as M

NAME = "kit_shopfront_wide_painted_glass"
PANE = (3.60, 2.13)


def build():
    data = os.path.join(M.ART, "data")
    png = os.path.join(data, NAME + "_sheet.png")
    p, sheet = W.paint(glass=True)
    sheet.save(png)
    pane = M.glass_picture(os.path.join(data, NAME + "_pane.png"), (256, 128), *PANE, seed=1903)
    tint = M.wall_factor(p, ("front", "brick"), W.WALL)
    M.clean()
    old.WZ, old.N, old.S = 30.0, -15.0, 15.0
    solid = op.borrow_solid(old, NAME)
    k = W.shape(sheet, p, NAME, 30, 0, glass=True)
    k.bake()
    k.make(NAME, png, tints={"wall": tint}, part="outside")
    k.make("inside", png, part="inside")
    M.glass_make(k, pane, PANE[0])
    solid.name = "solid-colonly"
    op.export_painted(NAME, M.ROOT, "Main Street kit, painted: the buff three-storey front of 1903 with see-through shop windows. `glass` is one surface, "
                      "`glass_clear`; `inside` must be shown whenever this model is. Same solid as %s." % W.BASE)
    print("OC_BUILD   outside %d, inside %d, glass %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner), 2 * len(k.panes)))
    p, sheet = W.paint()                                     # far away the windows are the painted ones
    k = W.shape(sheet, p, NAME, 30, 0)
    k.bake()
    M.far_shop(copy.copy(k), NAME + "_far", W.HIGH, 12.54, M.wall_factor(p, ("front", "brick"), W.WALL), "Far version of %s, its windows painted." % NAME, **W.FAR)


if __name__ == "__main__":
    build()
    M.pictures(NAME, 30, 13.2, 12.0, ("front", "in", -0.75))
