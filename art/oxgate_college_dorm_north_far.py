"""The far level of the second college's north hall of residence (art/oxgate_college_dorm_north.py): plain masses, painted from the near
model (art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_dorm_north")
f.box(-24.4, 5.1, -6.8, 5.6, -1.5, 6.3, "buff_brick", top=False)                # the brick floors, either side of the way through
f.box(9.0, 19.6, -6.8, 5.6, -1.5, 6.3, "buff_brick", top=False)
f.box(-24.4, 19.6, -6.8, 5.6, 6.3, 12.85, "boards", top=False, under=True)
f.ground(5.1, 9.0, -8.0, 5.6, 0.03, "paving")
f.ground(-1.5, 18.9, 5.6, 7.9, 0.03, "paving")
f.gable(-24.9, 19.95, -7.5, 6.4, 12.8, 16.5, "shingle", ends="boards")
f.box(-18.8, -10.0, 5.6, 7.2, -1.5, 12.9, "buff_brick", top=False)              # the red bay and its own gable
f.gable(-19.2, -9.6, 0.5, 7.6, 12.88, 15.9, "shingle", along="z", ends="boards_red")
f.box(19.5, 24.8, -1.6, 7.6, -1.5, 15.65, "boards_red", top=False)              # the glass stair tower
f.gable(19.0, 25.2, -2.2, 8.0, 15.62, 16.8, "shingle", along="z", hip=2.8)
f.box(-18.9, -12.0, -6.7, -3.9, 12.9, 14.53, "white_sash", top="shingle")       # the wide dormer
f.box(12.0, 14.7, -6.7, -4.0, 12.9, 13.6, "boards", top=False)
f.gable(11.7, 15.0, -6.9, -3.8, 13.6, 14.6, "shingle", along="z", ends="boards")
f.box(-3.75, -2.25, 0.05, 1.15, 14.5, 17.0, "buff_brick", top="limestone")
f.box(-0.6, 3.3, 5.6, 7.6, 2.85, 3.15, "white_sash", under=True)                # the porch
for x in (-0.4, 3.1):
    f.box(x - 0.15, x + 0.15, 7.2, 7.5, 0.0, 2.85, "white_sash", top=False)
f.box(-24.2, -19.8, 5.8, 6.7, 0.0, 0.8, "hedge")
f.box(-9.1, -2.5, 5.9, 7.1, 0.0, 0.65, "hedge")
f.box(9.4, 17.8, 5.6, 6.4, 0.0, 0.7, "hedge")
f.tree(-8.6, 7.1, 0.8, 1.6, 4.7, sides=5)
f.done("The north hall of residence seen from far off: brick below, boards above, the way through, the red bay, the glass stair tower and the roofs.")
