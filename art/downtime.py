"""Downtime, the machine that made "Idle Process" (staging/gemini/design_downtime.md).

A bolted five-foot industrial computer cabinet (0.68 m wide, 0.62 m deep, 1.52 m tall)
housed in a salvaged Merrock Telemetry steel rack: flood-alert relay and FM carrier
watchdog by charter, spare-cycle music synthesizer for Claude Radio (103.5) by night.

Run with:
    python3 art/build.py downtime
Writes mods/base/models/downtime.glb and art/data/downtime.json.

Conventions (art/lib/oc_build.py):
  * Metres, Blender Z up, front faces -Y (+Z in the game), +X is the cabinet's left.
  * Levelling feet rest on Z = 0, centred on the origin.
  * Every light is its own named Part parented to `cabinet`, with its origin at its
    lens centre, so Godot can drive emission colour and energy per lamp from Claude
    Radio's audio bus (beat, RMS level, bass, mid and treble bands apart).
  * Solid collision: `solid-colonly` covers the steel cabinet and plinth.
  * Markers: `monitor_speaker`, `volume_knob`, `lamp_test_button`,
    `flood_relay_toggle`, `log_card` give exact interaction points.

Named light parts (matching staging/gemini/design_downtime.md):
  light_status_power, light_status_tx, light_beat_crown,
  light_bass_1..4, light_mid_1..4, light_treble_1..4,
  light_level_1..8, light_vent_glow.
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

import oc_build as oc

# Overall cabinet dimensions (metres)
W = 0.68          # across X (-0.34 .. +0.34)
D = 0.62          # along Y  (-0.31 .. +0.31; front face at y = -D/2)
H = 1.52          # total height including rain-cap hood (about 5 ft)
PLINTH_H = 0.06
BODY_TOP = 1.46
FRONT_Y = -D / 2.0


def build():
    oc.reset()
    m = {
        "steel_body": oc.mat("steel_body", "#606c76", rough=0.65),
        "steel_frame": oc.mat("steel_frame", "#2b3138", rough=0.55),
        "panel_dark": oc.mat("panel_dark", "#15181c", rough=0.80),
        "trim": oc.mat("trim", "#9ca3a8", rough=0.35),
        "conduit": oc.mat("conduit", "#8e9396", rough=0.50),
        "cable": oc.mat("cable", "#1b1d20", rough=0.85),
        "copper": oc.mat("copper", "#b86b3a", rough=0.40),
        "glass_smoke": oc.mat("glass_smoke", "#1e2830", rough=0.20),
        "card": oc.mat("card", "#ebe6d8", rough=0.85),
        # Light roles (baseline unlit/lit colours; overridden per Part in Godot)
        "lamp_green": oc.mat("lamp_green", "#3de070", rough=0.25),
        "lamp_red": oc.mat("lamp_red", "#ff453a", rough=0.25),
        "lamp_cream": oc.mat("lamp_cream", "#fff2cc", rough=0.25),
        "lamp_amber": oc.mat("lamp_amber", "#ff9e2c", rough=0.25),
        "lamp_teal": oc.mat("lamp_teal", "#38d6c4", rough=0.25),
        "lamp_ice": oc.mat("lamp_ice", "#85c7ff", rough=0.25),
        "lamp_meter_low": oc.mat("lamp_meter_low", "#4ae07a", rough=0.25),
        "lamp_meter_mid": oc.mat("lamp_meter_mid", "#f2b830", rough=0.25),
        "lamp_meter_high": oc.mat("lamp_meter_high", "#ff4b3e", rough=0.25),
        "lamp_vent": oc.mat("lamp_vent", "#e87a24", rough=0.45),
    }

    cab = oc.Part("cabinet")

    # --- Plinth and four bolted levelling feet (Z = 0 .. 0.06) ---
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx, fy = sx * (W / 2 - 0.06), sy * (D / 2 - 0.06)
            cab.disc((fx, fy, 0.01), 0.036, 0.02, m["steel_frame"], axis="z", sides=8)
            cab.box((fx, fy, 0.025), (0.04, 0.04, 0.03), m["conduit"])
    cab.box((0.0, 0.0, 0.042), (W - 0.03, D - 0.03, 0.036), m["steel_frame"])

    # --- Main folded steel housing (Z = 0.06 .. 1.46) ---
    # Recessed back behind the front bays so the bays sit inside real pockets
    cab.box((0.0, 0.025, 0.76), (W - 0.02, D - 0.05, BODY_TOP - PLINTH_H), m["steel_body"])

    # Four heavy vertical corner rails framing the enclosure
    for sx in (-1, 1):
        for sy in (-1, 1):
            cab.box(
                (sx * (W / 2 - 0.02), sy * (D / 2 - 0.02), 0.76),
                (0.042, 0.042, BODY_TOP - PLINTH_H + 0.01),
                m["steel_frame"],
            )

    # Top sloped weather-hood / rain cap (Z = 1.46 .. 1.52, pitched toward -Y front)
    cab.prism(
        (0.0, 0.0, BODY_TOP, W + 0.02, D + 0.03),
        (0.0, 0.02, H, W - 0.02, D - 0.04),
        m["steel_frame"],
    )
    # Brushed trim drip-lip along the front brow
    cab.box((0.0, FRONT_Y - 0.012, BODY_TOP + 0.008), (W + 0.02, 0.014, 0.018), m["trim"])

    # --- Horizontal front bay dividers ---
    for z_bar in (0.08, 0.61, 0.85, 1.35, 1.45):
        cab.box((0.0, FRONT_Y + 0.006, z_bar), (W - 0.04, 0.028, 0.022), m["steel_frame"])

    # --- Bay 1: Crown & status bezel (Z = 1.36 .. 1.45) ---
    cab.box((0.0, FRONT_Y + 0.018, 1.405), (W - 0.08, 0.02, 0.08), m["panel_dark"])
    # Jewel lamp collars on the left (power + TX)
    for lx in (-0.255, -0.205):
        cab.disc((lx, FRONT_Y + 0.006, 1.405), 0.018, 0.014, m["trim"], axis="y", sides=10)
    # Riveted brushed-aluminium nameplate on the right ("DOWNTIME / AUX-04")
    cab.box((0.22, FRONT_Y + 0.004, 1.405), (0.12, 0.008, 0.042), m["trim"])
    cab.box((0.22, FRONT_Y - 0.001, 1.412), (0.092, 0.004, 0.008), m["panel_dark"])
    cab.box((0.22, FRONT_Y - 0.001, 1.398), (0.068, 0.004, 0.006), m["panel_dark"])

    # --- Bay 2: Light-show spectrum bay (Z = 0.86 .. 1.34) ---
    # Deep matte-black recess with smoked glass backing strips and column mullions
    cab.box((0.0, FRONT_Y + 0.028, 1.10), (W - 0.08, 0.02, 0.48), m["panel_dark"])
    cab.box((0.0, FRONT_Y + 0.016, 1.10), (W - 0.09, 0.004, 0.46), m["glass_smoke"])
    for mx in (-0.13, 0.02, 0.145):
        cab.box((mx, FRONT_Y + 0.008, 1.10), (0.014, 0.024, 0.47), m["steel_frame"])
    # Outer brushed bezel framing the spectrum window
    for sx in (-1, 1):
        cab.box((sx * 0.295, FRONT_Y + 0.002, 1.10), (0.014, 0.018, 0.48), m["trim"])
    for sz in (0.862, 1.338):
        cab.box((0.0, FRONT_Y + 0.002, sz), (0.60, 0.018, 0.012), m["trim"])

    # --- Bay 3: Control & monitor deck (Z = 0.62 .. 0.84) ---
    # Slightly sloped recessed steel shelf
    cab.prism(
        (0.0, FRONT_Y + 0.020, 0.625, W - 0.08, 0.045),
        (0.0, FRONT_Y + 0.032, 0.835, W - 0.08, 0.024),
        m["steel_body"],
    )
    # Circular monitor speaker grille on the left (-X)
    cab.disc((-0.19, FRONT_Y + 0.008, 0.73), 0.072, 0.014, m["steel_frame"], axis="y", sides=14)
    cab.disc((-0.19, FRONT_Y + 0.002, 0.73), 0.060, 0.008, m["panel_dark"], axis="y", sides=14)
    for row in (-0.032, -0.011, 0.011, 0.032):
        cab.box((-0.19, FRONT_Y - 0.002, 0.73 + row), (0.088, 0.004, 0.006), m["trim"])
    # Knurled volume knob (centre-left)
    cab.disc((-0.05, FRONT_Y + 0.002, 0.74), 0.024, 0.020, m["steel_frame"], axis="y", sides=12)
    cab.disc((-0.05, FRONT_Y - 0.008, 0.74), 0.018, 0.010, m["trim"], axis="y", sides=12)
    # Guarded FLOOD RELAY toggle switch with copper tamper-wire loop (centre-right)
    cab.box((0.06, FRONT_Y + 0.004, 0.74), (0.048, 0.012, 0.058), m["panel_dark"])
    cab.box((0.06, FRONT_Y - 0.010, 0.74), (0.010, 0.024, 0.018), m["trim"])
    for gx in (0.038, 0.082):
        cab.box((gx, FRONT_Y - 0.012, 0.74), (0.006, 0.026, 0.044), m["steel_frame"])
    cab.beam((0.038, FRONT_Y - 0.024, 0.752), (0.082, FRONT_Y - 0.024, 0.728), 0.005, 0.005, m["copper"])
    # Recessed lamp-test button
    cab.disc((0.15, FRONT_Y + 0.004, 0.74), 0.016, 0.010, m["steel_frame"], axis="y", sides=10)
    cab.disc((0.15, FRONT_Y - 0.002, 0.74), 0.010, 0.008, m["trim"], axis="y", sides=10)
    # Six-jack patch strip along the lower deck
    for j in range(6):
        jx = -0.06 + j * 0.048
        cab.disc((jx, FRONT_Y + 0.002, 0.665), 0.009, 0.010, m["trim"], axis="y", sides=8)
        cab.disc((jx, FRONT_Y - 0.003, 0.665), 0.004, 0.004, m["panel_dark"], axis="y", sides=8)

    # --- Bay 4: Lower maintenance door and louvers (Z = 0.09 .. 0.60) ---
    # Door perimeter frame leaving a louver window in the middle
    cab.box((0.0, FRONT_Y + 0.010, 0.565), (W - 0.08, 0.02, 0.06), m["steel_body"])
    cab.box((0.0, FRONT_Y + 0.010, 0.135), (W - 0.08, 0.02, 0.08), m["steel_body"])
    for sx in (-1, 1):
        cab.box((sx * 0.255, FRONT_Y + 0.010, 0.35), (0.09, 0.02, 0.37), m["steel_body"])
    # Recessed dark cavity behind the front louvers
    cab.box((0.0, FRONT_Y + 0.048, 0.35), (0.44, 0.02, 0.37), m["panel_dark"])
    # Six angled horizontal intake louver slats (spaced so internal vent glow reads through)
    for i in range(6):
        lz = 0.20 + i * 0.058
        cab.prism(
            (0.0, FRONT_Y + 0.002, lz, 0.42, 0.012),
            (0.0, FRONT_Y + 0.026, lz + 0.026, 0.42, 0.012),
            m["steel_frame"],
        )
    # Flush T-handle door latch on the right edge
    cab.box((0.255, FRONT_Y + 0.001, 0.36), (0.042, 0.012, 0.078), m["panel_dark"])
    cab.box((0.255, FRONT_Y - 0.007, 0.36), (0.030, 0.010, 0.012), m["trim"])

    # --- Side panels: bolted inspection plates, handles, exhaust louvers, laminated log card ---
    for sx in (-1, 1):
        x_side = sx * (W / 2.0)
        # Raised stamped side inspection panel
        cab.box((x_side - sx * 0.004, 0.02, 0.80), (0.012, 0.44, 1.18), m["steel_body"])
        # Side exhaust louvers (upper & lower banks)
        for z0 in (0.28, 1.06):
            for i in range(4):
                cab.box((x_side + sx * 0.004, 0.02, z0 + i * 0.045), (0.010, 0.30, 0.014), m["steel_frame"])
        # Bolted steel carry handle (mid-height)
        for hy in (-0.08, 0.12):
            cab.box((x_side + sx * 0.012, hy, 0.78), (0.024, 0.018, 0.024), m["steel_frame"])
        cab.box((x_side + sx * 0.022, 0.02, 0.78), (0.014, 0.22, 0.020), m["trim"])
    # Laminated maintenance log card clipped to the cabinet's right side (-X in Blender)
    cab.box((-W / 2 - 0.008, -0.05, 0.65), (0.006, 0.14, 0.20), m["card"])
    cab.box((-W / 2 - 0.012, -0.05, 0.74), (0.008, 0.045, 0.016), m["steel_frame"])

    # --- Rear roof-mast conduit collar & braided umbilical cables (+Y back) ---
    back_y = D / 2.0
    # Top galvanized roof-mast conduit stub rising slightly at rear of hood
    cab.disc((0.0, back_y - 0.11, H + 0.03), 0.042, 0.08, m["conduit"], axis="z", sides=10)
    cab.disc((0.0, back_y - 0.11, H - 0.005), 0.062, 0.02, m["steel_frame"], axis="z", sides=10)
    # Rear steel junction box, asset tag plate, and two thick rubber umbilical cables
    cab.box((0.0, back_y + 0.022, 0.42), (0.24, 0.05, 0.28), m["steel_frame"])
    cab.box((0.0, back_y + 0.004, 1.18), (0.18, 0.008, 0.09), m["trim"])
    cab.box((0.0, back_y + 0.008, 1.195), (0.13, 0.004, 0.012), m["panel_dark"])
    cab.box((0.0, back_y + 0.008, 1.168), (0.10, 0.004, 0.010), m["panel_dark"])
    for cx in (-0.055, 0.055):
        cab.beam((cx, back_y + 0.030, 0.30), (cx, back_y + 0.065, 0.14), 0.024, 0.024, m["cable"])
        cab.beam((cx, back_y + 0.065, 0.14), (cx, back_y - 0.010, 0.045), 0.024, 0.024, m["cable"])

    parts = [cab]

    # --- 24 individually controllable light Parts (parented to `cabinet`) ---
    def add_box_light(name, centre, size, mat):
        p = oc.Part(name, origin=centre, parent=cab)
        p.box(centre, size, mat)
        parts.append(p)
        return p

    def add_disc_light(name, centre, radius, depth, mat, sides=10):
        p = oc.Part(name, origin=centre, parent=cab)
        p.disc(centre, radius, depth, mat, axis="y", sides=sides)
        parts.append(p)
        return p

    # 1-2. Status jewel lamps (crown left)
    add_disc_light("light_status_power", (-0.255, FRONT_Y - 0.002, 1.405), 0.012, 0.012, m["lamp_green"])
    add_disc_light("light_status_tx", (-0.205, FRONT_Y - 0.002, 1.405), 0.012, 0.012, m["lamp_red"])

    # 3. Beat crown light bar (centre brow)
    add_box_light("light_beat_crown", (-0.015, FRONT_Y + 0.004, 1.405), (0.28, 0.018, 0.036), m["lamp_cream"])

    # 4-7. Bass column (4 wide amber lens blocks, bottom to top)
    for i in range(4):
        lz = 0.935 + i * 0.110
        add_box_light(f"light_bass_{i + 1}", (-0.212, FRONT_Y + 0.006, lz), (0.115, 0.018, 0.072), m["lamp_amber"])

    # 8-11. Mid column (4 square teal lens blocks, bottom to top)
    for i in range(4):
        lz = 0.935 + i * 0.110
        add_box_light(f"light_mid_{i + 1}", (-0.055, FRONT_Y + 0.006, lz), (0.095, 0.018, 0.072), m["lamp_teal"])

    # 12-19. RMS level ladder (8 slim horizontal bars, mint -> amber -> coral red)
    for i in range(8):
        lz = 0.900 + i * 0.057
        mat_key = "lamp_meter_low" if i < 4 else "lamp_meter_mid" if i < 6 else "lamp_meter_high"
        add_box_light(f"light_level_{i + 1}", (0.082, FRONT_Y + 0.006, lz), (0.078, 0.016, 0.032), m[mat_key])

    # 20-23. Treble column (4 sharp faceted ice-blue pin lenses, bottom to top)
    for i in range(4):
        lz = 0.935 + i * 0.110
        add_disc_light(f"light_treble_{i + 1}", (0.218, FRONT_Y + 0.004, lz), 0.028, 0.018, m["lamp_ice"], sides=8)

    # 24. Lower louver internal vent glow baffle (seen through the six front slats)
    add_box_light("light_vent_glow", (0.0, FRONT_Y + 0.036, 0.35), (0.39, 0.010, 0.33), m["lamp_vent"])

    # --- Solid collider (one clean hull covering the bolted steel cabinet) ---
    solid = oc.Part("solid-colonly")
    solid.box((0.0, 0.0, BODY_TOP / 2.0), (W - 0.01, D - 0.01, BODY_TOP), m["steel_frame"])
    parts.append(solid)

    # --- Interaction markers (exact positions on the front deck and side) ---
    oc.marker("monitor_speaker", (-0.19, FRONT_Y - 0.01, 0.73), parent=cab)
    oc.marker("volume_knob", (-0.05, FRONT_Y - 0.02, 0.74), parent=cab)
    oc.marker("flood_relay_toggle", (0.06, FRONT_Y - 0.02, 0.74), parent=cab)
    oc.marker("lamp_test_button", (0.15, FRONT_Y - 0.01, 0.74), parent=cab)
    oc.marker("log_card", (-W / 2 - 0.02, -0.05, 0.65), parent=cab, turn=-90.0)

    notes = (
        "Downtime, the 1.52 m bolted steel rack that runs Moot Television's flood-alert relay and writes "
        "Claude Radio's Idle Process in its spare cycles (staging/gemini/design_downtime.md). "
        "Front faces -Y here (+Z in the game); feet rest on Z = 0. "
        "24 individually named light Parts parented to `cabinet` (light_status_power, light_status_tx, "
        "light_beat_crown, light_bass_1..4, light_mid_1..4, light_treble_1..4, light_level_1..8, "
        "light_vent_glow) so the game can drive beat, RMS level, bass, mid and treble apart. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("downtime", parts, notes=notes)
    solid.obj.hide_render = True
    solid.obj.hide_viewport = True
    oc.preview("downtime", record["size_m"], shots=(("front", 28, 12), ("back", 208, 14)))


if __name__ == "__main__":
    build()

# Next: staging/gemini/sheet_stanehollow_pub.md.
