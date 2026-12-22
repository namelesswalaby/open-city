"""The far level of the college shops on Main (art/oxgate_college_shops.py): plain masses, painted from the near
model (art/lib/oc_far.py says how)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_far import Far

f = Far("oxgate_college_shops")
f.mass([(-26.85, -9.6), (-6.2, -9.6), (-6.2, 10.25), (-22.1, 10.25), (-25.5, 8.9), (-26.85, 5.5)], -1.5, 5.0, "tile_cream", top="roof")     # the bookshop and its round corner
f.box(-22.1, -8.0, 10.25, 10.9, 3.35, 3.58, "tile_cream", under=True)
f.box(-17.15, -16.6, 9.05, 10.8, 3.5, 9.7, "tile_cream")                        # its upright sign
f.box(-11.9, -8.9, 0.5, 3.5, 4.4, 5.4, "chrome", top="glass")
f.box(-21.7, -19.5, -3.8, -2.2, 4.4, 5.6, "steel")
f.box(-6.2, 7.3, -8.8, 8.45, -1.5, 4.93, "buff_brick", top="roof")              # the copy shop
f.box(-5.3, 2.2, 8.45, 10.0, 2.6, 3.0, "canopy", tops=[3.2, 3.2, 2.75, 2.75])
f.box(3.8, 5.4, -4.1, -2.7, 4.3, 5.3, "steel")
f.box(7.3, 22.6, -8.0, 9.4, -1.5, 3.4, "stucco", top=False)                     # the pizza place under its mansard
f.frustum(f.rect(7.3, 23.25, -8.65, 10.25), f.rect(8.5, 21.4, -6.6, 8.5), 3.35, 5.85, "shingle", top="roof")
f.box(14.2, 20.5, 9.4, 10.1, 3.5, 5.35, "red")
f.mass(f.ring(11.0, -4.8, 0.45, 6), 5.8, 8.3, "steel")
f.box(17.7, 19.5, -2.7, -1.3, 5.8, 6.8, "steel")
f.frustum(f.ring(25.6, 1.0, 1.35, 6), (25.6, 1.0), 2.2, 2.7, "red")
f.box(11.5, 17.5, -12.5, -10.1, 0.0, 1.8, "buff_brick")                         # the bins' pen
f.box(23.2, 24.7, -7.4, -2.6, 0.0, 0.75, "hedge")
f.ground(-26.9, 22.6, -12.5, -8.0, 0.03, "asphalt")
f.ground(-26.9, 22.6, 8.4, 12.4, 0.03, "paving")
f.ground(22.6, 27.4, -1.1, 12.4, 0.03, "paving")
f.done("The college shops seen from far off: the bookshop with its round corner, the copy shop and the pizza place under its mansard.")
