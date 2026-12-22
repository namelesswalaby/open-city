"""The painted florist and uniform shop: today's `kit_florist_uniforms` (30 x 22 m, two tenants) drawn the painted way.
One side sells stems and takes wedding orders, the other scrubs and work shirts: buckets and mannequins in the glass,
cards taped up, crates and bins out back. Both sign bands are blank. Same rooms, doors and solid shape.

Run with:  python3 art/build.py kit_florist_uniforms_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, heads, hung, oval, panel, repaint, shelf, words

BLOOMS = ("#b53f3c", "#d9a536", "#8a689e", "#e8d8d0")
CLOTH = ("#2c425c", "#b5a07a", "#ebeee8", "#3a7a78")


def front(sp):
    for k, x in enumerate((-11.75, -3.25)):                              # buckets in the florist's glass
        for i in range(6):
            a = x - 2.1 + i * 0.82
            panel(sp, a - 0.22, 0.62, a + 0.22, 1.02, "#7a8288")
            oval(sp, a, 1.18, 0.30, 0.26, "#3e6b3a")
            for j in range(5):
                oval(sp, a - 0.18 + j * 0.09, 1.22 + 0.13 * (j % 2), 0.08, 0.08, BLOOMS[(i + j + k) % 4])
    for k, x in enumerate((3.25, 11.75)):                                 # shirts on forms next door
        for i in range(4):
            a, col = x - 1.8 + i * 1.2, CLOTH[(i + k) % 4]
            panel(sp, a - 0.04, 0.6, a + 0.04, 1.1, "#8a929a", False)
            panel(sp, a - 0.30, 1.05, a + 0.30, 2.0, col)
            panel(sp, a - 0.46, 1.55, a - 0.30, 2.0, col, False)
            panel(sp, a + 0.30, 1.55, a + 0.46, 2.0, col, False)
            oval(sp, a, 2.18, 0.15, 0.17, "#d8d0c0")
            panel(sp, a - 0.02, 1.15, a + 0.02, 1.95, "#1d2226", False)
    words(sp, -11.75, 2.55, "FRESH CUT", 0.32, "#f3ecd6")
    words(sp, -3.25, 2.55, "WEDDINGS", 0.32, "#f3ecd6")
    words(sp, 3.25, 2.55, "WORK SHIRTS", 0.30, "#f3ecd6")
    words(sp, 11.75, 2.55, "SCRUBS", 0.32, "#f3ecd6")
    card(sp, -10.2, 1.75, "WE DELIVER", size=0.17)
    card(sp, 4.6, 1.75, "NAMES SEWN ON", "#e8d870", size=0.17)


def facade(sp):
    words(sp, -7.50, 3.30, "OPEN", 0.2, "#f3ecd6", "#4a735c")
    words(sp, 7.50, 3.30, "OPEN", 0.2, "#f3ecd6", "#2c425c")


def back(sp):
    bins(sp, -13.4, 0.06, 3)
    crates(sp, -5.6, 0.06, 4, "#7a5a34")
    crates(sp, -4.8, 0.06, 2, "#4a735c")
    bins(sp, 10.2, 0.06, 2)
    words(sp, -7.50, 2.55, "FLOWERS ONLY", 0.2, "#f3ecd6", "#4a735c")
    words(sp, 7.50, 2.55, "PACKAGES", 0.2, "#f3ecd6", "#2c425c")


def partition_florist(sp):
    words(sp, -5.8, 2.6, "ORDER EARLY", 0.28, "#4a735c", "#f3ecd6")
    for z in (2.0, 5.0):
        shelf(sp, z - 1.0, z + 1.0, 1.7, BLOOMS, 0.35, 0.25)
    words(sp, 8.0, 2.4, "NO REFUNDS ON LILIES", 0.16, "#8c2f26", "#f3ecd6")


def partition_uniform(sp):
    words(sp, -5.8, 2.6, "FITTINGS AT BACK", 0.24, "#2c425c", "#f3ecd6")
    for z in (2.0, 5.0, -2.0):
        for y in (1.2, 1.75):
            shelf(sp, z - 1.1, z + 1.1, y, CLOTH, 0.28, 0.42)


def bench(sp):
    for x, z, c in ((-5.6, -5.6, "#3e6b3a"), (-4.9, -5.5, "#b53f3c"), (-2.2, -5.7, "#f3ecd6"), (-1.8, -5.4, "#d9a536")):
        panel(sp, x - 0.25, z - 0.2, x + 0.25, z + 0.2, c)


def till(sp):
    for x, c in ((2.0, "#2c425c"), (3.1, "#ebeee8"), (5.2, "#b5a07a")):
        panel(sp, x - 0.3, -7.05, x + 0.3, -6.55, c)


repaint(__file__, "kit_florist_uniforms", 8711, "The painted florist and uniform shop. Both sign bands are blank.",
        rooms=((-14.72, 14.72, 0.0, 4.0, -10.72, 10.07),), sheet=1536, model=("sign_panel",),
        flat=("foliage", "flower_red", "flower_gold", "flower_lilac", "chrome"),
        kinds=dict(tile_florist="tile", tile_uniform="tile", wood="boards"),
        colours=dict(blooms="#3e6b3a"),
        skin=dict(blooms=heads(BLOOMS), navy=hung(("#2c425c", "#37547a", "#23344a")), khaki=hung(("#b5a07a", "#9a8660", "#c8b690")),
                  white_coat=hung(("#ebeee8", "#d5dcd8", "#c4d4d0")), wood=lambda r, c: (r.fill(c), heads(BLOOMS)(r.cut(0.05, r.mh * 0.45, r.mw - 0.05, r.mh - 0.02, "buckets"), c)) if r.mw > 1.0 else r.fill(c)),
        add=tuple(((x, 1.06, z), (2.2, 0.34, 0.6), "blooms") for x, z in ((-11.75, 8.55), (-3.25, 8.55), (-11.2, 3.2), (-3.6, 3.2))),
        extra=(("S", 10.235, front), ("S", 10.35, facade), ("N", -11.0, back), ("W", -0.11, partition_florist),
               ("E", 0.11, partition_uniform), ("U", 1.08, bench), ("U", 1.08, till)))
