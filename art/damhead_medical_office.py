"""Standing List Round 21 (2/4, Damhead): Greenway Medical Office Pavilion (`damhead_medical_office`).

Design sheet: `staging/gemini/design_damhead_medical_office.md`.
Canonical lore (`docs/towns/damhead.md:46, 57, 61`): Contemporary Hamilton-County / Carmel style
two-storey Indiana-limestone and heritage-brick medical office complex on Damhead's greenway loop
beside the surviving farm barn, featuring a double-height bronze curtain-wall atrium, drive-under
patient drop-off porte-cochère (+Z), greenway trail entrance (-Z), freestanding limestone monument
sign, and walkable travertine reception lobby.

Key dimensions:
  - Overall: ~24.40 m wide (x = -12.20..+12.20 m) x 17.50 m deep (z = -7.80..+9.70 m)
    x 10.40 m tall to screened rooftop HVAC penthouse.
  - Main building: 24.00 x 12.60 m (x = -12.00..+12.00 m, z = -7.00..+5.60 m); two-storey wings
    (y = 0..9.20 m) flanking a proud double-height glazed atrium core (x = -3.80..+3.80 m, y = 0..10.10 m).
  - Porte-cochère (+Z): z = +5.60..+9.60 m, 3.80 m clear drive-under height, 9.20 m span between
    limestone piers, cedar soffit with glowing strips, and blank fascia signboard (`sign_panel`).
  - Step-free walk-through: open 2.80 x 2.50 m +Z front doorway and 2.40 x 2.40 m -Z greenway exit.
  - Two parts: `damhead_medical_office` + `solid-colonly`.

Run with:  python3 art/build.py damhead_medical_office
Writes mods/base/models/damhead_medical_office.glb and art/data/damhead_medical_office.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d8d1c2",      # warm dressed Indiana limestone base, piers, bands & coping
    "limestone_dark": "#b5ad9c", # shadow plinth, bollards & architectural reveals
    "brick": "#8c4a3b",          # refined Midwest heritage-red 2nd-storey brick wings
    "bronze": "#353330",         # architectural anodized dark-bronze mullions, canopies & screens
    "cedar": "#9c6b43",          # warm cedar-slat porte-cochère soffit & reception desk front
    "travertine": "#e3ddd0",     # pale travertine atrium lobby floor & flush entry aprons
    "roof": "#686c70",           # flat commercial TPO roof deck behind parapets
    "glass": "#7da3b0",          # double-height atrium curtain wall & clinical wing glazing
    "sage": "#5c7d72",           # calm sage-green upholstered waiting-room benches
    "oak": "#7c5838",            # lobby side tables & atrium wood trim
    "planter_leaf": "#3f633e",   # landscaped entry & interior boxwood planters
    "lamp": "#f9ebc0",           # recessed porte-cochère soffit lights & atrium ceiling rings
    "sign_panel": "#f4efe2",     # blank porte-cochère fascia, monument sign & suite directory
}

HW = 12.00                       # 24.00 m main building width (x = -12.00..+12.00 m)
ATR_HW = 3.80                    # 7.60 m wide central double-height glass atrium (x = -3.80..+3.80 m)
Z_REAR = -7.00                   # -Z greenway rear facade
Z_FRONT = 5.60                   # +Z main facade (atrium bumps out to +5.90 m)
WT = 0.34                        # exterior masonry wall thickness
H_WINGS = 8.90                   # 2-storey clinical wings roof height (parapet 9.25 m)
H_ATR = 9.95                     # proud central atrium roof height (parapet 10.25 m)


def add_punched_window(b, cx, cy, z_face, nz, w, h, m):
    """Recessed architectural window with dark-bronze mullions & Indiana-limestone sill/lintel."""
    b.box((cx, cy, z_face + nz * 0.025), (w, h, 0.05), m["glass"])
    # Limestone sill & header lintel
    b.box((cx, cy - h * 0.5 - 0.05, z_face + nz * 0.06), (w + 0.24, 0.10, 0.14), m["limestone"])
    b.box((cx, cy + h * 0.5 + 0.06, z_face + nz * 0.05), (w + 0.24, 0.12, 0.12), m["limestone"])
    # Dark-bronze perimeter frame & vertical mullion divider
    b.box((cx, cy + h * 0.5 - 0.03, z_face + nz * 0.05), (w + 0.04, 0.07, 0.08), m["bronze"])
    b.box((cx, cy - h * 0.5 + 0.03, z_face + nz * 0.05), (w + 0.04, 0.07, 0.08), m["bronze"])
    for sx in (-1.0, 0.0, 1.0):
        b.box((cx + sx * (w * 0.5), cy, z_face + nz * 0.05), (0.07, h, 0.08), m["bronze"])
    b.box((cx, cy + h * 0.18, z_face + nz * 0.055), (w, 0.05, 0.06), m["bronze"])


def add_side_window(b, x_face, nx, cy, cz, w, h, m):
    """Punched architectural window on -X or +X end walls."""
    b.box((x_face + nx * 0.025, cy, cz), (0.05, h, w), m["glass"])
    b.box((x_face + nx * 0.06, cy - h * 0.5 - 0.05, cz), (0.14, 0.10, w + 0.24), m["limestone"])
    b.box((x_face + nx * 0.05, cy + h * 0.5 + 0.06, cz), (0.12, 0.12, w + 0.24), m["limestone"])
    for sz in (-1.0, 0.0, 1.0):
        b.box((x_face + nx * 0.05, cy, cz + sz * (w * 0.5)), (0.08, h, 0.07), m["bronze"])
    b.box((x_face + nx * 0.055, cy + h * 0.18, cz), (0.06, 0.05, w), m["bronze"])


def add_planter(b, cx, cz, sx, sz, m):
    """Dressed Indiana-limestone architectural boxwood planter."""
    b.box((cx, 0.30, cz), (sx, 0.60, sz), m["limestone"])
    b.box((cx, 0.62, cz), (sx + 0.08, 0.08, sz + 0.08), m["limestone_dark"])
    b.box((cx, 0.84, cz), (sx - 0.14, 0.42, sz - 0.14), m["planter_leaf"])
    b.hit((cx, 0.46, cz), (sx + 0.04, 0.92, sz + 0.04))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("glass", "lamp"):
            rough = 0.18
        elif role in ("bronze", "travertine", "sign_panel"):
            rough = 0.42
        else:
            rough = 0.82
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_medical_office", solid_name="solid-colonly")
    b.first = m["limestone"]

    # --- 1. Flush Travertine Entry Aprons & Ground Floor Slab ---
    b.box((0.0, 0.02, -0.70), (HW * 2.0 + 0.30, 0.04, (Z_FRONT - Z_REAR) + 0.40), m["travertine"])
    # Front patient drop-off apron (+Z under porte-cochère) & rear greenway plaza (-Z)
    b.box((0.0, 0.02, Z_FRONT + 2.00), (11.20, 0.04, 4.10), m["travertine"])
    b.box((0.0, 0.02, Z_REAR - 1.15), (6.40, 0.04, 2.30), m["travertine"])
    b.hit((0.0, 0.02, 0.50), (HW * 2.0 + 0.40, 0.04, 18.60))

    # --- 2. Symmetrical 2-Storey Indiana-Limestone & Heritage-Brick Clinical Wings ---
    # West wing (x = -12.00..-3.80 m) and East wing (x = +3.80..+12.00 m), z = -7.00..+5.60 m
    WING_W = HW - ATR_HW          # 8.20 m per wing
    WING_D = Z_FRONT - Z_REAR     # 12.60 m
    WING_ZC = (Z_REAR + Z_FRONT) * 0.5  # -0.70 m
    Y_BELT = 4.45                 # limestone 1st-storey / brick 2nd-storey stringcourse split

    for sx_sign in (-1.0, 1.0):
        wxc = sx_sign * (ATR_HW + WING_W * 0.5)  # +-7.90 m
        # Ground storey (y = 0..4.45 m) in warm dressed Indiana limestone
        b.box((wxc, Y_BELT * 0.5, WING_ZC), (WING_W, Y_BELT, WING_D), m["limestone"])
        # Darker limestone plinth watertable around wing base
        b.box((wxc, 0.36, WING_ZC), (WING_W + 0.08, 0.72, WING_D + 0.08), m["limestone_dark"])
        # 2nd storey (y = 4.45..8.90 m) in refined heritage-red brick
        b.box((wxc, Y_BELT + (H_WINGS - Y_BELT) * 0.5, WING_ZC), (WING_W, H_WINGS - Y_BELT, WING_D), m["brick"])
        # Crisp projecting limestone stringcourse belt (y = 4.45 m) & upper parapet cornice (y = 8.90..9.25 m)
        b.box((wxc, Y_BELT, WING_ZC), (WING_W + 0.16, 0.24, WING_D + 0.16), m["limestone"])
        b.box((wxc, H_WINGS + 0.18, WING_ZC), (WING_W + 0.12, 0.36, WING_D + 0.12), m["limestone"])
        b.box((wxc, H_WINGS + 0.38, WING_ZC), (WING_W + 0.22, 0.10, WING_D + 0.22), m["limestone_dark"])
        # Flat roof recess inside parapet
        b.box((wxc, H_WINGS + 0.04, WING_ZC), (WING_W - 0.30, 0.10, WING_D - 0.30), m["roof"])
        # Limestone corner pilasters framing each wing on outer corners
        b.box((sx_sign * (HW - 0.10), H_WINGS * 0.5, Z_FRONT - 0.10), (0.48, H_WINGS, 0.48), m["limestone"])
        b.box((sx_sign * (HW - 0.10), H_WINGS * 0.5, Z_REAR + 0.10), (0.48, H_WINGS, 0.48), m["limestone"])
        b.hit((wxc, H_WINGS * 0.5, WING_ZC), (WING_W + 0.10, H_WINGS, WING_D + 0.10))

        # Punched 2-bay clinical windows on +Z front & -Z rear of each wing (1st & 2nd floor)
        for bx in (sx_sign * 5.85, sx_sign * 9.85):
            add_punched_window(b, bx, 2.35, Z_FRONT, 1.0, 2.30, 2.15, m)
            add_punched_window(b, bx, 6.65, Z_FRONT, 1.0, 2.30, 2.15, m)
            add_punched_window(b, bx, 2.35, Z_REAR, -1.0, 2.30, 2.15, m)
            add_punched_window(b, bx, 6.65, Z_REAR, -1.0, 2.30, 2.15, m)

        # Punched 3-bay clinical windows on -X and +X side facades (1st & 2nd floor)
        for bz in (-4.40, -0.70, 3.00):
            add_side_window(b, sx_sign * HW, sx_sign, 2.35, bz, 2.30, 2.15, m)
            add_side_window(b, sx_sign * HW, sx_sign, 6.65, bz, 2.30, 2.15, m)

    # --- 3. Proud Central Double-Height Glass Curtain-Wall Atrium (x = -3.80..+3.80 m) ---
    # Atrium projects 0.30 m proud at +Z (z = +5.90 m) and -Z (z = -7.20 m) and rises to y = 10.20 m!
    AZ_F, AZ_R = Z_FRONT + 0.30, Z_REAR - 0.20
    # Tall dressed-limestone portal piers framing the glass atrium on all four corners
    for sx_sign in (-1.0, 1.0):
        for az in (AZ_F - 0.24, AZ_R + 0.24):
            b.box((sx_sign * (ATR_HW - 0.20), H_ATR * 0.5, az), (0.56, H_ATR, 0.56), m["limestone"])
            b.hit((sx_sign * (ATR_HW - 0.20), H_ATR * 0.5, az), (0.60, H_ATR, 0.60))

    # Atrium roof slab, clerestory side enclosures & cantilevered dark-bronze brow cornice (y = 9.80..10.25 m)
    b.box((0.0, H_ATR - 0.05, (AZ_R + AZ_F) * 0.5), (ATR_HW * 2.0 + 0.16, 0.34, AZ_F - AZ_R + 0.16), m["limestone"])
    b.box((0.0, H_ATR + 0.18, (AZ_R + AZ_F) * 0.5), (ATR_HW * 2.0 + 0.56, 0.20, AZ_F - AZ_R + 0.56), m["bronze"])
    b.box((0.0, H_ATR - 0.25, (AZ_R + AZ_F) * 0.5), (ATR_HW * 2.0 - 0.30, 0.16, AZ_F - AZ_R - 0.30), m["cedar"])  # warm wood atrium ceiling
    # Airtight east & west upper clerestory lantern walls closing y = H_WINGS..H_ATR along x = +-ATR_HW
    for sx_sign in (-1.0, 1.0):
        cx_cl = sx_sign * (ATR_HW - 0.10)
        b.box((cx_cl, (H_WINGS + H_ATR - 0.20) * 0.5, (AZ_R + AZ_F) * 0.5),
              (0.16, H_ATR - H_WINGS, AZ_F - AZ_R - 0.40), m["glass"])
        for mz in (-4.40, -1.90, 0.60, 3.10):
            b.box((cx_cl, (H_WINGS + H_ATR - 0.20) * 0.5, mz), (0.20, H_ATR - H_WINGS, 0.12), m["bronze"])
        b.box((cx_cl, H_WINGS + 0.08, (AZ_R + AZ_F) * 0.5), (0.24, 0.18, AZ_F - AZ_R), m["bronze"])

    # Front (+Z = +5.90) & Rear (-Z = -7.20) bronze curtain-wall glazing leaving open step-free walk portals!
    for az, nz, dw, dh in ((AZ_F, 1.0, 2.80, 2.52), (AZ_R, -1.0, 2.40, 2.44)):
        # Upper full-width curtain wall above doorway (y = dh..H_ATR-0.24)
        uh = (H_ATR - 0.24) - dh
        b.box((0.0, dh + uh * 0.5, az - nz * 0.08), (ATR_HW * 2.0 - 0.72, uh, 0.08), m["glass"])
        # Side sidelight glazing flanking open doorway (y = 0.04..dh)
        side_w = (ATR_HW - 0.36) - dw * 0.5
        for sx_sign in (-1.0, 1.0):
            sxc = sx_sign * (dw * 0.5 + side_w * 0.5)
            b.box((sxc, dh * 0.5, az - nz * 0.08), (side_w, dh, 0.08), m["glass"])
            b.box((sxc, 0.28, az - nz * 0.08), (side_w, 0.52, 0.14), m["bronze"])  # low kick panel
            b.hit((sxc, dh * 0.5, az - nz * 0.08), (side_w, dh, 0.22))
        # Dark-bronze vertical & horizontal curtain-wall mullions
        for mx in (-3.44, -dw * 0.5, 0.0, dw * 0.5, 3.44):
            if abs(mx) < 0.01:
                # Center mullion starts ABOVE the open walk doorway!
                b.box((mx, dh + uh * 0.5, az - nz * 0.05), (0.10, uh, 0.16), m["bronze"])
            else:
                b.box((mx, (H_ATR - 0.24) * 0.5, az - nz * 0.05), (0.12, H_ATR - 0.24, 0.16), m["bronze"])
        for my in (dh, 4.60, 6.45, 8.25, H_ATR - 0.24):
            b.box((0.0, my, az - nz * 0.05), (ATR_HW * 2.0 - 0.68, 0.12, 0.16), m["bronze"])

    # --- 4. Drive-Under Patient Drop-Off Porte-Cochère (+Z, z = +5.90..+9.60 m) ---
    PC_X = 5.10                   # piers at x = +-5.10 m -> 9.20 m clear drive-under span
    PC_Z0, PC_Z1 = AZ_F, AZ_F + 3.70  # z = +5.90..+9.60 m
    PC_Y0, PC_Y1 = 3.84, 4.68     # 3.84 m clear ambulance/SUV drive-under height

    # Paired dressed-limestone drive-under columns on stone plinths + protective bollards
    for sx_sign in (-1.0, 1.0):
        px = sx_sign * PC_X
        pz = PC_Z1 - 0.36
        b.box((px, 0.50, pz), (0.92, 1.00, 0.92), m["limestone_dark"])
        b.box((px, 1.00 + (PC_Y0 - 1.00) * 0.5, pz), (0.72, PC_Y0 - 1.00, 0.72), m["limestone"])
        b.box((px, PC_Y0 - 0.08, pz), (0.88, 0.16, 0.88), m["limestone_dark"])
        b.hit((px, PC_Y0 * 0.5, pz), (0.94, PC_Y0, 0.94))
        # Protective dark-bronze steel bollards flanking inner drive face of piers
        for bz_b in (pz - 0.68, pz + 0.68):
            b.box((px - sx_sign * 0.58, 0.46, bz_b), (0.14, 0.92, 0.14), m["bronze"])

    # Canopy structure: dark-bronze architectural fascia, warm cedar soffit, linear soffit light strips
    b.box((0.0, (PC_Y0 + PC_Y1) * 0.5, (PC_Z0 + PC_Z1) * 0.5),
          (PC_X * 2.0 + 1.24, PC_Y1 - PC_Y0, PC_Z1 - PC_Z0), m["bronze"])
    b.box((0.0, PC_Y1 + 0.04, (PC_Z0 + PC_Z1) * 0.5),
          (PC_X * 2.0 + 1.34, 0.10, PC_Z1 - PC_Z0 + 0.10), m["limestone"])
    b.box((0.0, PC_Y0 + 0.04, (PC_Z0 + PC_Z1) * 0.5),
          (PC_X * 2.0 + 0.60, 0.08, PC_Z1 - PC_Z0 - 0.30), m["cedar"])
    for lz in (PC_Z0 + 1.05, PC_Z0 + 2.55):
        b.box((0.0, PC_Y0 - 0.01, lz), (8.20, 0.04, 0.22), m["lamp"])

    # Prominent Blank Porte-Cochère Fascia Signboard (`sign_panel`, 7.40 x 0.62 m) proud on +Z beam
    b.box((0.0, (PC_Y0 + PC_Y1) * 0.5, PC_Z1 + 0.03), (7.56, 0.72, 0.06), m["limestone"])
    b.box((0.0, (PC_Y0 + PC_Y1) * 0.5, PC_Z1 + 0.06), (7.40, 0.62, 0.04), m["sign_panel"])

    # Rear (-Z) Greenway Trail Cantilevered Bronze Canopy & Boxwood Planters
    b.box((0.0, 3.30, AZ_R - 0.95), (5.20, 0.24, 1.90), m["bronze"])
    b.box((0.0, 3.18, AZ_R - 0.95), (4.80, 0.05, 1.50), m["cedar"])
    b.box((0.0, 3.15, AZ_R - 0.95), (3.40, 0.04, 0.20), m["lamp"])
    # Architectural limestone boxwood planters flanking both front and rear entrances
    for sx_sign in (-1.0, 1.0):
        add_planter(b, sx_sign * 2.85, AZ_F + 0.62, 1.40, 0.76, m)
        add_planter(b, sx_sign * 2.65, AZ_R - 0.60, 1.30, 0.72, m)

    # --- 5. Freestanding Indiana-Limestone Monument Sign (`sign_panel`, 2.20 x 1.10 m) ---
    MS_X, MS_Z = -8.60, 8.60
    b.box((MS_X, 0.28, MS_Z), (2.96, 0.56, 0.68), m["limestone_dark"])
    b.box((MS_X, 1.12, MS_Z), (2.68, 1.24, 0.44), m["limestone"])
    b.box((MS_X, 1.80, MS_Z), (2.82, 0.14, 0.54), m["limestone_dark"])
    # Double-sided blank directory panel (`sign_panel`)
    b.box((MS_X, 1.14, MS_Z + 0.23), (2.20, 1.02, 0.04), m["sign_panel"])
    b.box((MS_X, 1.14, MS_Z - 0.23), (2.20, 1.02, 0.04), m["sign_panel"])
    b.hit((MS_X, 0.94, MS_Z), (2.96, 1.88, 0.72))

    # --- 6. Paired Screened Rooftop HVAC Enclosures on Clinical Wing Roofs (Clear of Central Atrium) ---
    for sx_sign in (-1.0, 1.0):
        hx = sx_sign * 7.90
        hz = -2.40
        b.box((hx, H_WINGS + 0.56, hz), (4.80, 1.08, 3.20), m["bronze"])
        b.box((hx, H_WINGS + 1.12, hz), (4.94, 0.09, 3.34), m["limestone"])
        for ly in (H_WINGS + 0.32, H_WINGS + 0.60, H_WINGS + 0.88):
            b.box((hx, ly, hz), (4.90, 0.05, 3.30), m["limestone_dark"])

    # --- 7. Walkable Sunlit Atrium Interior (Reception Desk, Lounge Benches, Directory & 2nd-Floor Overlook) ---
    # West cedar-and-limestone check-in reception desk (x = -3.40..-1.35 m, z = -1.60..+1.80 m)
    b.box((-2.40, 0.56, 0.10), (1.05, 1.04, 3.20), m["cedar"])
    b.box((-2.40, 1.11, 0.10), (1.16, 0.08, 3.30), m["limestone"])
    b.box((-2.02, 0.88, 0.10), (0.34, 0.44, 3.20), m["limestone_dark"])  # transaction ledge
    b.hit((-2.40, 0.58, 0.10), (1.20, 1.16, 3.32))
    # Blank interior bronze-framed suite directory on west atrium wall (`sign_panel`, 1.80 x 1.20 m)
    b.box((-3.74, 1.72, 2.85), (0.08, 1.32, 1.92), m["bronze"])
    b.box((-3.69, 1.72, 2.85), (0.04, 1.20, 1.80), m["sign_panel"])

    # East waiting lounge: two sage upholstered benches & oak side table (x = +1.70..+3.35 m)
    for bz in (-1.45, 1.55):
        b.box((2.55, 0.44, bz), (0.86, 0.14, 1.95), m["sage"])
        b.box((2.92, 0.78, bz), (0.14, 0.56, 1.95), m["sage"])
        for lz in (-0.82, 0.82):
            b.box((2.55, 0.22, bz + lz), (0.76, 0.44, 0.08), m["oak"])
        b.hit((2.55, 0.52, bz), (0.94, 1.04, 2.00))
    b.box((2.40, 0.48, 0.05), (0.72, 0.08, 0.72), m["oak"])
    b.box((2.40, 0.24, 0.05), (0.14, 0.48, 0.14), m["bronze"])

    # Visible 2nd-floor atrium overlook bridge/balcony along east/west edges & hanging halo pendant lamps
    for sx_sign in (-1.0, 1.0):
        b.box((sx_sign * 3.10, 4.55, -0.70), (1.30, 0.22, 11.40), m["limestone"])
        b.box((sx_sign * 2.50, 5.16, -0.70), (0.06, 1.04, 11.40), m["glass"])
        b.box((sx_sign * 2.50, 5.68, -0.70), (0.10, 0.08, 11.40), m["bronze"])
    # Three luminous warm atrium pendant lamp fixtures descending from the cedar ceiling
    for lz in (-3.60, -0.70, 2.20):
        b.box((0.0, 8.65, lz), (0.05, 1.90, 0.05), m["bronze"])
        b.box((0.0, 7.64, lz), (1.40, 0.14, 1.40), m["lamp"])

    # --- 8. Export & Previews ---
    notes = (
        "Standing List Round 21 (2/4): Damhead Greenway Medical Office Pavilion (`damhead_medical_office`, "
        "~24.40 x 17.50 x 10.40 m, +Z porte-cochère front, 2 parts `damhead_medical_office` + `solid-colonly`, "
        "role `sign_panel`). Contemporary Hamilton-County style 2-storey Indiana-limestone & heritage-brick "
        "clinical wings flanking a proud double-height dark-bronze curtain-wall atrium; 3.84 m drive-under "
        "patient drop-off porte-cochère with cedar soffit, linear soffit lighting & blank fascia signboard; "
        "freestanding double-sided limestone monument sign; step-free open +Z/-Z walk-through travertine "
        "lobby with cedar reception desk, sage lounge benches, 2nd-floor glass overlook balconies, blank "
        "interior suite directory, rear greenway canopy & louvered rooftop HVAC screen."
    )
    record = oc.export("damhead_medical_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_medical_office", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 4.60, 0.60)))
    print(f"Built damhead_medical_office: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
