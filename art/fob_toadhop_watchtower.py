"""W-04 steel observation tower with a ladder to the cab floor hatch."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fob_toadhop_build as kit
from oc_painter import Skin, rgb


def paint(s, night):
    steel, rim, lens = kit.hardware(s, night)
    cab = kit.cladding(s, "guard cab", 3, 2.34, "#71775b", 109)
    kit.glass(cab, night, 0.17, 0.91, 2.83, 2.11, 3)
    cab.fill(kit.SLATE, cab.box(0, 0.08, 3, 0.73))
    kit.hazard(cab, 0, 0.13, 0.68, 0.52)
    kit.hazard(cab, 2.32, 0.13, 0.68, 0.52)
    kit.stencil(cab, "W-04", 1.5, 0.4, 1.34, 0.42)
    roof = kit.cladding(s, "roof", 3.5, 3.5, kit.STEEL, 45)
    shoe = kit.concrete(s, "pier", 0.48, 0.33, 135)
    red = kit.patch(s, "aviation red", 0.2, 0.2, 200, "#ed251c")
    red.light(red.box(0.035, 0.03, 0.075, 0.19), "#ffb998", 0.74)
    night[red] = lambda x, y: rgb("#ff2013")
    return steel, rim, lens, cab, roof, shoe, red


def model(s, parts, far):
    steel, rim, lens, cab, roof, shoe, red = [r.uv() for r in parts]
    k = Skin(s)
    for x in (-1.45, 1.45):
        for z in (-1.45, 1.45):
            k.box(x - 0.1, x + 0.1, 0 if far else 0.3, 4.22, z - 0.1, z + 0.1, rim, "NSEW")
            if not far:
                k.box(x - 0.24, x + 0.24, 0, 0.32, z - 0.24, z + 0.24, shoe)
        if far:
            # At the switch distance keep each X as two outward-facing ribbons.
            for d in (-1.45, 1.45):
                q = [(d, 2.31, x), (d, 2.52, x), (-d, 4.19, x), (-d, 3.98, x)]
                k.quad(q if x * d > 0 else q[::-1], steel)
                k.quad([(z, y, a) for a, y, z in (q if x * d < 0 else q[::-1])], steel)
        else:
            for d in (-1.45, 1.45):
                kit.beam(k, (x, 2.42, d), (x, 4.09, -d), 0.107, steel)
                kit.beam(k, (d, 2.42, x), (-d, 4.09, x), 0.107, steel)
    k.box(-1.75, 1.75, 4.2, 4.45, -1.75, 1.75, rim)
    k.box(-1.5, 1.5, 4.45, 6.79, -1.5, 1.5, cab, "NSEW")
    k.box(-1.75, 1.75, 6.79, 6.97, -1.75, 1.75, rim, uvs={"U": roof})
    k.box(-0.08, 0.08, 6.97, 8.3, -0.08, 0.08, steel, "NS" if far else "NSEW")
    k.box(-0.115, 0.115, 8.3, 8.5, -0.115, 0.115, red, "NSEW" if far else "NSEWU")
    k.box(-0.67, 0.67, 7.63, 7.79, -0.115, 0.115, rim, "NS" if far else "NSEWUD")
    if not far:
        # The X bracing starts above head height. Keep both centerlines open.
        boxes = [(-1.75, 1.75, 4.2, 4.45, -1.75, 1.75),
                 (-1.5, 1.5, 4.45, 6.79, -1.5, 1.5),
                 (-1.75, 1.75, 6.79, 6.97, -1.75, 1.75),
                 (-1.27, -0.63, 0, 4.2, -1.15, -1.09)]
        for x in (-1.45, 1.45):
            for z in (-1.45, 1.45):
                boxes.append((x - 0.24, x + 0.24, 0, 0.32, z - 0.24, z + 0.24))
                boxes.append((x - 0.1, x + 0.1, 0.32, 4.2, z - 0.1, z + 0.1))
        kit.solid(boxes)
        k.box(-0.32, 0.32, 6.97, 7.18, -0.32, 0.32, steel, "NSEWU")
        for x in (-1.23, -0.67):
            k.box(x - 0.033, x + 0.033, 0, 4.2, -1.15, -1.09, steel, "NSEW")
        for i in range(13):
            y = 0.31 + i * 0.3
            k.box(-1.23, -0.67, y, y + 0.04, -1.14, -1.1, steel, "NSUD")
        k.box(-1.38, -0.52, 4.15, 4.2, -1.32, -0.44, steel, "NSEWD")
        for x in (-1.08, 1.08):
            k.box(x - 0.04, x + 0.04, 6.97, 7.2, 1.49, 1.59, rim, "NSEW")
            k.box(x - 0.32, x + 0.32, 7.1, 7.46, 1.43, 1.61, rim)
            # Canted lens throws the light toward the foot of the tower.
            k.quad([(x - 0.27, 7.14, 1.62), (x + 0.27, 7.14, 1.62),
                    (x + 0.27, 7.42, 1.73), (x - 0.27, 7.42, 1.73)], lens)
    else:
        for x in (-1.08, 1.08):
            k.south(x - 0.31, x + 0.31, 6.97, 7.4, 1.6, lens)
    return {"": k}


if __name__ == "__main__":
    kit.build(__file__, "Toadhop Watchtower", [3.5, 8.5, 3.5], 5200, 412, (512, 512), paint, model)
