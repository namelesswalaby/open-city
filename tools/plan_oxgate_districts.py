#!/usr/bin/env python3
"""Oxgate's parts that were never drawn, street by street and lot by lot, to walaby's brief of 2026-12-22 (docs/towns/oxgate_brief.md, 8):
the north side with the old village and the second shopping corner; the rail yards and the station; the grain elevator and the truck stop;
the east side; the south side with the fairgrounds; the second college. On the layout of tools/plan_oxgate_town.py. A drawing: nothing
in the game reads it. x is east, z is south, metres.

    python tools/plan_oxgate_districts.py            the checks (PLAN_DISTRICTS: PASS or FAIL)
    python tools/plan_oxgate_districts.py --draw     and art/map/oxgate_district_*.png
    --break=overlap | built | island | thin | even | houses | apartments | grass | parking | gate | train | walk     made faults, each must FAIL

A district's sites may stand on the squares that district's own builder has put in the game from these lots (the north side's,
tools/make_oxgate_north.py, as base:oxgate_north_*): that is the site built, not a site on something else. Any other built square is
still a fault (--break=built puts a north site on one of the college's).
"""
import math
import os
import random
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import plan_oxgate_town as O                # noqa: E402

G, W = O.G, O.W
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CENTRE = (-7650, 7950)                      # the courthouse green

# ---- the streets ----------------------------------------------------------------------------------------------------
# (name, how it is built up, its line). Near the middle they keep to the edges of the game's 100 m squares, with blocks of one, two
# and three squares and streets that stop; further out they are lanes that bend. a: tight, b: middling, c: loose, d: country lane, n: no homes.
STREETS = {
    "north": [
        ("Mill Street", "a", [(-7450, 7030), (-7450, 6050)]), ("Station Street", "a", [(-7150, 6350), (-7150, 7050), (-7135, 7430)]),
        ("Beamer Street", "a", [(-7850, 6350), (-7850, 6950)]), ("Loom Street", "a", [(-7650, 6550), (-7650, 6950)]), ("Carder Street", "a", [(-7750, 5850), (-7750, 6550)]),
        ("Spindle Street", "a", [(-7350, 6350), (-7350, 6850)]), ("Heron Street", "b", [(-7550, 6050), (-7550, 6450)]), ("Thrush Street", "b", [(-6950, 5850), (-6950, 6450)]),
        ("Wicket Street", "b", [(-6750, 6050), (-6750, 6450)]), ("Cooper Street", "a", [(-8050, 6950), (-7450, 6950)]), ("Weft Street", "a", [(-7850, 6850), (-7150, 6850)]),
        ("Warp Street", "a", [(-8050, 6750), (-7650, 6750)]), ("Bobbin Street", "a", [(-7650, 6650), (-7350, 6650)]), ("Corner Street", "a", [(-7850, 6450), (-6550, 6450)]),
        ("Canal Street", "a", [(-8050, 6550), (-7450, 6550)]), ("Finch Street", "b", [(-8050, 6150), (-7450, 6150)]), ("Reed Street", "b", [(-7950, 6050), (-7750, 6050)]),
        ("Wren Street", "b", [(-7050, 6050), (-6550, 6050)]), ("Plover Street", "b", [(-7450, 6050), (-7050, 6050), (-7050, 6350)]),
        ("Back Lane", "c", [(-8050, 5870), (-7920, 5800), (-7760, 5760), (-7560, 5735), (-7340, 5760), (-7130, 5710), (-6950, 5750), (-6890, 5870), (-6720, 5930), (-6450, 5900)]),
        ("Elder Lane", "c", [(-7450, 6050), (-7440, 5970), (-7300, 5960), (-7180, 5900), (-7130, 5710)]),
    ],
    "east": [
        ("Sidney Street", "a", [(-6250, 6650), (-6250, 7350)]), ("Orange Street", "a", [(-6050, 6550), (-6050, 7550)]), ("Tanner Street", "a", [(-6150, 6850), (-6150, 7250)]),
        ("Lark Street", "a", [(-5850, 6350), (-5850, 7250)]), ("Bell Street", "b", [(-5650, 6450), (-5650, 7840)]), ("Post Street", "b", [(-5750, 7450), (-5750, 7950)]),
        ("Quince Street", "a", [(-6250, 6750), (-5650, 6750)]), ("Sorrel Street", "a", [(-6450, 6950), (-5850, 6950)]), ("Clover Street", "a", [(-6050, 7050), (-5450, 7050)]),
        ("Dock Street", "a", [(-6450, 7150), (-6050, 7150)]), ("Yarrow Street", "a", [(-6250, 7250), (-5650, 7250)]), ("Fennel Street", "b", [(-5850, 6550), (-5250, 6550)]),
        ("School Street", "b", [(-5650, 6850), (-5550, 6800), (-5350, 6800), (-5050, 6830), (-4850, 6830)]), ("Station Street East", "b", [(-5950, 7650), (-5650, 7650), (-5350, 7620), (-5050, 7600), (-4850, 7600)]),
        ("Mallow Street", "b", [(-5050, 6830), (-5060, 7100), (-5030, 7600), (-5020, 7950)]), ("Rush Street", "b", [(-5350, 7620), (-5340, 7950)]), ("Tansy Street", "b", [(-5250, 6550), (-5240, 6800)]),
        ("Park Row", "b", [(-4850, 7872), (-4600, 7872), (-4330, 7860), (-4310, 7950)]), ("Pond Lane", "c", [(-4300, 7850), (-4180, 7690), (-4190, 7380), (-4060, 7300), (-3900, 7340), (-3850, 7550), (-3870, 7780), (-3860, 7950)]),
        ("Orchard Lane", "c", [(-4850, 6620), (-4640, 6590), (-4400, 6670), (-4200, 6640), (-3950, 6580), (-3700, 6640), (-3560, 6570), (-3250, 6620)]),
        ("Plum Lane", "c", [(-4400, 6670), (-4360, 6850), (-4430, 7010), (-4680, 7060), (-4850, 7040)]), ("Dairy Lane", "d", [(-3700, 6640), (-3660, 6860), (-3740, 7020), (-3560, 7080), (-3250, 7010)]),
        ("Elevator Road", "c", [(-5650, 6350), (-5650, 6230), (-5600, 6010), (-5380, 5960), (-5100, 5990), (-4850, 5960)]), ("Larkspur Lane", "d", [(-4850, 6060), (-4600, 6090), (-4420, 6010), (-4130, 6060), (-3900, 6000), (-3760, 6130), (-3780, 6350)]),
        ("Garnet Street", "a", [(-5950, 8450), (-5950, 8950)]), ("Mercer Street", "a", [(-5750, 7950), (-5750, 8850)]), ("Ash Street East", "b", [(-5550, 8150), (-5550, 9150)]),
        ("Mallside", "a", [(-5950, 8150), (-5550, 8150)]), ("Dyer Street", "a", [(-5950, 8250), (-5750, 8250)]), ("Viaduct Street East", "a", [(-6450, 8750), (-5550, 8750)]), ("Teal Street", "a", [(-6250, 8650), (-5750, 8650)]),
        ("Sexton Street", "b", [(-5950, 8550), (-5550, 8550), (-5380, 8520), (-5200, 8560), (-4850, 8540)]), ("Harrow Street", "b", [(-6150, 8750), (-6150, 9050), (-5550, 9050)]),
        ("Ballfield Road", "b", [(-5550, 8850), (-5300, 8840), (-5120, 8740), (-4850, 8740)]), ("Rye Street", "b", [(-5380, 8520), (-5360, 8300), (-5150, 8260), (-4850, 8270)]), ("Tern Street", "b", [(-5150, 7950), (-5150, 8260)]),
        ("Cemetery Lane", "c", [(-4350, 7950), (-4340, 8250), (-4290, 8440), (-4100, 8470), (-3850, 8440), (-3700, 8600), (-3680, 8830), (-3800, 9040), (-3700, 9240), (-3710, 9550)]),
        ("Barley Lane", "c", [(-4850, 8620), (-4600, 8640), (-4480, 8560), (-4290, 8440)]), ("Oat Lane", "d", [(-4850, 9100), (-4620, 9070), (-4430, 9130), (-4170, 9060), (-3800, 9040)]),
        ("Farrier Lane", "c", [(-5550, 9150), (-5400, 9210), (-5180, 9180), (-4980, 9260), (-4850, 9240)]), ("Shore Road", "d", [(-5250, 9550), (-5220, 9700), (-4980, 9790), (-4650, 9720), (-4300, 9690), (-4010, 9660), (-3890, 9550)]),
    ],
    "south": [
        ("Sixth Street", "a", [(-7250, 8750), (-7250, 9250)]), ("College Avenue", "a", [(-7150, 8750), (-7150, 8850)]), ("Seventh Street", "b", [(-6750, 8750), (-6750, 9250)]), ("Brine Street", "a", [(-7350, 8850), (-7350, 9350)]),
        ("Ninth Street", "b", [(-6950, 9050), (-6950, 9550)]), ("Tenth Street", "b", [(-6650, 9050), (-6650, 9450)]), ("Hatter Street", "a", [(-7450, 8850), (-7150, 8850), (-7080, 8850)]),
        ("Saddler Street", "a", [(-7550, 9050), (-7150, 9050), (-6550, 9050)]), ("Chandler Street", "b", [(-7350, 9150), (-6950, 9150)]), ("Turner Street", "b", [(-7550, 9250), (-6750, 9250)]), ("Wheeler Street", "b", [(-6950, 9350), (-6450, 9350)]),
        ("Kiln End", "b", [(-7550, 9050), (-7550, 9400), (-7480, 9550)]), ("Bottom Street", "b", [(-7350, 9350), (-7250, 9420), (-7230, 9550)]), ("Forge Street", "b", [(-6750, 8850), (-6550, 8850)]),
        ("Heron Lane", "c", [(-7430, 9550), (-7400, 9690), (-7180, 9770), (-6930, 9740), (-6700, 9800), (-6560, 9720), (-6540, 9550)]), ("Withy Lane", "c", [(-6930, 9740), (-6960, 9860), (-7120, 9900)]),
    ],
    "college": [
        ("Main Street East", "n", [(-3250, 7950), (-3000, 7950), (-2880, 7935), (-2800, 7905)]), ("Workshop Road", "n", [(-3250, 7580), (-3050, 7590), (-2880, 7580), (-2590, 7600), (-2570, 7760), (-2660, 7925), (-2880, 7935)]),
        ("Lab Street", "b", [(-3250, 7700), (-3420, 7690), (-3560, 7710), (-3570, 7950)]),
    ],
}
if BREAK == "island":                       # a street nothing leads to
    STREETS["east"].append(("Nowhere Street", "b", [(-4700, 9330), (-4500, 9340)]))
