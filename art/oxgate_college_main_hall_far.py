"""The far level of the second college's main hall (art/oxgate_college_main_hall.py): plain masses, painted from the near
model (art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_main_hall")
f.box(-38.55, 26.0, -9.05, 10.05, -1.5, 13.5, "buff_brick", top="roof")         # the main hall
f.box(-36.0, -15.0, -13.4, -9.05, -1.5, 6.14, "buff_brick", top="roof")
f.box(25.9, 39.65, -6.2, 8.0, -1.5, 12.1, "buff_dark", top=False)               # the wing of the sixties
f.box(26.0, 40.0, -7.1, 8.8, 12.1, 12.45, "concrete", under=True)
f.box(-13.4, -5.2, 4.2, 11.6, -1.5, 18.9, "buff_brick", top=False)              # the clock tower and its copper roof
f.box(-13.75, -4.95, 4.0, 11.85, 18.9, 19.2, "limestone", top="roof")
f.frustum(f.rect(-12.3, -6.4, 5.1, 10.7), f.rect(-10.7, -8.6, 7.3, 8.5), 19.0, 20.6, "copper", top="copper")
f.box(-9.5, -9.35, 7.8, 7.95, 20.6, 25.1, "iron", top=False)
f.box(13.0, 15.1, -10.4, -8.9, -1.5, 17.77, "buff_dark", top="limestone")       # the boiler's chimney
f.gable(9.4, 16.6, -0.4, 2.4, 12.8, 13.66, "glass")
f.box(-31.7, -28.4, -3.2, -0.8, 12.5, 13.9, "concrete")
f.box(31.0, 35.2, -1.4, 1.6, 12.4, 14.05, "bronze")
f.box(-12.6, -6.2, 11.6, 13.1, -0.5, 0.6, "concrete")
f.box(-6.2, 1.9, 11.4, 13.0, -0.5, 0.35, "concrete")
f.box(26.5, 30.7, 8.0, 9.7, 3.26, 3.46, "concrete", under=True)
f.box(26.6, 30.4, 8.0, 10.2, -0.5, 0.6, "concrete")
f.box(15.9, 19.9, -10.7, -9.05, -0.5, 0.6, "concrete")
f.ground(-16.4, 6.4, 11.5, 15.0, 0.03, "concrete")
for x0, x1, h in ((-37.1, -24.5, 0.7), (-22.1, -16.1, 1.0), (-4.7, 1.9, 0.9), (5.5, 22.6, 0.8)):
    f.box(x0, x1, 10.3, 11.3, 0.0, h, "hedge")
f.done("The main hall seen from far off: three floors of buff brick, the clock tower with its copper roof, the chimney and the wing of the sixties.")
