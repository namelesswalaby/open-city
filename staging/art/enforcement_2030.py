"""The 2030 Port Accord AI Courts & Planetary Containment street hardware kit:
municipal biometric/ALPR camera masts, armoured perimeter checkpoint booths, and automated
containment sentry bollards.

Run with: python art/build.py enforcement_2030
Writes three models to mods/base/models/ and their records to art/data/:

  ai_camera_mast     6.2 m municipal AI-court camera mast for street corners, motorways and plazas:
                     octagonal dark steel post, armoured fibre-junction cabinet at its foot, cross-bar
                     carrying an ALPR licence-plate scanner bar, two directional box cameras and a
                     360-degree tinted dome under a weather hood, plus glowing status optics ("lamp").
                     Zero at the post's foot; front faces +Z (the road). Solid post & cabinet.
  checkpoint_booth   2030 automated/staffed containment checkpoint kiosk, 3.2 x 2.2 m and 2.95 m high:
                     chamfered concrete plinth, dark armoured steel walls, hazard-amber belt, angled
                     ballistic glass all round, roof sensor mast and lit biometric lane display.
                     Zero on the ground at its middle; window/lane side to +Z. Solid.
  sentry_bollard     1.65 m retractable/fixed armoured containment sentry post: heavy octagonal steel
                     base, slate turret head, glowing optic strip ("lamp") and twin acoustic/taser
                     projector barrels facing +Z. Zero at its foot. Solid.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#282c32",
    "steel_light": "#6e757d",
    "cabinet": "#3a4048",
    "concrete": "#8e8c85",
    "hazard": "#e0a018",
    "white": "#dce2e8",
    "glass": "#243b4a",
    "dome": "#11161c",
    "lamp": "#4ef2e0",      # glowing cyan AI-court active scanner optic (lit by street lamp/glow shader)
    "tally_red": "#ff2a20",
}
GLOSSY = ("steel_light", "glass", "dome", "lamp")


def start():
    oc.reset()
    return {role: oc.mat(role, col, rough=0.22 if role in GLOSSY else 0.78) for role, col in COLOURS.items()}


# ---------------------------------------------------------------------------------------
# 1. Port Accord AI Courts Camera Mast (ai_camera_mast)
m = start()
c = Build("ai_camera_mast")
# Plinth & armoured roadside fibre/edge-AI cabinet
c.box((0, 0.20, 0), (0.48, 0.40, 0.48), m["concrete"], solid=True)
c.box((0, 0.95, -0.34), (0.56, 1.15, 0.36), m["cabinet"], solid=True)
c.box((0, 1.25, -0.155), (0.36, 0.10, 0.02), m["hazard"])
# Main mast up to 6.0 m + forward outreach arm to z = +1.35
c.box((0, 3.10, 0), (0.20, 5.80, 0.20), m["steel"], solid=True)
c.beam((0, 5.75, 0), (0, 5.95, 1.35), 0.13, 0.13, m["steel"])
c.beam((0, 4.95, 0.05), (0, 5.82, 0.95), 0.08, 0.08, m["steel"])
# Cross-arm ALPR plate reader bar + 360 dome + twin directional AI cameras
c.box((0, 5.95, 1.38), (1.36, 0.14, 0.16), m["steel_light"])
c.box((0, 5.95, 1.47), (1.18, 0.06, 0.03), m["lamp"])  # IR/cyan ALPR scanner array
# Underslung 360 hemisphere dome housing
c.box((0, 5.74, 1.35), (0.34, 0.10, 0.34), m["white"])
c.box((0, 5.58, 1.35), (0.26, 0.22, 0.26), m["dome"])
# Left & right directional PTZ cameras aimed down at the lanes
for sx in (-0.54, 0.54):
    c.box((sx, 6.12, 1.38), (0.10, 0.20, 0.10), m["steel"])
    c.beam((sx, 6.24, 1.24), (sx * 1.08, 6.14, 1.62), 0.20, 0.16, m["white"])
    c.box((sx * 1.09, 6.13, 1.63), (0.14, 0.11, 0.03), m["dome"])
    c.box((sx * 1.09, 6.20, 1.63), (0.05, 0.03, 0.03), m["tally_red"])
c.done(
    "Port Accord AI Courts surveillance mast: 6.25 m tall, armoured base cabinet, ALPR scanner bar, "
    "360 dome and twin directional PTZ cameras. Zero at foot, faces +Z. Solid shape: 'solid-colonly'.",
    shots=(("front", 30, 14), ("back", 210, 14)), middle=bl((0, 3.1, 0.4)),
)


# ---------------------------------------------------------------------------------------
# 2. 2030 Armoured Containment Checkpoint Booth (checkpoint_booth)
m = start()
b = Build("checkpoint_booth")
# Chamfered anti-ram concrete base slab
b.box((0, 0.18, 0), (3.30, 0.36, 2.30), m["concrete"], solid=True)
# Lower armoured wall tub (0.36 to 1.28 m) + hazard stripe
b.box((0, 0.82, 0), (3.00, 0.92, 2.00), m["steel"], solid=True)
b.box((0, 1.14, 0), (3.03, 0.14, 2.03), m["hazard"])
# Upper ballistic glass cabin (1.28 to 2.46 m) + corner armor mullions
b.box((0, 1.87, 0), (2.88, 1.18, 1.88), m["glass"], solid=True)
for sx in (-1.42, 1.42):
    for sz in (-0.92, 0.92):
        b.box((sx, 1.87, sz), (0.16, 1.20, 0.16), m["steel"])
# Overhanging armoured roof canopy + biometric lane status panel + sensor mast
b.box((0, 2.58, 0.08), (3.36, 0.24, 2.42), m["steel"], solid=True)
b.box((0, 2.74, 0.08), (2.80, 0.10, 1.90), m["white"])
b.box((0, 2.58, 1.30), (1.60, 0.16, 0.04), m["lamp"])  # glowing lane clearance sign
b.box((-0.95, 3.10, -0.45), (0.08, 0.72, 0.08), m["steel_light"])
b.box((-0.95, 3.48, -0.45), (0.18, 0.12, 0.18), m["tally_red"])
b.done(
    "2030 armoured perimeter checkpoint booth: 3.36 x 2.42 m, 3.54 m to mast tip, ballistic glass "
    "and lit lane display. Zero on ground at middle, lane side +Z. Solid shape: 'solid-colonly'.",
    shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 1.6, 0)),
)


# ---------------------------------------------------------------------------------------
# 3. Containment Sentry Bollard (sentry_bollard)
m = start()
s = Build("sentry_bollard")
s.box((0, 0.12, 0), (0.76, 0.24, 0.76), m["concrete"], solid=True)
s.box((0, 0.68, 0), (0.56, 0.88, 0.56), m["steel"], solid=True)
s.box((0, 1.02, 0), (0.58, 0.10, 0.58), m["hazard"])
# Upper sensor/emitter turret head
s.box((0, 1.34, 0), (0.50, 0.44, 0.54), m["white"], solid=True)
s.box((0, 1.38, 0.275), (0.38, 0.10, 0.03), m["lamp"])
for sx in (-0.14, 0.14):
    s.beam((sx, 1.24, 0.24), (sx, 1.24, 0.44), 0.07, 0.07, m["steel_light"])
s.box((0, 1.59, 0), (0.20, 0.07, 0.20), m["tally_red"])
s.done(
    "2030 armoured containment sentry bollard: 1.63 m high, glowing optic visor and twin emitter barrels "
    "facing +Z. Zero on ground at middle. Solid shape: 'solid-colonly'.",
    shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 0.85, 0)),
)