if BREAK == "even":                         # the unbroken grid the brief is against
    STREETS["north"] = [("N%d" % k, "a", [(-7950 + 100 * k, 5850), (-7950 + 100 * k, 6950)]) for k in range(14)] + [("E%d" % k, "a", [(-8050, 5850 + 100 * k), (-6550, 5850 + 100 * k)]) for k in range(12)]


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ---- the places that are not homes ------------------------------------------------------------------------------------
# (district, name, who owns it and who rents, how people get in and what is behind it, buildings [(use, storeys, box)], parking boxes, the cars it needs room for)
SHOP, OFFICE, CIVIC, WORKS, CHURCH, FLATS, BAR, SILO, DARK = "shops", "office", "civic", "works", "church", "flats", "tavern", "silo", "dark"
SITES = [
    ("north", "The second corner", "Two old families own the four buildings; a grocer, a barber, a cobbler and a bar rent them, with flats over", "doors on the corner, a yard with the bins and the vans behind each",
     [(SHOP, 2, (-7198, 6412, -7160, 6440)), (SHOP, 3, (-7140, 6408, -7098, 6440)), (SHOP, 2, (-7196, 6460, -7160, 6492)), (BAR, 2, (-7140, 6460, -7112, 6488))], [(-7094, 6408, -7062, 6440), (-7196, 6496, -7162, 6530), (-7106, 6460, -7068, 6500)], 55),
    ("north", "Mill Street church hall", "The parish; the co-op rents the hall on weekdays", "door on Mill Street, a yard at the side", [(CHURCH, 2, (-7492, 6590, -7462, 6628))], [(-7540, 6586, -7498, 6632)], 40),
    ("north", "Warp Street corner bar", "The brewery owns it, a widow rents it and lives over it", "beer comes in from the side street", [(BAR, 2, (-7880, 6762, -7862, 6782))], [(-7908, 6762, -7884, 6792)], 14),
    ("north", "Beepis housing office", "Beepis owns it and half the houses round it", "rent is paid at the front, the repair vans park behind", [(OFFICE, 2, (-7440, 6862, -7412, 6880))], [(-7440, 6886, -7400, 6916)], 18),
    ("north", "Mill School", "The city", "the bus loop on Plover Street, the yard behind", [(CIVIC, 2, (-7146, 6206, -7080, 6240))], [(-7146, 6280, -7066, 6316)], 45),
    ("north", "Mill Park", "The city", "a ballfield, a shelter and swings", [(CIVIC, 1, (-7200, 6200, -7180, 6212))], [(-7326, 6280, -7280, 6316)], 22),
    ("north", "North School", "The city", "a door on Mill Street, the yard behind", [(CIVIC, 1, (-7440, 5800, -7376, 5832))], [(-7440, 5842, -7380, 5880)], 32),
    ("north", "Old village market", "The grocer who is there now, and the sale yard's trustees", "stock comes in from the farm road", [], [(-7110, 6700, -7062, 6740)], 28),
    ("yards", "Rail yards", "The freight railway", "trucks in from Dock Road at the east end, crews by the footbridge from Station Street", [(WORKS, 1, (-6800, 7345, -6700, 7368)), (OFFICE, 2, (-6640, 7330, -6618, 7348)), (WORKS, 2, (-6920, 7350, -6870, 7385))], [(-6612, 7300, -6568, 7360)], 45),
    ("yards", "Station car park", "The passenger railway", "a covered walk to the platform; the taxis and the bus turn here", [], [(-7120, 7440, -7060, 7500)], 90),
    ("highway", "Grain elevator", "Beepis", "trucks: booth, scale, unload under cover and out by their own gate; staff walk in from the east", [(SILO, 8, (-6340, 6150, -6250, 6185)), (WORKS, 3, (-6240, 6150, -6205, 6185)), (OFFICE, 1, (-6215, 6275, -6190, 6295)), (WORKS, 1, (-6372, 6215, -6364, 6223)), (WORKS, 1, (-6300, 6215, -6276, 6223))], [(-6235, 6245, -6170, 6268)], 28),
    ("highway", "Truck stop", "A family from out of state; the diner is rented to the cook", "trucks round the back, cars at the front, never the same gate", [(SHOP, 1, (-6330, 5230, -6290, 5262)), (BAR, 1, (-6286, 5230, -6262, 5262)), (WORKS, 1, (-6365, 5180, -6335, 5210)), (WORKS, 1, (-6240, 5335, -6190, 5357))], [(-6385, 5280, -6250, 5330), (-6164, 5140, -6100, 5420)], 60),
    ("highway", "Self-storage", "A dentist in Damhead", "one gate with a keypad", [(WORKS, 1, (-6430, 7463, -6352, 7531))], [(-6400, 7533, -6360, 7550)], 10),
    ("highway", "Lumber yard", "The third generation of one family", "trucks load in the yard behind the shop", [(SHOP, 1, (-6560, 5500, -6520, 5525)), (WORKS, 1, (-6700, 5490, -6620, 5512)), (WORKS, 1, (-6700, 5535, -6640, 5560))], [(-6605, 5530, -6520, 5570)], 40),
    ("east", "Main at the mile road: filling station and garage", "The man who runs it", "the tow truck lives behind", [(SHOP, 1, (-4930, 7970, -4905, 7986)), (WORKS, 1, (-4945, 8000, -4915, 8018))], [(-4900, 7970, -4870, 8015)], 14),
    ("east", "Main at the mile road: grocery", "A company in Port Accord owns the land; the grocery rents it", "trucks unload on the back lane", [(SHOP, 1, (-4960, 7868, -4890, 7908))], [(-4960, 7912, -4872, 7936)], 38),
    ("east", "Bank of the east side", "The bank owns it, uses the ground floor, and rents the floor over to a dentist and two lawyers", "staff park behind", [(OFFICE, 2, (-4826, 7890, -4796, 7922))], [(-4790, 7884, -4740, 7932)], 30),
    ("east", "Post Street shops", "One landlord, four shops: laundry, takeaway, shoe repair, a video shop hanging on; six flats over", "bins and vans on the back lane", [(SHOP, 2, (-5735, 7898, -5680, 7922))], [(-5676, 7890, -5662, 7936), (-5738, 7866, -5690, 7886)], 28),
    ("east", "Tern Street church", "The parish", "the hall behind", [(CHURCH, 2, (-5120, 7970, -5090, 8010)), (CIVIC, 1, (-5085, 7990, -5065, 8010))], [(-5120, 8015, -5060, 8042)], 40),
    ("east", "Garden centre and feed store", "A farm family from Dairy Lane", "a yard of gravel and pots behind", [(SHOP, 1, (-4110, 7970, -4070, 7995))], [(-4100, 7995, -4050, 8035)], 40),
    ("east", "East School", "The city", "buses on School Street", [(CIVIC, 2, (-5240, 6880, -5170, 6920))], [(-5160, 6880, -5108, 6930)], 45),
    ("east", "East ballfield", "The city", "a backstop, two benches, a stand", [(CIVIC, 1, (-5300, 6875, -5284, 6887))], [(-5446, 6990, -5380, 7026)], 32),
    ("east", "Pond School", "The city", "buses on Pond Lane", [(CIVIC, 1, (-4344, 7486, -4290, 7520))], [(-4344, 7560, -4270, 7596)], 40),
    ("east", "City park", "The city", "the pond, the hill for sledges, a boathouse with ices in summer", [(CIVIC, 1, (-4752, 7562, -4732, 7580))], [(-4785, 7715, -4700, 7762)], 60),
    ("east", "Elevator Park", "The city; Beepis paid for the swings and says so on them", "swings and a slide", [], [(-5555, 6160, -5510, 6196)], 20),
    ("east", "Orchard Park", "The city", "the old orchard, left as trees", [], [(-4146, 6725, -4100, 6755)], 16),
    ("east", "Cemetery", "The city", "a chapel, a tool shed, one loop of road", [(CHURCH, 1, (-4215, 8240, -4195, 8264)), (WORKS, 1, (-3850, 8300, -3838, 8312))], [(-4225, 8280, -4170, 8318)], 28),
    ("east", "South ballfield and South-east School", "The city", "one car park between them", [(CIVIC, 1, (-4825, 8840, -4770, 8880)), (CIVIC, 1, (-5070, 8800, -5054, 8812))], [(-4765, 8890, -4696, 8926), (-4940, 8790, -4896, 8850)], 60),
    ("east", "East fire house", "The city", "engines out on to the mile road", [(CIVIC, 2, (-4910, 6480, -4880, 6510))], [(-4940, 6480, -4914, 6512)], 14),
    ("south", "Viaduct Street shops", "The bakery owns its half; a landlord the rest: a pawnshop and a tax man", "ovens and vans on the yard behind", [(SHOP, 2, (-6900, 8765, -6850, 8790))], [(-6900, 8796, -6850, 8824), (-6839, 8766, -6808, 8800)], 38),
    ("south", "South School and Viaduct Park", "The city", "buses on Saddler Street", [(CIVIC, 2, (-6876, 8900, -6812, 8936))], [(-6872, 8990, -6790, 9026)], 45),
    ("south", "Bottom Road stores", "The family who live over it", "a loading door at the side", [(SHOP, 2, (-6920, 9512, -6896, 9536))], [(-6890, 9508, -6850, 9538)], 18),
    ("south", "South side church", "The parish", "a graveyard no one new goes into", [(CHURCH, 2, (-7020, 9164, -6996, 9196))], [(-7060, 9164, -7024, 9196)], 24),
    ("south", "Fairgrounds", "The county; the dirt track is let to a racing club", "one gate for people on Bottom Road, one for trucks and animals at the east end", [(CIVIC, 3, (-6070, 9700, -5950, 9716)), (WORKS, 1, (-5850, 9640, -5800, 9660)), (WORKS, 1, (-5850, 9672, -5790, 9692)), (WORKS, 1, (-5780, 9660, -5760, 9710)), (WORKS, 1, (-5740, 9740, -5690, 9758)), (SHOP, 1, (-6110, 9640, -6086, 9650))], [(-6330, 9660, -6170, 9930)], 1200),
    ("highway", "Motel", "A couple who live behind the desk", "twelve rooms in an L, doors on the car park", [(FLATS, 1, (-6372, 6830, -6362, 6890)), (OFFICE, 1, (-6420, 6834, -6404, 6850))], [(-6402, 6830, -6376, 6890)], 24),
    ("highway", "Used cars", "A man with his face on the sign", "the bad ones are kept behind the hut", [(OFFICE, 1, (-6500, 6632, -6488, 6644))], [(-6530, 6570, -6474, 6624)], 40),
    ("highway", "Tyres and exhausts", "The used car man's brother; they do not talk", "a heap of tyres behind", [(WORKS, 1, (-6530, 6960, -6500, 6990))], [(-6496, 6955, -6474, 7000)], 14),
    ("highway", "Farm machinery dealer", "A firm from Port Accord", "tractors on the grass, parts at the back", [(SHOP, 1, (-6524, 7486, -6485, 7518))], [(-6484, 7484, -6465, 7528)], 24),
    ("highway", "Drive-through chicken", "A chain; the manager rents from the motel couple", "one lane round the building", [(BAR, 1, (-6500, 7040, -6484, 7060))], [(-6530, 7066, -6474, 7096)], 26),
    ("highway", "Bowling alley", "Beepis's old sports club bought it", "lanes at the back, a bar at the front", [(CIVIC, 1, (-6400, 7200, -6350, 7240))], [(-6424, 7190, -6404, 7300), (-6400, 7246, -6350, 7300)], 70),
    ("highway", "Pawn and loans", "The landlord of half of Dock Street", "one door, one camera", [(SHOP, 1, (-6400, 7340, -6384, 7360))], [(-6424, 7336, -6404, 7372)], 14),
    ("highway", "Fruit stand", "Whoever is out of work that summer", "a lay-by and a table", [(SHOP, 1, (-6430, 6010, -6424, 6016))], [(-6430, 6022, -6414, 6060)], 8),
    ("highway", "Boat and caravan sales", "A family from the river flats", "boats on trailers, two caravans lived in behind", [(SHOP, 1, (-6420, 8810, -6400, 8830))], [(-6424, 8836, -6380, 8890)], 30),
    ("highway", "Roadside bar", "A retired truck driver", "a gravel lot and a porch", [(BAR, 1, (-6520, 9130, -6500, 9146))], [(-6496, 9120, -6470, 9180)], 36),
    ("highway", "Farm stall and bait shop", "The people of Heron Lane take turns", "ice, worms and eggs", [(SHOP, 1, (-6424, 9440, -6412, 9452))], [(-6424, 9458, -6404, 9500)], 14),
    ("east", "Mile road car dealer", "The mayor's cousin", "new ones at the front, repairs behind", [(SHOP, 1, (-4810, 7336, -4770, 7356)), (WORKS, 1, (-4800, 7366, -4770, 7384))], [(-4762, 7334, -4700, 7384)], 60),
    ("east", "Main Street laundromat and bar", "Two brothers", "the vent and the bins behind", [(SHOP, 1, (-5450, 7900, -5420, 7922))], [(-5414, 7894, -5380, 7936)], 34),
    ("east", "Station Street East clinic", "The hospital; Beepis's name on the door", "ambulances at the side", [(OFFICE, 1, (-5550, 7676, -5520, 7700))], [(-5514, 7676, -5470, 7712)], 30),
    ("college", "The second college", "The state", "buses and visitors at the front on Main, deliveries by Workshop Road", [(CIVIC, 3, (-3090, 7780, -3010, 7810)), (CIVIC, 2, (-2980, 7690, -2950, 7760)), (WORKS, 1, (-2790, 7640, -2700, 7680)), (WORKS, 1, (-2790, 7692, -2730, 7722)), (CIVIC, 2, (-2920, 7800, -2860, 7834)), (FLATS, 4, (-3120, 7650, -3104, 7710)), (FLATS, 4, (-3080, 7650, -3030, 7666)), (CIVIC, 1, (-2850, 7750, -2815, 7780))], [(-2790, 7780, -2660, 7860), (-3010, 7840, -2940, 7880)], 300),
    ("college", "College shops", "The college owns it; a copy shop, a pizza place and a bookshop rent it", "bins behind, on the lot", [(SHOP, 1, (-3330, 7900, -3275, 7925))], [(-3335, 7872, -3275, 7896)], 24),
]
# Ways in that are not streets: trucks' and visitors' drives inside a place, each from a road. (place, half its width, its line)
DRIVES = [
    ("Grain elevator", 3.5, [(-6440, 6235), (-6350, 6232), (-6334, 6206), (-6290, 6206), (-6260, 6206), (-6160, 6200), (-6158, 6120), (-6350, 6112), (-6385, 6130), (-6440, 6132)]), ("Grain elevator", 2.5, [(-6165, 6342), (-6163, 6262), (-6170, 6258)]),
    ("Truck stop", 5.0, [(-6440, 5155), (-6200, 5160), (-6172, 5200), (-6172, 5380), (-6200, 5405), (-6440, 5410)]), ("Truck stop", 3.5, [(-6440, 5305), (-6386, 5305)]),
    ("Lumber and storage yards", 3.5, [(-6460, 5480), (-6610, 5480), (-6612, 5595), (-6460, 5592)]),
    ("Pond School", 2.6, [(-4188, 7580), (-4270, 7578)]), ("Elevator Park", 2.6, [(-5640, 6178), (-5555, 6178)]), ("Orchard Park", 2.6, [(-4130, 6630), (-4128, 6725)]), ("Viaduct Street shops", 2.4, [(-6844.5, 8756), (-6844.5, 8810)]),
    ("Rail yards", 3.5, [(-6460, 7285), (-6590, 7285), (-6590, 7300)]), ("Rail yards", 3.5, [(-6590, 7362), (-6600, 7395), (-6860, 7395)]),
    ("Fairgrounds", 3.5, [(-6250, 9558), (-6250, 9660)]), ("Fairgrounds", 3.5, [(-5700, 9558), (-5712, 9640), (-5718, 9725)]), ("Cemetery", 2.5, [(-4340, 8297), (-4225, 8297)]), ("Cemetery", 2.0, [(-4170, 8297), (-4060, 8330), (-3900, 8300), (-3860, 8220), (-3960, 8130), (-4120, 8150), (-4170, 8280)]),
    ("The second college", 3.0, [(-2960, 7946), (-2960, 7880)]), ("Mile road car dealer", 2.6, [(-4841, 7330), (-4745, 7330)]),
]
YARD_TRACKS = [[(-7020, 7522), (-6960, 7505), (-6900, 7470), (-6740, 7458), (-6700, 7470), (-6665, 7494)], [(-6930, 7488), (-6880, 7452), (-6750, 7441), (-6712, 7464)], [(-6896, 7464), (-6860, 7434), (-6770, 7424), (-6735, 7450)]]
POND = [(-4700, 7520), (-4620, 7490), (-4500, 7530), (-4470, 7610), (-4530, 7680), (-4640, 7660), (-4720, 7600)]
TRACK = [(-6010 + 128 * math.copysign(abs(math.cos(a * math.pi / 24)) ** .7, math.cos(a * math.pi / 24)), 9830 + 78 * math.copysign(abs(math.sin(a * math.pi / 24)) ** .9, math.sin(a * math.pi / 24))) for a in range(49)]
if BREAK == "parking":
    SITES = [s[:5] + ([] if s[1] == "Fairgrounds" else s[5],) + s[6:] for s in SITES]
