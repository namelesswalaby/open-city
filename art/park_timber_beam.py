"""Heavy notched trestle timber beam with bolted steel splice plate (loose theme park piece).

Single-part 3.60 m structural baulk timber lying horizontal on Z = 0:
- Three slightly cambered rough-sawn brown timber sections so the beam does not look machined,
  with a cut half-lap mortise notch at the front (-Y) end exposing paler raw heartwood.
- Off-centre galvanized steel splice plate with four hex bolt heads, a dark iron end-band near
  the back (+Y) end, and a painted lumber-mill grade mark on the end grain.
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
        "wood": oc.mat("wood", "#765334", rough=0.88),
        "heartwood": oc.mat("heartwood", "#b58b58", rough=0.84),
        "wood_dark": oc.mat("wood_dark", "#563b23", rough=0.90),
        "metal": oc.mat("metal", "#52585e", rough=0.58),
        "steel": oc.mat("steel", "#9da4aa", rough=0.45),
        "paint": oc.mat("paint", "#b5382a", rough=0.75),
    }

    p = oc.Part("park_timber_beam")

    # Main heavy timber baulk (~0.30 m wide x 0.28 m tall, y = -1.80 .. +1.80, resting on Z = 0.00)
    # Front (-Y = -1.80 .. -1.32): cut half-lap tenon notch (0.14 m high, raw heartwood top & shoulder!)
    p.loft((-1.80, 0.0, 0.14, 0.148), (-1.32, 0.0, 0.14, 0.150), m["wood"],
           faces={"top": m["heartwood"], "front": m["heartwood"]})
    # Middle-front section (-1.32 .. +0.25) with slight natural bow/twist in width & subtle 1 cm crown
    p.loft((-1.32, 0.0, 0.28, 0.150), (0.25, 0.0, 0.29, 0.154), m["wood"],
           faces={"front": m["heartwood"]})
    # Back section (+0.25 .. +1.80) tapering slightly to +1.80 with darker weathered underside/back
    p.loft((0.25, 0.0, 0.29, 0.154), (1.80, 0.0, 0.275, 0.146), m["wood"],
           faces={"back": m["heartwood"], "right": m["wood_dark"]})

    # Asymmetric chamfered mortise pocket cut into top face near y = +0.92
    p.box((0.03, 0.92, 0.276), (0.14, 0.24, 0.03), m["wood_dark"])

    # Off-centre bolted steel gusset splice plate on both sides at y = +0.18
    p.box((0.0, 0.18, 0.145), (0.33, 0.46, 0.19), m["metal"])
    for by in (0.04, 0.32):
        for bz in (0.09, 0.20):
            p.box((0.0, by, bz), (0.36, 0.04, 0.04), m["steel"])

    # Rusty iron anti-split binding strap near back end (y = +1.56) & red mill grade dab on +Y end
    p.box((0.0, 1.56, 0.138), (0.308, 0.07, 0.284), m["metal"])
    p.box((-0.05, 1.805, 0.17), (0.11, 0.015, 0.09), m["paint"])

    notes = (
        "Heavy notched trestle timber beam (3.60 x 0.36 x 0.29 m, single loose piece grounded "
        "at Z = 0). Rough-sawn weathered brown baulk with half-lap tenon notch exposing pale "
        "heartwood at one end, off-centre bolted steel splice plate, mortise pocket, iron "
        "anti-split strap, and painted lumber-mill end mark."
    )
    record = oc.export("park_timber_beam", [p], notes=notes)
    oc.preview("park_timber_beam", record["size_m"], shots=(("front", 38, 20), ("back", 218, 20)))


if __name__ == "__main__":
    build()
