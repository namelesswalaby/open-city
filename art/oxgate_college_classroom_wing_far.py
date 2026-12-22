"""The far level of the second college's classroom wing (art/oxgate_college_classroom_wing.py): its bar, glass
stair, lecture hall with the falling roof, science end and court as plain masses, painted from the near model
(art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_classroom_wing")
f.box(-14.6, -1.0, -34.6, 33.0, -1.5, 7.5, "buff_brick", top=False)             # the long bar of classrooms
f.box(-15.05, -0.7, -35.0, 33.4, 7.5, 7.86, "concrete", top="roof", under=True)
f.box(-4.6, 5.0, 27.4, 34.0, -1.5, 7.5, "glass", top=False)                     # the glass stair at the street end
f.box(-4.9, 5.3, 27.1, 34.35, 7.5, 8.0, "concrete", top="roof")
f.box(-1.0, 13.0, -33.6, -19.0, -1.5, 8.2, "buff_brick", top="roof")            # the science end
f.mass([(-1.0, 7.3), (13.2, 7.3), (13.2, 26.8), (-1.0, 24.1)], -1.5, 7.0, "buff_brick", top="concrete", tops=[4.7, 7.4, 7.4, 4.7])      # the lecture hall
f.box(-1.0, 1.7, 4.6, 7.3, 0.0, 9.4, "brick_new", top="concrete")               # the lift
f.box(7.1, 10.1, -25.7, -23.6, 7.5, 8.7, "concrete")
f.box(-14.2, -12.8, -32.9, -31.7, 7.8, 10.2, "buff_brick")                      # the old chimney
f.box(-1.0, 12.6, -19.0, 7.3, -1.5, 0.03, "paving")                             # the court
f.box(-1.0, 3.8, 34.3, 34.95, 2.9, 3.06, "concrete", under=True)
f.box(6.5, 12.5, 29.8, 30.7, 0.0, 0.75, "hedge")
f.tree(6.3, -11.0, 1.9, 2.0, 6.2)
f.box(6.2, 6.6, -11.2, -10.8, 0.0, 2.4, "bark", top=False)
f.done("The classroom wing seen from far off: the bar, the glass stair, the lecture hall, the science end and the court.")