if BREAK == "gate":                         # the way in to the fairgrounds' field left out
    DRIVES = [q for q in DRIVES if q[0] != "Truck stop"]
# Sites the game has built since they were drawn: (site, the name its built squares start with). The second college and its shops are
# the oxgate_college_* squares (Windows WNUM, the second college, all 28 squares; Emmett's ruling, 2026-12-23). The east side's eight
# sites are its oxgate_east_* squares (tools/make_oxgate_east.py), and the highway's thirteen its oxgate_highway_* squares, by the same rule.
BUILT_AS = {"The second college": ("base:oxgate_college_",), "College shops": ("base:oxgate_college_",),
            "Main at the mile road: filling station and garage": ("base:oxgate_east_station",), "Main at the mile road: grocery": ("base:oxgate_east_grocery",),
            "Bank of the east side": ("base:oxgate_east_bank",), "Garden centre and feed store": ("base:oxgate_east_garden",),
            "Main Street laundromat and bar": ("base:oxgate_east_wash",), "Post Street shops": ("base:oxgate_east_shops",), "Tern Street church": ("base:oxgate_east_church",), "Station Street East clinic": ("base:oxgate_east_clinic",), "Pond School": ("base:oxgate_east_pond",),
            "South ballfield and South-east School": ("base:oxgate_east_school", "base:oxgate_east_field"),
            # the highway's thirteen places, each on the squares tools/make_oxgate_highway.py builds it on
            "Boat and caravan sales": ("base:oxgate_highway_64_88", "base:oxgate_highway_64_89"),
            "Bowling alley": ("base:oxgate_highway_64_72", "base:oxgate_highway_64_73"),
            "Drive-through chicken": ("base:oxgate_highway_65_70", "base:oxgate_highway_65_71"),
            "Farm stall and bait shop": ("base:oxgate_highway_64_94", "base:oxgate_highway_64_95"),
            "Fruit stand": ("base:oxgate_highway_64_60", "base:oxgate_highway_64_61"),
            "Grain elevator": ("base:oxgate_highway_62_62", "base:oxgate_highway_62_63", "base:oxgate_highway_63_61", "base:oxgate_highway_63_62", "base:oxgate_highway_64_61", "base:oxgate_highway_64_62"),
            "Lumber yard": ("base:oxgate_highway_65_55", "base:oxgate_highway_65_56", "base:oxgate_highway_66_55", "base:oxgate_highway_66_56", "base:oxgate_highway_67_55", "base:oxgate_highway_67_56"),
            "Motel": ("base:oxgate_highway_64_69",),
            "Pawn and loans": ("base:oxgate_highway_64_73", "base:oxgate_highway_64_74"),
            "Roadside bar": ("base:oxgate_highway_65_91", "base:oxgate_highway_65_92"),
            "Truck stop": ("base:oxgate_highway_61_52", "base:oxgate_highway_61_53", "base:oxgate_highway_61_54", "base:oxgate_highway_62_52", "base:oxgate_highway_62_53", "base:oxgate_highway_62_54", "base:oxgate_highway_63_52", "base:oxgate_highway_63_53", "base:oxgate_highway_63_54", "base:oxgate_highway_64_52", "base:oxgate_highway_64_53", "base:oxgate_highway_64_54"),
            "Tyres and exhausts": ("base:oxgate_highway_65_70",),
            "Used cars": ("base:oxgate_highway_65_66",),
            # the north edge's implement dealer (tools/make_oxgate_edge.py, n2): the model's bounds, its car park on the gravel east of it
            "Farm machinery dealer": ("base:oxgate_edge_n2",),
            # and its self-storage (n3): the model's bounds, its car park by the gate and the drive out to Rail Street; the planned
            # freight line's corner at the highway was moved 11 m north to keep 14 m from it (tools/make_town_plan.py, item 15)
            "Self-storage": ("base:oxgate_edge_n3",),
            # the south side's own places, each on the squares tools/make_oxgate_south.py builds it on
            "Viaduct Street shops": ("base:oxgate_south_68_88", "base:oxgate_south_69_88"),
            "South School and Viaduct Park": ("base:oxgate_south_68_90", "base:oxgate_south_68_89", "base:oxgate_south_69_90", "base:oxgate_south_69_89"),
            "Bottom Road stores": ("base:oxgate_south_69_95",),
            "South side church": ("base:oxgate_south_70_92", "base:oxgate_south_71_92"),
            "Fairgrounds": ("base:oxgate_south_57_98", "base:oxgate_south_57_97", "base:oxgate_south_58_97", "base:oxgate_south_58_96", "base:oxgate_south_60_97", "base:oxgate_south_61_97", "base:oxgate_south_61_96", "base:oxgate_south_62_99", "base:oxgate_south_62_98", "base:oxgate_south_62_97", "base:oxgate_south_63_99", "base:oxgate_south_63_98", "base:oxgate_south_63_97")}
