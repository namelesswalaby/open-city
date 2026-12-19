"""Standing List Round 21 (4/4, Oxgate): 1964 Bottom Road Flats Coin Laundromat (`oxgate_laundromat`).

Design sheet: `staging/gemini/design_oxgate_laundromat.md`.
Canonical lore (`docs/towns/oxgate.md:55, 93`): Named neighborhood service (#41) on Bottom Road
in Oxgate's south-west river flats — a warmly lit 1964 brick-and-turquoise single-storey coin
laundromat with full-height aluminum storefront glazing, backlit blank fascia & corner blade
signs (`sign_panel`), lit aluminum awning, walkable tiled floor with back-to-back stainless
washer island, stacked porthole dryer bank, Formica folding counter, coin/soap dispensers,
retro waiting bench, and an unmistakable rear bank of 5 galvanized dryer exhaust vent stacks.

Key dimensions:
  - Overall: ~15.85 m wide (x = -7.40..+8.45 m incl. east blade sign) x 11.80 m deep
    (z = -5.65..+6.15 m) x 5.75 m tall to galvanized dryer vent hoods & rooftop unit.
  - Main box: 14.40 x 10.20 m (x = -7.20..+7.20 m, z = -5.40..+4.80 m), parapet y = 4.45 m.
  - Step-free access: open 1.80 x 2.34 m +Z front doorway (x = 0.00) and open 1.40 x 2.24 m -Z
    rear alley doorway (x = -4.20), linked by >2.20 m clear aisles around the washer island.
  - Two parts: `oxgate_laundromat` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_laundromat
Writes mods/base/models/oxgate_laundromat.glb and art/data/oxgate_laundromat.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9d634d",          # weathered 1960s working-class tan-red brick side & rear walls
    "turquoise": "#29858c",      # mid-century enameled aqua-turquoise storefront fascia & bulkhead
    "mustard": "#dba437",        # retro golden-yellow fascia accent strip & laundry baskets
    "coral": "#d85f3c",          # retro orange-coral molded waiting bench & laundry baskets
    "chrome": "#c3cacf",         # anodized aluminum mullions, stainless washer faces & porthole rings
    "cream": "#ece7d9",          # enameled commercial dryer cabinets, parapet trim & Formica counter
    "tile_floor": "#e2ddd0",     # bright cream linoleum-tile laundromat floor
    "tile_accent": "#76a8ab",    # aqua inlaid tile aisle runner bands
    "concrete": "#9a9890",       # flush sidewalk & rear alley concrete aprons
    "roof": "#62666b",           # flat built-up commercial roof membrane
    "steel": "#464d54",          # rooftop makeup-air unit, galvanized exhaust stacks & brackets
    "dark_porthole": "#262c32",  # deep recessed dark glass washer/dryer drum portholes
    "glass": "#8cb7c2",          # full-height storefront plate-glass display windows
    "lamp": "#fbf0be",           # bright fluorescent ceiling troffers & awning soffit strips
    "sign_panel": "#f5f1e6",     # blank fascia cabinet, projecting blade sign & interior rules board
}

HW = 7.20                        # 14.40 m wide storefront (x = -7.20..+7.20 m)
Z_REAR = -5.40                   # -Z alley elevation
Z_FRONT = 4.80                   # +Z Bottom Road storefront
WT = 0.30                        # exterior masonry wall thickness
H_PARAPET = 4.45                 # front turquoise parapet top
H_ROOF = 3.85                    # interior roof deck height


def add_washer(b, cx, cz, face_nx, m):
    """Commercial front-loading stainless-steel washer facing +X or -X."""
    # Stainless cabinet body (0.76 m deep x 0.96 m tall x 0.72 m wide along Z)
    b.box((cx, 0.52, cz), (0.74, 0.96, 0.70), m["chrome"])
    # Upper control panel strip & coin slide
    b.box((cx + face_nx * 0.38, 0.90, cz), (0.04, 0.16, 0.66), m["turquoise"])
    # Circular-look square-chamfered dark drum porthole & chrome ring
    b.box((cx + face_nx * 0.38, 0.46, cz), (0.05, 0.48, 0.48), m["cream"])
    b.box((cx + face_nx * 0.40, 0.46, cz), (0.04, 0.36, 0.36), m["dark_porthole"])


def add_dryer_stack(b, cx, cz, m):
    """Tall stacked double commercial tumbler dryer cabinet along west wall (facing +X)."""
    b.box((cx, 1.12, cz), (0.94, 2.16, 0.92), m["cream"])
    # Twin upper & lower round-look tumbler portholes facing +X
    for dy in (0.64, 1.62):
        b.box((cx + 0.48, dy, cz), (0.05, 0.62, 0.62), m["chrome"])
        b.box((cx + 0.50, dy, cz), (0.04, 0.46, 0.46), m["dark_porthole"])
    # Center coin box band between stacked tumblers
    b.box((cx + 0.48, 1.13, cz), (0.05, 0.14, 0.84), m["turquoise"])


def add_basket(b, cx, cy, cz, mat, m):
    """Bright retro plastic laundry basket sitting on folding counter or floor."""
    b.box((cx, cy + 0.16, cz), (0.48, 0.32, 0.64), mat)
    b.box((cx, cy + 0.33, cz), (0.52, 0.05, 0.68), m["cream"])  # folded towels/rim


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp", "dark_porthole", "chrome"):
            rough = 0.20
        elif role in ("turquoise", "mustard", "coral", "cream", "tile_floor", "tile_accent", "sign_panel"):
            rough = 0.42
        else:
            rough = 0.85
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_laundromat", solid_name="solid-colonly")
    b.first = m["brick"]

    # --- 1. Floor Slab, Flush Concrete Aprons & Bright Tiled Laundromat Floor ---
    b.box((0.0, 0.02, -0.30), (HW * 2.0 + 0.20, 0.04, (Z_FRONT - Z_REAR) + 0.20), m["tile_floor"])
    # Front sidewalk apron (+Z) & rear alley landing (-Z)
    b.box((0.0, 0.02, Z_FRONT + 0.72), (HW * 2.0 + 0.20, 0.04, 1.44), m["concrete"])
    b.box((-4.20, 0.02, Z_REAR - 0.55), (2.60, 0.04, 1.10), m["concrete"])
    # Aqua tile aisle runner strips down west & east walkways (3.2 cm solid sunk to 6 mm proud)
    for ax in (-3.30, 3.30):
        b.box((ax, 0.030, -0.30), (0.56, 0.032, 8.80), m["tile_accent"])
    b.hit((0.0, 0.02, 0.0), (HW * 2.0 + 0.40, 0.04, 12.60))

    # --- 2. Side (-X, +X) & Rear (-Z) Brick Walls + Flat Roof Deck ---
    # West (-X) & East (+X) solid brick walls (y = 0..4.25 m stepping slightly down toward rear)
    for sx_sign in (-1.0, 1.0):
        wx = sx_sign * (HW - WT * 0.5)
        b.box((wx, 2.12, (Z_REAR + Z_FRONT) * 0.5), (WT, 4.24, Z_FRONT - Z_REAR), m["brick"])
        # Cream stone coping cap along side roof parapets
        b.box((sx_sign * (HW - 0.14), 4.28, (Z_REAR + Z_FRONT) * 0.5), (0.36, 0.10, Z_FRONT - Z_REAR + 0.06), m["cream"])
        # High clerestory ribbon windows along East (+X) wall above folding tables (z = -3.40..+2.80 m)
        if sx_sign > 0:
            for cz in (-2.20, 0.80):
                b.box((HW + 0.02, 2.95, cz), (0.06, 0.84, 2.40), m["glass"])
                b.box((HW + 0.03, 2.95, cz), (0.08, 0.06, 2.44), m["chrome"])
                b.box((HW + 0.03, 2.52, cz), (0.08, 0.08, 2.48), m["cream"])
                b.box((HW + 0.03, 3.38, cz), (0.08, 0.08, 2.48), m["cream"])
        b.hit((wx, 2.12, (Z_REAR + Z_FRONT) * 0.5), (WT + 0.06, 4.24, Z_FRONT - Z_REAR))

    # Rear (-Z, z = -5.40 m) brick wall with open 1.40 x 2.24 m alley service door at x = -4.20 m
    RZ = Z_REAR + WT * 0.5
    RDX, RDW, RDH = -4.20, 1.40, 2.24
    # Left segment (-7.20..-4.90) & Right segment (-3.50..+7.20)
    b.box(((-HW + (RDX - RDW * 0.5)) * 0.5, 2.12, RZ), ((RDX - RDW * 0.5) - (-HW), 4.24, WT), m["brick"])
    b.box((((RDX + RDW * 0.5) + HW) * 0.5, 2.12, RZ), (HW - (RDX + RDW * 0.5), 4.24, WT), m["brick"])
    b.box((RDX, RDH + (4.24 - RDH) * 0.5, RZ), (RDW + 0.04, 4.24 - RDH, WT), m["brick"])
    b.box((0.0, 4.28, RZ), (HW * 2.0 + 0.08, 0.10, 0.36), m["cream"])
    b.hit(((-HW + (RDX - RDW * 0.5)) * 0.5, 2.12, RZ), ((RDX - RDW * 0.5) - (-HW), 4.24, WT + 0.06))
    b.hit((((RDX + RDW * 0.5) + HW) * 0.5, 2.12, RZ), (HW - (RDX + RDW * 0.5), 4.24, WT + 0.06))
    # Rear steel door frame, open door leaf & compact metal rain hood
    b.box((RDX, RDH + 0.05, Z_REAR), (RDW + 0.16, 0.10, 0.34), m["steel"])
    for ds in (-1.0, 1.0):
        b.box((RDX + ds * (RDW * 0.5 + 0.04), RDH * 0.5, Z_REAR), (0.08, RDH, 0.34), m["steel"])
    b.box((RDX - RDW * 0.5 + 0.08, RDH * 0.5 - 0.02, Z_REAR - 0.56), (0.06, RDH - 0.06, 1.08), m["turquoise"])
    b.box((RDX, RDH + 0.32, Z_REAR - 0.44), (1.96, 0.10, 0.92), m["steel"])

    # Flat commercial roof slab & interior bright white ceiling (y = 3.70..3.94 m)
    b.box((0.0, 3.82, (Z_REAR + Z_FRONT) * 0.5), (HW * 2.0 - 0.20, 0.24, Z_FRONT - Z_REAR - 0.20), m["roof"])
    b.box((0.0, 3.68, (Z_REAR + Z_FRONT) * 0.5), (HW * 2.0 - 0.36, 0.06, Z_FRONT - Z_REAR - 0.36), m["cream"])

    # --- 3. Mid-Century Turquoise & Plate-Glass Storefront (+Z, z = +4.80 m) ---
    FZ = Z_FRONT - WT * 0.5
    # Corner brick piers framing the glazed storefront (x = -7.20..-6.45 and +6.45..+7.20 m)
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * (HW - 0.38), 1.62, FZ), (0.76, 3.24, WT), m["brick"])
        b.hit((sx_sign * (HW - 0.38), 1.62, FZ), (0.80, 3.24, WT + 0.06))
        # Turquoise glazed bulkhead beneath full-height display glass (x = 0.90..6.45 m, y = 0..0.68 m)
        bxc = sx_sign * (0.90 + 5.55 * 0.5)  # +-3.675 m
        b.box((bxc, 0.34, FZ), (5.55, 0.68, WT), m["turquoise"])
        b.box((bxc, 0.69, Z_FRONT + 0.02), (5.60, 0.07, 0.34), m["chrome"])
        # Full-height plate-glass display windows (y = 0.72..2.94 m) showing the washers & bench inside!
        b.box((bxc, 1.83, FZ), (5.48, 2.22, 0.08), m["glass"])
        b.hit((bxc, 1.50, FZ), (5.55, 3.00, 0.26))
        # Vertical anodized aluminum storefront mullions
        for mx in (sx_sign * 0.92, sx_sign * 2.75, sx_sign * 4.60, sx_sign * 6.42):
            b.box((mx, 1.83, Z_FRONT - 0.04), (0.09, 2.34, 0.14), m["chrome"])

    # Open Step-Free Front Entry Portal (center x = -0.90..+0.90 m, y = 0..2.36 m) + transom & swung-open door
    b.box((0.0, 2.38, Z_FRONT - 0.04), (1.92, 0.10, 0.18), m["chrome"])
    b.box((0.0, 2.66, FZ), (1.80, 0.48, 0.08), m["glass"])     # entry transom glass
    b.box((0.0, 2.94, Z_FRONT - 0.04), (12.96, 0.12, 0.18), m["chrome"])
    # Swung-open aluminum-and-glass front door pinned inward on east jamb
    b.box((0.82, 1.18, Z_FRONT - 0.68), (0.06, 2.28, 1.02), m["chrome"])
    b.box((0.82, 1.18, Z_FRONT - 0.68), (0.04, 1.88, 0.82), m["glass"])

    # Mid-Century Turquoise Enameled Parapet Fascia (y = 3.00..4.45 m) with Mustard & Cream Speed Trim
    b.box((0.0, 3.74, FZ), (HW * 2.0 + 0.08, 1.44, WT + 0.08), m["turquoise"])
    b.box((0.0, 4.48, FZ), (HW * 2.0 + 0.16, 0.12, WT + 0.16), m["cream"])
    b.box((0.0, 3.18, Z_FRONT + 0.05), (HW * 2.0 + 0.10, 0.14, 0.08), m["mustard"])
    b.box((0.0, 4.32, Z_FRONT + 0.05), (HW * 2.0 + 0.10, 0.10, 0.08), m["mustard"])
    # Prominent Blank Backlit-Style Fascia Sign Box (`sign_panel`, 9.20 x 0.84 m)
    b.box((0.0, 3.82, Z_FRONT + 0.10), (9.42, 0.98, 0.16), m["chrome"])
    b.box((0.0, 3.82, Z_FRONT + 0.18), (9.20, 0.84, 0.04), m["sign_panel"])

    # Cantilevered Aluminum Storefront Awning (z = +4.80..+6.15 m, y = 2.86..3.12 m) with Glowing Soffit Strips
    b.box((0.0, 2.98, Z_FRONT + 0.68), (HW * 2.0 - 0.20, 0.24, 1.36), m["chrome"])
    b.box((0.0, 2.98, Z_FRONT + 1.36), (HW * 2.0 - 0.16, 0.12, 0.06), m["turquoise"])
    for lx in (-4.40, 0.0, 4.40):
        b.box((lx, 2.85, Z_FRONT + 0.68), (3.40, 0.04, 0.20), m["lamp"])

    # Projecting Double-Sided Corner Blade Sign (`sign_panel`, 0.92 x 1.56 m) off East Storefront Corner
    BL_X = HW + 0.72
    BL_Z = Z_FRONT - 0.22
    for by in (2.82, 4.18):
        b.box((HW + 0.36, by, BL_Z), (0.76, 0.07, 0.07), m["steel"])
    b.box((BL_X, 3.50, BL_Z), (1.08, 1.72, 0.18), m["turquoise"])
    b.box((BL_X, 3.50, BL_Z), (1.14, 1.78, 0.12), m["mustard"])
    b.box((BL_X, 3.50, BL_Z + 0.095), (0.92, 1.56, 0.04), m["sign_panel"])
    b.box((BL_X, 3.50, BL_Z - 0.095), (0.92, 1.56, 0.04), m["sign_panel"])

    # --- 4. Unmistakable Laundromat Mechanical Exhaust Stacks & Rooftop Makeup-Air Unit (-Z / Roof) ---
    # Rear boiler/water-heater utility closet bump-out (x = +2.80..+6.80 m, z = -5.65..-5.40 m) & vent louvers
    b.box((4.80, 1.45, Z_REAR - 0.14), (3.60, 2.90, 0.28), m["brick"])
    b.box((4.80, 1.75, Z_REAR - 0.30), (1.80, 0.96, 0.06), m["steel"])
    # Bank of 5 Galvanized Dryer Exhaust Vent Stacks emerging from a horizontal manifold plenum at y = 0.95 m!
    # Horizontal galvanized lint-collector manifold plenum bolted flush to the rear brick wall
    b.box((-0.10, 0.96, Z_REAR - 0.16), (5.20, 0.44, 0.34), m["chrome"])
    for vx in (-2.40, -1.25, -0.10, 1.05, 2.20):
        # Vertical galvanized exhaust riser climbing cleanly from manifold (y = 1.15) up past parapet to y = 5.30 m
        b.box((vx, 3.22, Z_REAR - 0.18), (0.28, 4.18, 0.26), m["chrome"])
        # Steel wall strap brackets clamping each stack to the brick wall
        for sy in (2.30, 3.70):
            b.box((vx, sy, Z_REAR - 0.16), (0.36, 0.08, 0.32), m["steel"])
        # Curved gooseneck weather exhaust hood facing -Z at top (y = 5.30 m)
        b.box((vx, 5.26, Z_REAR - 0.32), (0.32, 0.28, 0.54), m["chrome"])
        b.box((vx, 5.10, Z_REAR - 0.54), (0.30, 0.24, 0.14), m["dark_porthole"])
    # Commercial rooftop makeup-air & condenser unit (screened cleanly behind front parapet)
    b.box((3.20, 4.46, -2.20), (3.40, 1.12, 2.40), m["steel"])
    b.box((3.20, 5.06, -2.20), (3.52, 0.10, 2.52), m["cream"])

    # --- 5. Walkable Laundromat Interior (Dryer Bank, Washer Island, Folding Tables, Bench & Lights) ---
    # West Wall Bank of 6 Stacked Commercial Tumbler Dryers (x = -6.54 m, z = -3.60..+2.90 m)
    for dz in (-3.25, -2.15, -1.05, 0.05, 1.15, 2.25):
        add_dryer_stack(b, -6.54, dz, m)
    # Continuous dryer soffit bulkhead closing gap from top of dryers (2.20) to ceiling (3.68)
    b.box((-6.54, 2.94, -0.50), (0.98, 1.48, 6.90), m["turquoise"])
    b.hit((-6.54, 1.50, -0.50), (1.02, 3.00, 6.90))

    # Central Back-to-Back Island of 8 Stainless-Steel Front-Loading Washers (4 facing -X, 4 facing +X)
    # Island spans x = -0.92..+0.92 m, z = -2.60..+1.80 m -> leaves >2.20 m clear aisles on all sides!
    b.box((0.0, 0.62, -0.40), (0.34, 1.24, 4.10), m["turquoise"])  # central plumbing chase spine
    for wz in (-1.95, -0.92, 0.12, 1.15):
        add_washer(b, -0.55, wz, -1.0, m)
        add_washer(b, 0.55, wz, 1.0, m)
    b.hit((0.0, 0.62, -0.40), (1.92, 1.24, 4.20))

    # East Wall Formica Folding Counter, Laundry Baskets, Coin Changer & Soap Dispenser (x = +6.48 m)
    b.box((6.50, 0.88, -1.75), (0.96, 0.08, 4.80), m["cream"])
    for lz in (-3.95, -1.75, 0.45):
        b.box((6.50, 0.44, lz), (0.86, 0.84, 0.10), m["chrome"])
    add_basket(b, 6.46, 0.92, -2.80, m["mustard"], m)
    add_basket(b, 6.46, 0.92, -0.45, m["coral"], m)
    b.hit((6.50, 0.50, -1.75), (1.00, 1.00, 4.84))

    # Wall-mounted Coin Change Machine & Soap Vending Dispenser + Blank Interior Rules Sign (`sign_panel`)
    b.box((6.78, 1.38, 1.65), (0.44, 1.10, 0.72), m["turquoise"])   # soap vending machine
    b.box((6.78, 1.42, 2.65), (0.38, 0.86, 0.58), m["mustard"])     # coin bill changer
    b.box((6.94, 2.52, 2.15), (0.08, 0.92, 1.72), m["turquoise"])
    b.box((6.89, 2.52, 2.15), (0.04, 0.80, 1.60), m["sign_panel"])  # blank wash-cycle / prices board

    # Retro Orange-Coral Molded Waiting Bench inside front +Z display window (x = +2.40..+5.20, z = +3.95)
    b.box((3.80, 0.46, 3.92), (2.70, 0.10, 0.58), m["coral"])
    b.box((3.80, 0.82, 4.18), (2.70, 0.62, 0.08), m["coral"])
    for bx in (2.68, 3.80, 4.92):
        b.box((bx, 0.23, 3.92), (0.08, 0.46, 0.50), m["chrome"])
    b.hit((3.80, 0.52, 3.95), (2.76, 1.04, 0.64))

    # Wheeled Chrome Wire Laundry Cart parked cleanly near folding aisle (x = +4.40, z = -2.40)
    b.box((4.40, 0.56, -2.40), (0.64, 0.42, 0.84), m["chrome"])
    b.box((4.40, 0.18, -2.40), (0.54, 0.32, 0.74), m["steel"])
    b.box((4.40, 0.92, -2.40), (0.06, 0.72, 0.84), m["chrome"])    # overhead garment hanger bar
    b.hit((4.40, 0.52, -2.40), (0.68, 1.04, 0.88))

    # Bright Overhead Fluorescent Ceiling Shop Troffers (two continuous aisle rows)
    for ax in (-3.30, 3.30):
        for tz in (-3.10, -0.30, 2.50):
            b.box((ax, 3.58, tz), (0.48, 0.08, 1.85), m["chrome"])
            b.box((ax, 3.53, tz), (0.38, 0.05, 1.75), m["lamp"])

    # --- 6. Export & Previews ---
    notes = (
        "Standing List Round 21 (4/4): 1964 Oxgate Bottom Road Flats Coin Laundromat "
        "(`oxgate_laundromat`, ~15.85 x 11.80 x 5.75 m, +Z Bottom Road storefront, 2 parts "
        "`oxgate_laundromat` + `solid-colonly`, role `sign_panel`). Working-class brick & "
        "mid-century aqua-turquoise neighborhood coin laundry with full-height plate-glass display "
        "windows, cantilevered lit aluminum awning, blank fascia cabinet & projecting east corner "
        "blade signs (`sign_panel`), step-free open +Z/-Z doors, bright tiled floor with central "
        "back-to-back 8-unit stainless washer island, west bank of 6 stacked porthole tumbler "
        "dryers, east Formica folding counter with baskets, coin changer, soap vendor, retro coral "
        "waiting bench, wheeled laundry cart, fluorescent ceiling troffers, and an alley-side bank "
        "of 5 galvanized gooseneck dryer exhaust vent stacks."
    )
    record = oc.export("oxgate_laundromat", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_laundromat", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.20, 2.30, 0.0)))
    print(f"Built oxgate_laundromat: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
