"""Branches Public Places — Roof Forest & Pond (35/36, <= 200 tris, 2 PARTS: kit_mast_beacon + Lamp):
Red aircraft-warning beacon on a short mast (`kit_mast_beacon`) with glowing dome (`Lamp`).

Short 1.60 m galvanized steel rooftop mast with bolted steel baseplate, twin base gusset
braces, conduit junction box, and red/orange beacon housing pedestal topped with a separate
lathed Fresnel red aviation-warning dome part named `Lamp` (emissive red material).
Origin on roof/ground at middle, +Z front. Every member >= 3 cm. At most 200 triangles.

Run with:  python3 art/build.py kit_mast_beacon
Writes mods/base/models/kit_mast_beacon.glb and art/data/kit_mast_beacon.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#343b42",           # roof baseplate, gusset braces & conduit box
    "galv_steel": "#949ca1",      # short tubular rooftop mast pipe
    "housing_red": "#9e2b22",     # aviation-red cast beacon base housing
    "lamp_red": "#ff2418",        # glowing Fresnel red aircraft-warning dome (`Lamp`)
}


def build():
    oc.reset()
    m = {}
    for role, c in COLOURS.items():
        rough = 0.14 if role == "lamp_red" else (0.42 if role in ("steel", "galv_steel") else 0.50)
        mat = oc.mat(role, c, rough=rough)
        if role == "lamp_red":
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.08, 0.04, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 2.6
        m[role] = mat

    b = Build("kit_mast_beacon", solid_name=None)
    b.first = m["galv_steel"]

    # --- 1. Short Rooftop Mast, Bolted Baseplate, Braces & Beacon Pedestal (116 tris) ---
    b.box((0.0, 0.02, 0.0), (0.38, 0.04, 0.38), m["steel"])          # roof flange plate (12)
    b.box((0.0, 0.08, 0.0), (0.20, 0.08, 0.20), m["steel"])          # collar hub (12)
    # Twin opposing base stabilizer struts (24).
    b.beam((-0.16, 0.04, 0.0), (-0.05, 0.36, 0.0), 0.036, 0.036, m["steel"])
    b.beam((0.16, 0.04, 0.0), (0.05, 0.36, 0.0), 0.036, 0.036, m["steel"])
    # Galvanized steel mast shaft (8-sided cylinder, y = 0.04..1.50, 28 tris).
    b.seen.disc(bl((0.0, 0.77, 0.0)), 0.055, 1.46, m["galv_steel"], axis="z", sides=8)
    # Conduit junction box mounted near mast base facing +Z (12 tris).
    b.box((0.0, 0.38, 0.085), (0.14, 0.18, 0.09), m["steel"])
    # Aviation-red cast beacon housing pedestal at mast top (y = 1.48..1.60, 28 tris).
    b.seen.disc(bl((0.0, 1.54, 0.0)), 0.115, 0.12, m["housing_red"], axis="z", sides=8)

    # --- 2. Separate Part: `Lamp` (glowing red Fresnel beacon dome, 62 tris) ---
    lamp = oc.Part("Lamp", origin=bl((0.0, 1.60, 0.0)))
    lamp.lathe((0.0, 0.0),
               [(1.60, 0.098), (1.72, 0.100), (1.80, 0.082), (1.855, 0.042), (1.875, 0.0)],
               8, m["lamp_red"])

    notes = (
        "Branches Roof Forest & Pond (35/36): Red aircraft-warning beacon on short mast "
        "(`kit_mast_beacon`, 0.38 x 0.38 x 1.88 m, +Z front, 2 parts: `kit_mast_beacon` + "
        "`Lamp`, <= 200 tris). Short galvanized steel rooftop mast with bolted flange, braces, "
        "conduit box, red cast pedestal, and separate emissive red Fresnel dome part `Lamp`."
    )
    record = oc.export("kit_mast_beacon", [b.seen, lamp], notes=notes)
    oc.preview("kit_mast_beacon", record["size_m"],
               shots=(("front", 30, 14), ("back", 210, 14)),
               middle=bl((0.0, 0.96, 0.0)))


if __name__ == "__main__":
    build()
