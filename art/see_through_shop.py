"""The picture that goes with kit_shopfront_wide_painted_glass: the painted shop window (left) and the see-through one
(right) from 3, 10 and 20 m, the same eye and the same light. Writes art/data/see_through_shop.png.

Run with:  python3 art/build.py see_through_shop
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter as op
import oc_painter_main as M

NAMES = ("kit_shopfront_wide_painted", "kit_shopfront_wide_painted_glass")
SIZE, BAND = (760, 520), 40
VIEWS = ((3, (-2.4, 1.7, 3.0), (-3.5, 1.65, 0.0), 58), (10, (0.6, 1.7, 10.0), (-0.9, 2.2, 0.0), 40), (20, (3.0, 1.7, 20.0), (-0.3, 4.6, 0.0), 40))


def caption(text):
    r = op.Sheet(1024, 64, ss=2).place(SIZE[0], BAND, SIZE[0] / 100, BAND / 100, name="caption")
    r.fill("#20262a")
    r.letters(text, r.mw / 2, 0.12, 0.17, "#f0e6cc", thick=0.16, thin=0.12, serif=False)
    return r.px.reshape(BAND, 2, SIZE[0], 2, 3).mean(axis=(1, 3))


def main():
    tmp = os.path.join(M.ROOT, ".test", "see_through.png")
    rows = []
    for far, eye, target, fov in VIEWS:
        cells = []
        for name, what in zip(NAMES, ("PAINTED", "REAL GLASS")):
            M.look([name], eye, target, fov, tmp, size=SIZE, places=[(0.0, -15.0)])
            cells.append(np.concatenate([caption("%s  %d M" % (what, far)), op.read_png(tmp)], axis=0))
        rows.append(np.concatenate([cells[0], np.zeros((cells[0].shape[0], 8, 3), np.float32), cells[1]], axis=1))
    op.write_png(os.path.join(M.ART, "data", "see_through_shop.png"), np.round(np.concatenate(rows, axis=0) * 255).astype(np.uint8))
    print("OC_BUILD see_through_shop: art/data/see_through_shop.png")


if __name__ == "__main__":
    main()
