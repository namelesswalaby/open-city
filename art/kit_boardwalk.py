"""Branches Public Places — Roof Forest & Pond (30/36, <= 1500 tris, 2 PARTS: kit_boardwalk + Rail):
Timber boardwalk section (`kit_boardwalk`) with removable side guardrail (`Rail`).

4.00 m long (X: -2.00..+2.00, made to join end-to-end) x 1.80 m wide (Z: -0.90..+0.90)
weathered cedar boardwalk on short pier posts and concrete footers (deck surface at y = 0.40 m),
with 20 transverse planks spaced on a clean 0.20 m tiling pitch, side toe curbs, and a
matching timber-and-steel side guardrail along the +Z edge as a separate part named `Rail`.
Origin on ground at middle, +Z railed overlook side. Every member >= 3 cm. No text or logo.

Run with:  python3 art/build.py kit_boardwalk
Writes mods/base/models/kit_boardwalk.glb and art/data/kit_boardwalk.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#7d5b3e",            # primary weathered cedar decking & posts
    "cedar_weathered": "#8e6e51",  # alternating sun-silvered planks & handrail
    "cedar_dark": "#5e432c",       # structural under-deck stringers & sleepers
    "concrete": "#8e8c84",         # precast pier footers
    "steel": "#343b42",            # post mounting brackets & tension rails
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45 if role == "steel" else 0.88)
         for role, c in COLOURS.items()}
    b = Build("kit_boardwalk", solid_name=None)
    b.first = m["cedar"]

    # --- 1. Short Pier Posts, Concrete Footers & Under-Deck Frame (4.00 m tiling repeat) ---
    for px in (-1.65, 0.0, 1.65):
        for sz in (-0.72, 0.72):
            b.box((px, 0.04, sz), (0.22, 0.08, 0.22), m["concrete"])     # pier footer block
            b.box((px, 0.17, sz), (0.14, 0.24, 0.14), m["cedar_dark"])   # short timber post
        # Transverse sleeper beam spanning Z across each post pair.
        b.box((px, 0.25, 0.0), (0.12, 0.12, 1.68), m["cedar_dark"])
    # Three full-length longitudinal stringers (exact 4.00 m X span for seamless end-to-end tiling).
    for sz in (-0.68, 0.0, 0.68):
        b.box((0.0, 0.31, sz), (4.00, 0.11, 0.09), m["cedar_dark"])

    # --- 2. Transverse Boardwalk Deck Planks (20 boards at 0.20 m pitch -> exact 4.00 m repeat) ---
    for i in range(20):
        x = -1.90 + i * 0.20
        pmat = m["cedar"] if (i % 3 != 1) else m["cedar_weathered"]
        b.box((x, 0.382, 0.0), (0.18, 0.044, 1.80), pmat)
    # Low timber toe curbs along both edges of the deck (y = 0.404 .. 0.464).
    for sz in (-0.855, 0.855):
        b.box((0.0, 0.434, sz), (4.00, 0.06, 0.08), m["cedar_dark"])

    # --- 3. Second Part: `Rail` (timber & steel guardrail along +Z side, exact 4.00 m span) ---
    rail = oc.Part("Rail", origin=bl((0.0, 0.40, 0.855)))
    for px in (-1.65, 0.0, 1.65):
        # Timber guardrail post rising 1.05 m above the 0.40 m deck.
        rail.box(bl((px, 0.90, 0.855)), (0.10, 0.10, 1.06), m["cedar"])
        # Dark steel mounting shoe clamping post to outer deck curb/stringer.
        rail.box(bl((px, 0.36, 0.905)), (0.12, 0.036, 0.20), m["steel"])
    # Wide smooth cedar handrail cap (exact 4.00 m span to join end-to-end).
    rail.box(bl((0.0, 1.45, 0.855)), (4.00, 0.125, 0.055), m["cedar_weathered"])
    # Upper mid-rail in cedar + two dark-steel horizontal safety rails (>= 3.2 cm).
    rail.box(bl((0.0, 1.12, 0.855)), (4.00, 0.050, 0.055), m["cedar"])
    for ry in (0.86, 0.64):
        rail.box(bl((0.0, ry, 0.855)), (4.00, 0.034, 0.034), m["steel"])

    notes = (
        "Branches Roof Forest & Pond (30/36): Tiling timber boardwalk section (`kit_boardwalk`, "
        "4.00 x 1.84 x 1.48 m, +Z railed overlook side, 2 parts: `kit_boardwalk` + `Rail`, "
        "<= 1500 tris). 4.00 m long x 1.80 m wide cedar deck on short posts and concrete footers "
        "built to join seamlessly end-to-end, with side guardrail as separate part `Rail`."
    )
    record = oc.export("kit_boardwalk", [b.seen, rail], notes=notes)
    oc.preview("kit_boardwalk", record["size_m"],
               shots=(("front", 32, 20), ("back", 212, 20)),
               middle=bl((0.0, 0.65, 0.0)))


if __name__ == "__main__":
    build()
