"""The painted roadside pharmacy: today's `kit_roadside_pharmacy` (30 x 24 m, corner tower, drive-through window) drawn
the painted way. Somebody counts pills here at night: shelves seen through the glass, a flu shot card, a bell at the
pick-up window, the delivery door and bins out back. The sign bands are blank. Same rooms, doors and solid shape.

Run with:  python3 art/build.py kit_roadside_pharmacy_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit_repaint import bins, card, crates, panel, repaint, shelf, stocked, words

STOCK = ("#376d8e", "#b54238", "#4c8a62", "#d49a35", "#e4dfd4")


def front(sp):
    for x, w, low in ((-13.25, 2.2, 0.75), (-7.6, 2.5, 0.75), (-1.2, 5.8, 1.15), (7.8, 5.8, 1.15)):
        for y in (low, low + 0.55, low + 1.1):
            shelf(sp, x - w / 2, x + w / 2, y, STOCK, 0.36, 0.27)
    words(sp, -1.2, 2.85, "PRESCRIPTIONS", 0.34, "#f6f2e8")
    words(sp, 7.8, 2.85, "SUNDRIES", 0.34, "#f6f2e8")
    card(sp, -2.8, 2.2, "FLU SHOTS TODAY", "#f3ecd6", size=0.19)
    card(sp, 9.4, 2.2, "PHOTOS 1 HOUR", "#e8d870", size=0.19)
    card(sp, -7.6, 2.9, "OPEN LATE", size=0.19)


def drive(sp):
    words(sp, -9.2, 2.45, "PICK UP", 0.26, "#f6f2e8", "#802830")
    words(sp, -9.2, 0.55, "RING FOR SERVICE", 0.14, "#1d1f21", "#f6f2e8")


def back(sp):
    bins(sp, -13.6, 0.06, 4)
    crates(sp, 9.2, 0.06, 4, "#8a6a42")
    crates(sp, 8.4, 0.06, 3, "#376d8e")
    words(sp, 11.0, 2.5, "DELIVERIES", 0.24, "#f6f2e8", "#4d5258")
    words(sp, -2.0, 2.4, "NO PARKING", 0.3, "#802830")


def east_inside(sp):
    words(sp, 5.0, 2.9, "ASK THE PHARMACIST", 0.3, "#802830", "#f6f2e8")
    for y in (0.9, 1.5):
        shelf(sp, -5.0, 9.0, y, STOCK, 0.34, 0.33)


def rx_counter(sp):
    for x, c in ((-9.5, "#f3ecd6"), (-6.0, "#376d8e"), (-2.0, "#f3ecd6"), (1.0, "#b54238")):
        panel(sp, x - 0.3, -8.5, x + 0.3, -8.0, c)


def cabinets(sp):
    for x in (-9.0, -3.5, 2.0):
        for y in (0.5, 1.05, 1.6):
            shelf(sp, x - 2.1, x + 2.1, y, ("#e4dfd4", "#d49a35", "#e4dfd4", "#8a929a"), 0.3, 0.22)


repaint(__file__, "kit_roadside_pharmacy", 8721, "The painted roadside pharmacy. The sign bands are blank.",
        rooms=((-14.68, 14.68, 0.0, 4.46, -11.68, 11.68),), sheet=1536, model=("sign_panel",), flat=("stock_a", "stock_b", "stock_c", "stock_d"),
        kinds=dict(tile="tile", stucco="plain"), skin=dict(shelf=stocked(STOCK[:4], 0.46), rx_white=stocked(("#f3f5f6", "#d49a35", "#376d8e"), 0.5)),
        extra=(("S", 11.865, front), ("W", -15.0, drive), ("N", -12.0, back), ("W", 14.68, east_inside), ("U", 1.2, rx_counter),
               ("S", -10.875, cabinets)))
