"""Main Street, Oxgate, block 9: Mill Street to the railroad. Shops both sides that live off the shift change and the stopped trains, with the grocery's lot and the Mill Street lot behind."""
MID = -7400
DEEP = {727: 25, 751: 25, 726: 20, 744: 20, 738: 20}
TREES = {'n': (-21, -5, 12), 's': (19, 34)}
N = {"streets": False,
     "lane": (-50.0, 34.0),
     "lot_half": [(0, 3, 4, 0), (0, 4, 2, 1), (0, 9, 3, 1), (0, 16, 5, 0), (1, 2, 2, 1), (1, 11, 2, 0), (1, 12, 0, 0), (1, 14, 4, 1), (1, 15, 0, 1), (1, 18, 2, 0), (2, 5, 0, 0), (2, 7, 0, 1), (2, 11, 2, 0), (2, 18, 3, 1), (2, 19, 5, 1), (2, 22, 1, 0), (3, 0, 2, 1), (3, 1, 1, 1), (3, 6, 1, 1), (3, 7, 5, 0), (3, 10, 5, 1)],
     "lot_ends": (-39.0, 33.5),
     "back_trees": [(28, 20, 7), (30, 36, 6)],
     "yard_cars": [(7.5, -11.45, 'in', 2), (-18.7, -11.45, 'out', 4)],
     "kerb_cars": [(1, 5, -0.09), (3, 5, 0.12), (4, 4, -0.25)],
     "street_trees": (6.2, 6.7, 4.3)}
S = {"streets": False,
     "lane": (-50.0, 12.0),
     "props": [('Track', 'oxgate_main_track_s', 0.0, 0.0, 'out')],
     "lot_half": [(0, 4, 1, 0), (0, 5, 3, 1), (0, 10, 0, 0), (2, 2, 5, 0), (2, 3, 5, 0), (2, 10, 2, 0), (3, 2, 3, 1)],
     "lot_ends": (-39.0, -2.5),
     "back_trees": [(4, 30, 8), (2, 14, 6), (-1, 36, 5)],
     "yard_cars": [(-0.9, -11.45, 'in', 2), (-18.8, -11.45, 'out', 1)],
     "kerb_cars": [(0, 1, -0.27), (2, 1, -0.13)],
     "street_trees": (6.8, 7.3)}
