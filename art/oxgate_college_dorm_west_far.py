"""The far level of the second college's west hall of residence (art/oxgate_college_dorm_west.py): plain masses, painted from the near
model (art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_dorm_west")
f.box(-7.7, 6.4, -26.6, 14.4, -1.5, 3.0, "buff_brick", top=False)
f.box(-7.7, 6.4, 14.4, 29.6, -1.5, 0.02, "concrete", top="paving")              # the open arcade at the street end
f.box(-6.5, 5.4, 14.4, 28.0, 0.0, 3.0, "aluminium", top=False)
f.box(-7.8, 6.5, -26.7, 29.7, 3.0, 12.9, "buff_brick", top="roof", under=True)
for z in (18.6, 23.0, 29.4):
    f.box(-7.7, -7.3, z - 0.2, z + 0.2, 0.0, 3.0, "concrete", top=False)
    f.box(6.0, 6.4, z - 0.2, z + 0.2, 0.0, 3.0, "concrete", top=False)
f.box(0.1, 7.7, 4.5, 8.1, -1.5, 14.8, "buff_dark", top="concrete")              # the stair tower
f.box(-5.0, -1.8, -14.2, -9.8, 12.3, 14.2, "buff_dark", top="concrete")
f.mass(f.ring(3.4, -20.0, 0.9, 6), 12.3, 14.2, "aluminium")                     # the water tank
f.box(6.4, 7.9, 8.4, 13.5, 2.7, 2.9, "concrete", under=True)
f.box(6.9, 7.65, -21.0, 0.0, 0.0, 0.83, "hedge")
for y in (3.2, 6.2, 9.2):                                                       # the fire stair: landings, flights, posts
    f.box(-2.0, 0.2, -29.8, -26.7, y - 0.1, y + 0.1, "iron", under=True)
for y in (1.55, 4.7, 7.7):
    f.box(2.1, 3.5, -29.8, -26.7, y - 0.1, y + 0.1, "iron", under=True)
for x in (-1.95, 3.6):
    f.box(x - 0.08, x + 0.08, -29.8, -29.64, -0.7, 9.9, "iron", top=False)
f.box(-3.3, 5.1, -30.0, -26.6, -0.5, 0.03, "paving")
f.done("The west hall of residence seen from far off: four floors over an open arcade, the stair tower, the tank and the fire stair.")
