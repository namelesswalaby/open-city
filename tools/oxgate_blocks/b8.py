"""Main Street, Oxgate, block 8: The railroad to Sixth. The signal tower's yard on the north; the music shops and a tavern on the south, with the arena's plaza behind."""
MID = -7300
# Shop number -> guitar offer and the hook on its left wall, in the shop's own metres.
GUITARS = {810: ("trial", -5.6, 6), 822: ("practice", -5.6, 8)}
DEEP = {822: 20, 846: 20, 862: 25}
TREES = {'n': (-13, 9, 33), 's': (-34, -3, 24)}
N = {"streets": False,
     "lane": None,
     "props": [('Tower', 'oxgate_signal_tower', -27.0, -20.0, 'e'), ('Shed1', 'oxgate_shed_old', 20.0, 14.0, 'in'), ('Track', 'oxgate_main_track_n', 0.0, 0.0, 'in')],
     "back_trees": [(4, 20, 9), (12, 28, 7), (-6, 30, 10), (34, -20, 8), (30, 34, 6), (-14, 8, 5)],
     "walks": [('TowerPath', -28.0, -26.0, -39.0, -24.5, 'walk'), ('Cinders', -36.0, -18.0, -24.5, -6.0, 'asphalt')],
     "kerb_cars": [(2, 3, 0.25), (5, 1, 0.03), (7, 1, 0.18)],
     "street_trees": (5.3, 5.6, 6.4)}
S = {"streets": False,
     "lane": (-36.0, 50.0),
     "walks": [('Plaza', -30.0, 50.0, 3.0, 39.0, 'walk')],
     "back_trees": [(-20, 8, 7), (-20, 20, 6), (-20, 32, 8), (2, 8, 7), (2, 32, 6), (24, 20, 8), (38, 34, 7)],
     "yard_cars": [(-22.0, -11.45, 'in', 2)],
     "kerb_cars": [(0, 2, 0.21), (1, 1, -0.24), (10, 4, -0.05)],
     "street_trees": (6.3, 3.4, 6.6)}
