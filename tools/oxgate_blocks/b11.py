"""Main Street, Oxgate, block 11: Fourth to Fifth. The courthouse on its green; across Main, bail bonds, the cafe and the Fifth Street Building, with its car park behind."""
MID = -7600
DEEP = {511: 25, 539: 20, 531: 25}
TREES = {'n': (-32, -12, -4), 's': (6, 16)}
N = {"alley": 'far',
     "lot_far": [(0, 5, 4, 0), (0, 11, 2, 1), (0, 12, 4, 1), (0, 13, 1, 0), (0, 21, 5, 0), (0, 22, 5, 1), (1, 11, 2, 1), (1, 22, 4, 1), (1, 23, 1, 1), (2, 4, 2, 1), (2, 9, 2, 0), (2, 11, 1, 1), (2, 19, 0, 1), (2, 20, 1, 0), (2, 22, 0, 1), (2, 23, 1, 0)],
     "yard_cars": [(-34.3, -11.45, 'in', 2), (-6.1, -11.45, 'in', 1)],
     "back_trees": [(-30, 34, 8), (-12, 36, 6), (6, 34, 9), (26, 36, 7)],
     "kerb_cars": [(0, 3, -0.28), (3, 4, 0.27), (4, 0, -0.23)],
     "street_trees": (3.7, 3.6, 5.6)}
S = {"lane": None,
     "props": [('Courthouse', 'oxgate_courthouse', 0.0, -1.0, 'in'), ('Bench1', 'bench', -9, -29, 'e'), ('Bench2', 'bench', 9, -26, 'w'), ('Bench3', 'bench', -32, -14, 'in'), ('Bench4', 'bench', 33, 8, 'out'), ('Bench5', 'bench', -14, 30, 'in'), ('Bench6', 'bench', 16, 28, 'out')],
     "walks": [('Steps', -3.0, 3.0, -39.0, -19.0, 'walk'), ('StepsS', -3.0, 3.0, 17.0, 39.0, 'walk'), ('StepsW', -39.0, -25.0, -3.0, 1.0, 'walk'), ('StepsE', 25.0, 39.0, -3.0, 1.0, 'walk'), ('RoundN', -31.0, 31.0, -24.0, -22.0, 'walk'), ('RoundS', -31.0, 31.0, 20.0, 22.0, 'walk'), ('RoundW', -31.0, -29.0, -22.0, 20.0, 'walk'), ('RoundE', 29.0, 31.0, -22.0, 20.0, 'walk')],
     "back_trees": [(-20, -32, 12), (-34, -30, 10), (14, -33, 11), (32, -31, 13), (-35, 12, 11), (35, -14, 9), (-26, 31, 13), (-9, 34, 10), (24, 32, 12), (36, 26, 10)],
     "kerb_cars": [(1, 1, -0.1), (2, 5, 0.23), (5, 2, 0.11)],
     "street_trees": (4.2, 4.2)}
