"""Walaby's double-sided highway fuel dispenser (base:walabys_pump):
maroon-and-gold cabinet with digital price/gallon display, twin grade buttons,
overhead hose arch, and detachable `cabinet`, `header`, and `hose_r` parts so
ramming an island breaks pumps apart (and can trigger an explosion hook).

Run with: python art/build.py walabys_pump
Writes mods/base/models/walabys_pump.glb, art/data/walabys_pump.json and previews.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def build():
    oc.reset()

    maroon = oc.mat("maroon", "#5c161e", rough=0.42)
    gold = oc.mat("gold", "#e5a428", rough=0.36)
    cream = oc.mat("cream", "#f2eadc", rough=0.52)
    dark = oc.mat("trim", "#1e2024", rough=0.72)
    screen = oc.mat("screen", "#9ad9c9", rough=0.20)
    green_nozzle = oc.mat("diesel", "#2b7a3d", rough=0.45)

    parts = []

    def part(name, origin, parent=None):
        p = oc.Part(name, origin, parent)
        parts.append(p)
        return p

    base = part("cabinet", (0.0, 0.0, 0.0))
    base.box((0.0, 0.0, 0.05), (0.96, 0.58, 0.10), dark)
    base.box((0.0, 0.0, 0.78), (0.88, 0.50, 1.36), cream)
    base.box((0.0, 0.0, 0.42), (0.90, 0.52, 0.62), maroon)

    # Both forecourt faces (-X and +X, since drive lanes run along Y on either side of island)
    for sx in (-1, 1):
        base.box((sx * 0.445, 0.0, 1.08), (0.02, 0.36, 0.32), dark)
        base.box((sx * 0.456, 0.0, 1.13), (0.01, 0.24, 0.13), screen)
        for gy, mat in ((-0.11, gold), (0.0, gold), (0.11, green_nozzle)):
            base.box((sx * 0.456, gy, 0.97), (0.012, 0.075, 0.075), mat)

    # Top-heavy branded valance arch (snaps off on impact)
    header = part("header", (0.0, 0.0, 1.46), base)
    for sy in (-0.21, 0.21):
        header.box((0.0, sy, 1.72), (0.14, 0.08, 0.52), dark)
    header.box((0.0, 0.0, 2.06), (0.98, 0.56, 0.34), maroon)
    header.box((0.0, 0.0, 1.93), (1.00, 0.58, 0.07), gold)

    # Side-holstered nozzle & hanging rubber hose loop
    hose = part("hose_r", (0.0, 0.27, 1.32), base)
    hose.box((0.0, 0.28, 1.08), (0.16, 0.09, 0.22), dark)
    hose.beam((0.0, 0.24, 1.88), (0.0, 0.34, 0.62), 0.036, 0.036, dark)
    hose.beam((0.0, 0.34, 0.62), (0.0, 0.28, 1.06), 0.036, 0.036, dark)

    record = oc.export("walabys_pump", parts, notes=(
        "Walaby's double-sided highway fuel dispenser (2.23 m tall): breakable cabinet, "
        "maroon/gold valance header, and hanging fuel hose."
    ))
    oc.preview("walabys_pump", record["size_m"], shots=(("front", 40, 16), ("back", 220, 16)), middle=(0, 0, 1.1))


build()