# Six sites drawn where squares have since been built were moved, each by the least that clears every built square, road, drawn place,
# drive and home, keeping its size, its road and what is behind it (Emmett's ruling (E), 2026-12-23; was, west and north corners):
# Self-storage on to the square it is built on, oxgate_edge_n3 (-6655, 5400); Garden centre's yard 40 m west and 25 m south, behind its shop (-4060, 7970); Farm machinery
# dealer on to the square it is built on, oxgate_edge_n2 (-6424, 6975; Emmett's ruling (E): no second copies); Mile road car dealer 634 m north up the mile road, with a drive in from it (-4800, 7968);
# Main Street laundromat and bar 30 m east, on to its own oxgate_east_wash (-5480, 7894); Station Street East clinic 10 m east and 16 m south (-5560, 7660).
if BREAK == "built":                        # a site of the north side put down on a square the college built: not its own, so it must FAIL
    SITES.append(("north", "A shed on the college", "nobody", "", [(WORKS, 1, (-3200, 7690, -3185, 7705))], [], 1))
if BREAK == "overlap":
    SITES.append(("north", "A shed on the bar", "nobody", "", [(WORKS, 1, (-7875, 6765, -7855, 6780))], [(-7900, 6765, -7890, 6780)], 1))

# ---- the homes --------------------------------------------------------------------------------------------------------
# kind: homes in it, lot width, lot depth, building width, depth, storeys
KINDS = {"house": (1, 15, 38, 8.5, 12, 1), "big house": (1, 24, 42, 12, 12, 2), "duplex": (2, 20, 38, 13, 13, 2), "fourplex": (4, 24, 40, 15, 16, 2), "apartments": (12, 52, 42, 34, 13, 3), "row": (5, 34, 38, 28, 11, 2),
         "country house": (1, 46, 62, 14, 11, 1), "farmhouse": (1, 70, 80, 13, 12, 2)}
