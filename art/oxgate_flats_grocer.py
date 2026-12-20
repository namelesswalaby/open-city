"""Standing List Round 23 (4/4, Oxgate): 1958 Bottom Road Flats Corner Grocery (`oxgate_flats_grocer`).

Design sheet: `staging/gemini/design_oxgate_flats_grocer.md`.
Canonical lore (`docs/towns/oxgate.md:55, 93`): Named neighborhood service (#41) pairing directly
beside `oxgate_laundromat` on Bottom Road in Oxgate's river flats — a 1958 brick & painted-block
corner grocery with a stepped market parapet carrying a blank `sign_panel` fascia, red-and-cream
striped sloped awnings shading outdoor wooden produce crates, sidewalk ice chest, bright
plate-glass windows, step-free open +Z/-Z doors, walkable stocked grocery aisles, checkout lane,
rear glass-front dairy/deli cooler case, rooftop refrigeration condensers & rear alley crate bay.

Key dimensions:
  - Overall: ~15.40 m wide (x = -7.70..+7.70 m) x 13.40 m deep (z = -6.40..+7.00 m)
    x 5.65 m tall to central stepped parapet coping.
  - Main store box: 15.20 x 10.80 m (x = -7.60..+7.60 m, z = -5.60..+5.20 m), parapet y = 4.65 m,
    central stepped crest y = 5.55 m.
  - Step-free access: open 2.20 x 2.40 m +Z double entry & open 1.50 x 2.30 m -Z alley exit.
  - Two parts: `oxgate_flats_grocer` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_flats_grocer
Check:     python3 tools/model_holes.py oxgate_flats_grocer
Writes mods/base/models/oxgate_flats_grocer.glb and art/data/oxgate_flats_grocer.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9a5743",          # working-class tan-red brick side & alley walls
    "cream": "#ece6d8",          # painted block upper front, parapet coping, awning stripes & shelves
    "market_red": "#b43429",     # classic independent-grocer red awning stripes & parapet trim
    "market_green": "#235c3e",   # fresh-produce green bulkhead, checkout lane & sign frames
    "chrome": "#c2c9ce",         # anodized aluminum storefront mullions, cooler trim & register
    "wood_crate": "#8a6642",     # slatted outdoor wooden produce stands & alley shipping pallets
    "produce_red": "#c83b2e",    # apples, tomatoes & red packaged grocery stock
    "produce_green": "#45803c",  # cabbages, greens & green packaged grocery stock
    "produce_orange": "#dc8529", # oranges, squash & cereal-box stock
    "tile_floor": "#e4dfd2",     # bright cream vinyl grocery floor
    "tile_accent": "#a95c48",    # warm terracotta checkered floor accent tiles
    "concrete": "#97958d",       # flush sidewalk & rear alley concrete aprons
    "roof": "#5d6166",           # flat built-up commercial roof membrane
    "steel": "#454c53",          # rooftop walk-in cooler condensers, rear frame & alley bin
    "glass": "#8ab5c0",          # full-height storefront glazing & rear dairy cooler doors
    "lamp": "#fbf0be",           # bright fluorescent ceiling strip lights & cooler glow
    "sign_panel": "#f5f1e6",     # blank stepped-parapet market fascia & interior butcher/deli board
}

HW = 7.60                        # 15.20 m wide market (x = -7.60..+7.60 m)
Z_REAR = -5.60                   # -Z alley elevation
Z_FRONT = 5.20                   # +Z Bottom Road storefront
WT = 0.30                        # masonry wall thickness
H_PARA = 4.65                    # main side parapet height
H_CREST = 5.55                   # central stepped front parapet crest


def add_prism_yz_x(b, pts_zy, x0, x1, mat):
    """Extrude a 2D (z, y) polygon along X from x0 to x1 (shared vertices)."""
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts_zy]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts_zy]
    slot = b.seen._slot(mat)
    b.seen.bm.faces.new(list(reversed(r0))).material_index = slot
    b.seen.bm.faces.new(r1).material_index = slot
    n = len(pts_zy)
    for i in range(n):
        j = (i + 1) % n
        b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]).material_index = slot


def add_striped_awning(b, x0, x1, z_wall, z_out, y_hi, y_lo, n_stripes, m):
    """Sloped red-and-cream striped market canvas awning with front valance skirt (shared vertices)."""
    w = (x1 - x0) / n_stripes
    pts = [(z_wall, y_hi), (z_out, y_lo), (z_out, y_lo + 0.09), (z_wall, y_hi + 0.09)]
    for i in range(n_stripes):
        sx0 = x0 + i * w
        sx1 = sx0 + w
        mat = m["market_red"] if (i % 2 == 0) else m["cream"]
        add_prism_yz_x(b, pts, sx0, sx1, mat)
        # Hanging front canvas valance drop (0.22 m tall)
        b.box(((sx0 + sx1) * 0.5, y_lo - 0.08, z_out - 0.03), (w, 0.24, 0.06), mat)


def add_produce_rack(b, cx, cz, sx, m):
    """Slanted wooden sidewalk produce display stand brimming with colorful fruit/veg bins."""
    b.box((cx, 0.38, cz), (sx, 0.72, 0.86), m["wood_crate"])
    # Three colorful produce crates resting atop the wooden stand
    cw = (sx - 0.28) / 3.0
    for i, pmat in enumerate((m["produce_red"], m["produce_green"], m["produce_orange"])):
        px = cx - sx * 0.5 + 0.14 + cw * (i + 0.5)
        b.box((px, 0.84, cz), (cw - 0.06, 0.24, 0.72), m["wood_crate"])
        b.box((px, 0.99, cz), (cw - 0.12, 0.14, 0.62), pmat)
    b.hit((cx, 0.52, cz), (sx + 0.04, 1.04, 0.90))


def add_gondola(b, cx, z0, z1, m):
    """Double-sided stocked neighborhood grocery shelf aisle."""
    zc = (z0 + z1) * 0.5
    L = z1 - z0
    # Central steel spine & base kick plinth
    b.box((cx, 0.88, zc), (0.14, 1.68, L), m["cream"])
    b.box((cx, 0.12, zc), (1.06, 0.18, L), m["market_green"])
    # Four shelf tiers stocked with colorful grocery boxes/cans on both sides
    stock_mats = (m["produce_red"], m["produce_orange"], m["market_green"], m["cream"])
    for k, sy in enumerate((0.46, 0.86, 1.26, 1.64)):
        b.box((cx, sy, zc), (1.00, 0.06, L), m["cream"])
        # Segmented colorful stock blocks along shelf
        for s_idx in range(4):
            sz = z0 + (s_idx + 0.5) * (L / 4.0)
            smat = stock_mats[(k + s_idx) % 4]
            b.box((cx - 0.28, sy + 0.15, sz), (0.34, 0.24, L / 4.0 - 0.14), smat)
            b.box((cx + 0.28, sy + 0.15, sz), (0.34, 0.24, L / 4.0 - 0.14), smat)
    b.hit((cx, 0.90, zc), (1.08, 1.80, L + 0.04))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp", "chrome"):
            rough = 0.20
        elif role in ("market_red", "market_green", "tile_floor", "tile_accent", "sign_panel"):
            rough = 0.44
        else:
            rough = 0.85
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_flats_grocer", solid_name="solid-colonly")
    b.first = m["brick"]

    # --- 1. Floor Slab, Checkered Tile Floor & Flush Concrete Sidewalk/Alley Aprons ---
    b.box((0.0, 0.02, -0.20), (HW * 2.0 + 0.20, 0.04, (Z_FRONT - Z_REAR) + 0.20), m["tile_floor"])
    # Front sidewalk apron (+Z, z = +5.20..+7.00 m) & rear alley pad (-Z, z = -6.50..-5.60 m)
    b.box((0.0, 0.02, Z_FRONT + 0.90), (HW * 2.0 + 0.24, 0.04, 1.80), m["concrete"])
    b.box((0.0, 0.02, Z_REAR - 0.50), (HW * 2.0 + 0.20, 0.04, 1.00), m["concrete"])
    # Checkered terracotta floor tiles inside store (3.2 cm solid sunk to 6 mm proud)
    for ix in range(-4, 5):
        for iz in range(-3, 4):
            if (ix + iz) % 2 == 0:
                b.box((ix * 1.60, 0.030, iz * 1.45), (1.20, 0.032, 1.15), m["tile_accent"])
    b.hit((0.0, 0.02, 0.20), (HW * 2.0 + 0.40, 0.04, 13.80))

    # --- 2. Side (-X, +X) & Rear (-Z) Brick Walls + Flat Commercial Roof ---
    for sx_sign in (-1.0, 1.0):
        wx = sx_sign * (HW - WT * 0.5)
        b.box((wx, H_PARA * 0.5, (Z_REAR + Z_FRONT) * 0.5), (WT, H_PARA, Z_FRONT - Z_REAR), m["brick"])
        b.box((sx_sign * (HW - 0.14), H_PARA + 0.05, (Z_REAR + Z_FRONT) * 0.5),
              (0.36, 0.10, Z_FRONT - Z_REAR + 0.06), m["cream"])
        # High clerestory glass-block-style side windows on East (+X) flank
        if sx_sign > 0:
            for cz in (-2.40, 1.20):
                b.box((HW + 0.02, 3.15, cz), (0.06, 0.88, 2.50), m["glass"])
                b.box((HW + 0.03, 3.15, cz), (0.08, 0.06, 2.54), m["chrome"])
                b.box((HW + 0.03, 2.70, cz), (0.08, 0.08, 2.60), m["cream"])
                b.box((HW + 0.03, 3.60, cz), (0.08, 0.08, 2.60), m["cream"])
        b.hit((wx, H_PARA * 0.5, (Z_REAR + Z_FRONT) * 0.5), (WT + 0.06, H_PARA, Z_FRONT - Z_REAR))

    # Rear (-Z, z = -5.60 m) brick wall with open 1.50 x 2.30 m alley receiving door at x = -3.80 m
    RZ = Z_REAR + WT * 0.5
    RDX, RDW, RDH = -3.80, 1.50, 2.30
    b.box(((-HW + (RDX - RDW * 0.5)) * 0.5, H_PARA * 0.5, RZ), ((RDX - RDW * 0.5) - (-HW), H_PARA, WT), m["brick"])
    b.box((((RDX + RDW * 0.5) + HW) * 0.5, H_PARA * 0.5, RZ), (HW - (RDX + RDW * 0.5), H_PARA, WT), m["brick"])
    b.box((RDX, RDH + (H_PARA - RDH) * 0.5, RZ), (RDW + 0.04, H_PARA - RDH, WT), m["brick"])
    b.box((0.0, H_PARA + 0.05, RZ), (HW * 2.0 + 0.08, 0.10, 0.36), m["cream"])
    b.hit(((-HW + (RDX - RDW * 0.5)) * 0.5, H_PARA * 0.5, RZ), ((RDX - RDW * 0.5) - (-HW), H_PARA, WT + 0.06))
    b.hit((((RDX + RDW * 0.5) + HW) * 0.5, H_PARA * 0.5, RZ), (HW - (RDX + RDW * 0.5), H_PARA, WT + 0.06))
    # Rear steel receiving doorway frame, swung-open green door leaf & metal rain hood
    b.box((RDX, RDH + 0.05, Z_REAR), (RDW + 0.16, 0.10, 0.34), m["steel"])
    for ds in (-1.0, 1.0):
        b.box((RDX + ds * (RDW * 0.5 + 0.04), RDH * 0.5, Z_REAR), (0.08, RDH, 0.34), m["steel"])
    b.box((RDX - RDW * 0.5 + 0.08, RDH * 0.5 - 0.02, Z_REAR - 0.60), (0.06, RDH - 0.06, 1.16), m["market_green"])
    b.box((RDX, RDH + 0.32, Z_REAR - 0.48), (2.10, 0.10, 0.98), m["steel"])

    # Flat commercial roof slab & bright white interior ceiling (y = 3.85..4.10 m)
    b.box((0.0, 3.98, (Z_REAR + Z_FRONT) * 0.5), (HW * 2.0 - 0.20, 0.24, Z_FRONT - Z_REAR - 0.20), m["roof"])
    b.box((0.0, 3.84, (Z_REAR + Z_FRONT) * 0.5), (HW * 2.0 - 0.36, 0.06, Z_FRONT - Z_REAR - 0.36), m["cream"])

    # --- 3. 1958 Neighborhood Market Storefront (+Z, z = +5.20 m) & Stepped Parapet Crest ---
    FZ = Z_FRONT - WT * 0.5
    # Flanking corner brick piers (x = +-7.60..+-6.80 m)
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * (HW - 0.40), 1.85, FZ), (0.80, 3.70, WT), m["brick"])
        b.hit((sx_sign * (HW - 0.40), 1.85, FZ), (0.84, 3.70, WT + 0.06))
        # Fresh-produce green glazed bulkhead beneath display windows (x = 1.10..6.80 m, y = 0..0.76 m)
        bxc = sx_sign * (1.10 + 5.70 * 0.5)  # +-3.95 m
        b.box((bxc, 0.38, FZ), (5.70, 0.76, WT), m["market_green"])
        b.box((bxc, 0.77, Z_FRONT + 0.02), (5.76, 0.07, 0.34), m["chrome"])
        # Wide plate-glass grocery display windows (y = 0.80..3.10 m)
        b.box((bxc, 1.95, FZ), (5.64, 2.30, 0.08), m["glass"])
        b.hit((bxc, 1.60, FZ), (5.70, 3.20, 0.26))
        for mx in (sx_sign * 1.12, sx_sign * 3.00, sx_sign * 4.90, sx_sign * 6.78):
            b.box((mx, 1.95, Z_FRONT - 0.04), (0.09, 2.40, 0.14), m["chrome"])

    # Step-Free Open Central Double Entry Portal (x = -1.10..+1.10 m, y = 0..2.42 m) + glass transom
    b.box((0.0, 2.44, Z_FRONT - 0.04), (2.32, 0.10, 0.18), m["chrome"])
    b.box((0.0, 2.78, FZ), (2.20, 0.64, 0.08), m["glass"])
    b.box((0.0, 3.12, Z_FRONT - 0.04), (13.68, 0.12, 0.18), m["chrome"])
    # Paired swung-open aluminum-and-glass entrance doors pinned inward inside entry
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 1.02, 1.20, Z_FRONT - 0.66), (0.06, 2.34, 0.98), m["chrome"])
        b.box((sx_sign * 1.02, 1.20, Z_FRONT - 0.66), (0.04, 1.94, 0.78), m["glass"])

    # Painted-Cream Upper Front Parapet (y = 3.16..4.65 m) + Stepped Central Crest (x = -5.40..+5.40 m, y = 4.65..5.55 m)
    b.box((0.0, 3.92, FZ), (HW * 2.0 + 0.06, 1.50, WT + 0.04), m["cream"])
    b.box((0.0, 5.10, FZ), (10.80, 0.90, WT + 0.06), m["cream"])
    # Market-red horizontal speed trim bands & cream parapet coping caps
    b.box((0.0, 3.42, Z_FRONT + 0.04), (HW * 2.0 + 0.08, 0.14, 0.08), m["market_red"])
    b.box((0.0, 5.58, FZ), (10.96, 0.14, WT + 0.16), m["market_red"])
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 6.50, H_PARA + 0.06, FZ), (2.30, 0.12, WT + 0.14), m["market_red"])

    # Prominent Blank Stepped-Parapet Market Fascia Signboard (`sign_panel`, 9.40 x 0.94 m)
    b.box((0.0, 4.46, Z_FRONT + 0.08), (9.66, 1.10, 0.14), m["market_green"])
    b.box((0.0, 4.46, Z_FRONT + 0.155), (9.40, 0.94, 0.04), m["sign_panel"])

    # Striped Red-and-Cream Sloped Market Awnings over Both Display Wings + Entry Rain Canopy
    add_striped_awning(b, -6.85, -1.25, Z_FRONT, Z_FRONT + 1.58, 3.22, 2.66, 8, m)
    add_striped_awning(b, 1.25, 6.85, Z_FRONT, Z_FRONT + 1.58, 3.22, 2.66, 8, m)
    # Central entry canopy connecting the two striped awnings cleanly above the doorway
    b.box((0.0, 3.16, Z_FRONT + 0.72), (2.52, 0.18, 1.44), m["market_green"])
    b.box((0.0, 3.06, Z_FRONT + 0.72), (1.90, 0.04, 0.24), m["lamp"])

    # Outdoor Slanted Wooden Produce Display Racks + Classic Sidewalk Ice Chest under Awnings (+Z)
    add_produce_rack(b, -4.40, Z_FRONT + 0.62, 3.40, m)
    add_produce_rack(b, 3.95, Z_FRONT + 0.62, 3.40, m)
    # White & chrome outdoor bag-ice freezer chest tucked beside front-east corner pier
    b.box((6.55, 0.62, Z_FRONT + 0.56), (1.36, 1.18, 0.78), m["cream"])
    b.box((6.55, 1.00, Z_FRONT + 0.96), (1.24, 0.32, 0.05), m["market_red"])
    b.hit((6.55, 0.62, Z_FRONT + 0.56), (1.40, 1.22, 0.82))

    # --- 4. Rear Alley Delivery Details (-Z) & Twin Rooftop Refrigeration Condensers ---
    # Stacked wooden delivery pallets & produce crates on east alley receiving pad (x = +1.80..+5.40 m)
    for px in (2.30, 3.85):
        b.box((px, 0.12, Z_REAR - 0.55), (1.20, 0.18, 0.92), m["wood_crate"])
        b.box((px, 0.42, Z_REAR - 0.55), (1.00, 0.44, 0.76), m["wood_crate"])
        b.hit((px, 0.34, Z_REAR - 0.55), (1.24, 0.68, 0.96))
    # Dark-steel alley cardboard/refuse dumpster on far east rear corner (x = +6.10 m)
    b.box((6.10, 0.58, Z_REAR - 0.66), (1.64, 1.12, 1.06), m["steel"])
    b.hit((6.10, 0.58, Z_REAR - 0.66), (1.68, 1.16, 1.10))
    # Twin rooftop walk-in cooler refrigeration condenser units (screened cleanly behind front parapet)
    for cx_r in (-3.60, 2.80):
        b.box((cx_r, 4.54, -2.60), (2.40, 0.96, 1.80), m["steel"])
        b.box((cx_r, 5.06, -2.60), (2.52, 0.08, 1.92), m["cream"])

    # --- 5. Walkable Neighborhood Grocery Interior (Gondolas, Rear Dairy/Deli Case, Checkout & Lights) ---
    # Two parallel double-sided stocked grocery gondola aisles (clear >2.10 m aisles around both!)
    add_gondola(b, -2.60, -2.40, 2.00, m)
    add_gondola(b, 2.40, -2.40, 2.00, m)

    # Rear-wall glass-front refrigerated dairy & butcher/deli display cooler (x = -1.60..+6.80 m, z = -4.95 m)
    b.box((2.60, 1.08, Z_REAR + 0.72), (8.20, 2.10, 0.94), m["cream"])
    b.box((2.60, 1.24, Z_REAR + 1.20), (7.80, 1.28, 0.06), m["glass"])
    b.box((2.60, 1.96, Z_REAR + 1.14), (7.80, 0.14, 0.14), m["lamp"])     # bright cooler showcase glow
    b.box((2.60, 0.34, Z_REAR + 1.20), (8.24, 0.62, 0.06), m["market_green"])
    b.hit((2.60, 1.08, Z_REAR + 0.72), (8.26, 2.16, 1.00))
    # Blank interior butcher/deli price board (`sign_panel`, 3.20 x 0.56 m) above rear cooler case
    b.box((2.60, 2.68, Z_REAR + 0.36), (3.36, 0.68, 0.08), m["market_green"])
    b.box((2.60, 2.68, Z_REAR + 0.40), (3.20, 0.56, 0.04), m["sign_panel"])

    # Front-west checkout lane counter with dark belt & chrome cash register (x = -5.20..-2.20 m, z = +3.35 m)
    b.box((-3.85, 0.48, 3.35), (2.70, 0.92, 0.86), m["market_green"])
    b.box((-3.85, 0.96, 3.35), (2.78, 0.07, 0.92), m["chrome"])
    b.box((-4.45, 1.18, 3.35), (0.52, 0.38, 0.46), m["chrome"])          # vintage cash register
    b.hit((-3.85, 0.52, 3.35), (2.80, 1.04, 0.96))

    # Overhead bright fluorescent grocery ceiling strips
    for ax in (-4.80, 0.0, 4.80):
        for tz in (-2.60, 0.80, 3.40):
            b.box((ax, 3.74, tz), (0.44, 0.08, 1.85), m["chrome"])
            b.box((ax, 3.69, tz), (0.34, 0.05, 1.75), m["lamp"])

    # --- 6. Export & Previews ---
    notes = (
        "Standing List Round 23 (4/4): 1958 Oxgate Bottom Road Flats Corner Grocery (`oxgate_flats_grocer`, "
        "~15.40 x 13.40 x 5.65 m, +Z Bottom Road storefront, 2 parts `oxgate_flats_grocer` + `solid-colonly`, "
        "role `sign_panel`). Independent working-class brick & painted-block neighborhood grocery pairing "
        "beside `oxgate_laundromat` on Bottom Road (town service #41): stepped market parapet carrying a "
        "blank `sign_panel` fascia (9.40 x 0.94 m), red-and-cream striped sloped awnings shading outdoor "
        "wooden produce stands brimming with fruit/veg crates, sidewalk bag-ice chest, full-height display "
        "glass, step-free open +Z/-Z doors, walkable checkered-tile interior with two double-sided stocked "
        "grocery gondolas, front-west checkout counter, rear glass-front refrigerated dairy/deli case with "
        "blank price board, rear alley delivery pallets/dumpster & twin rooftop cooler condensers."
    )
    record = oc.export("oxgate_flats_grocer", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_flats_grocer", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 2.35, 0.10)))
    print(f"Built oxgate_flats_grocer: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
