"""Oxgate river gorge bluff stair: 173 steps in 8 flights with 7 intermediate landings.

Measured in game axes (+X east up toward Water Street, -X west down to the park landing,
+Y up, +Z south). It stands with its middle at x -8104, z 7966.5 and its foot at 1.00 m:
  * Total rise: 28.43 m, from the riverside park landing (y = 0.00 here, 1.00 m in the town, its open
    west end at x -8146) up to Water Street and Main Street's south bridge walk (y = 28.43 here,
    29.43 m in the town, its open east end at x -8062).
  * 173 steps divided across 8 terrain-fitted flights (22, 21, 22, 21, 21, 22, 22, 22 steps)
    with 7 flat intermediate landings of varied length (2.60 m to 3.60 m), plus 3.00 m top and
    bottom entry aprons (total length 84.00 m, x = -42.00 .. +42.00 m).
  * Clear 2.80 m unobstructed walking width (z = -1.40 .. +1.40 m) with asymmetric rest bays:
      - South (+Z) river-view bench alcove at Landing 3 (y = 10.68 m) atop the lower retaining
        bastion wall.
      - North (-Z) bridge-view rest alcove with cast-iron drinking post at Landing 6 (y = 21.20 m).
      - Staggered WPA municipal lantern posts on alternating cheek pilasters.
  * Walkable collision: each flight's treads are drawn one by one; what is solid is one smooth
    26.5-degree ramp through the middle of every tread, so shoes never catch on a step and are never more
    than 8 cm over or under one.
    The cheeks and rails follow the same line and are solid to 0.95 m: the game's player steps up
    0.5 m, so the cheeks alone would not keep anybody on the stair.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9f9b92",
    "concrete_dark": "#7c7870",
    "step": "#b5b0a5",
    "nosing": "#8c877d",
    "limestone": "#c8bfa9",
    "limestone_dark": "#9e9582",
    "handrail": "#333d3a",
    "iron": "#282c2e",
    "timber": "#7d5939",
    "lamp": "#f3e3b0",
    "drain_grate": "#3f4346",
}

TOTAL_RISE = 28.43
FLIGHTS = (22, 21, 22, 21, 21, 22, 22, 22)  # exact sum = 173 steps in 8 flights
LANDINGS = (2.80, 2.60, 3.60, 2.70, 3.00, 3.40, 2.81)  # 7 intermediate landings = 20.91 m
TREAD_G = 0.33
STEP_R = TOTAL_RISE / sum(FLIGHTS)          # 0.164335 m per riser
APRON_BOT = 3.00
APRON_TOP = 3.00
CLEAR_W = 2.80                              # z = -1.40 .. +1.40 m clear inside cheek walls
CHEEK_T = 0.38
RAIL_TOP = 0.95                             # solid this high over the steps' front edges


def _handrail_run(b, m, x0, y0, x1, y1, z):
    """Painted tubular steel municipal handrail (top rail 0.92 m, mid bar 0.54 m) with stanchions."""
    b.beam((x0, y0 + 0.92, z), (x1, y1 + 0.92, z), 0.06, 0.06, m["handrail"])
    b.beam((x0, y0 + 0.54, z), (x1, y1 + 0.54, z), 0.045, 0.045, m["handrail"])
    span = abs(x1 - x0)
    n_p = max(2, int(span / 1.85) + 1)
    for i in range(n_p):
        t = i / max(1, n_p - 1)
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        b.box((px, py + 0.66, z), (0.055, 0.54, 0.055), m["iron"])
    # solid from the cheek's top to the rail, though only the bars are drawn
    b.slab([(x0, z + 0.05), (x1, z + 0.05), (x1, z - 0.05), (x0, z - 0.05)], 0.0, 0.0, m["iron"], solid=True, seen=False,
           top_y=[y0 + RAIL_TOP, y1 + RAIL_TOP, y1 + RAIL_TOP, y0 + RAIL_TOP],
           bottom_y=[y0 + 0.45, y1 + 0.45, y1 + 0.45, y0 + 0.45])


def _lamp_pilaster(b, m, x, y_deck, z_sign):
    """Limestone cheek pilaster crowned by an iron lantern standard."""
    pz = z_sign * (CLEAR_W / 2.0 + 0.35)         # its cap stops at the clear width
    b.box((x, y_deck + 0.56, pz), (0.64, 1.16, 0.62), m["limestone"], solid=True)
    b.box((x, y_deck + 1.18, pz), (0.72, 0.10, 0.70), m["limestone_dark"])
    b.box((x, y_deck + 2.10, pz), (0.13, 1.76, 0.13), m["iron"])
    b.box((x, y_deck + 3.04, pz), (0.36, 0.12, 0.36), m["iron"])
    b.box((x, y_deck + 2.86, pz), (0.26, 0.26, 0.26), m["lamp"])


def build():
    assert sum(FLIGHTS) == 173
    assert len(FLIGHTS) == 8 and len(LANDINGS) == 7

    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.28 if role == "lamp" else (0.46 if role in ("handrail", "iron", "drain_grate") else 0.88)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_gorge_stair")
    b.first = m["concrete"]
    # The far copy (core/block_scene.gd attach_far): the same outline in one colour, a box a flight and a box a
    # landing, no steps, rails or lamps. Past the switch (mods/base/painted.json) nobody can tell a tread.
    # Its boxes are only noted here and built at the end, in a scene of their own: a model's file holds its whole scene.
    far = []

    total_len = APRON_BOT + sum(FLIGHTS) * TREAD_G + sum(LANDINGS) + APRON_TOP  # 84.00 m
    assert abs(total_len - 84.0) < 1e-6
    x_cur = -total_len / 2.0  # -42.00 m
    y_cur = 0.00
    z_cheek_n = -(CLEAR_W / 2.0 + CHEEK_T / 2.0)  # -1.59 m
    z_cheek_s = CLEAR_W / 2.0 + CHEEK_T / 2.0     # +1.59 m
    outer_w = CLEAR_W + 2.0 * CHEEK_T             # 3.56 m

    # --- 1. Bottom Park-Landing Entry Apron (x = -42.00 .. -39.00 m, y = 0.00 m) ---
    ax0, ax1 = x_cur, x_cur + APRON_BOT
    b.box(((ax0 + ax1) / 2.0, -0.76, 0.0), (APRON_BOT, 1.50, outer_w + 0.40), m["limestone_dark"], solid=True)
    b.box(((ax0 + ax1) / 2.0, -0.04, 0.0), (APRON_BOT, 0.08, CLEAR_W + 0.10), m["concrete"], solid=True)
    far.append(("box", (((ax0 + ax1) / 2.0, -0.32, 0.0), (APRON_BOT, 2.38, outer_w + 0.40)), {}))
    # Recessed storm drain grate across the foot of Flight 1
    b.box((ax1 - 0.35, 0.006, 0.0), (0.36, 0.02, CLEAR_W - 0.20), m["drain_grate"])
    # Flanking bottom entry cheek walls & single asymmetric south lantern pylon (non-mirrored!)
    b.box(((ax0 + ax1) / 2.0, 0.42, z_cheek_n), (APRON_BOT, 0.88, CHEEK_T), m["limestone"], solid=True)
    b.box(((ax0 + ax1) / 2.0, 0.42, z_cheek_s), (APRON_BOT, 0.88, CHEEK_T), m["limestone"], solid=True)
    _lamp_pilaster(b, m, ax0 + 0.42, 0.00, 1.0)
    b.box((ax0 + 0.42, 0.50, z_cheek_n - 0.09), (0.62, 1.02, 0.56), m["limestone"], solid=True)

    x_cur = ax1

    # --- 2. Eight Flights (158 Steps) and Seven Varied Landings ---
    for f_idx, n_steps in enumerate(FLIGHTS):
        fx0 = x_cur
        fy0 = y_cur
        run_x = n_steps * TREAD_G
        rise_y = n_steps * STEP_R
        fx1 = fx0 + run_x
        fy1 = fy0 + rise_y

        # The line along the steps' front edges: the drawn pitch line, one tread earlier. The solid ramp, the
        # cheeks and the rails run on it, and it meets each landing where the step before it does.
        nx0, nx1 = fx0 - TREAD_G, fx1 - TREAD_G

        # Visual steps (173 individual treads + subtle nosing bars; seen only)
        for s in range(n_steps):
            sx0 = fx0 + s * TREAD_G
            sx1 = sx0 + TREAD_G
            sy_top = fy0 + (s + 1) * STEP_R
            sy_bot = sy_top - STEP_R - 0.14
            b.box(((sx0 + sx1) / 2.0, (sy_bot + sy_top) / 2.0, 0.0),
                  (TREAD_G + 0.02, sy_top - sy_bot, CLEAR_W), m["step"], solid=False)
            b.box((sx0 + 0.02, sy_top - 0.018, 0.0),
                  (0.045, 0.038, CLEAR_W), m["nosing"], solid=False)

        # Visible concrete under-carriage, and the smooth walkable ramp along the nosings
        ramp_outline = [(fx0, CLEAR_W / 2.0), (fx1, CLEAR_W / 2.0), (fx1, -CLEAR_W / 2.0), (fx0, -CLEAR_W / 2.0)]
        b.slab(ramp_outline, 0.0, 0.0, m["concrete_dark"], solid=False, seen=True,
               top_y=[fy0 - 0.04, fy1 - 0.04, fy1 - 0.04, fy0 - 0.04],
               bottom_y=[fy0 - 0.52, fy1 - 0.52, fy1 - 0.52, fy0 - 0.52])
        # (The walking line runs through the middle of every tread, half a tread on from the nosings' line: a shoe is
        # never more than half a riser, 8 cm, over or under the step drawn, and the line meets both landings flush.
        # On the nosings' line it stood a whole riser, 16 cm, over the back of each tread: Codex, Crucible 747.)
        wx0, wx1 = nx0 + TREAD_G / 2.0, nx1 + TREAD_G / 2.0
        walk_outline = [(wx0, CLEAR_W / 2.0), (wx1, CLEAR_W / 2.0), (wx1, -CLEAR_W / 2.0), (wx0, -CLEAR_W / 2.0)]
        b.slab(walk_outline, 0.0, 0.0, m["concrete"], solid=True, seen=False,
               top_y=[fy0, fy1, fy1, fy0],
               bottom_y=[fy0 - 0.36, fy1 - 0.36, fy1 - 0.36, fy0 - 0.36])

        far_out = [(nx0, outer_w / 2.0), (nx1, outer_w / 2.0), (nx1, -outer_w / 2.0), (nx0, -outer_w / 2.0)]
        far_low = [-1.50] * 4 if f_idx <= 2 else [fy0 - 0.74, fy1 - 0.74, fy1 - 0.74, fy0 - 0.74]
        far.append(("slab", (far_out, 0.0, 0.0), {"top_y": [fy0 + 0.52, fy1 + 0.52, fy1 + 0.52, fy0 + 0.52], "bottom_y": far_low}))

        # Sloped concrete cheek walls and steel handrails on both sides of the flight
        for z_c in (z_cheek_n, z_cheek_s):
            cheek_out = [(nx0, z_c + CHEEK_T / 2.0), (nx1, z_c + CHEEK_T / 2.0),
                         (nx1, z_c - CHEEK_T / 2.0), (nx0, z_c - CHEEK_T / 2.0)]
            b.slab(cheek_out, 0.0, 0.0, m["concrete"], solid=True,
                   top_y=[fy0 + 0.52, fy1 + 0.52, fy1 + 0.52, fy0 + 0.52],
                   bottom_y=[fy0 - 0.74, fy1 - 0.74, fy1 - 0.74, fy0 - 0.74])
            _handrail_run(b, m, nx0, fy0, nx1, fy1, z_c)
        # The last tread is level with what it reaches
        # (from where the walking line ends, the middle of that tread: begun at the tread's nosing it was a hidden rise of 9 cm, Codex on b7f0bc229)
        b.hit((fx1 - TREAD_G / 4.0 + 0.01, fy1 - 0.18, 0.0), (TREAD_G / 2.0 + 0.02, 0.36, CLEAR_W))

        # Lower flights (Flights 1..3, y = 0 .. 10.68 m) sit on a full battered limestone retaining bastion!
        if f_idx <= 2:
            bastion_out = [(fx0, outer_w / 2.0 + 0.14), (fx1, outer_w / 2.0 + 0.14),
                           (fx1, -outer_w / 2.0 - 0.14), (fx0, -outer_w / 2.0 - 0.14)]
            b.slab(bastion_out, 0.0, 0.0, m["limestone_dark"], solid=True,
                   top_y=[fy0 - 0.48, fy1 - 0.48, fy1 - 0.48, fy0 - 0.48],
                   bottom_y=[-1.50, -1.50, -1.50, -1.50])

        x_cur = fx1
        y_cur = fy1

        # Build intermediate flat landing after Flights 0..6
        if f_idx < len(LANDINGS):
            ln_len = LANDINGS[f_idx]
            lx0, lx1 = x_cur, x_cur + ln_len
            lmx = (lx0 + lx1) / 2.0
            rx0, rx1 = lx0 - TREAD_G, lx1 - TREAD_G      # its cheeks and rails: between the flights' own
            rmx = (rx0 + rx1) / 2.0

            # Flat walkable landing deck
            b.box((lmx, y_cur - 0.24, 0.0), (ln_len + 0.04, 0.48, outer_w), m["concrete"], solid=True)
            far_bot = -1.50 if f_idx <= 2 else y_cur - 6.26
            # (the far copy's flights end a tread early, as the cheeks do, so its landings begin there too: they left eight gaps of 0.31 m)
            far.append(("box", ((rmx, (y_cur + 0.54 + far_bot) / 2.0, 0.0), (ln_len + 0.04, y_cur + 0.54 - far_bot, outer_w)), {}))
            b.box((lmx, y_cur - 0.01, 0.0), (ln_len, 0.03, CLEAR_W), m["step"])

            # Supporting pier or retaining bastion underneath the landing
            if f_idx <= 2:
                b.box((lmx, (y_cur - 0.48 - 1.50) / 2.0, 0.0),
                      (ln_len + 0.04, y_cur - 0.48 + 1.50, outer_w + 0.34), m["limestone_dark"], solid=True)
            else:
                # Deep grounded bluff pier pair reaching 5.8 m below landing into the 93 m bank slope
                pier_h = 5.80
                for pz in (-1.18, 1.18):
                    b.box((lmx, y_cur - 0.46 - pier_h / 2.0, pz), (1.10, pier_h, 0.88), m["concrete_dark"], solid=True)
                b.box((lmx, y_cur - 1.10, 0.0), (0.96, 0.55, outer_w - 0.20), m["concrete_dark"])

            # Landing side cheek walls + asymmetric scenic alcoves!
            if f_idx == 2:
                # Landing 3 (y = 10.68 m): South (+Z) river-view bench alcove atop the lower bastion!
                b.box((rmx, y_cur + 0.26, z_cheek_n), (ln_len, 0.54, CHEEK_T), m["concrete"], solid=True)
                _handrail_run(b, m, rx0, y_cur, rx1, y_cur, z_cheek_n)

                # The cheek beside the last tread, up to the alcove's own wall
                b.box((lx0 - TREAD_G / 2.0, y_cur + 0.08, z_cheek_s), (TREAD_G, 0.90, CHEEK_T), m["concrete"], solid=True)
                b.hit((lx0 - TREAD_G / 2.0, y_cur + 0.70, z_cheek_s), (TREAD_G, 0.50, 0.10))

                # Widen south side out to z = +2.85 m with walkable stone deck & park bench
                b.box((lmx, y_cur - 0.24, 2.12), (ln_len, 0.48, 1.50), m["limestone"], solid=True)
                b.box((lmx, (y_cur - 0.48 - 1.50) / 2.0, 2.12),
                      (ln_len, y_cur - 0.48 + 1.50, 1.56), m["limestone_dark"], solid=True)
                # Alcove perimeter parapet & handrail around south bay
                b.box((lmx, y_cur + 0.44, 2.72), (ln_len, 0.90, 0.34), m["limestone"], solid=True)
                b.box((lx0 + 0.17, y_cur + 0.44, 2.12), (0.34, 0.90, 1.46), m["limestone"], solid=True)
                b.box((lx1 - 0.17, y_cur + 0.44, 2.12), (0.34, 0.90, 1.46), m["limestone"], solid=True)
                # Heavy cedar-slat bench facing north and west over the river
                b.box((lmx, y_cur + 0.44, 2.28), (1.95, 0.07, 0.48), m["timber"], solid=True)
                b.box((lmx, y_cur + 0.78, 2.48), (1.95, 0.32, 0.07), m["timber"])
                for bx in (lmx - 0.72, lmx + 0.72):
                    b.box((bx, y_cur + 0.22, 2.28), (0.14, 0.42, 0.44), m["limestone_dark"], solid=True)
                _lamp_pilaster(b, m, lx1 - 0.32, y_cur, -1.0)

            elif f_idx == 5:
                # Landing 6 (y = 21.20 m): North (-Z) bridge-view alcove with cast-iron water post!
                b.box((rmx, y_cur + 0.26, z_cheek_s), (ln_len, 0.54, CHEEK_T), m["concrete"], solid=True)
                _handrail_run(b, m, rx0, y_cur, rx1, y_cur, z_cheek_s)

                b.box((lx0 - TREAD_G / 2.0, y_cur + 0.08, z_cheek_n), (TREAD_G, 0.90, CHEEK_T), m["concrete"], solid=True)
                b.hit((lx0 - TREAD_G / 2.0, y_cur + 0.70, z_cheek_n), (TREAD_G, 0.50, 0.10))
                b.box((lmx, y_cur - 0.24, -2.05), (ln_len, 0.48, 1.35), m["limestone"], solid=True)
                b.box((lmx, y_cur - 0.46 - pier_h / 2.0, -2.05), (1.10, pier_h, 0.88), m["concrete_dark"], solid=True)
                b.box((lmx, y_cur + 0.44, -2.58), (ln_len, 0.90, 0.32), m["limestone"], solid=True)
                b.box((lx0 + 0.16, y_cur + 0.44, -2.05), (0.32, 0.90, 1.30), m["limestone"], solid=True)
                b.box((lx1 - 0.16, y_cur + 0.44, -2.05), (0.32, 0.90, 1.30), m["limestone"], solid=True)
                # Drinking fountain pedestal tucked into north alcove out of the 2.80 m through-walk
                b.box((lmx - 0.35, y_cur + 0.45, -2.18), (0.34, 0.90, 0.34), m["iron"], solid=True)
                b.box((lmx - 0.35, y_cur + 0.93, -2.18), (0.42, 0.08, 0.42), m["limestone"])
                _lamp_pilaster(b, m, lx0 + 0.32, y_cur, 1.0)

            else:
                for z_c in (z_cheek_n, z_cheek_s):
                    b.box((rmx, y_cur + 0.26, z_c), (ln_len, 0.54, CHEEK_T), m["concrete"], solid=True)
                    _handrail_run(b, m, rx0, y_cur, rx1, y_cur, z_c)
                # Staggered single lamp pilasters on Landings 1 and 4
                if f_idx == 0:
                    _lamp_pilaster(b, m, lmx, y_cur, -1.0)
                elif f_idx == 3:
                    _lamp_pilaster(b, m, lmx, y_cur, 1.0)

            x_cur = lx1

    # --- 3. Top Water-Street and Bridge Threshold Apron (x = +39.00 .. +42.00 m, y = 28.43 m) ---
    tx0, tx1 = x_cur, x_cur + APRON_TOP
    tmx = (tx0 + tx1) / 2.0
    b.box((tmx, TOTAL_RISE - 0.28, 0.0), (APRON_TOP, 0.56, outer_w + 0.36), m["limestone"], solid=True)
    b.box((tmx, TOTAL_RISE - 3.23, 0.0), (APRON_TOP, 5.34, outer_w + 0.20), m["limestone_dark"], solid=True)
    far.append(("box", ((tmx - TREAD_G / 2.0, TOTAL_RISE - 2.50, 0.0), (APRON_TOP + TREAD_G, 6.80, outer_w + 0.36)), {}))
    b.box((tmx, TOTAL_RISE - 0.01, 0.0), (APRON_TOP, 0.03, CLEAR_W), m["step"])
    for z_c in (z_cheek_n, z_cheek_s):
        b.box((tmx - TREAD_G / 2.0, TOTAL_RISE + 0.44, z_c), (APRON_TOP + TREAD_G, 0.90, CHEEK_T), m["limestone"], solid=True)
    # Asymmetric top portal: north side has lamp pilaster, south side has low stone marker post
    _lamp_pilaster(b, m, tx1 - 0.42, TOTAL_RISE, -1.0)
    b.box((tx1 - 0.42, TOTAL_RISE + 0.58, z_cheek_s + 0.10), (0.58, 1.18, 0.58), m["limestone"], solid=True)

    notes = (
        "Downtown river gorge stair: 173 steps in 8 unequal flights (22, 21, 22, 21, 21, 22, 22, "
        "22 steps) with 7 flat intermediate landings, rising 28.43 m from the riverside landing "
        "(y = 0.00 m at the open west foot) to Water Street and the south bridge walk (y = 28.43 m at "
        "the open east top) over 84.00 m along X. Stands with its middle at x -8104, z 7966.5 and its "
        "foot at 1.00 m. Clear 2.80 m walkthrough width, battered limestone lower retaining bastion, "
        "south bench overlook at Landing 3, north drinking-post alcove at Landing 6, and staggered "
        "lantern pilasters. Solid-colonly: one 26.5-degree ramp a flight through the middle of every tread, "
        "and cheeks and rails solid to 0.95 m. Far version: oxgate_gorge_stair_far."
    )
    record = oc.export("oxgate_gorge_stair", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_gorge_stair",
        (80.0, 18.0, 32.0),
        shots=(("front", 48, 18), ("back", 228, 18)),
        middle=bl((0.0, 14.2, 0.0)),
    )

    oc.reset()
    stone = oc.mat("concrete", COLOURS["concrete"], rough=0.88)
    f = Build("oxgate_gorge_stair_far", solid_name=None)
    f.first = stone
    for how, args, more in far:
        getattr(f, how)(*args, stone, **more)
    oc.export("oxgate_gorge_stair_far", [f.seen], notes="The bluff stair from far off: its outline in one colour, a box a flight and a box a landing.")


if __name__ == "__main__":
    build()
