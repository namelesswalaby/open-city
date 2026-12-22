"""Sack of cement gone hard in the rain with split kraft paper wrapper (loose theme park piece).

Single-part ~0.88 x 0.54 x 0.26 m petrified paper cement bag resting flat on Z = 0:
- Slumped asymmetric pillow profile (flatter at one dropped end, humped off-centre) with pinched
  stitched kraft-paper ears at the ends and a faded red-and-cream printed band across one half.
- Rotted torn burst along one corner and flank where the rain-hardened grey cement stone lump
  bulges out of the split paper bag.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc


def build():
    oc.reset()
    m = {
        "paper": oc.mat("paper", "#a6855b", rough=0.88),
        "paper_dark": oc.mat("paper_dark", "#785d3d", rough=0.92),
        "cement": oc.mat("cement", "#8b8d88", rough=0.93),
        "cement_light": oc.mat("cement_light", "#a3a59f", rough=0.90),
        "brand": oc.mat("brand", "#a83a2c", rough=0.84),
        "label": oc.mat("label", "#dfd8c6", rough=0.85),
    }

    p = oc.Part("park_cement_sack")

    # Slumped petrified sack body resting strictly on Z = 0.00 along Y (-0.42 .. +0.42)
    # Front-end pinched stitched paper ear (-0.45 .. -0.34)
    p.loft((-0.45, 0.01, 0.07, 0.24), (-0.33, 0.00, 0.17, 0.255), m["paper_dark"], cx=-0.01)
    # Front-middle slumped section (-0.33 .. -0.04) — split open on the -X side!
    p.loft((-0.33, 0.00, 0.17, 0.255), (-0.04, 0.00, 0.24, 0.265), m["paper"],
           faces={"bottom": m["paper_dark"], "right": m["cement"]}, cx=0.01)
    # Humped rear-middle section (-0.04 .. +0.28)
    p.loft((-0.04, 0.00, 0.24, 0.265), (0.28, 0.00, 0.21, 0.25), m["paper"],
           faces={"bottom": m["paper_dark"]}, cx=0.015)
    # Back-end pinched stitched paper ear (+0.28 .. +0.44)
    p.loft((0.28, 0.00, 0.21, 0.25), (0.44, 0.01, 0.08, 0.225), m["paper_dark"], cx=-0.005)

    # Hardened grey cement lump bulging asymmetrically out of the split front-right (-X/-Y) tear!
    p.prism((-0.14, -0.17, 0.02, 0.26, 0.34), (-0.12, -0.15, 0.245, 0.21, 0.27), m["cement"])
    p.prism((-0.09, -0.14, 0.22, 0.18, 0.22), (-0.07, -0.13, 0.26, 0.11, 0.14), m["cement_light"])
    # Torn curled kraft-paper flaps hugging the burst cement seam
    p.beam((-0.22, -0.30, 0.16), (-0.02, -0.02, 0.252), 0.07, 0.02, m["paper"])
    p.beam((-0.23, -0.01, 0.16), (-0.18, -0.26, 0.13), 0.055, 0.02, m["paper_dark"])

    # Faded printed red-and-cream Portland cement brand band on the intact (+X/+Y) half of the bag
    p.prism((0.08, 0.11, 0.215, 0.31, 0.26), (0.07, 0.10, 0.246, 0.27, 0.22), m["label"])
    p.box((0.075, 0.105, 0.248), (0.24, 0.09, 0.015), m["brand"])

    notes = (
        "Rain-hardened petrified sack of cement with split kraft paper bag (0.89 x 0.55 x 0.26 m, "
        "single loose piece grounded flat at Z = 0). Slumped asymmetric pillow shape with pinched "
        "stitched paper ears, faded red-and-cream printed label band on one half, and a burst "
        "corner revealing the lumpy grey hardened cement block inside."
    )
    record = oc.export("park_cement_sack", [p], notes=notes)
    oc.preview("park_cement_sack", [1.15, 1.15, record["size_m"][2]], shots=(("front", 36, 26), ("back", 216, 26)))


if __name__ == "__main__":
    build()
