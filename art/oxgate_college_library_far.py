"""The far level of the second college's library and students' hall (art/oxgate_college_library.py): plain masses, painted from the near
model (art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_library")
f.box(-30.0, 8.05, -16.45, 15.6, 3.8, 9.6, "concrete", top="roof", under=True)  # the reading floor, out over its columns
f.box(-27.8, 8.05, -13.6, 11.0, -1.6, 3.8, "buff_brick", top=False)
for x in (-28.9, -14.2, -7.2, -1.0, 5.6):
    f.box(x - 0.2, x + 0.2, 13.9, 15.1, -1.6, 3.8, "concrete", top=False)
for x in (-27.0, -19.4, -12.6, -3.0, 4.8):
    f.box(x - 0.2, x + 0.2, -16.0, -15.0, -1.6, 3.8, "concrete", top=False)
for z in (-6.4, 3.4):
    f.box(-29.8, -28.9, z - 0.2, z + 0.2, -1.6, 3.8, "concrete", top=False)
f.box(-22.0, -17.4, 10.6, 17.05, -1.6, 12.15, "buff_brick", top="concrete")     # the stair tower
f.frustum(f.rect(-7.9, -1.1, -4.0, 3.0), (-3.45, -0.5), 9.4, 11.4, "glass")
f.box(-24.9, -20.1, -10.8, -7.4, 8.8, 10.6, "concrete_wet")
f.box(1.5, 3.3, 7.9, 9.7, 8.8, 9.9, "bronze")
f.mass([(8.05, -13.4), (29.6, -13.4), (29.6, -3.4), (29.6, 13.6), (8.05, 13.6), (8.05, -3.4)], -1.6, 9.5, "buff_brick", top=False,
       tops=[7.4, 7.4, 9.4, 4.3, 4.3, 9.4])                                     # the students' hall
f.face([(8.05, 4.0, 15.0), (30.0, 4.0, 15.0), (30.0, 9.5, -3.4), (8.05, 9.5, -3.4)], "metal_roof", facing=(0, 1, 0))
f.face([(8.05, 7.35, -14.1), (30.0, 7.35, -14.1), (30.0, 9.5, -3.4), (8.05, 9.5, -3.4)], "metal_roof", facing=(0, 1, 0))
f.ground(-17.4, 30.0, 11.0, 16.8, 0.03, "paving")
f.box(8.6, 12.2, 15.3, 16.5, 0.0, 0.8, "hedge")
f.done("The library and the students' hall seen from far off: the concrete reading floor on its columns, the brick stair tower, the green roof.")
