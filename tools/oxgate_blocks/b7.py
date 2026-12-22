"""Main Street, Oxgate, block 7: Sixth to College Avenue. Student shops on the north, down to the bookshop on the corner, and houses behind; big old houses on the south."""
MID = -7200
DEEP = {911: 20, 923: 25, 935: 20, 947: 25, 959: 20, 967: 25}
TREES = {'n': (-25, 15, 34), 's': (-16, -7, 1)}
N = {"homes": [('Home1', 'kit_cape_cod', -32.8, 31.4), ('Home2', 'kit_victorian_brick', -18.0, 28.0), ('Home3', 'mill_glebe_duplex', -1.4, 31.0), ('Home4', 'kit_foursquare', 14.0, 28.0), ('Home5', 'kit_victorian_frame', 31.0, 29.0)],
     "bays_z": 1.95,
     "lot_cars": (3, 4, 8, 13, 17, 19),
     "yards": [('kit_alley_garage_2', -33.2, -13.2, 'out'), ('kit_backyard_a', -32.0, 16.0, 'out'), ('kit_backyard_wide_a', -1.0, 18.0, 'out'), ('kit_bike_rack', 22.8, 12.0, 'out'), ('kit_compost_bins', 14.0, 14.0, 'out')],
     "back_trees": [(-25.6, 17.6, 9.0), (7.0, 33.6, 7.0), (22.6, 31.0, 10.0), (-10.0, 35.0, 5.5)],
     "yard_cars": [(3.2, -10.5, 'out', 4), (8.0, -10.1, 'in', 1)],
     "kerb_cars": [(2, 1, -0.33), (4, 5, 0.03), (5, 0, 0.01)],
     "street_trees": (7.5, 5.7, 7.0)}
S = {"fronts": [('Front1', 'kit_victorian_brick', -28.4, -26.8), ('Front2', 'kit_victorian_frame', -8.4, -29.2), ('Front3', 'kit_victorian_brick', 11.2, -27.6), ('Front4', 'kit_victorian_frame', 31.2, -28.8)],
     "homes": [('Home1', 'kit_ranch_house', -28.0, 31.6), ('Home2', 'damhead_hillside_duplex', -10.6, 31.0), ('Home3', 'kit_gable_cottage', 4.2, 28.6), ('Home4', 'kit_gable_cottage', 14.8, 29.6), ('Home5', 'mill_glebe_duplex', 30.8, 30.4)],
     "yards": [('kit_carriage_house', -26.0, -12.2, 'out'), ('kit_alley_garage_1', -6.6, -11.3, 'out'), ('kit_alley_garage_2', 12.4, -11.6, 'out'), ('kit_carriage_house', 33.4, -12.0, 'out'), ('kit_alley_garage_1', -31.0, 3.4, 'in'), ('kit_alley_garage_2', 8.8, 3.8, 'in'), ('kit_backyard_b', -10.4, 17.0, 'out'), ('kit_backyard_c', 29.6, 16.4, 'out'), ('kit_shed', -20.4, 17.0, 'in')],
     "back_trees": [(-18.4, -19.4, 9.5), (1.4, -22.0, 11.0), (21.4, -18.6, 8.0), (-19.0, 24.6, 7.0), (22.4, 32.6, 9.0), (-36.6, 18.0, 6.0)],
     "yard_cars": [(-18.4, -10.2, 'out', 0), (19.4, -10.0, 'in', 3), (-22.0, 2.1, 'in', 4), (20.4, 2.0, 'out', 5)],
     "kerb_cars": [(0, 0, 0.05), (2, 1, 0.21), (3, 3, -0.34)],
     "street_trees": (6.1, 4.7, 3.6)}
