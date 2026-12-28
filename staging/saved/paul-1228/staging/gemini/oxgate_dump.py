"""Oxgate Municipal Transfer & Brush Yard — the town dump (`oxgate_dump`).

Spec (`staging/gemini/PACK.md`, 17 December night, item 1; `staging/gemini_desktop/reply_8.md`, Job 4.4):
- Footprint about `110 x 70 m` (`x = -55.0..+55.0`, `z = -35.0..+35.0`), origin `(0, 0, 0)` on the
  ground at the middle, `+Z` is the gate on Bottom Road.
- **Chosen**:
  * Movable welded iron pipe barrier gate (`gate` + child `gate-colonly`, pivoted at the west hinge
    post `(+13.10, 0.90, +33.20)`) is modelled swung open `90 deg` inward along the west lane verge so
    the `+Z` entry lane, flush truck scale, and jump ramp are immediately drivable in play while game
    code can swing `gate` `-90 deg` about Y to close the `7.80 m` bridge-neck lane onto the east latch post.
  * Base gravel yard pad sits visual-only (`y = 0.00..0.04 m`, `solid=False`) so terrain stays flat
    at `y = 0.0`, while `solid-colonly` covers strictly the shack (leaving the `1.16 x 2.18 m` door and
    lane-side sliding receipt window open), the four hollow open-top roll-off bins, the three transfer
    hoppers' walls and sloped roof, the `2.50 m` earth berm, the `1.50 m` concrete tipping deck and its
    `1 in 11.2` (`16.80 m` run) earth jump ramp and edge kerb, the two concrete highway barriers, the
    gate posts, and the emergency sand hopper legs/body.
- **The gate lane (`+Z`, centred at `x = +17.00`)**:
  * Green corrugated-tin gate shack (`3.20 x 4.20 m` at `x = +10.50, z = +23.50`) with a lane-side
    (`+X`) sliding receipt window & stainless shelf, one `0.16 m` concrete step to an open `1.16 x 2.18 m`
    door (`0.70 x 1.80 m` player verified), walkable scale desk & brass spring scale inside, stove flue,
    and blank front `sign_panel`.
  * Flush steel platform truck scale (`4.20 x 14.00 m` at `x = +17.00, z = +23.50`) set flush in the
    concrete pit (`y = 0.09 m`) with low yellow edge rub-rails (`4.44 m` clear for Borg 220).
  * Iron pipe swing gate at `z = +33.20` and two tapered concrete highway barriers at `z = +13.60`
    narrowing the lane past the shack to `4.60 m` clear.
- **The tipping platform & four open roll-off bins (west half)**:
  * Raised concrete tipping deck **`1.50 m` up** (`28.0 x 12.0 m`, `x = -46.0..-18.0, z = -1.5..+10.5`),
    reached from `+Z` by a **`1 in 11.2`** earth-and-gravel ramp (`16.80 m` run, `z = +27.3..+10.5`,
    `<= 1 in 10`), with segmented `0.24 m` wheel-stop kerbs along the `-Z = -1.50 m` tipping/launch edge
    and side guardrails on `-X`/`+X`.
  * Below the `-Z` edge stand **four open roll-off bins** (`6.50 x 2.40 m, 1.80 m` deep, hollow open
    tops at `x = -42.2, -35.4, -28.6, -21.8`): scrap iron, torn asphalt shingles, flattened cardboard
    cartons, and bulky waste (old mattresses & timber frames).
- **Three covered concrete transfer hoppers (north-east)**:
  * Three `11.0 m` reinforced-concrete tipping bays (`x = +12.0..+45.0, z = -30.0..-17.5`) with
    refuse-truck-height (`1.15 m`) front tipping kerbs and dark chute mouths under **one continuous
    sloped corrugated-steel roof** (`y = 4.67..6.47 m`).
- **The brush pit, gravel push-pad & emergency sand hopper (north-west & centre)**:
  * Wide shallow brush hollow (`x = -43.0..-9.0, z = -29.0..-16.0`) behind a **`2.50 m` high**
    three-sided sloped earth berm, filled with heaped storm-split limbs and brush.
  * Pale crushed-limestone gravel push-pad (`x = -12.0..+11.0, z = -17.0..+2.0`) where the tracked
    loader works, with the **emergency sand hopper on steel legs** (`x = +4.60, z = -15.80`) holding
    dry golden sand and a bottom dump lever beside the brush pit mouth.
- At most `8,000` triangles; nothing thinner than `3 cm`.

Run with:  python3 art/build.py oxgate_dump
Writes mods/base/models/oxgate_dump.glb and art/data/oxgate_dump.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "lib")
if not os.path.isdir(LIB):
    LIB = os.path.join(os.path.dirname(os.path.dirname(HERE)), "art", "lib")
sys.path.insert(0, LIB)
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel": "#8c8679",
    "gravel_pad": "#a59f91",
    "lane_asphalt": "#56585c",
    "earth_berm": "#5d6847",
    "earth_pit": "#4d4234",
    "concrete": "#9f9b92",
    "concrete_dark": "#7b776f",
    "tin_green": "#2e5b3c",
    "tin_rib": "#22462d",
    "roof_steel": "#535b63",
    "steel_scale": "#4a525a",
    "steel_dark": "#2c3136",
    "pipe_yellow": "#d6a328",
    "safety_red": "#b5332a",
    "bin_blue": "#2e5275",
    "bin_oxide": "#7a3b2e",
    "bin_green": "#35593c",
    "bin_ochre": "#9a7128",
    "scrap_rust": "#6e4029",
    "shingle_dark": "#36383b",
    "cardboard": "#b8925a",
    "mattress": "#dfd9c8",
    "wood_limb": "#6b5035",
    "brush_dry": "#59613a",
    "sand_gold": "#d4b46a",
    "chute_dark": "#1d2024",
    "glass": "#2b3f4e",
    "sign_panel": "#f2ece0",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_dump")
    b.first = m["concrete"]

    # --- 1. Visual Yard Gravel Apron, Loader Push-Pad & +Z Gate Lane (y = 0.00..0.04 m) ---
    b.box((0.0, 0.020, 0.0), (108.0, 0.040, 68.0), m["gravel"])
    # Pale crushed-limestone tracked-loader push-pad between hoppers, bins, and brush pit (top 0.055 m)
    b.box((-0.50, 0.030, -7.50), (23.0, 0.050, 19.0), m["gravel_pad"])
    # Gate approach lane entering from Bottom Road (+Z = +35.0 inward to +6.0 at x = +17.0, top 0.052 m)
    b.box((17.00, 0.028, 20.50), (8.60, 0.048, 29.0), m["lane_asphalt"])

    # Low weathered perimeter earth/timber boundary markers at outer corners (keeps 110 x 70 m readable)
    for px in (-54.2, 54.2):
        for pz in (-34.2, 34.2):
            b.box((px, 0.55, pz), (0.28, 1.10, 0.28), m["wood_limb"])

    # --- 2. The Gate Lane (+Z): Iron Pipe Swing Gate, Green Corrugated-Tin Shack, Scale & Barriers ---
    # Heavy iron gate hinge post (west, x = +12.90) & latch post (east, x = +21.10) at z = +33.20 (7.92 m clear)
    for gx in (12.90, 21.10):
        b.box((gx, 0.72, 33.20), (0.28, 1.44, 0.28), m["steel_dark"], solid=True)
        b.box((gx, 1.47, 33.20), (0.32, 0.06, 0.32), m["pipe_yellow"])

    # Movable welded iron pipe gate (`gate` + `gate-colonly`) pivoted at hinge post (+13.10, 0.90, +33.20),
    # modelled swung open 90 deg inward (-Z) along the west lane shoulder so trucks & ramp jumpers drive straight in
    gate_origin = bl((13.10, 0.90, 33.20))
    gate = oc.Part("gate", origin=gate_origin, parent=b.seen)
    gate_col = oc.Part("gate-colonly", origin=gate_origin, parent=gate)

    def gbox(center, size, mat_use):
        gate.box(bl(center), (size[0], size[2], size[1]), mat_use)

    # 7.80 m welded 2-rail iron pipe barrier running from z = +33.20 inward to z = +25.40 along x = +13.10
    for ry in (0.58, 1.12):
        gbox((13.10, ry, 29.30), (0.09, 0.09, 7.80), m["pipe_yellow"])
    for vz in (33.12, 30.55, 27.95, 25.48):
        gbox((13.10, 0.85, vz), (0.09, 0.64, 0.09), m["steel_dark"])
    gate.beam(bl((13.10, 1.10, 33.05)), bl((13.10, 0.60, 28.05)), 0.08, 0.08, m["pipe_yellow"])
    gbox((13.10, 0.85, 29.30), (0.14, 0.42, 1.20), m["safety_red"])
    gate_col.box(bl((13.10, 0.85, 29.30)), (0.18, 7.80, 0.72), b.first)

    # Flush platform truck scale (`4.20 x 14.00 m` at x = +17.00, z = +23.50)
    SX, SZ = 17.00, 23.50
    b.box((SX, 0.035, SZ), (4.80, 0.07, 14.60), m["concrete_dark"], solid=True)
    b.box((SX, 0.055, SZ), (4.20, 0.07, 14.00), m["steel_scale"], solid=True)
    for side in (-1, 1):
        b.box((SX + side * 2.34, 0.14, SZ), (0.24, 0.20, 14.00), m["pipe_yellow"], solid=True)

    # Green corrugated-tin gate shack (`3.20 x 4.20 m` at x = +10.50, z = +23.50; east wall x = +12.10 faces scale!)
    HX, HZ = 10.50, 23.50
    HW, HD = 1.60, 2.10    # 3.20 x 4.20 m
    WT = 0.16
    FL_Y = 0.16
    # Concrete base slab + single entry step on -X/+Z door side (0.16 m step, walkable, player 0.70 x 1.80 m verified)
    b.box((HX, FL_Y / 2.0, HZ), (3.32, FL_Y, 4.32), m["concrete"], solid=True)
    b.box((HX - 0.15, 0.08, HZ + HD + 0.30), (1.50, 0.16, 0.56), m["concrete"], solid=True)
    # Shack walls: +Z front has open 1.16 x 2.18 m door at x = HX - 0.15; +X lane side has sliding receipt window!
    b.wall("x", HZ + HD - WT / 2.0, HX - HW, HX + HW, 2.66, m["tin_green"],
           gaps=[(HX - 0.15, 1.16, FL_Y, FL_Y + 2.18)], thick=WT, bottom=FL_Y)
    b.wall("x", HZ - HD + WT / 2.0, HX - HW, HX + HW, 2.66, m["tin_green"],
           gaps=[(HX, 1.10, 1.15, 2.05)], thick=WT, bottom=FL_Y)
    b.wall("z", HX - HW + WT / 2.0, HZ - HD + WT, HZ + HD - WT, 2.72, m["tin_green"], thick=WT, bottom=FL_Y)
    # East (+X) lane-facing wall with sliding receipt window (`1.50 x 1.05 m`, half open!)
    b.wall("z", HX + HW - WT / 2.0, HZ - HD + WT, HZ + HD - WT, 2.98, m["tin_green"],
           gaps=[(HZ + 0.15, 1.50, 1.08, 2.13)], thick=WT, bottom=FL_Y)
    # Trapezoidal top wall fill under single-slope shed roof (2.66 m base -> west 2.72 m, east 2.98 m; >= 6 cm everywhere)
    for wz in (HZ - HD + WT / 2.0, HZ + HD - WT / 2.0):
        b.slab([(HX - HW, wz - WT / 2.0), (HX + HW, wz - WT / 2.0),
                (HX + HW, wz + WT / 2.0), (HX - HW, wz + WT / 2.0)],
               2.66, 2.98, m["tin_green"], solid=True,
               bottom_y=[2.66, 2.66, 2.66, 2.66], top_y=[2.72, 2.98, 2.98, 2.72])
    # Corrugated vertical ribs (>= 4 cm) on exterior walls
    for k in range(5):
        rz = HZ - 1.60 + k * 0.80
        b.box((HX - HW - 0.025, 1.44, rz), (0.05, 2.52, 0.06), m["tin_rib"])
        if abs(rz - (HZ + 0.15)) > 0.85:
            b.box((HX + HW + 0.025, 1.55, rz), (0.05, 2.75, 0.06), m["tin_rib"])
    # Sliding receipt window glass (rear fixed pane + slid-back front pane leaving 0.72 m open pass-through) & receipt shelf
    b.box((HX + HW - 0.06, 1.60, HZ - 0.22), (0.05, 1.02, 0.76), m["glass"])
    b.box((HX + HW - 0.02, 1.60, HZ - 0.16), (0.05, 1.02, 0.76), m["glass"])
    b.box((HX + HW + 0.14, 1.05, HZ + 0.15), (0.34, 0.07, 1.66), m["steel_scale"], solid=True)
    b.box((HX, 1.60, HZ - HD + 0.08), (1.06, 0.88, 0.05), m["glass"], solid=True)
    # Open door leaf swung inward against west interior wall + interior scale desk & brass spring scale
    b.box((HX - 0.70, FL_Y + 1.06, HZ + HD - WT - 0.54), (0.07, 2.12, 1.04), m["tin_rib"], solid=True)
    b.box((HX + 0.95, FL_Y + 0.44, HZ + 0.15), (0.58, 0.88, 2.20), m["wood_limb"], solid=True)
    b.box((HX + 0.95, FL_Y + 1.05, HZ + 0.55), (0.28, 0.34, 0.28), m["sand_gold"])
    # Sloped corrugated-steel shack roof (west 2.73 m -> east 3.03 m) + stove pipe + blank front `sign_panel`
    b.slab([(HX - HW - 0.26, HZ - HD - 0.26), (HX + HW + 0.32, HZ - HD - 0.26),
            (HX + HW + 0.32, HZ + HD + 0.26), (HX - HW - 0.26, HZ + HD + 0.26)],
           2.73, 3.17, m["roof_steel"], solid=True,
           bottom_y=[2.73, 3.03, 3.03, 2.73], top_y=[2.87, 3.17, 3.17, 2.87])
    b.seen.lathe((HX - 0.85, -(HZ - 1.15)), [(2.85, 0.09), (3.85, 0.09), (3.96, 0.16)], 8, m["steel_dark"])
    b.box((HX, 2.52, HZ + HD + 0.04), (2.56, 0.54, 0.07), m["steel_dark"])
    b.box((HX, 2.52, HZ + HD + 0.09), (2.40, 0.44, 0.04), m["sign_panel"])

    # Two tapered concrete highway barriers narrowing the lane past the shack (`z = +13.60`, 4.60 m clear gap!)
    for bx in (13.55, 20.45):
        b.seen.prism((bx, -13.60, 0.0, 2.30, 0.64), (bx, -13.60, 0.92, 2.30, 0.24), m["concrete"])
        b.solid.prism((bx, -13.60, 0.0, 2.30, 0.64), (bx, -13.60, 0.92, 2.30, 0.24), b.first)
        b.box((bx, 0.76, 13.60), (0.36, 0.18, 0.32), m["pipe_yellow"])

    # --- 3. Raised Concrete Tipping Platform (1.50 m up), 1-in-11.2 Earth Jump Ramp & 4 Open Roll-Off Bins ---
    # Concrete tipping deck: x = -46.0..-18.0 (28.0 m), z = -1.50..+10.50 (12.0 m), top strictly y = 1.50 m
    DX0, DX1 = -46.0, -18.0
    DZ0, DZ1 = -1.50, 10.50
    DECK_H = 1.50
    b.box(((DX0 + DX1) / 2.0, (DECK_H - 0.20) / 2.0, (DZ0 + DZ1) / 2.0),
          (DX1 - DX0, DECK_H + 0.20, DZ1 - DZ0), m["concrete"], solid=True)
    # Dark concrete retaining face strip along the -Z tipping drop wall
    b.box(((DX0 + DX1) / 2.0, 0.75, DZ0 - 0.04), (DX1 - DX0 + 0.08, 1.46, 0.08), m["concrete_dark"])
    # Segmented wheel-stop concrete kerbs along the -Z = -1.50 m tipping edge (0.24 m high: holds backing pickups, launches fast jump trucks!)
    for kx in (-42.2, -35.4, -28.6, -21.8):
        b.box((kx, DECK_H + 0.12, DZ0 + 0.18), (4.80, 0.24, 0.34), m["pipe_yellow"], solid=True)
    # Side steel safety guardrails on West (-46.0) & East (-18.0) edges ONLY (+Z ramp & -Z tipping jump edge stay wide open!)
    for sx in (DX0 + 0.16, DX1 - 0.16):
        b.box((sx, DECK_H + 0.94, (DZ0 + DZ1) / 2.0), (0.10, 0.09, 11.40), m["steel_dark"], solid=True)
        b.box((sx, DECK_H + 0.48, (DZ0 + DZ1) / 2.0), (0.08, 0.08, 11.40), m["steel_dark"])
        for pz in (-1.1, 2.6, 6.3, 10.0):
            b.box((sx, DECK_H + 0.48, pz), (0.12, 0.96, 0.12), m["steel_dark"], solid=True)

    # Earth & gravel access/jump ramp climbing South-to-North: z = +27.30 (y = 0.00) -> z = +10.50 (y = 1.50)
    # Horizontal run = 16.80 m for 1.50 m rise => exact 1 in 11.20 slope (strictly gentler than 1 in 10!)
    RX_MID = -32.0
    RZ_TOP, RZ_BOT = 10.50, 27.30
    # Earth embankment core with sloped grass shoulders (18.4 m base narrowing to 14.4 m roadway crest)
    b.slab([(RX_MID - 9.2, RZ_TOP), (RX_MID + 9.2, RZ_TOP),
            (RX_MID + 9.2, RZ_BOT), (RX_MID - 9.2, RZ_BOT)],
           -0.15, DECK_H, m["earth_berm"], solid=True,
           bottom_y=[-0.15, -0.15, -0.15, -0.15],
           top_y=[DECK_H - 0.06, DECK_H - 0.06, 0.00, 0.00])
    # Compacted gravel drivable ramp roadway (`13.6 m` wide, flush onto the `1.50 m` concrete deck!)
    b.slab([(RX_MID - 6.8, RZ_TOP), (RX_MID + 6.8, RZ_TOP),
            (RX_MID + 6.8, RZ_BOT), (RX_MID - 6.8, RZ_BOT)],
           -0.10, DECK_H, m["gravel_pad"], solid=True,
           bottom_y=[-0.10, -0.10, -0.10, -0.10],
           top_y=[DECK_H, DECK_H, 0.03, 0.03])

    # Four open roll-off bins standing directly below the -Z = -1.50 m tipping edge (6.50 x 2.40 m, 1.80 m deep)
    bin_specs = [
        (-42.2, m["bin_blue"], "iron"),
        (-35.4, m["bin_oxide"], "shingles"),
        (-28.6, m["bin_green"], "cardboard"),
        (-21.8, m["bin_ochre"], "bulky"),
    ]
    BZ_MID = -5.10    # spans z = -8.35 .. -1.85 (6.50 m long, tucked right under z = -1.50 tipping wall!)
    BL, BW, BH = 6.50, 2.40, 1.80
    BT = 0.12
    for bx, bmat, kind in bin_specs:
        # Hollow open-top steel bin floor + 4 walls (solid=True on each wall so open interior is real!)
        b.box((bx, 0.09, BZ_MID), (BW, 0.14, BL), bmat, solid=True)
        b.box((bx - BW / 2.0 + BT / 2.0, BH / 2.0 + 0.03, BZ_MID), (BT, BH, BL), bmat, solid=True)
        b.box((bx + BW / 2.0 - BT / 2.0, BH / 2.0 + 0.03, BZ_MID), (BT, BH, BL), bmat, solid=True)
        b.box((bx, BH / 2.0 + 0.03, BZ_MID - BL / 2.0 + BT / 2.0), (BW - 2 * BT, BH, BT), bmat, solid=True)
        b.box((bx, BH / 2.0 + 0.03, BZ_MID + BL / 2.0 - BT / 2.0), (BW - 2 * BT, BH, BT), bmat, solid=True)
        # Exterior vertical stiffener ribs & steel hook-lift bail + rear ground rollers
        for rz in (BZ_MID - 2.1, BZ_MID, BZ_MID + 2.1):
            b.box((bx - BW / 2.0 - 0.03, BH / 2.0 + 0.03, rz), (0.06, BH - 0.12, 0.10), m["steel_dark"])
            b.box((bx + BW / 2.0 + 0.03, BH / 2.0 + 0.03, rz), (0.06, BH - 0.12, 0.10), m["steel_dark"])
        for rx in (-0.82, 0.82):
            b.seen.disc(bl((bx + rx, 0.16, BZ_MID - BL / 2.0 - 0.10)), 0.16, 0.18, m["steel_dark"], axis="x", sides=8)

        # Distinct load inside each open roll-off bin:
        if kind == "iron":
            b.box((bx, 0.55, BZ_MID), (2.05, 0.78, 5.90), m["scrap_rust"], solid=True)
            b.beam((bx - 0.45, 0.95, BZ_MID - 1.8), (bx + 0.55, 1.48, BZ_MID + 1.6), 0.18, 0.16, m["steel_scale"])
            b.beam((bx + 0.50, 0.92, BZ_MID - 1.5), (bx - 0.40, 1.38, BZ_MID + 1.9), 0.14, 0.14, m["scrap_rust"])
            b.seen.disc(bl((bx - 0.25, 1.25, BZ_MID + 0.3)), 0.38, 0.12, m["steel_dark"], axis="x", sides=8)
        elif kind == "shingles":
            b.box((bx, 0.62, BZ_MID), (2.05, 0.92, 5.90), m["shingle_dark"], solid=True)
            b.beam((bx - 0.25, 1.12, BZ_MID - 1.6), (bx + 0.30, 1.32, BZ_MID + 1.4), 1.45, 0.18, m["shingle_dark"])
        elif kind == "cardboard":
            b.box((bx, 0.64, BZ_MID), (2.05, 0.96, 5.90), m["cardboard"], solid=True)
            b.beam((bx - 0.15, 1.18, BZ_MID - 1.7), (bx + 0.20, 1.42, BZ_MID + 1.5), 1.65, 0.14, m["cardboard"])
        else:
            b.box((bx, 0.58, BZ_MID), (2.05, 0.84, 5.90), m["wood_limb"], solid=True)
            # Two tossed old box-spring mattresses tilted inside the bulky-waste bin
            b.beam((bx - 0.18, 1.02, BZ_MID - 1.9), (bx + 0.12, 1.62, BZ_MID + 0.3), 1.55, 0.24, m["mattress"])
            b.beam((bx + 0.15, 0.98, BZ_MID + 0.2), (bx - 0.10, 1.52, BZ_MID + 2.2), 1.48, 0.22, m["mattress"])

    # --- 4. Three Covered Concrete Transfer Hoppers Under One Sloped Steel Roof (NE Sector) ---
    # Spans x = +12.0..+45.0 (33.0 m = three 11.0 m bays), z = -30.0..-17.5 (12.5 m deep)
    HX0, HX1 = 12.0, 45.0
    HZ0, HZ1 = -30.0, -17.5
    H_BACK, H_FRONT = 4.65, 6.05
    # Continuous concrete back wall (z = -30.0)
    b.box(((HX0 + HX1) / 2.0, H_BACK / 2.0, HZ0 + 0.22), (HX1 - HX0, H_BACK, 0.45), m["concrete"], solid=True)
    # Four sloped-top concrete divider & end wing walls matching the single-slope steel roof soffit
    for wx in (12.0, 23.0, 34.0, 45.0):
        x_lo = wx if wx == 12.0 else (wx - 0.45 if wx == 45.0 else wx - 0.225)
        x_hi = x_lo + 0.45
        b.slab([(x_lo, HZ0), (x_hi, HZ0), (x_hi, HZ1), (x_lo, HZ1)],
               0.0, H_FRONT, m["concrete"], solid=True,
               bottom_y=[0.0, 0.0, 0.0, 0.0],
               top_y=[H_BACK, H_BACK, H_FRONT, H_FRONT])
        b.box(((x_lo + x_hi) / 2.0, 1.25, HZ1 + 0.12), (0.52, 2.50, 0.24), m["pipe_yellow"])
    # Three truck-height (`1.15 m`) front tipping kerbs & recessed dark hopper mouths
    for bcx in (17.5, 28.5, 39.5):
        b.box((bcx, 0.58, HZ1 - 0.22), (10.10, 1.15, 0.45), m["concrete_dark"], solid=True)
        b.box((bcx, 1.21, HZ1 - 0.22), (10.10, 0.12, 0.50), m["pipe_yellow"], solid=True)
        # Sloped dark hopper throat behind the 1.15 m truck tipping sill
        b.slab([(bcx - 5.0, HZ0 + 0.45), (bcx + 5.0, HZ0 + 0.45),
                (bcx + 5.0, HZ1 - 0.45), (bcx - 5.0, HZ1 - 0.45)],
               0.15, 1.95, m["chute_dark"], solid=True,
               bottom_y=[0.15, 0.15, 0.15, 0.15],
               top_y=[1.95, 1.95, 0.45, 0.45])
    # One continuous sloped corrugated-steel roof spanning all three hoppers (`34.6 x 14.8 m`)
    b.slab([(HX0 - 0.8, HZ0 - 0.8), (HX1 + 0.8, HZ0 - 0.8),
            (HX1 + 0.8, HZ1 + 1.5), (HX0 - 0.8, HZ1 + 1.5)],
           H_BACK + 0.02, H_FRONT + 0.42, m["roof_steel"], solid=True,
           bottom_y=[H_BACK + 0.02, H_BACK + 0.02, H_FRONT + 0.16, H_FRONT + 0.16],
           top_y=[H_BACK + 0.26, H_BACK + 0.26, H_FRONT + 0.42, H_FRONT + 0.42])

    # --- 5. The Brush Pit Behind a 2.50 m Earth Berm + Tangled Limb Heap (NW Sector) ---
    # Wide shallow dark-earth brush pit floor (`x = -43.0..-9.0, z = -29.0..-16.0`)
    b.box((-26.0, 0.035, -22.5), (32.0, 0.07, 13.0), m["earth_pit"])
    # Three-sided 2.50 m high sloped earth berm wrapping North (-Z), West (-X), and SW flank of brush pit
    BERM_H = 2.50
    # North berm (`x = -47.0..-5.0, z = -34.0..-27.5`, flat crest 2.0 m wide at y = 2.50 m)
    b.slab([(-47.0, -34.0), (-5.0, -34.0), (-7.0, -31.6), (-45.0, -31.6)],
           -0.15, BERM_H, m["earth_berm"], solid=True,
           bottom_y=[-0.15] * 4, top_y=[0.0, 0.0, BERM_H, BERM_H])
    b.slab([(-45.0, -31.6), (-7.0, -31.6), (-7.0, -29.8), (-45.0, -29.8)],
           -0.15, BERM_H, m["earth_berm"], solid=True)
    b.slab([(-45.0, -29.8), (-7.0, -29.8), (-5.0, -27.2), (-43.0, -27.2)],
           -0.15, BERM_H, m["earth_berm"], solid=True,
           bottom_y=[-0.15] * 4, top_y=[BERM_H, BERM_H, 0.04, 0.04])
    # West berm (`x = -47.0..-40.5, z = -31.6..-14.0`, 2.50 m high)
    b.slab([(-47.0, -31.6), (-44.8, -31.6), (-44.8, -14.0), (-47.0, -14.0)],
           -0.15, BERM_H, m["earth_berm"], solid=True,
           bottom_y=[-0.15] * 4, top_y=[0.0, BERM_H, BERM_H, 0.0])
    b.slab([(-44.8, -31.6), (-43.0, -31.6), (-43.0, -15.0), (-44.8, -15.0)],
           -0.15, BERM_H, m["earth_berm"], solid=True)
    b.slab([(-43.0, -29.8), (-40.4, -27.2), (-40.4, -14.0), (-43.0, -15.0)],
           -0.15, BERM_H, m["earth_berm"], solid=True,
           bottom_y=[-0.15] * 4, top_y=[BERM_H, 0.04, 0.04, BERM_H])

    # Tangled heap of storm-split limbs, brush mounds, and forked trunks inside the brush pit
    for lx, lz, r0, pk, mat_m in (
        (-33.5, -23.0, 5.2, 2.35, m["brush_dry"]),
        (-25.5, -22.0, 6.0, 2.75, m["brush_dry"]),
        (-18.0, -23.5, 4.8, 2.15, m["earth_pit"]),
    ):
        b.seen.lathe((lx, -lz), [(0.05, r0), (1.15, r0 * 0.68), (pk, 0.45)], 7, mat_m)
    limb_runs = [
        ((-36.0, 0.35, -24.5), (-27.0, 2.85, -21.5), 0.26),
        ((-29.5, 0.40, -19.0), (-21.0, 2.95, -23.8), 0.24),
        ((-24.0, 0.30, -25.5), (-15.5, 2.45, -20.5), 0.22),
        ((-32.0, 1.10, -20.5), (-23.5, 3.10, -22.5), 0.18),
        ((-20.5, 0.55, -19.5), (-26.5, 2.65, -24.5), 0.20),
        ((-35.0, 0.80, -21.0), (-28.5, 2.30, -25.0), 0.18),
    ]
    for p0, p1, d_limb in limb_runs:
        b.beam(p0, p1, d_limb, d_limb, m["wood_limb"])

    # --- 6. Emergency Sand Hopper on Steel Legs Beside the Brush Pit (`x = +4.60, z = -15.80`) ---
    SHX, SHZ = 4.60, -15.80
    b.box((SHX, 0.06, SHZ), (3.20, 0.12, 3.20), m["concrete"], solid=True)
    for lx in (-1.15, 1.15):
        for lz in (-1.15, 1.15):
            b.box((SHX + lx, 1.28, SHZ + lz), (0.16, 2.44, 0.16), m["steel_dark"], solid=True)
    # Cross-bracing & dump-gate lever for smothering lithium battery flares
    b.box((SHX, 1.25, SHZ - 1.15), (2.30, 0.10, 0.10), m["steel_dark"])
    b.box((SHX + 1.15, 1.25, SHZ), (0.10, 0.10, 2.30), m["steel_dark"])
    b.beam((SHX + 0.35, 1.62, SHZ + 0.35), (SHX + 1.45, 1.15, SHZ + 1.25), 0.08, 0.08, m["safety_red"])
    # Inverted pyramidal steel sand hopper (`y = 1.65..3.55 m`) + upper rim collar + golden sand heap
    b.seen.prism((SHX, -SHZ, 1.65, 0.76, 0.76), (SHX, -SHZ, 3.55, 2.64, 2.64), m["pipe_yellow"])
    b.solid.prism((SHX, -SHZ, 1.65, 0.76, 0.76), (SHX, -SHZ, 3.55, 2.64, 2.64), b.first)
    b.box((SHX, 3.70, SHZ), (2.74, 0.30, 2.74), m["safety_red"], solid=True)
    b.seen.prism((SHX, -SHZ, 3.82, 2.48, 2.48), (SHX, -SHZ, 4.28, 0.70, 0.70), m["sand_gold"])

    notes = (
        "Oxgate Municipal Transfer & Brush Yard — the town dump (`oxgate_dump`, 110 x 70 m, +Z gate on "
        "Bottom Road). Chosen: welded iron pipe barrier (`gate` + `gate-colonly`, pivoted at west hinge "
        "post (+13.10, 0.90, +33.20)) stands swung open inward along the west verge so the +Z scale lane "
        "and 1:11.2 tipping-deck jump ramp are immediately drivable while rotatable -90 deg to close the "
        "lane. Includes green corrugated-tin gate shack (3.2 x 4.2 m, lane-side sliding receipt window, "
        "walkable 1.16 x 2.18 m door + step, blank `sign_panel`), flush 4.2 x 14.0 m platform truck scale, "
        "two tapered concrete highway barriers narrowing the lane, 1.50 m raised concrete tipping platform "
        "with 1:11.2 earth ramp & wheel-stop kerbs over four open 6.5 x 2.4 x 1.8 m roll-off bins (scrap "
        "iron, shingles, cardboard, bulky mattresses), three covered concrete transfer hoppers under one "
        "sloped steel roof, 2.50 m earth berm enclosing the limb-heaped brush pit, loader gravel push-pad, "
        "and emergency sand hopper on steel legs."
    )
    record = oc.export("oxgate_dump", [b.seen, b.solid, gate, gate_col], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    gate_col.obj.hide_render = True
    gate_col.obj.hide_viewport = True
    oc.preview("oxgate_dump", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 2.0, 0.0)))
    return record


if __name__ == "__main__":
    build()
