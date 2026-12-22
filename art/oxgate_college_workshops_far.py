"""The far level of the second college's big workshops (art/oxgate_college_workshops.py): plain masses, painted from the near
model (art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_workshops")
ARCH = [(-45.05, 6.1), (-41.8, 7.95), (-38.0, 9.6), (-33.6, 10.8), (-28.2, 11.35), (-22.8, 10.8), (-18.4, 9.6), (-14.6, 7.95), (-11.35, 6.1)]
f.box(-44.65, -11.65, -19.45, 16.65, -1.5, 6.1, "buff_brick", top=False)        # the hangar shed of 1948
for (xa, ya), (xb, yb) in zip(ARCH, ARCH[1:]):
    f.face([(xa, ya, -19.8), (xb, yb, -19.8), (xb, yb, 17.0), (xa, ya, 17.0)], "hangar_roof", facing=(0, 1, 0))
f.face([(x, y, 16.65) for x, y in ARCH], "hangar_roof", facing=(0, 0, 1))
f.face([(x, y, -19.45) for x, y in ARCH], "hangar_roof", facing=(0, 0, -1))
for x, z in ((-30.15, -12.0), (-27.15, 0.0), (-29.15, 11.0)):
    f.box(x - 0.6, x + 0.6, z - 0.6, z + 0.6, 11.1, 12.3, "steel")
f.box(-11.65, 20.0, -16.85, 13.45, -1.5, 7.85, "buff_brick", top="roof")        # the middle shed of 1966 and its lantern
f.box(-7.8, 14.2, -8.76, -2.44, 7.0, 9.7, "steel", top=False)
f.box(-8.1, 14.7, -9.3, -2.1, 9.7, 9.91, "roof", under=True)
f.box(14.4, 16.8, 7.4, 9.3, 7.0, 8.4, "steel")
f.box(-11.7, 5.1, 13.45, 18.6, -1.5, 4.15, "buff_dark", top="roof")
f.box(20.0, 44.65, -14.85, 18.45, -1.5, 9.0, "siding", top=False, tops=[5.75, 5.75, 9.0, 9.0])      # the new shed of 2009
f.face([(19.8, 5.89, -15.3), (45.05, 5.89, -15.3), (45.05, 9.28, 19.2), (19.8, 9.28, 19.2)], "metal_roof", facing=(0, 1, 0))
f.box(12.6, 16.8, -19.8, -17.4, 0.0, 2.3, "steel", top="roof")
f.box(-0.9, 6.0, -19.2, -18.0, 0.0, 1.78, "steel")
f.box(14.6, 18.2, 14.4, 16.4, 0.0, 1.5, "tool_red", top="patch")
f.mass(f.ring(38.35, -16.8, 1.1, 6), 1.2, 6.0, "hangar_roof")
f.box(40.8, 42.4, -17.2, -15.6, 0.0, 1.8, "machine_b")
f.ground(-44.7, 44.7, 13.4, 20.0, 0.03, "asphalt")
f.done("The workshops seen from far off: the hangar shed under its arch, the brick shed with its lantern, the new steel shed.")