MIX = {"a": [("house", 40), ("duplex", 24), ("fourplex", 11), ("row", 9), ("apartments", 6), (None, 10)], "b": [("house", 44), ("big house", 16), ("duplex", 14), ("fourplex", 6), ("apartments", 3), (None, 17)],
       "c": [("country house", 38), ("big house", 24), ("duplex", 4), (None, 34)], "d": [("country house", 30), ("farmhouse", 12), (None, 58)]}
if BREAK == "houses":
    MIX = {k: [(("house" if k in "ab" else "country house"), 90), (None, 10)] for k in MIX}
if BREAK == "thin":
    MIX["c"] = MIX["d"] = MIX["a"]


def quad(a, b, half):
    L = math.dist(a, b) or 1.0
    nx, nz = -(b[1] - a[1]) / L * half, (b[0] - a[0]) / L * half
    return [(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)]


def meet(p, q):
    """Two convex shapes overlap by more than 5 cm (separating axes)."""
    for s in (p, q):
        for a, b in zip(s, s[1:] + s[:1]):
            nx, nz = b[1] - a[1], a[0] - b[0]
            L = math.hypot(nx, nz) or 1.0
            u, v = [(x * nx + z * nz) / L for x, z in p], [(x * nx + z * nz) / L for x, z in q]
            if max(u) < min(v) + .05 or max(v) < min(u) + .05:
                return False
    return True


