"""Standing List Round 5: Oxgate Neighbourhood Park Shelter House (`oxgate_park_shelter`).

Design sheet: staging/gemini/design_oxgate_park_shelter.md
12.0 x 9.0 m 1936 WPA Indiana-limestone & heavy-timber neighbourhood park pavilion (+Z park walk
and ballfield front, -Z playground & shade-tree back):
  * West coursed Indiana-limestone outdoor fireplace hearth & battered chimney (6.20 m) flanked by
    twin grounded cast-iron charcoal pedestal grills.
  * Center-west open-sided heavy-timber picnic pavilion on four oak posts with coursed limestone
    pier bases, 45-degree timber knee braces, exposed tie beams, and four grounded heavy-timber
    park picnic tables (2 x 2 layout with wide step-free walkways).
  * East coursed Indiana-limestone restroom & ballfield concession core: open serving hatch with
    oak ledge, rolled steel shutter hood, blank menu `sign_panel`, interior stainless prep bench
    & cooler, rear park-crew door (-Z), step-free public restroom alcove (+Z) with interior
    privacy baffle & sink, high frosted east clerestory windows, and sheltered pavilion-side
    2030 solar drinking fountain & bottle-filler / park air-quality readout kiosk.
  * Continuous hipped dark-shingle roof crowned by a louvered oxidized-copper park cupola and a
    front-facing blank park-name `sign_panel` fascia plaque.

Run with Blender (or move to art/ and run `python3 art/build.py oxgate_park_shelter`).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for candidate in (
    os.path.join(HERE, "lib"),
    os.path.join(HERE, "..", "..", "art", "lib"),
):
    if os.path.isdir(candidate) and candidate not in sys.path:
        sys.path.insert(0, candidate)
sys.dont_write_bytecode = True

import oc_build as oc
from oc_game import Build


COLOURS = {
    "limestone": "#cec5b0",
    "limestone_dark": "#a89f8c",
    "concrete": "#9e9b93",
    "firebrick": "#3c3633",
    "oak_dark": "#5e432d",
    "cedar": "#996d44",
    "roof_shingle": "#44474a",
    "roof_trim": "#323538",
    "copper_patina": "#5c8a78",
    "iron": "#2f3338",
    "stainless": "#b8c0c7",
    "glass_frosted": "#7d96a1",
    "plaster_in": "#e3ded2",
    "cooler_blue": "#36617d",
    "lamp_warm": "#f5e2a4",
    "screen_teal": "#2ec4b6",
    "sign_panel": "#f0ece0",
}


def add_picnic_table(b, cx, cz, y0, m_cedar, m_oak):
    """Grounded heavy-timber park picnic table (1.90 m along X x 1.46 m along Z)."""
    # Tabletop (solid=True) + twin side benches (solid=True)
    b.box((cx, y0 + 0.74, cz), (1.90, 0.06, 0.72), m_cedar, solid=True)
    b.box((cx, y0 + 0.42, cz - 0.56), (1.90, 0.055, 0.26), m_cedar, solid=True)
    b.box((cx, y0 + 0.42, cz + 0.56), (1.90, 0.055, 0.26), m_cedar, solid=True)
    # Two grounded A-frame leg & bench-support assemblies (zero floating benches)
    for lx in (cx - 0.64, cx + 0.64):
        b.box((lx, y0 + 0.36, cz), (0.075, 0.08, 1.32), m_oak)
        b.beam((lx, y0 + 0.02, cz - 0.54), (lx, y0 + 0.72, cz - 0.20), 0.075, 0.075, m_oak)
        b.beam((lx, y0 + 0.02, cz + 0.54), (lx, y0 + 0.72, cz + 0.20), 0.075, 0.075, m_oak)


def add_pedestal_grill(b, cx, cz, y0, m_iron, m_steel):
    """Grounded cast-iron park pedestal charcoal grill."""
    b.box((cx, y0 + 0.40, cz), (0.09, 0.80, 0.09), m_iron, solid=True)
    b.box((cx, y0 + 0.89, cz), (0.48, 0.20, 0.36), m_iron, solid=True)
    b.box((cx, y0 + 1.01, cz), (0.44, 0.04, 0.32), m_steel)


def build():
    oc.reset()
    shiny = ("iron", "stainless", "glass_frosted", "copper_patina", "cooler_blue", "lamp_warm", "screen_teal")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}

    b = Build("oxgate_park_shelter")
    b.first = m["limestone"]

    # Footprint: 12.00 m wide (-6.00..+6.00) x 9.00 m deep (-4.50..+4.50)
    FLOOR_Y = 0.05
    EAVE_Y = 3.00
    RIDGE_Y = 5.35

    # --- 1. Limestone Footing Skirt & Flush Step-Free Pavilion Slab ---
    b.box((0.0, -0.225, 0.0), (12.00, 0.45, 9.00), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (12.00, FLOOR_Y, 9.00), m["concrete"], solid=True)

    # --- 2. West Coursed Limestone Hearth Fireplace, Battered Chimney & Pedestal Grills ---
    # Hearth stone floor apron facing east into pavilion
    b.box((-4.35, FLOOR_Y + 0.03, 0.0), (0.48, 0.06, 2.00), m["limestone_dark"], solid=True)
    # Chimney base back wall (x = -5.75..-5.18) + firebox side cheeks (z = +/-0.82)
    b.box((-5.465, FLOOR_Y + 1.45, 0.0), (0.57, 2.90, 2.30), m["limestone"], solid=True)
    for sz in (-0.82, 0.82):
        b.box((-4.865, FLOOR_Y + 0.72, sz), (0.63, 1.44, 0.66), m["limestone"], solid=True)
    # Raised hearth base, dark firebrick recess, iron log grate, stone lintel, upper breast, & mantel
    b.box((-4.865, FLOOR_Y + 0.08, 0.0), (0.63, 0.16, 0.98), m["limestone_dark"], solid=True)
    b.box((-5.16, FLOOR_Y + 0.62, 0.0), (0.06, 0.92, 0.96), m["firebrick"])
    b.box((-4.88, FLOOR_Y + 0.22, 0.0), (0.38, 0.06, 0.64), m["iron"])
    b.box((-4.865, FLOOR_Y + 2.18, 0.0), (0.63, 1.46, 2.30), m["limestone"], solid=True)
    b.box((-4.44, FLOOR_Y + 1.60, 0.0), (0.28, 0.12, 2.42), m["limestone_dark"])
    # Darker plinth band around west/north/south base of chimney breast
    b.box((-5.76, FLOOR_Y + 0.30, 0.0), (0.05, 0.60, 2.34), m["limestone_dark"])

    # Battered limestone upper chimney shaft rising cleanly through west hip roof to cap (y = 6.20 m)
    b.seen.prism((-5.15, 0.0, 2.95, 1.18, 2.16), (-5.15, 0.0, 6.06, 0.86, 1.34), m["limestone"])
    b.solid.prism((-5.15, 0.0, 2.98, 1.10, 2.08), (-5.15, 0.0, 6.00, 0.78, 1.26), b.first)
    b.box((-5.15, 6.13, 0.0), (1.02, 0.14, 1.50), m["limestone_dark"])
    b.box((-5.15, 6.26, 0.0), (0.48, 0.14, 0.72), m["firebrick"])

    # Twin grounded cast-iron park pedestal charcoal grills flanking west hearth
    add_pedestal_grill(b, -5.45, 2.90, FLOOR_Y, m["iron"], m["stainless"])
    add_pedestal_grill(b, -5.45, -2.90, FLOOR_Y, m["iron"], m["stainless"])

    # --- 3. Open-Sided Heavy-Timber Picnic Pavilion (Posts, Beams, Braces & 4 Picnic Tables) ---
    for px in (-4.35, -1.40):
        for pz in (-3.90, 3.90):
            # Coursed limestone pier base + cap + heavy oak post
            b.box((px, FLOOR_Y + 0.44, pz), (0.46, 0.88, 0.46), m["limestone"], solid=True)
            b.box((px, FLOOR_Y + 0.92, pz), (0.54, 0.08, 0.54), m["limestone_dark"])
            b.box((px, FLOOR_Y + 1.90, pz), (0.22, 1.88, 0.22), m["oak_dark"], solid=True)
            # 45-degree WPA timber knee braces along eaves beam and inward along tie beam
            for dx_b in (-0.52, 0.52):
                if px + dx_b >= -4.95:
                    b.beam((px, 2.34, pz), (px + dx_b, 2.84, pz), 0.10, 0.10, m["oak_dark"])
            dz_in = -0.52 if pz > 0 else 0.52
            b.beam((px, 2.34, pz), (px, 2.84, pz + dz_in), 0.10, 0.10, m["oak_dark"])

    # Perimeter & interior heavy-timber oak eaves & tie beams (y = 2.88 m)
    b.box((-1.42, 2.88, 3.90), (6.26, 0.24, 0.22), m["oak_dark"], solid=True)
    b.box((-1.42, 2.88, -3.90), (6.26, 0.24, 0.22), m["oak_dark"], solid=True)
    b.box((-4.35, 2.88, 0.0), (0.22, 0.24, 8.02), m["oak_dark"], solid=True)
    b.box((-1.40, 2.88, 0.0), (0.20, 0.22, 7.60), m["oak_dark"])
    b.box((-1.42, 2.88, 0.0), (5.80, 0.20, 0.20), m["oak_dark"])

    # Two warm park pavilion overhead pendant lights along central spine beam
    for lx in (-2.85, 0.05):
        b.box((lx, 2.74, 0.0), (0.26, 0.08, 0.26), m["iron"])
        b.box((lx, 2.66, 0.0), (0.12, 0.10, 0.12), m["lamp_warm"])

    # Four grounded heavy-timber picnic tables (2 x 2 grid with >= 1.40 m clear aisles)
    for tx in (-2.85, 0.05):
        for tz in (-1.75, 1.75):
            add_picnic_table(b, tx, tz, FLOOR_Y, m["cedar"], m["oak_dark"])

    # --- 4. East Coursed Indiana-Limestone Restroom & Ballfield Concession Core ---
    CX0, CX1 = 1.60, 5.80        # 4.20 m wide
    CZ0, CZ1 = -3.90, 3.90       # 7.80 m deep
    WT = 0.30
    CORE_H = EAVE_Y

    # Core flat ceiling slab (y = 2.86..2.98 m)
    b.box((0.5 * (CX0 + CX1), 2.92, 0.0), (CX1 - CX0 - 0.10, 0.12, CZ1 - CZ0 - 0.10), m["plaster_in"], solid=True)

    # South front wall (+Z, z = +3.75): concession hatch (+2.85, 1.70 x 1.04) + restroom entry (+4.80, 1.20 x 2.20)
    front_gaps = [
        (2.85, 1.70, 0.98, 2.02),
        (4.80, 1.20, FLOOR_Y, FLOOR_Y + 2.20),
    ]
    b.wall("x", CZ1 - WT / 2.0, CX0, CX1, CORE_H, m["limestone"], gaps=front_gaps, thick=WT, bottom=FLOOR_Y, solid=True)
    # Front darker limestone plinth band (cleanly broken at restroom doorway x = +4.20..+5.40)
    b.box((2.88, FLOOR_Y + 0.30, CZ1 + 0.02), (2.60, 0.60, 0.04), m["limestone_dark"])
    b.box((5.61, FLOOR_Y + 0.30, CZ1 + 0.02), (0.42, 0.60, 0.04), m["limestone_dark"])

    # North rear wall (-Z, z = -3.75): park-crew equipment door (+2.85, 1.10 x 2.15)
    rear_gaps = [(2.85, 1.10, FLOOR_Y, FLOOR_Y + 2.15)]
    b.wall("x", CZ0 + WT / 2.0, CX0, CX1, CORE_H, m["limestone"], gaps=rear_gaps, thick=WT, bottom=FLOOR_Y, solid=True)
    b.box((1.94, FLOOR_Y + 0.30, CZ0 - 0.02), (0.72, 0.60, 0.04), m["limestone_dark"])
    b.box((4.61, FLOOR_Y + 0.30, CZ0 - 0.02), (2.42, 0.60, 0.04), m["limestone_dark"])

    # East wall (+X, x = +5.65): twin high frosted clerestory restroom windows (z = -1.65, +1.65)
    east_gaps = [(-1.65, 1.20, 2.05, 2.65), (1.65, 1.20, 2.05, 2.65)]
    b.wall("z", CX1 - WT / 2.0, CZ0 + WT, CZ1 - WT, CORE_H, m["limestone"], gaps=east_gaps, thick=WT, bottom=FLOOR_Y, solid=True)
    b.box((CX1 + 0.02, FLOOR_Y + 0.30, 0.0), (0.04, 0.60, CZ1 - CZ0 + 0.04), m["limestone_dark"])
    for wz in (-1.65, 1.65):
        b.box((CX1 - WT / 2.0, 2.35, wz), (WT + 0.04, 0.60, 1.20), m["oak_dark"])
        b.box((CX1 - WT / 2.0, 2.35, wz), (WT + 0.065, 0.48, 1.08), m["glass_frosted"])

    # West core wall (-X, x = +1.75, facing into picnic pavilion)
    b.wall("z", CX0 + WT / 2.0, CZ0 + WT, CZ1 - WT, CORE_H, m["limestone"], thick=WT, bottom=FLOOR_Y, solid=True)
    b.box((CX0 - 0.02, FLOOR_Y + 0.30, 0.0), (0.04, 0.60, CZ1 - CZ0 + 0.04), m["limestone_dark"])

    # Interior dividing wall separating concession room (west) and public restroom vestibule (east)
    b.wall("z", 3.95, CZ0 + WT, CZ1 - WT, 2.86, m["limestone"], thick=0.22, bottom=FLOOR_Y, solid=True)

    # Concession hatch oak serving shelf, steel roll-up shutter hood, & blank menu sign_panel
    b.box((2.85, 0.95, CZ1 + 0.08), (1.84, 0.07, 0.44), m["oak_dark"], solid=True)
    b.box((2.85, 2.10, CZ1 + 0.08), (1.80, 0.20, 0.22), m["iron"])
    b.box((2.85, 2.52, CZ1 + 0.025), (1.42, 0.46, 0.045), m["oak_dark"])
    b.box((2.85, 2.52, CZ1 + 0.05), (1.30, 0.36, 0.04), m["sign_panel"])

    # Restroom front stone lintel & blank restroom sign_panel plaque
    b.box((4.80, 2.31, CZ1 + 0.02), (1.38, 0.12, 0.06), m["limestone_dark"])
    b.box((4.80, 2.56, CZ1 + 0.025), (0.64, 0.26, 0.045), m["oak_dark"])
    b.box((4.80, 2.56, CZ1 + 0.05), (0.54, 0.18, 0.04), m["sign_panel"])
    # Rear equipment door stone lintel
    b.box((2.85, 2.26, CZ0 - 0.02), (1.28, 0.12, 0.06), m["limestone_dark"])

    # Concession interior fixtures (stainless prep counter, cooler, ceiling lamp)
    b.box((2.28, FLOOR_Y + 0.44, -0.35), (0.66, 0.88, 2.40), m["oak_dark"], solid=True)
    b.box((2.28, FLOOR_Y + 0.90, -0.35), (0.72, 0.05, 2.46), m["stainless"])
    b.box((3.40, FLOOR_Y + 0.92, -1.60), (0.72, 1.84, 0.86), m["cooler_blue"], solid=True)
    b.box((2.85, 2.78, 0.50), (0.48, 0.08, 0.24), m["lamp_warm"])

    # Restroom interior privacy baffle, stainless sink + mirror, & warm ceiling globe
    b.box((4.52, FLOOR_Y + 1.15, 2.40), (0.94, 2.30, 0.18), m["limestone"], solid=True)
    b.box((5.28, FLOOR_Y + 0.78, -0.60), (0.44, 0.24, 0.68), m["stainless"], solid=True)
    b.box((5.46, FLOOR_Y + 1.46, -0.60), (0.04, 0.72, 0.56), m["glass_frosted"])
    b.box((4.80, 2.78, 0.20), (0.34, 0.08, 0.34), m["lamp_warm"])

    # USABLE #3 (One Note Different, 2030): Pavilion-side drinking fountain & bottle-filler / AQI kiosk
    fx, fz = 1.44, 1.90
    b.box((fx, FLOOR_Y + 0.52, fz), (0.32, 1.04, 0.92), m["iron"], solid=True)
    b.box((fx - 0.14, FLOOR_Y + 0.70, fz + 0.24), (0.34, 0.16, 0.34), m["stainless"], solid=True)
    b.box((fx - 0.14, FLOOR_Y + 0.94, fz - 0.22), (0.34, 0.16, 0.34), m["stainless"], solid=True)
    b.box((fx, FLOOR_Y + 1.38, fz - 0.18), (0.28, 0.68, 0.44), m["stainless"])
    b.box((fx - 0.13, FLOOR_Y + 1.42, fz - 0.18), (0.05, 0.42, 0.26), m["iron"])      # bottle-fill alcove
    b.box((fx, FLOOR_Y + 1.88, fz), (0.24, 0.34, 0.68), m["iron"])                     # 2030 solar AQI hood
    b.box((fx - 0.13, FLOOR_Y + 1.88, fz), (0.04, 0.22, 0.54), m["screen_teal"])       # AQI & bottle counter

    # --- 5. Continuous Hipped Shingle Roof, Park-Name Fascia Sign, & Louvered Cupola ---
    # Hipped roof prism covering x = -5.65..+6.15, z = -4.60..+4.60 (ridge x = -2.35..+2.85, y = 5.35)
    b.seen.prism((0.25, 0.0, EAVE_Y, 11.80, 9.20), (0.25, 0.0, RIDGE_Y, 5.20, 0.12), m["roof_shingle"])
    b.solid.prism((0.25, 0.0, EAVE_Y + 0.02, 11.70, 9.10), (0.25, 0.0, RIDGE_Y - 0.04, 5.14, 0.10), b.first)
    # Dark eaves fascia band & ridge cap
    b.box((0.25, EAVE_Y - 0.04, 4.60), (11.86, 0.14, 0.06), m["roof_trim"])
    b.box((0.25, EAVE_Y - 0.04, -4.60), (11.86, 0.14, 0.06), m["roof_trim"])
    b.box((-5.65, EAVE_Y - 0.04, 0.0), (0.06, 0.14, 9.26), m["roof_trim"])
    b.box((6.15, EAVE_Y - 0.04, 0.0), (0.06, 0.14, 9.26), m["roof_trim"])
    b.box((0.25, RIDGE_Y + 0.04, 0.0), (5.34, 0.10, 0.20), m["roof_trim"])

    # Front blank park-name plaque (`sign_panel`) centered on front pavilion eaves fascia (+Z)
    b.box((-1.40, 2.82, 4.63), (3.54, 0.50, 0.06), m["oak_dark"])
    b.box((-1.40, 2.82, 4.66), (3.40, 0.38, 0.04), m["sign_panel"])

    # Centered WPA louvered cupola with oxidized-copper pyramid cap (x = +0.25, z = 0.0)
    b.box((0.25, 5.36, 0.0), (1.16, 0.62, 1.16), m["oak_dark"])
    b.box((0.25, 5.44, 0.0), (1.20, 0.34, 0.88), m["iron"])
    b.box((0.25, 5.44, 0.0), (0.88, 0.34, 1.20), m["iron"])
    b.seen.prism((0.25, 0.0, 5.66, 1.38, 1.38), (0.25, 0.0, 6.22, 0.10, 0.10), m["copper_patina"])
    b.box((0.25, 6.28, 0.0), (0.12, 0.14, 0.12), m["copper_patina"])

    notes = (
        "Oxgate Neighbourhood Park Shelter House (`oxgate_park_shelter`, 12.0 x 9.0 m, +Z park walk "
        "and ballfield front): 1936 WPA Indiana-limestone and heavy-timber pavilion combining a west "
        "coursed-limestone outdoor hearth fireplace and battered chimney (6.26 m) flanked by twin "
        "grounded cast-iron pedestal grills, an open-sided heavy-timber picnic pavilion on oak posts "
        "with limestone pier bases and four grounded timber picnic tables, and an east limestone "
        "restroom and ballfield concession core (open snack hatch with oak shelf, blank menu "
        "`sign_panel`, rear park-crew door, step-free public restroom alcove with privacy baffle, and "
        "a pavilion-side 2030 solar drinking fountain & bottle-filler / AQI kiosk) under one continuous "
        "hipped dark-shingle roof with oxidized-copper cupola and front blank park-name `sign_panel`. "
        "`solid-colonly` covers slab, piers, hearth, walls, roof & grounded fixtures."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
