"""Standing List Round 11: Tolvermill Village Green Bandstand (`mill_bandstand`).

Design sheet: staging/gemini/design_mill_bandstand.md
1892 Victorian octagonal timber-and-sandstone bandstand on Tolvermill Green for autumn
corn-festival brass bands and village concerts (`mods/base/lore/city.md:592-605`):
  * Octagonal coursed sandstone pier base (6.56 m across flats, y = 0.00..0.96 m) with
    forest-green recessed lattice vent bays, dressed sandstone coping rim, and walkable
    planked oak octagonal stage deck (y = 0.96 m).
  * Wide 2.10 m front (+Z) five-riser sandstone-cheeked stair with smooth walkable ramp
    collider, turned newel posts, and forest-green timber handrails.
  * Eight cream-painted octagonal pavilion columns with bases, capitals, carved forest-green
    brackets, octagonal frieze beam, and continuous turned-baluster railing on all 7 non-stair
    sides; bandleader's wooden music stand, two musicians' benches, and warm overhead globe
    lamps inside.
  * Tiered overhanging octagonal Welsh-slate pagoda roof, octagonal louvered cupola lantern,
    steep upper slate spire cap, and brass weathervane finial rising to y = 6.80 m.
  * Blank `sign_panel` faces only (zero text): front frieze plaque and freestanding front-west
    village event notice board.
  * Origin on ground at middle (y = 0.00 m), +Z front stair.
  * 2 parts: `mill_bandstand` + `solid-colonly`.

Run with:  python3 art/build.py mill_bandstand
Writes mods/base/models/mill_bandstand.glb and art/data/mill_bandstand_*.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build

COLOURS = {
    "sandstone": "#b59b78",
    "sandstone_dark": "#8a7355",
    "sandstone_cap": "#cfb997",
    "cream": "#efe8d8",
    "green": "#254434",
    "green_dark": "#1b3326",
    "oak": "#8d6844",
    "wood_dark": "#573d27",
    "slate": "#383e45",
    "copper": "#4e8070",
    "brass": "#c89f3d",
    "lamp": "#f9eab2",
    "iron": "#2b2f35",
    "sign_panel": "#f2ede2",
}


class BandstandBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["sandstone"]

    def _m(self, mat):
        return self.mats[mat] if isinstance(mat, str) else mat

    def box(self, c, s, material, solid=False, seen=True):
        super().box(c, s, self._m(material), solid=solid, seen=seen)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        super().beam(a, b, width, height, self._m(material), solid=solid, seen=seen)

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        super().slab(outline, y0, y1, self._m(material), solid=solid, seen=seen, top_y=top_y, bottom_y=bottom_y)

    def oct_frustum(self, r0, r1, y0, y1, material, solid=False, seen=True, cx=0.0, cz=0.0):
        """Watertight 8-sided frustum with flat faces aligned to +/-X and +/-Z (CCW in Blender XY)."""
        self.first = self.first or self._m(material)
        for part in self._parts(solid, seen):
            mat = self._m(material) if part is self.seen else self.first
            slot = part._slot(mat)
            lo = []
            hi = []
            for k in range(8):
                phi = (2 * k + 1) * math.pi / 8.0
                c, s = math.cos(phi), math.sin(phi)
                # Blender (bx, by, bz) = (x, -z, y)
                lo.append(part._v(cx + r0 * c, -cz + r0 * s, y0))
                hi.append(part._v(cx + r1 * c, -cz + r1 * s, y1))
            for ring in (lo[::-1], hi):
                f = part.bm.faces.new(ring)
                f.material_index = slot
            for i in range(8):
                j = (i + 1) % 8
                f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
                f.material_index = slot


def _oct_verts(radius):
    """Return 8 (x, z) vertices in CCW Blender order; edge 5->6 is the flat +Z front."""
    pts = []
    for k in range(8):
        phi = (2 * k + 1) * math.pi / 8.0
        pts.append((radius * math.cos(phi), -radius * math.sin(phi)))
    return pts


def _lerp(p0, p1, t):
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def build():
    oc.reset()
    shiny = ("brass", "lamp", "copper")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    bsdf = mats["lamp"].node_tree.nodes.get("Principled BSDF")
    for inp in ("Emission Color", "Emission"):
        if inp in bsdf.inputs:
            bsdf.inputs[inp].default_value = (1.00, 0.92, 0.66, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.80

    b = BandstandBuild("mill_bandstand", mats)

    DECK_Y = 0.96
    EAVE_Y = 3.66
    R_BASE = 3.55  # flat-to-flat = 6.56 m; flat edge at z = +3.28 m
    R_COL = 3.30   # columns sit slightly inside coping rim

    # ── 1. Octagonal Sandstone Base & Walkable Oak Stage Deck (y = 0.00..0.96 m) ──
    # Recessed dark forest-green lattice plinth core
    b.oct_frustum(R_BASE - 0.14, R_BASE - 0.14, 0.00, DECK_Y - 0.06, "green_dark", solid=True)
    # Sandstone lower footing band
    b.oct_frustum(R_BASE + 0.06, R_BASE + 0.02, 0.00, 0.22, "sandstone_dark", solid=False)
    # Dressed sandstone coping rim around stage perimeter
    b.oct_frustum(R_BASE + 0.08, R_BASE + 0.08, DECK_Y - 0.10, DECK_Y, "sandstone_cap", solid=True)
    # Walkable planked oak octagonal stage floor (slightly proud at y = 0.96 m)
    b.oct_frustum(R_BASE - 0.12, R_BASE - 0.12, DECK_Y - 0.04, DECK_Y + 0.02, "oak", solid=True)

    # Eight sandstone corner piers + decorative green lattice bars on the 7 non-front base bays
    base_pts = _oct_verts(R_BASE - 0.02)
    for k in range(8):
        px, pz = base_pts[k]
        b.box((px, 0.48, pz), (0.42, 0.88, 0.42), "sandstone", solid=False)
        if k != 5:  # edge 5->6 is front stair (+Z)
            p0 = base_pts[k]
            p1 = base_pts[(k + 1) % 8]
            # Crisp cross-lattice timber strips across the dark vent recess
            for t in (0.28, 0.50, 0.72):
                lx, lz = _lerp(p0, p1, t)
                b.box((lx, 0.54, lz), (0.07, 0.62, 0.07), "green", solid=False)
            b.beam((p0[0], 0.54, p0[1]), (p1[0], 0.54, p1[1]), 0.08, 0.08, "green", solid=False)

    # ── 2. Front (+Z) Walkable Five-Riser Stair (x = -1.08..+1.08, z = +3.26..+4.66) ──
    ST_W = 2.16
    ST_Z0 = 3.26  # top against coping
    ST_Z1 = 4.66  # bottom on ground
    # Ground threshold slab at stair foot
    b.box((0.0, 0.02, ST_Z1 + 0.25), (ST_W + 0.60, 0.04, 0.60), "sandstone_dark", solid=True)
    # Smooth walkable ramp collider slab (solid=True, seen=False)
    outline = [(-ST_W * 0.5, ST_Z1), (ST_W * 0.5, ST_Z1), (ST_W * 0.5, ST_Z0), (-ST_W * 0.5, ST_Z0)]
    b.slab(
        outline,
        y0=0.0,
        y1=DECK_Y,
        material="oak",
        solid=True,
        seen=False,
        bottom_y=[0.0, 0.0, 0.0, 0.0],
        top_y=[0.04, 0.04, DECK_Y + 0.02, DECK_Y + 0.02],
    )
    # Five crisp oak stair treads + cream risers
    steps = 5
    for i in range(steps):
        tz = ST_Z1 - (i + 0.5) * ((ST_Z1 - ST_Z0) / steps)
        ty = (i + 1) * (DECK_Y / steps)
        b.box((0.0, ty * 0.5, tz), (ST_W, ty, (ST_Z1 - ST_Z0) / steps + 0.02), "sandstone", solid=False)
        b.box((0.0, ty - 0.02, tz + 0.02), (ST_W + 0.04, 0.05, (ST_Z1 - ST_Z0) / steps + 0.05), "oak", solid=False)
    # Stepped sandstone cheek walls, green turned newel posts & sloped handrails
    for sx in (-ST_W * 0.5 - 0.14, ST_W * 0.5 + 0.14):
        b.slab(
            [(sx - 0.13, ST_Z1 + 0.06), (sx + 0.13, ST_Z1 + 0.06), (sx + 0.13, ST_Z0 - 0.06), (sx - 0.13, ST_Z0 - 0.06)],
            y0=0.0,
            y1=DECK_Y,
            material="sandstone",
            solid=True,
            seen=True,
            bottom_y=[0.0, 0.0, 0.0, 0.0],
            top_y=[0.32, 0.32, DECK_Y + 0.04, DECK_Y + 0.04],
        )
        # Bottom & top newel posts with cream ball caps
        b.box((sx, 0.62, ST_Z1), (0.16, 1.16, 0.16), "cream", solid=True)
        b.box((sx, 1.24, ST_Z1), (0.18, 0.14, 0.18), "green", solid=False)
        b.box((sx, DECK_Y + 0.52, ST_Z0), (0.16, 1.04, 0.16), "cream", solid=True)
        b.box((sx, DECK_Y + 1.08, ST_Z0), (0.18, 0.14, 0.18), "green", solid=False)
        # Sloped forest-green handrail & mid-rail
        b.beam((sx, 1.12, ST_Z1), (sx, DECK_Y + 0.96, ST_Z0), 0.08, 0.09, "green", solid=False)
        b.beam((sx, 0.72, ST_Z1), (sx, DECK_Y + 0.56, ST_Z0), 0.05, 0.06, "cream", solid=False)

    # ── 3. Octagonal Pavilion Colonnade, Railings & Frieze (y = 0.96..3.66 m) ────
    col_pts = _oct_verts(R_COL)
    for k in range(8):
        cx, cz = col_pts[k]
        # Column pedestal base, cream shaft, green collar, and molded capital
        b.box((cx, DECK_Y + 0.16, cz), (0.28, 0.32, 0.28), "green", solid=True)
        b.box((cx, 0.5 * (DECK_Y + 0.32 + EAVE_Y - 0.22), cz), (0.18, EAVE_Y - DECK_Y - 0.54, 0.18), "cream", solid=True)
        b.box((cx, EAVE_Y - 0.14, cz), (0.28, 0.20, 0.28), "green", solid=False)

        p0 = col_pts[k]
        p1 = col_pts[(k + 1) % 8]
        # Upper octagonal cream frieze beam & dark green cornice mold
        b.beam((p0[0], EAVE_Y - 0.12, p0[1]), (p1[0], EAVE_Y - 0.12, p1[1]), 0.22, 0.30, "cream", solid=True)
        b.beam((p0[0], EAVE_Y + 0.03, p0[1]), (p1[0], EAVE_Y + 0.03, p1[1]), 0.28, 0.08, "green", solid=False)

        # Decorative forest-green diagonal brackets at both ends of every bay
        b0 = _lerp(p0, p1, 0.22)
        b1 = _lerp(p0, p1, 0.78)
        b.beam((p0[0], EAVE_Y - 0.72, p0[1]), (b0[0], EAVE_Y - 0.20, b0[1]), 0.07, 0.09, "green", solid=False)
        b.beam((p1[0], EAVE_Y - 0.72, p1[1]), (b1[0], EAVE_Y - 0.20, b1[1]), 0.07, 0.09, "green", solid=False)

        # Continuous turned-baluster railing on the 7 non-stair bays (k != 5)
        if k != 5:
            # Top & bottom rails (solid collider on top rail so player stays inside safely)
            b.beam((p0[0], DECK_Y + 0.90, p0[1]), (p1[0], DECK_Y + 0.90, p1[1]), 0.11, 0.09, "green", solid=True)
            b.beam((p0[0], DECK_Y + 0.16, p0[1]), (p1[0], DECK_Y + 0.16, p1[1]), 0.09, 0.08, "green", solid=True)
            # Invisible waist-high solid rail panel between rails
            b.beam((p0[0], DECK_Y + 0.54, p0[1]), (p1[0], DECK_Y + 0.54, p1[1]), 0.10, 0.68, "green", solid=True, seen=False)
            # 7 crisp cream turned balusters per bay
            for bi in range(1, 8):
                bx, bz = _lerp(p0, p1, bi / 8.0)
                b.box((bx, DECK_Y + 0.53, bz), (0.055, 0.70, 0.055), "cream", solid=False)

    # ── 4. Interior Stage Furnishings & Warm Overhead Lamps ───────────────────────
    # Bandleader's wooden music stand facing the stage (z = +1.35)
    b.box((0.0, DECK_Y + 0.05, 1.35), (0.42, 0.06, 0.42), "iron", solid=False)
    b.box((0.0, DECK_Y + 0.58, 1.35), (0.06, 1.06, 0.06), "iron", solid=False)
    b.beam((0.0, DECK_Y + 1.06, 1.48), (0.0, DECK_Y + 1.28, 1.24), 0.52, 0.05, "wood_dark", solid=False)
    # Two musicians' wooden benches tucked along the rear-west and rear-east rails
    for bx, bz in ((-1.35, -1.85), (1.35, -1.85)):
        b.box((bx, DECK_Y + 0.44, bz), (1.55, 0.06, 0.44), "oak", solid=True)
        b.box((bx, DECK_Y + 0.78, bz - 0.18), (1.55, 0.34, 0.05), "oak", solid=False)
        for sx in (-0.64, 0.64):
            b.box((bx + sx, DECK_Y + 0.22, bz), (0.07, 0.44, 0.40), "iron", solid=False)
    # Beaded timber ceiling soffit & central + ring warm glowing globe lamps
    b.oct_frustum(R_COL + 0.12, R_COL + 0.12, EAVE_Y + 0.02, EAVE_Y + 0.10, "oak", solid=False)
    b.box((0.0, EAVE_Y - 0.16, 0.0), (0.06, 0.36, 0.06), "iron", solid=False)
    b.box((0.0, EAVE_Y - 0.38, 0.0), (0.34, 0.28, 0.34), "lamp", solid=False)
    for lx, lz in ((0.0, 2.25), (0.0, -2.25), (-2.25, 0.0), (2.25, 0.0)):
        b.box((lx, EAVE_Y - 0.14, lz), (0.18, 0.18, 0.18), "lamp", solid=False)

    # ── 5. Tiered Octagonal Welsh-Slate Roof, Louvered Cupola & Finial ────────────
    # Overhanging cream soffit fascia ring
    b.oct_frustum(4.12, 4.12, EAVE_Y - 0.02, EAVE_Y + 0.10, "green", solid=True)
    # Main lower octagonal Welsh-slate pagoda slope (y = 3.68..5.08 m)
    b.oct_frustum(4.20, 1.56, EAVE_Y + 0.04, 5.08, "slate", solid=True)
    # Decorative verdigris-copper collar at cupola base
    b.oct_frustum(1.64, 1.46, 5.04, 5.14, "copper", solid=False)
    # Octagonal louvered cupola lantern (y = 5.12..5.80 m)
    b.oct_frustum(1.24, 1.24, 5.12, 5.76, "green_dark", solid=True)
    cup_pts = _oct_verts(1.28)
    for k in range(8):
        cx, cz = cup_pts[k]
        b.box((cx, 5.44, cz), (0.14, 0.66, 0.14), "cream", solid=False)
    b.oct_frustum(1.42, 1.42, 5.72, 5.82, "cream", solid=False)
    # Upper steep octagonal Welsh-slate spire cap (y = 5.80..6.42 m)
    b.oct_frustum(1.56, 0.14, 5.80, 6.42, "slate", solid=True)
    # Verdigris-copper spire cap & brass weathervane finial (y = 6.40..6.86 m)
    b.oct_frustum(0.24, 0.06, 6.38, 6.56, "copper", solid=False)
    b.box((0.0, 6.66, 0.0), (0.05, 0.42, 0.05), "brass", solid=False)
    b.box((0.0, 6.62, 0.0), (0.16, 0.16, 0.16), "brass", solid=False)
    b.box((0.0, 6.78, 0.0), (0.72, 0.06, 0.05), "brass", solid=False)
    b.box((0.30, 6.78, 0.0), (0.16, 0.18, 0.04), "brass", solid=False)

    # ── 6. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: framed fascia plaque centered prominently on the outer +Z roof eave
    EAVE_FRONT_Z = 4.12 * math.cos(math.pi / 8.0)  # +3.806 m
    b.box((0.0, EAVE_Y + 0.06, EAVE_FRONT_Z + 0.03), (2.12, 0.36, 0.06), "green", solid=False)
    b.box((0.0, EAVE_Y + 0.06, EAVE_FRONT_Z + 0.07), (2.00, 0.28, 0.04), "sign_panel", solid=False)

    # sign_panel 2: freestanding village-green event notice board beside front-east stair cheek
    NX, NZ = 1.92, 4.02
    for dx in (-0.42, 0.42):
        b.box((NX + dx, 0.88, NZ), (0.09, 1.76, 0.09), "green", solid=True)
    b.box((NX, 1.38, NZ), (0.92, 0.64, 0.08), "green", solid=True)
    b.box((NX, 1.38, NZ + 0.045), (0.78, 0.52, 0.04), "sign_panel", solid=False)
    b.box((NX, 1.74, NZ), (1.06, 0.08, 0.24), "slate", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1892 Victorian octagonal timber-and-sandstone Tolvermill Village Green bandstand with "
        "walkable front steps, turned colonnade, musicians' benches, tiered Welsh-slate pagoda "
        "roof, louvered cupola, weathervane finial, and blank frieze & notice sign panels."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
