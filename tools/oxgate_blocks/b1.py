"""Main Street, Oxgate, block 1: Eleventh to Twelfth. Shops both sides; behind them five houses of four flats (north) and an apartment building (south)."""
MID = -6600
DEEP = {1519: 25, 1551: 20, 1569: 25, 1510: 25, 1542: 20, 1550: 25, 1562: 20, 1580: 25}
TREES = {"n": (-24, -4, 5, 34), "s": (-13, 14, 22)}
PAVED = (1542, 1550)
N = {"homes": [("Home1", "kit_victorian_brick", -32.5, 29.6), ("Home2", "kit_victorian_frame", -17.6, 27.4), ("Home3", "kit_victorian_brick", 0.6, 29.9), ("Home4", "kit_victorian_frame", 14.2, 28.2), ("Home5", "kit_victorian_brick", 32.2, 25.8)],
     "bays_z": 1.95,                                            # straight off the alley
     "yards": [("kit_alley_garage_2", 3.7, -13.0, "out"), ("kit_backyard_a", -33.0, 13.4, "out"), ("kit_shed", -12.5, 9.0, "in"), ("kit_raised_bed", -20.5, 11.0, "out"), ("kit_raised_bed", -17.4, 12.2, "out"),
               ("kit_backyard_wide_a", 12.0, 12.6, "out"), ("kit_alley_garage_1", 34.6, 9.6, "in")],
     "back_trees": [(-24.8, 15.0, 9.5), (6.9, 9.6, 6.0), (23.0, 22.5, 10.5), (22.0, 11.5, 5.0), (-8.4, 34.0, 8.0)], "street_trees": (7.4, 3.6, 5.6, 6.6),
     "kerb_cars": [(0, 1, .2), (1, 4, -.3), (4, 2, .1), (6, 3, -.2)], "lot_cars": (0, 2, 3, 9, 12, 20), "yard_cars": [(21.6, -10.2, "out", 1), (25.0, -9.9, "in", 5)]}
S = {"homes": [("Flats", "kit_garden_flats", 0.0, 27.0)],
     "bays_z": 14.7,                                            # in a lot of their own
     "yards": [("kit_shed", -5.3, -15.6, "out"), ("kit_alley_garage_1", 17.0, -13.2, "out"), ("kit_bike_rack", -37.0, 19.4, "out")],
     "back_trees": [(6.0, -10.6, 6.5), (38.0, 9.0, 8.5), (-38.2, 9.5, 5.0), (12.0, 36.6, 7.0)], "street_trees": (5.0, 7.8, 4.2),
     "kerb_cars": [(1, 0, .3), (4, 5, -.1), (5, 3, .25)], "lot_cars": (1, 5, 6, 7, 14, 17, 21), "yard_cars": [(-36.6, -10.4, "in", 4), (-30.6, -10.0, "out", 3), (35.4, -10.1, "in", 2)]}
# The end walls: shop number -> ([windows: (metres back from the front, height of the middle, width, height)], (words, metres back, height, how wide)).
END = {1577: ([(4.0, 6.2, 1.2, 1.9), (8.0, 6.2, 1.2, 1.9), (17.0, 6.2, 1.2, 1.9), (24.5, 6.2, 1.2, 1.9), (4.0, 9.6, 1.2, 1.7), (8.0, 9.6, 1.2, 1.7), (24.5, 9.6, 1.2, 1.7)], ("PLAZA ANNEX", 15.4, 9.7, 11.0)),
       1580: ([(5.2, 6.4, 1.0, 1.9), (12.5, 6.4, 1.0, 1.9), (15.0, 6.4, 1.0, 1.9)], ("TANNING", 6.4, 3.0, 6.4)),
       1510: ([(3.5, 9.6, 1.2, 1.7), (19.0, 9.6, 1.2, 1.7), (21.6, 6.2, 1.2, 1.9)], ("FUTONS", 10.6, 7.2, 11.5)),
       1511: ([(6.0, 5.9, 1.0, 1.7), (9.0, 5.9, 1.0, 1.7), (20.5, 5.9, 1.0, 1.7), (24.0, 2.6, 1.6, 0.8)], None)}
