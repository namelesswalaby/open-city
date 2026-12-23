"""Main Street's shop front kit, painted: `kit_shopfront_wide_b_20`, the tiled front of 1911 on a lot 20 m deep, for any trade.

The same building as kit_shopfront_wide_b_25_painted.py, whose painting and shape these are, by an owner with other taste:
sea-green glaze, black window frames, a checked floor. Its flaw: tiles have come off a pier over the shop, down to the brick.

Run with:  python3 art/build.py kit_shopfront_wide_b_20_painted
Writes kit_shopfront_wide_b_20_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
image, its guide and layout, and pictures. To repaint it by hand: art/hand/README.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
from kit_shopfront_wide_b_25_painted import make

TWENTY = dict(
    deep=20, trim="#2b3238", lit="#8b979c", dark="#101417", door="#7a3a26", tiles=("#f0e4c8", "#fdf4da", "#b7a27c"), glaze=(0.83, 0.94, 0.93), wall="#8f6350",
    look={"tile": "#37444a", "tile2": "#c9d6c4", "tiles": ("#425157", "#2f3a40"), "grout": "#aab4ac", "prism": ("#8fb0a4", "#b9cfb8", "#7d9c98", "#d2cfa0"),
          "scene": {"shade": "#8a4a2c", "wall": "#45403a", "glow": "#94743f", "cloth": "#7a4038"}},
    scenes=("shelves", "drape"), bays=((1, 0), (0, 0), (0, 1), (0, 1), (1, 1), (0, 0)), first="home", room=("#c3cdb8", "#46525a"),
    flaw="missing", sign=("#1f262b", "#c9d6c4"))

if __name__ == "__main__":
    make(TWENTY)
