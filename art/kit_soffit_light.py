"""Trailhead Lot Kit (8/10, <= 200 tris, TWO PARTS: `kit_soffit_light` and `Lamp`):
Vandal-proof ceiling soffit light for the concrete overhang (`kit_soffit_light`).

Low 0.50 m diameter die-cast aluminum housing hanging below its mounting plate and steel
conduit stub (y = 0.00 at ceiling soffit down to y = -0.34 m), with a heavy crossed steel
wire guard protecting the 0.42 m polycarbonate diffuser lens (`Lamp`, separate part so Claude
makes it glow). Every bar >= 3.2 cm.

Run with:  python3 art/build.py kit_soffit_light
Writes mods/base/models/kit_soffit_light.glb and art/data/kit_soffit_light.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "housing": "#363c42",     # dark vandal-proof die-cast aluminum cylinder
    "conduit": "#70777d",     # galvanized steel conduit stub & mounting box
    "guard": "#23272b",       # heavy dark-steel wire guard cage
    "lamp": "#f7f1d8",        # frosted warm-white diffuser face (`Lamp` part)
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.25 if role == "lamp" else 0.50) for role, c in COLOURS.items()}

    # --- Part 1: Fixture Housing, Conduit Stub & Wire Guard (mounting plane at y = 0.00) ---
    body = oc.Part("kit_soffit_light", origin=bl((0.0, 0.0, 0.0)))
    # Ceiling junction flange + horizontal soffit conduit stub + vertical drop stem.
    box(body, (0.0, -0.02, 0.0), (0.16, 0.04, 0.16), m["conduit"])
    box(body, (0.15, -0.02, 0.0), (0.26, 0.04, 0.04), m["conduit"])
    box(body, (0.0, -0.105, 0.0), (0.055, 0.15, 0.055), m["conduit"])

    # Low 0.50 m across vandal-proof cylinder housing (y = -0.26 .. -0.17, 10 sides = 36 tris).
    body.disc(bl((0.0, -0.215, 0.0)), 0.25, 0.09, m["housing"], axis="z", sides=10)

    # Heavy steel wire guard cage below the lamp diffuser (all bars >= 3.2 cm).
    box(body, (0.0, -0.324, 0.0), (0.50, 0.032, 0.032), m["guard"])
    box(body, (0.0, -0.324, 0.0), (0.032, 0.032, 0.50), m["guard"])
    for x, z in ((-0.234, 0.0), (0.234, 0.0), (0.0, -0.234), (0.0, 0.234)):
        box(body, (x, -0.282, z), (0.034, 0.095, 0.034), m["guard"])

    # --- Part 2: Glowing Diffuser Lens (`Lamp`, 0.42 m across, y = -0.305 .. -0.255) ---
    lamp = oc.Part("Lamp", origin=bl((0.0, 0.0, 0.0)))
    lamp.disc(bl((0.0, -0.280, 0.0)), 0.21, 0.05, m["lamp"], axis="z", sides=10)

    notes = (
        "Trailhead Lot Kit (8/10): Vandal-proof ceiling soffit light (`kit_soffit_light`, "
        "0.53 x 0.50 x 0.34 m, y = -0.34 .. 0.00 m with mounting plate at y = 0, two parts "
        "`kit_soffit_light` + `Lamp`, <= 200 tris). Low 0.50 m cylinder housing with galvanized "
        "conduit stub above, heavy crossed wire guard below, and separate `Lamp` diffuser face."
    )
    record = oc.export("kit_soffit_light", [body, lamp], notes=notes)
    oc.preview("kit_soffit_light", record["size_m"],
               shots=(("front", 35, -26), ("back", 215, 24)),
               middle=bl((0.0, -0.17, 0.0)))


if __name__ == "__main__":
    build()
