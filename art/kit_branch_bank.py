"""Midwest Kit: single-storey roadside branch bank with public lobby, tellers & side drive-up window (`kit_branch_bank`).

Built to the exact 20.00 x 18.00 m Crossroads strip/drag footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7850] east and Main north; frontage 20 m along X, depth 18 m along Z; no forecourt/drive).

Features:
  * Exact footprint: 20.00 x 18.00 m (bank shell 20.00 x 16.40 m at z = -9.00 .. +7.40 plus
    1.60 m recessed limestone front portico at z = +7.40 .. +9.00; parapet 6.10 m).
  * Warm Midwest brick & pale Indiana-limestone mid-century branch architecture with 4 front
    limestone piers, blank carved `sign_panel` (13.60 x 1.05 m), open 2.20 x 2.45 m bronze-framed
    front double doorway, and tall floor-to-ceiling front lobby windows.
  * West side drive-up teller window (-X at z = -1.20) with stainless deal shelf and 0.75 m
    rain eyebrow at y = 3.05 m (1.15 m clear above Borg 220), plus walk-up ATM recess on front.
  * Walkable travertine public lobby: check-writing stand (clear walk-around on all sides),
    4-station mahogany-and-marble teller line with brass dividers, visible brushed-steel vault
    door on the rear wall behind the tellers, and 2 East personal-banker desks.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#dcd5c5",       # Pale Indiana-limestone upper fascia, piers & portico
    "limestone_dark": "#b4ac9c",  # Base plinth & coping trim
    "brick": "#8c4a38",           # Warm Midwest bank brick infill walls
    "bronze": "#3a3228",          # Dark architectural bronze mullions & frames
    "brass": "#b69244",           # Teller station dividers & accents
    "sign_panel": "#f2ede2",      # Blank limestone fascia sign band
    "glass": "#253945",
    "concrete": "#92918b",
    "terrazzo": "#e5e0d4",        # Public banking lobby floor
    "carpet": "#3d5466",          # Banker-desk zone carpet inlay
    "plaster": "#efeae0",
    "mahogany": "#5b3626",        # Teller counter & check-writing stand
    "marble": "#e8e4da",          # Teller counter slab & desk tops
    "vault_steel": "#9aa2a8",     # Brushed steel round vault door behind tellers
    "steel": "#6c747c",
    "door": "#433b33",
    "roof": "#3d4145",
    "lamp_bank": "#fff8e4",
    "dark": "#1c1e20",
}

WX, WZ = 20.00, 18.00             # Exact 20.00 x 18.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -10.00 .. +10.00
N, S = -WZ / 2.0, WZ / 2.0        # -9.00 .. +9.00
FRONT_Z = 7.40                    # Front glass wall recessed 1.60 m inside S = +9.00 portico
T = 0.34
FLOOR_Y = 0.08
CEIL_Y = 4.45
ROOF_Y = 4.65
PARAPET_Y = 6.10


def build():
    oc.reset()
    shiny = ("glass", "brass", "terrazzo", "marble", "vault_steel", "lamp_bank")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_branch_bank")
    b.first = m["limestone"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m), Portico Apron & Travertine Lobby Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["terrazzo"])
    b.box((6.80, FLOOR_Y + 0.022, 2.40), (4.80, 0.014, 7.60), m["carpet"])

    # --- 2. Outer Walls (y = 0.08 .. 6.10 m) ---
    # South Front Wall (z = +7.40): OPEN 2.20 x 2.45 m bronze double door + tall lobby windows
    s_gaps = [
        (-5.20, 6.20, 0.42, 3.85),
        (0.00, 2.20, FLOOR_Y, FLOOR_Y + 2.45),
        (0.00, 2.20, FLOOR_Y + 2.55, 3.85),
        (5.20, 6.20, 0.42, 3.85),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    for wx, ww in ((-5.20, 6.20), (5.20, 6.20)):
        b.box((wx, 2.135, FRONT_Z - T / 2.0), (ww, 3.43, 0.05), m["glass"])
        b.hit((wx, 2.135, FRONT_Z - T / 2.0), (ww, 3.43, 0.12))
        b.box((wx, 0.42, FRONT_Z - 0.02), (ww + 0.10, 0.08, 0.12), m["bronze"])
        b.box((wx, 3.86, FRONT_Z - 0.02), (ww + 0.10, 0.08, 0.12), m["bronze"])
        for mx in (-1.55, 1.55):
            b.box((wx + mx, 2.135, FRONT_Z - 0.02), (0.08, 3.43, 0.10), m["bronze"])
    b.box((0.0, 3.24, FRONT_Z - T / 2.0), (2.20, 1.22, 0.05), m["glass"])
    b.hit((0.0, 3.24, FRONT_Z - T / 2.0), (2.20, 1.22, 0.12))
    for ds in (-1, 1):
        b.box((ds * 1.05, FLOOR_Y + 1.20, FRONT_Z - T - 0.52), (0.06, 2.38, 0.96), m["bronze"])
    # Walk-up ATM alcove inset on front-West brick pier (x = -9.10)
    b.box((-9.10, 1.40, FRONT_Z + 0.02), (0.95, 1.25, 0.08), m["bronze"])
    b.box((-9.10, 1.55, FRONT_Z + 0.07), (0.56, 0.42, 0.03), m["glass"])

    # West Wall (-10.00): SIDE DRIVE-UP TELLER WINDOW (z = -1.20) + front lobby side window (+3.80)
    b.wall("z", W + T / 2.0, N, FRONT_Z, PARAPET_Y, m["brick"],
           gaps=[(3.80, 3.60, 0.42, 3.85), (-1.20, 2.20, 1.12, 2.42)], thick=T, bottom=FLOOR_Y)
    b.box((W + T / 2.0, 2.135, 3.80), (0.05, 3.43, 3.60), m["glass"])
    b.hit((W + T / 2.0, 2.135, 3.80), (0.12, 3.43, 3.60))
    # Side drive-up teller window with stainless deal drawer & protective limestone/bronze rain hood
    b.box((W + T / 2.0, 1.77, -1.20), (0.06, 1.30, 2.20), m["glass"])
    b.hit((W + T / 2.0, 1.77, -1.20), (0.14, 1.30, 2.20))
    b.box((W - 0.16, 1.10, -1.20), (0.36, 0.16, 2.40), m["vault_steel"], solid=True)
    b.box((W - 0.36, 3.08, -1.20), (0.72, 0.20, 3.80), m["limestone"], solid=True)

    # East Wall (+10.00): tall glazed bays illuminating the personal-banker desks
    b.wall("z", E - T / 2.0, N, FRONT_Z, PARAPET_Y, m["brick"],
           gaps=[(3.60, 3.80, 0.42, 3.85), (-1.20, 3.40, 0.42, 3.85)], thick=T, bottom=FLOOR_Y)
    for wz, ww in ((3.60, 3.80), (-1.20, 3.40)):
        b.box((E - T / 2.0, 2.135, wz), (0.05, 3.43, ww), m["glass"])
        b.hit((E - T / 2.0, 2.135, wz), (0.12, 3.43, ww))

    # North Rear Wall (-9.00): inset between side walls + solid armored/staff rear door
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["brick"],
           gaps=[(6.20, 1.25, FLOOR_Y, FLOOR_Y + 2.20)], thick=T, bottom=FLOOR_Y)
    b.box((6.20, FLOOR_Y + 1.10, N + T / 2.0), (1.25, 2.20, 0.12), m["door"], solid=True)

    # --- 3. Indiana-Limestone Portico, Upper Fascia, Blank Sign Band & Flat Roof ---
    # Deep projecting limestone portico entablature spanning S = +9.00 supported by 4 crisp piers!
    b.box((0.0, (4.35 + PARAPET_Y) / 2.0, (FRONT_Z + S) / 2.0), (WX, PARAPET_Y - 4.35, S - FRONT_Z), m["limestone"], solid=True)
    for px in (-9.65, -3.40, 3.40, 9.65):
        b.box((px, (FLOOR_Y + 4.35) / 2.0, S - 0.30), (0.68, 4.35 - FLOOR_Y, 0.60), m["limestone"], solid=True)
        b.box((px, FLOOR_Y + 0.25, S - 0.30), (0.76, 0.50, 0.68), m["limestone_dark"])
    b.box((0.0, 4.34, (FRONT_Z + S) / 2.0), (5.40, 0.04, 0.50), m["lamp_bank"])
    # Upper limestone cornice band wrapping West, East & North sides cleanly past brick corners (y = 4.35 .. 6.10)
    b.box((W + T / 2.0 - 0.02, (4.35 + PARAPET_Y) / 2.0, (N + FRONT_Z) / 2.0), (T + 0.10, PARAPET_Y - 4.35, FRONT_Z - N + 0.06), m["limestone"])
    b.box((E - T / 2.0 + 0.02, (4.35 + PARAPET_Y) / 2.0, (N + FRONT_Z) / 2.0), (T + 0.10, PARAPET_Y - 4.35, FRONT_Z - N + 0.06), m["limestone"])
    b.box((0.0, (4.35 + PARAPET_Y) / 2.0, N + T / 2.0 - 0.02), (WX + 0.12, PARAPET_Y - 4.35, T + 0.10), m["limestone"])
    # Prominent BLANK SIGN PANEL (`sign_panel`, 13.60 x 1.05 m) centered on South limestone fascia!
    b.box((0.0, 5.22, S + 0.04), (13.60, 1.05, 0.08), m["sign_panel"])
    # 4 perimeter limestone coping strips (keeps dark flat roof cleanly visible inside parapet!)
    b.box((0.0, PARAPET_Y + 0.08, S - 0.20), (WX + 0.24, 0.16, 0.56), m["limestone_dark"])
    b.box((0.0, PARAPET_Y + 0.08, N + 0.20), (WX + 0.24, 0.16, 0.56), m["limestone_dark"])
    for sx in (W + 0.20, E - 0.20):
        b.box((sx, PARAPET_Y + 0.08, 0.0), (0.56, 0.16, WZ + 0.24), m["limestone_dark"])
    # Dark flat roof cleanly set inside limestone parapet + rooftop HVAC
    b.box((0.0, ROOF_Y - 0.10, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.24, FRONT_Z - N - 2 * T), m["roof"], solid=True)
    b.box((0.0, ROOF_Y + 0.42, -3.50), (2.20, 0.80, 1.80), m["steel"])

    # --- 4. Walkable Banking Hall: Check Stand, 4-Station Teller Counter, Vault Door & Banker Desks ---
    # Central Check-Writing Stand (x = -1.20, z = +3.20; leaves 3.8+ m clear around it!)
    b.box((-1.20, FLOOR_Y + 0.56, 3.20), (1.80, 1.12, 0.72), m["mahogany"], solid=True)
    b.box((-1.20, FLOOR_Y + 1.14, 3.20), (1.92, 0.06, 0.82), m["marble"])

    # Four-Station Mahogany & Marble Teller Counter Line (z = -2.20, x = -6.20 .. +4.60)
    b.box((-0.80, FLOOR_Y + 0.54, -2.20), (10.80, 1.08, 0.92), m["mahogany"], solid=True)
    b.box((-0.80, FLOOR_Y + 1.10, -2.20), (11.00, 0.08, 1.08), m["marble"], solid=True)
    for tx in (-4.80, -2.10, 0.60, 3.30):
        b.box((tx, FLOOR_Y + 1.48, -2.20), (0.14, 0.68, 0.88), m["brass"])
    # Gleaming Brushed-Steel Bank Vault Door on rear masonry vault bulkhead (z = -6.80, x = -2.50)!
    b.box((-2.50, FLOOR_Y + 1.70, -7.70), (5.20, 3.40, 2.00), m["limestone_dark"], solid=True)
    b.box((-2.50, FLOOR_Y + 1.42, -6.68), (2.20, 2.40, 0.14), m["vault_steel"])
    b.box((-2.50, FLOOR_Y + 1.42, -6.58), (1.50, 1.50, 0.10), m["steel"])
    b.box((-2.50, FLOOR_Y + 1.42, -6.50), (0.48, 0.48, 0.08), m["brass"])

    # Two Personal-Banker Desks along the sunlit East wall (x = +7.20, z = +1.00 and +4.40)
    for dz in (1.00, 4.40):
        b.box((7.20, FLOOR_Y + 0.38, dz), (1.70, 0.76, 0.90), m["mahogany"], solid=True)
        b.box((7.20, FLOOR_Y + 0.78, dz), (1.80, 0.06, 0.98), m["marble"])
    for lx in (-4.5, 0.0, 4.5):
        for lz in (-1.0, 3.6):
            b.box((lx, CEIL_Y - 0.04, lz), (2.20, 0.06, 0.65), m["lamp_bank"])

    notes = (
        "Midwest kit single-storey roadside branch bank (`kit_branch_bank`, exact 20.00 x 18.00 m "
        "Crossroads strip/drag footprint from `tools/plan_oxgate_crossroads.py`, parapet 6.10 m; "
        "no forecourt/drive). Indiana-limestone portico & fascia over warm red-brown brick with "
        "4 limestone piers, blank `sign_panel` (13.60 x 1.05 m), open 2.20 x 2.45 m bronze double "
        "entrance (+Z), front walk-up ATM recess, and West side drive-up teller window (0.72 m hood "
        "at y = 3.08 m, 1.18 m clear above Borg 220). Walkable travertine banking lobby with check "
        "stand, 4-station mahogany/marble teller counter with brass dividers, visible brushed-steel "
        "vault door behind the tellers, and 2 East personal-banker desks. Front faces +Z; zero on "
        "ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_branch_bank", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_branch_bank", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
