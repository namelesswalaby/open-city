"""The painted muffler shop: today's `kit_muffler_shop` (22 x 16 m brick, three drive-in bays and a little waiting room)
drawn the painted way. Somebody bends pipe here: estimates free, a heap of dead mufflers out back, stock stood on end
against the walls and a bench for whoever is waiting.

Same bays, doors, counter, bench, racks, lift posts, floor and solid shape as today's model, which is not changed. The
long sign band over the bays is left blank. It has a far copy. The drawing is art/kit_tire_shop_painted.py's.

Run with:  python3 art/build.py kit_muffler_shop_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
from kit_tire_shop_painted import build

MUFFLER = dict(
    seed=8601, sheet=1024, X=11.0, Z=8.0, parapet=5.75, roof=4.75, ceil=4.52,
    wall="brick", colour="#99533c", accent="#273e57", coping="#dfd8c8", wainscot=None, ware="pipes",
    stripes=((3.79, 0.10, "#d49a2a"), (3.91, 0.22, "#273e57"), (5.41, 0.18, "#273e57")),
    sign=(16.0, 4.295, 1.05),
    bays=(-2.20, 3.10, 8.40), bw=3.80, bh=3.40, post=0.22,
    office=(-11.0, -5.0), officeend="west", px=-5.0, door=(-8.0, 1.50, 2.25), dtop=2.95, brow=(-8.0, 5.40, 3.28),
    windows=((-9.65, 1.35, 0.90, 2.95, "pipes", "OPEN"), (-6.35, 1.35, 0.90, 2.95, "pipes", "BRAKES")),
    endwindows=((4.20, 2.40, 0.90, 2.95, "pipes", "FREE ESTIMATES"), (0.40, 2.40, 0.90, 2.95, "pipes", "")),
    high=((-3.50, 2.60, 2.50, 3.60), (1.00, 2.60, 2.50, 3.60), (4.80, 2.20, 2.50, 3.60)),
    boards=((0.45, 3.00, 1.2, ("PIPES", "BENT", "HERE"), "#f2ead2", "#273e57", 0.24),
            (5.75, 3.00, 1.2, ("FREE", "ESTIMATE"), "#d49a2a", "#1d1f21", 0.22),
            (-4.55, 3.00, 0.8, ("NO", "SMOKING"), "#f2ead2", "#8a2f26", 0.16)),
    stacks=(),
    mural=(-0.6, "MUFFLERS", "IF IT ROARS WE CAN HUSH IT"),
    backdoors=((-8.0, 1.15, 2.15, "#3e464e", False), (3.10, 2.40, 2.60, "#c9ccd0", True)),
    yard=(("scrap", 8.4, 11), ("drums", -1.8, 3), ("scrap", -4.6, 7), ("tires", 9.9, 3)),
    backboard=(-4.4, 3.1, 2.6, ("PARTS", "DELIVERY")), meter=-9.9,
    frontthings=(("hose", 0.45), ("hose", 5.75)),
    shopback=(("NO WELDING|WITHOUT A SCREEN", 0.8), ("hose", 5.4)),
    sidethings=(("pipes", -5.2), ("tires", -1.2), ("pegboard", 2.6), ("drums", 6.2)),
    backthings=(("coffee", -9.6), ("cork", -6.4)),
    endthings=(("machine", -5.5), ("QUIET IS KIND|#a8d0e0", -2.6), ("calendar", 6.6)),
    pdoor=(-1.80, 1.25, 2.20), pwin=(3.20, 3.60, 1.15, 2.75),
    lifts=(-2.20, 3.10), liftz=0.80, lift=(2.30, 3.50, 0.24, 0.30), stowed=(3.98, 3.80),
    shoplamps=(-2.40, 2.60), roomlamps=(3.00,), roomx=-8.0,
    racks=((-2.00, -7.20, "x", 3.40), (8.20, -7.20, "x", 3.40)),
    chest=None, desk=(-8.0, -0.40, 4.00, 0.80), counter="#584839", paynote="TICKETS", seat="#3a536b",
    seats=((-10.50, -9.80, -10.52, -10.38, 2.40, 5.20),),
    unit=(-7.50, -2.50, 1.80, 1.50, 0.60),
)

if __name__ == "__main__":
    build(__file__, "kit_muffler_shop", MUFFLER, "The painted muffler shop. The long sign band is blank.")