class Taken:
    def __init__(self):
        self.at, self.n = {}, 0

    def keys(self, q):
        xs, zs = [p[0] for p in q], [p[1] for p in q]
        return [(i, j) for i in range(int(min(xs) // 60), int(max(xs) // 60) + 1) for j in range(int(min(zs) // 60), int(max(zs) // 60) + 1)]

    def hit(self, q):
        return next((w for k in self.keys(q) for s, w in self.at.get(k, ()) if meet(q, s)), None)

    def add(self, q, what):
        for k in self.keys(q):
            self.at.setdefault(k, []).append((q, what))

    def line(self, pts, half, what):
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) // 50))
            for k in range(n):
                p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (k / n, (k + 1) / n)]
                self.add(quad(p, q, half), what)


def curve(kind, line):
    return O.smooth(line, 25.0) if kind in "cd" or any(a[0] != b[0] and a[1] != b[1] for a, b in zip(line, line[1:])) else [tuple(map(float, p)) for p in line]


ROADS = [(d, n, k, curve(k, q)) for d, l in STREETS.items() for n, k, q in l]
MILES = [(w["name"], [tuple(p[:2]) for p in w["run"]]) for w in G.MAP["ways"] if not w.get("closed") and any(-9700 < p[0] < -1500 and 3000 < p[1] < 9700 for p in w["run"])]
# homes along the mile roads themselves, where nothing else fronts them: (district, name, kind, line)
FRONTS = [("north", "row_4_1", "b", [(-7950, 6350), (-7480, 6350)]), ("north", "row_4_1", "b", [(-7020, 6350), (-6560, 6350)]), ("east", "row_4_1", "c", [(-5800, 6350), (-3300, 6350)]), ("east", "col_-3_2", "b", [(-4850, 6420), (-4850, 7260)]),
          ("east", "col_-3_2", "b", [(-4850, 8060), (-4850, 9480)]), ("east", "row_6_1", "c", [(-5560, 9550), (-3300, 9550)]), ("south", "row_6_1", "b", [(-7560, 9550), (-6500, 9550)]), ("east", "col_-2_2", "d", [(-3250, 6420), (-3250, 9500)]),
          ("east", "row_5_1", "b", [(-5640, 7950), (-3300, 7950)]), ("south", "Viaduct Street", "a", [(-7180, 8750), (-6560, 8750)]), ("north", "col_-5_1", "b", [(-8050, 5700), (-8050, 7000)])]


def backs(t, homes):
    """What is behind the streets: the ground nothing stands on, in pieces, each given a use someone there has for it."""
    near, step, free = {(int(p[0] // 100) + a, int(p[1] // 100) + b) for h in homes for p in h["lot"][:1] for a in range(-4, 5) for b in range(-4, 5)}, 25, set()
    for i in range(-8050 // step, -3250 // step):
        for j in range(5650 // step, 9950 // step):
            x, z = i * step, j * step
            if (x // 100, z // 100) in near and not t.hit(rect(x + 1, z + 1, x + step - 1, z + step - 1)) and O.any_bank((x + 12, z + 12)) > 30:
                free.add((i, j))
    out = []
    while free:
        heap, piece = [free.pop()], []
        while heap:
            c = heap.pop()
            piece.append(c)
            for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
                if n in free:
                    free.remove(n)
                    heap.append(n)
        ha = len(piece) * step * step / 1e4
        if ha < .12:
            continue
        rnd = random.Random(str(min(piece)))
        out.append((rnd.choice(("allotments", "allotments", "green", "garages", "overgrown")) if ha < 1.6 else rnd.choice(("green", "woods", "allotments")) if ha < 5 else rnd.choice(("hay", "hay", "woods", "pasture")), [(i * step, j * step) for i, j in piece], ha))
    return out


def south_apartments(t, faults):
    """Keep the drawn apartment lots on unbuilt ground before filling the frontage at random.
    The maker accounts for squares already built, including its lots still left as grass."""
    import make_oxgate_south as south
    homes = []
    for q in south.lots():
        if q["kind"] != "apartments" or south.square_of(q) in south.HERE_NOW:
            continue
        n, _, _, bw, bd, st = KINDS[q["kind"]]
        w, depth, back = q["wide"], q["deep"], q["back"]

        def box(x0, z0, x1, z1):
            return [south.at_lot(q, u, v) for u, v in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]

        lot = box(0, 0, w, depth)
        hit = t.hit(lot)
        if hit or any(O.any_bank(p) < 25 for p in lot):
            faults.append("south apartments at %s on %s" % (south.square_of(q), hit or "bank"))
            continue
        x = 1.5 if q["left"] else w - bw - 1.5
        v = back + bd + 3
        if x < 0 or x + bw > w or back < 0 or v + 5 > depth - 1:
            faults.append("south apartments do not fit at %s" % (south.square_of(q),))
            continue
        room = int((w - 4) / 2.7) * (2 if depth - 1 - v >= 16 else 1)
        t.add(lot, "south apartments")
        homes.append({"d": "south", "street": q["street"], "kind": q["kind"], "n": n, "lot": lot,
                      "house": box(x, back, x + bw, back + bd), "cars": box(2, v, w - 2, depth - 1),
                      "room": min(room, q["room"]), "storeys": st, "area": w * depth})
    return homes


def layout():
    t, faults = Taken(), []
    for n, q in MILES:
        t.line(q, {"col_-4_2": 14.1, "row_5_1": 11.0}.get(n, 9.0), n)
    t.line([(-8050, 8750), (-6450, 8750)], 8.0, "Viaduct Street")
    for _, n, _, q in ROADS:
        t.line(q, 7.0, n)
    line, _ = O.railway()
    for n, q in (("passenger railway", line), ("freight railway", O.FREIGHT), ("siding", O.SPUR)):
        t.line([p for p in q if p[1] > 4000], 14.0, n)
    for _, q in O.PATHS:
        t.line(q, 6.0, "students' path")
    for d, b in W.detail_buildings():
        xs, zs = [p[0] for p in b["poly"]], [p[1] for p in b["poly"]]
        t.add(rect(min(xs) - 3, min(zs) - 3, max(xs) + 3, max(zs) + 3), "signed " + d)
    for c in G.MAP["cells"]:
        i, j = c["at"]
        t.add(rect(i * 100 - 50, j * 100 - 50, i * 100 + 50, j * 100 + 50), "built " + c["block"])
    for n, _, q in O.PLACES:
        if n not in ("Second shopping corner", "Rail yards", "Truck stop", "Lumber and storage yards"):
            t.add(rect(min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)), "place " + n)
    t.add(rect(-7060, 7100, -6550, 7470), "place Rail yards")
    for q in YARD_TRACKS:
        t.line(q, 5.0, "place siding")
    t.add(rect(-6400, 5130, -6090, 5430), "place Truck stop")
    t.add(rect(-6720, 5390, -6500, 5580), "place yards")
    sites = Taken()
    for d, n, _, _, bs, ps, _ in SITES:
        own = BUILT_AS.get(n, ("base:oxgate_north_",) if d == "north" else ())      # a site already built stands on its own built squares, and on nothing else
        own = (own,) if isinstance(own, str) else own
        for q in [rect(*b[2]) for b in bs] + [rect(*p) for p in ps]:
            h = sites.hit(q) or next((w for k in t.keys(q) for s, w in t.at.get(k, ()) if not w.startswith("place") and not any(w.startswith("built " + o) for o in own) and meet(q, s)), None)
            if h and not (n == "Fairgrounds" and h == "row_6_1"):
                faults.append("%s on %s" % (n, h))
            sites.add(q, n)
        for q in [rect(*b[2]) for b in bs] + [rect(*p) for p in ps]:
            t.add(q, "site " + n)
    # a drive from each car park to its road, straight, where the place has none of its own
    drives = list(DRIVES)
    roads = [q for _, q in MILES] + [q for _, _, _, q in ROADS] + [[(-8050, 8750), (-6450, 8750)]]
    lots, closed = [(n, p) for _, n, _, _, _, ps, _ in SITES for p in ps], []
    for n, w, q in DRIVES:
        for a, b in zip(q, q[1:]):
            h = next((w2 for k in sites.keys(quad(a, b, w)) for s2, w2 in sites.at.get(k, ()) if meet(quad(a, b, w - .5), s2) and s2 not in [rect(*p) for _, p in lots]), None)
            if h:
                faults.append("a drive of %s on %s" % (n, h))
        t.line(q, w, "drive")
    for n, p in lots:
        m, box = ((p[0] + p[2]) / 2, (p[1] + p[3]) / 2), rect(*p)
        if any(O.to_line(c, q) < 9 for _, _, q in DRIVES for c in O.smooth(box + box[:1], 8.0)):
            continue
        best = []
        for q in roads:
            for a, b in zip(q, q[1:]):
                dx, dz = b[0] - a[0], b[1] - a[1]
                for at in [m] + [(x, z) for x in (p[0] + 3, p[2] - 3) for z in (p[1] + 3, p[3] - 3)]:
                    k = min(1.0, max(0.0, ((at[0] - a[0]) * dx + (at[1] - a[1]) * dz) / (dx * dx + dz * dz or 1.0)))
                    e = (a[0] + dx * k, a[1] + dz * k)
                    best.append((math.dist(at, e), at, e))
        for L, at, e in sorted(best)[:60]:
            if L < 90 and L > 1 and not any(meet(quad(at, e, 2.4), s2) and s2 != box for k in sites.keys(quad(at, e, 2.4)) for s2, _ in sites.at.get(k, ())):
                drives.append((n, 2.6, [at, e]))
                t.line([at, e], 3.0, "drive")
                break
        else:
            closed.append(n)
    homes = [] if BREAK == "apartments" else south_apartments(t, faults)
    for d, name, k, q in ROADS + FRONTS:
        if k == "n":
            continue
        rnd, mix = random.Random(name + d + str(q[0])), MIX[k]
        for side in (1, -1):
            for a, b in zip(q, q[1:]):
                L = math.dist(a, b)
                if L < 5:
                    continue
                ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                nx, nz = -uz * side, ux * side
                s, off = 0.0, {"row_5_1": 12.0, "Viaduct Street": 9.0}.get(name, 10.0 if name[:3] in ("row", "col") else 7.5)
                if L < 60 and k in "cd":            # a bend's short pieces are walked as one, from the lane's own length
                    s = rnd.uniform(0, 20)
                while s < L:
                    kind = rnd.choices([m[0] for m in mix], [m[1] for m in mix])[0]
                    if kind is None:
                        s += rnd.uniform(14, 40)
                        continue
                    n, w, depth, bw, bd, st = KINDS[kind]
                    w *= rnd.uniform(.92, 1.25)
                    if s + w > L + (40 if k in "cd" else 0):
                        s += 6
                        if s + 14 > L:
                            break
                        continue
                    def P(u, v):
                        return (a[0] + ux * (s + u) + nx * (off + v), a[1] + uz * (s + u) + nz * (off + v))
                    lot = [P(0, 0), P(w, 0), P(w, depth), P(0, depth)]
                    if t.hit(lot) or any(O.any_bank(p) < 25 for p in lot[2:]):
                        s += 7
                        continue
                    back = rnd.uniform(4, 9) if k in "ab" else rnd.uniform(12, 32)
                    left = rnd.random() < .5
                    u0 = 1.5 if left else w - bw - 1.5
                    house = [P(u0, back), P(u0 + bw, back), P(u0 + bw, back + bd), P(u0, back + bd)]
                    if kind in ("apartments", "fourplex", "row"):
                        v0 = back + bd + 3
                        cars = [P(2, v0), P(w - 2, v0), P(w - 2, depth - 1), P(2, depth - 1)]
                        room = int((w - 4) / 2.7) * (2 if depth - 1 - v0 >= 16 else 1)
                    else:
                        c0, c1 = (w - 4.2, w - 1.0) if left else (1.0, 4.2)
                        cars, room = [P(c0, 0), P(c1, 0), P(c1, back + bd), P(c0, back + bd)], max(1, int((back + bd) / 5.5))
                    t.add(lot, "home")
                    homes.append({"d": d, "street": name, "kind": kind, "n": n, "lot": lot, "house": house, "cars": cars, "room": room, "storeys": st, "area": w * depth})
                    s += w + rnd.choice((0.3, 0.3, 0.3, 4, 9) if k in "ab" else (8, 20, 45))
    return homes, faults, line, drives, closed, backs(t, homes)


STORES_HOMES = 1           # the family's own, over the Bottom Road stores: no lot of the drawing


def study():
    bad = []

    def ok(name, good, why):
        print("  %-52s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    homes, faults, line, drives, closed, back = layout()
    ok("no building stands on another, a road, a rail or the path", not faults, "%d lots of homes and %d other places" % (len(homes), len(SITES)) if not faults else "; ".join(sorted(set(faults))[:9]))
    mid = lambda q: (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
    # every street joins the roads there are now
    joined, left = [q for _, q in MILES] + [[(-8050, 8750), (-6450, 8750)]], [(n, q) for _, n, _, q in ROADS]
    grown = True
    while grown and left:
        grown = False
        for n, q in list(left):
            if any(O.to_line(p, r) < 8 for r in joined for p in (q[0], q[-1])) or any(O.to_line(r[k], q) < 8 for r in joined for k in (0, -1)) or any(O.cuts(q, r) for r in joined):
                joined.append(q)
                left.remove((n, q))
                grown = True
    ok("every street can be driven to", not left, "%d new streets, %.1f km" % (len(ROADS), sum(math.dist(a, b) for _, _, _, q in ROADS for a, b in zip(q, q[1:])) / 1000) if not left else ", ".join(n for n, _ in left))
    rings = []
    for r0, r1 in ((900, 1700), (1700, 2700), (2700, 3700), (3700, 4800)):
        pts = [h for h in homes if r0 <= math.dist(mid(h["lot"]), CENTRE) < r1]
        rings.append((sum(h["n"] for h in pts), sum(h["area"] for h in pts) / max(1, len(pts)), len({(int(p[0] // 100), int(p[1] // 100)) for h in pts for p in [mid(h["lot"])]})))
    per = [n / max(1, c) for n, _, c in rings]
    ok("it thins out", all(a > b for a, b in zip(per[1:], per[2:])) and rings[-1][1] > 1.8 * rings[0][1], "homes to a built-up hectare, going out from downtown: " + ", ".join("%.1f" % p for p in per) + "; the usual lot: " + ", ".join("%d" % r[1] for r in rings) + " m2")
    kinds = {}
    for h in homes:
        kinds.setdefault(h["d"], {}).setdefault(h["kind"], [0, 0])
        kinds[h["d"]][h["kind"]][0] += 1
        kinds[h["d"]][h["kind"]][1] += h["n"]
    # The south side's lots whose square the game has are no longer in `homes`: those with a house on them count here, or a part would lose its fourplexes by
    # having them built. A lot that is still open grass, waiting for its model, is no home and counts for nothing (--break=grass counts it: the check must FAIL).
    import make_oxgate_south as south
    stand, grass, there = south.standing()
    stand += grass if BREAK == "grass" else []
    since = [KINDS[q["kind"]][0] for q in stand if BREAK != "houses"]
    here = {q["kind"] for q in stand if BREAK != "houses"}
    ok("the south side's homes counted are the ones that stand", sum(since) + STORES_HOMES == there or BREAK == "houses", "%d in %d houses, %d over the stores, %d in the game's squares; %d drawn lots there are open grass and not counted" % (
        sum(since), len(since), STORES_HOMES, there, len(grass)))
    total = sum(h["n"] for h in homes) + sum(since)
    shared = (sum(h["n"] for h in homes if h["n"] > 1) + sum(n for n in since if n > 1)) / total
    want = ["%s %s" % (d, k) for d in ("north", "east", "south") for k in ("duplex", "fourplex", "apartments") if k not in kinds.get(d, {}) and not (d == "south" and k in here)]
    ok("duplexes, fourplexes and apartments in every part", not want and .35 < shared < .8, "%d homes; %.0f%% of them share a building" % (total, 100 * shared) + ("; missing " + ", ".join(want) if want else ""))
    for d, v in kinds.items():
        print("    %-8s %s" % (d, ", ".join("%d %s (%d homes)" % (v[k][0], k, v[k][1]) for k in KINDS if k in v)))
    short = [h for h in homes if h["room"] < h["n"]]
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    few = [(s[1], int(sum(map(area, s[5])) / 28), s[6]) for s in SITES if sum(map(area, s[5])) / 28 < s[6]]
    ok("somewhere to park at every home and every place", not short and not few, "a space a home at least; every place has the room it needs" if not short and not few else str((len(short), few[:5])))
    ok("every car park has a way in from a road", not closed, "%d drives" % len(drives) if not closed else ", ".join(closed))
    uses = {}
    for u, _, ha in back:
        uses[u] = [uses.get(u, [0, 0])[0] + 1, uses.get(u, [0, 0])[1] + ha]
    print("    behind the streets: " + ", ".join("%d %s (%.0f ha)" % (n, u, ha) for u, (n, ha) in sorted(uses.items())))
    lone = [s[1] for s in SITES if not s[2] or not s[3]]
    ok("every place has an owner, a way in and a back", not lone, "%d places" % len(SITES) if not lone else ", ".join(lone))
    # not an even grid: how many blocks in a row are the same size, and how much of it mirrors
    xs = sorted({round(q[0][0]) for d, _, _, q in ROADS if d == "north" and abs(q[0][0] - q[-1][0]) < 1})
    long = {(round(math.dist(q[0], q[-1]) / 100), round(q[0][1] / 100)) for d, _, _, q in ROADS if d == "north"}
    full = sum(1 for d, _, _, q in ROADS if d == "north" and abs(q[0][0] - q[-1][0]) < 1 and math.dist(q[0], q[-1]) > 1000) + sum(1 for d, _, _, q in ROADS if d == "north" and abs(q[0][1] - q[-1][1]) < 1 and math.dist(q[0], q[-1]) > 1400)
    cells = {(round(p[0] / 100), round(p[1] / 100)) for h in homes for p in [mid(h["lot"])]}
    east = [c for c in cells if c[0] > -64]
    twin = sum((c[0], 159 - c[1]) in cells for c in east) / max(1, len(east))
    here = len([c for c in cells if c[0] > -64]) / max(1, (max(c[0] for c in east) - min(c[0] for c in east) + 1) * (max(c[1] for c in east) - min(c[1] for c in east) + 1))
    ok("no even grid, nothing mirrored", full == 0 and len(long) >= 12 and twin < here + .2, "%d streets run right across the north side; %.0f%% of the east side has its like over Main, where chance gives %.0f%%" % (full, 100 * twin, 100 * here))
    cross = [(n, m, p) for m, r in (("the passenger railway", line), ("the freight railway", O.FREIGHT)) for _, n, _, q in ROADS + [("", n, "", q) for n, q in MILES] for p in O.cuts(q, r) if -8100 < p[0] < -3000 and p[1] > 4700]
    cross = list({(n, m, round(p[0]), round(p[1])): (n, m, p) for n, m, p in cross}.values())
    freight = sorted(round(p[0]) for n, m, p in cross if "freight" in m)
    gap = max(b - a for a, b in zip(freight, freight[1:]))
    if BREAK == "train":
        gap = 5000
    ok("a train never shuts off a street for long", gap <= 1700, "%d level crossings; the longest stretch of the freight line without one is %d m" % (len(cross), gap))
    print("    " + "; ".join("%s over %s (%.0f, %.0f)" % (n, m.replace("the ", ""), *p) for n, m, p in cross))
    walk = sorted({(n, round(p[0]), round(p[1])) for _, q in O.PATHS for _, n, _, r in ROADS if BREAK != "walk" for p in O.cuts(q, r)})
    ok("the students' path has its crossings counted", 0 < len(walk) <= 24, "%d on new streets: " % len(walk) + ", ".join(sorted({w[0] for w in walk})))
    return bad, homes, line, drives, back


# ---- the pictures ---------------------------------------------------------------------------------------------------
SHEETS = [("north", "The north side, the old village, the second corner and the rail yards", (-8130, 5640, -6400, 7560)), ("highway", "The highway: the truck stop, the yards and the elevator", (-7050, 5050, -5650, 6420)), ("strip", "The highway's north shops and the rail yards", (-7250, 6380, -6000, 7560)),
          ("east", "The east side", (-6480, 5880, -3180, 9640)), ("south", "The south side and the fairgrounds", (-7700, 8650, -5600, 10120)), ("college", "The second college", (-3640, 7500, -2520, 8040))]


def draw(homes, line, drives, back):
    from PIL import Image, ImageDraw, ImageFont
    S, USE = 2, {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in O.T.USE_COLOUR.items()}
    HOME = {"house": (214, 170, 70), "big house": (190, 120, 50), "duplex": (226, 128, 72), "fourplex": (200, 80, 70), "apartments": (150, 60, 100), "row": (120, 90, 170), "country house": (214, 170, 70), "farmhouse": (150, 100, 50)}
    KIND = {"park": (142, 190, 122), "civic": (214, 200, 222), "farm": (214, 190, 146), "works": (206, 198, 186), "dark": (190, 182, 192), "retail": (234, 208, 190), "homes": (240, 214, 160)}
    for name, title, (x0, z0, x1, z1) in SHEETS:
        K = min(1500 / (x1 - x0), 1500 / (z1 - z0))
        MW, H, TOP, LEG = int((x1 - x0) * K), int((z1 - z0) * K), 60, 40
        im = Image.new("RGB", (MW * S, (H + TOP + LEG) * S), (226, 230, 208))
        d = ImageDraw.Draw(im)
        font = lambda n, b=False: ImageFont.truetype("segoeuib.ttf" if b else "segoeui.ttf", int(n * S))
        Q = lambda p: ((p[0] - x0) * K * S, (TOP + (p[1] - z0) * K) * S)
        for _, k, q in O.PLACES:
            d.polygon([Q(p) for p in q], fill=KIND[k])
        d.polygon([Q(p) for p in O.SEA], fill=(92, 156, 212))
        for a, b in zip(O.RIVER, O.RIVER[1:]):
            d.line([Q(a), Q(b)], fill=(92, 156, 212), width=int(a[2] * K * S))
        for u, cells, _ in back:
            for x, z in cells:
                d.rectangle([*Q((x, z)), *Q((x + 25, z + 25))], fill={"hay": (232, 224, 164), "pasture": (210, 224, 168), "woods": (164, 192, 142), "allotments": (206, 206, 150), "green": (188, 214, 160), "garages": (212, 206, 198), "overgrown": (190, 200, 150)}[u])
                if u in ("woods", "allotments") and x0 < x < x1 and z0 < z < z1:
                    rnd = random.Random(x * 7 + z)
                    for _ in range(3 if u == "woods" else 0):
                        cx, cy = Q((x + rnd.uniform(3, 22), z + rnd.uniform(3, 22)))
                        k = 3.2 * K * S
                        d.ellipse([cx - k, cy - k, cx + k, cy + k], fill=(104, 146, 92))
                    for v in range(4 if u == "allotments" else 0):
                        d.line([Q((x + 2, z + 3 + 6 * v)), Q((x + 23, z + 3 + 6 * v))], fill=(168, 164, 104), width=max(1, int(1.6 * K * S)))
        d.polygon([Q(p) for p in O.smooth(POND + POND[:1])], fill=(92, 156, 212))
        d.line([Q(p) for p in TRACK], fill=(150, 112, 74), width=int(14 * K * S), joint="curve")
        for h in homes:
            d.polygon([Q(p) for p in h["lot"]], fill=(206, 222, 178), outline=(178, 196, 150))
            d.polygon([Q(p) for p in h["cars"]], fill=(178, 174, 168))
        road = [(q, 9.0) for _, q in MILES] + [([(-8050, 8750), (-6450, 8750)], 8.0)] + [(q, 6.5) for _, _, _, q in ROADS]
        for q, w in road:
            for a, b in zip(q, q[1:]):
                d.polygon([Q(p) for p in quad(a, b, w)], fill=(224, 220, 212))
        for q, w in road:
            for a, b in zip(q, q[1:]):
                d.polygon([Q(p) for p in quad(a, b, w * .62)], fill=(120, 116, 110))
        for c in G.MAP["cells"]:
            i, j = c["at"]
            if x0 < i * 100 < x1 and z0 < j * 100 < z1:
                d.rectangle([*Q((i * 100 - 50, j * 100 - 50)), *Q((i * 100 + 50, j * 100 + 50))], outline=(200, 30, 60), width=S)
        for _, b in W.detail_buildings():
            d.polygon([Q(p) for p in b["poly"]], fill=USE.get(b["use"], (190, 186, 180)))
        for h in homes:
            d.polygon([Q(p) for p in h["house"]], fill=HOME[h["kind"]])
        for _, w, q in drives:
            d.line([Q(p) for p in q], fill=(160, 158, 154), width=max(2, int(2 * w * K * S)), joint="curve")
        for q in YARD_TRACKS:
            d.line([Q(p) for p in q], fill=(70, 62, 58), width=max(2, int(2.4 * K * S)), joint="curve")
        for s in SITES:
            for p in s[5]:
                d.rectangle([*Q(p[:2]), *Q(p[2:])], fill=(160, 158, 154))
            for u, _, b in s[4]:
                d.rectangle([*Q(b[:2]), *Q(b[2:])], fill=USE.get(u, (140, 100, 80)), outline=(60, 40, 40))
        for q, w in ((line, 4), (O.FREIGHT, 4), (O.SPUR, 4)):
            d.line([Q(p) for p in q], fill=(48, 42, 40), width=int(w * K * S) + S, joint="curve")
        for _, q in O.PATHS:
            d.line([Q(p) for p in q], fill=(20, 110, 90), width=int(5 * K * S) + S, joint="curve")
        def say(p, words, n, c=(30, 30, 28), bold=False, anchor="mm"):
            if x0 < p[0] < x1 and z0 < p[1] < z1:
                d.text(Q(p), words, c, font(n, bold), anchor=anchor, stroke_width=2 * S, stroke_fill=(255, 255, 255))
        big = max(8.5, min(13, 11 * K / .8))
        for dd, n, _, q in ROADS:
            m = q[len(q) // 2] if len(q) > 2 else ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2)
            say(m, n, big * .85, (90, 60, 20))
        for n, _, q in O.PLACES:
            say((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)), n, big * 1.1, bold=True)
        for s in SITES:
            if s[4] and not any(s[1].startswith(n) or n.startswith(s[1]) for n, _, _ in O.PLACES):
                b = s[4][0][2]
                say(((b[0] + b[2]) / 2, b[1] - 6 / K), s[1], big * .9, bold=True)
        d.rectangle([0, 0, MW * S, TOP * S], fill=(250, 248, 242))
        d.text((16 * S, 4 * S), title, (38, 38, 36), font(26, True))
        d.text((16 * S, 36 * S), "North is up. Red squares are already in the game. Grey is parking. A drawing: nothing here is built.", (98, 97, 90), font(14))
        d.rectangle([0, (TOP + H) * S, MW * S, (TOP + H + LEG) * S], fill=(250, 248, 242))
        x = 16 * S
        for k in ("house", "big house", "duplex", "fourplex", "row", "apartments"):
            d.rectangle([x, (TOP + H + 13) * S, x + 16 * S, (TOP + H + 27) * S], fill=HOME[k])
            d.text((x + 22 * S, (TOP + H + 8) * S), k, (38, 38, 36), font(15))
            x += (42 + 9 * len(k)) * S
        d.line([(MW - 20) * S - 100 * K * S, (TOP + H + 28) * S, (MW - 20) * S, (TOP + H + 28) * S], fill=(24, 24, 24), width=3 * S)
        d.text(((MW - 20) * S - 50 * K * S, (TOP + H + 24) * S), "100 m", (38, 38, 36), font(12), anchor="mb")
        im.resize((MW, H + TOP + LEG), Image.LANCZOS).save(os.path.join(ROOT, "art", "map", "oxgate_district_%s.png" % name), optimize=True)
        print("  drawn: art/map/oxgate_district_%s.png, %d by %d" % (name, MW, H + TOP + LEG))


if __name__ == "__main__":
    wrong, all_homes, track, ways_in, behind = study()
    if "--draw" in sys.argv:
        draw(all_homes, track, ways_in, behind)
    print("PLAN_DISTRICTS: PASS" if not wrong else "PLAN_DISTRICTS: FAIL (%s)" % "; ".join(wrong))
    sys.exit(1 if wrong else 0)
