"""What Oxgate's works buildings share (glass works, engine house and the like), on top of oc_trade: ribbed steel over a
brick dado, the blank sign board, the conveyor collar on a wall and the roof vent."""
import numpy as np

import oc_civic as cv
import oc_painter as op

STEEL, STEEL_DARK, STEEL_LIGHT = "#485058", "#2c3136", "#8d969e"
CLAD, CONC, ROOF = "#c6c1b4", "#9c968b", "#46484a"
RUSTY = "#8a5030"


def concrete(r, y0, y1, x0=0.0, x1=None):
    x1 = r.mw if x1 is None else x1
    r.fill(CONC, r.box(x0, y0, x1, y1))
    r.shade(r.box(x0, y0, x1, y1) * r.noise(1.6, 0.5), "#5a5040", 0.35)
    r.light(r.box(x0, y1 - 0.08, x1, y1), alpha=0.5)


def brickband(r, y0, y1, colour):
    """Brickwork on a strip of wall only, from y0 to y1."""
    base = op.rgb(colour)
    m = r.box(-1, y0, r.mw + 1, y1)
    r.fill(base, m)
    course = 0.2
    row = np.floor(r.Y / course)
    joint = ((r.Y % course) < 0.035) | (((r.X + 0.3 * (row % 2)) % 0.6) < 0.035)
    r.fill("#b89d85", m * joint, 0.45)
    r.shade(m * r.noise(2.5, 0.8), "#4a2a20", 0.35)
    r.light(m * r.noise(0.9, 0.4) ** 3, "#ffc9a0", 0.3)


def cladding(r, y0, y1, colour=CLAD, pitch=0.5, bay=16.0, at=0.0, patches=3):
    """Ribbed steel from y0 to y1, a heavy rib every `bay` metres from `at`, rust at the sheet laps."""
    m = r.box(-1, y0, r.mw + 1, y1)
    r.fill(colour, m)
    f = (r.X / pitch) % 1.0
    r.shade(m * (f < 0.22), "#6a6258", 0.45)
    r.light(m * ((f >= 0.22) & (f < 0.42)), "#fff6e0", 0.35)
    lap = y0 + (y1 - y0) * 0.52
    r.shade(r.box(0, lap - 0.08, r.mw, lap), "#4a4238", 0.45)
    r.shade(m * r.noise(5.0, 2.0), "#7a6a54", 0.22)
    for _ in range(patches):                                                    # a sheet replaced, newer or older
        x = float(int(r.rng.uniform(0, r.mw / pitch - 8)) * pitch)
        r.fill(("#d6d2c6", "#a9a498", "#b7b9b4")[int(r.rng.integers(3))], r.box(x, y0, x + pitch * 4, lap), 0.55)
    for _ in range(int(r.mw / 2.2)):
        x = float(r.rng.uniform(0, r.mw))
        r.drip(x, lap if r.rng.random() < 0.6 else y1, float(r.rng.uniform(0.6, 2.6)), float(r.rng.uniform(0.08, 0.2)), RUSTY, 0.45)
    x = at
    while x < r.mw + 0.01:
        r.shade(r.box(x + 0.32, y0, x + 0.75, y1), "#3a3028", 0.45)
        r.fill("#aaa598", r.box(x - 0.32, y0, x + 0.32, y1))
        r.light(r.box(x - 0.32, y0, x - 0.14, y1), alpha=0.45)
        x += bay
    r.shade(r.box(0, y1 - 0.45, r.mw, y1), "#3a3028", 0.5)


def coping(r, y0, y1):
    r.fill("#565d64", r.box(0, y0, r.mw, y1))
    r.light(r.box(0, y1 - 0.14, r.mw, y1), "#c8d0d4", 0.45)
    r.shade(r.box(0, y0, r.mw, y0 + 0.14), "#14181c", 0.55)


def signboard(r):
    """A blank painted board: cream, a dark red line inside a steel frame, weather on it."""
    w, h = r.mw, r.mh
    r.fill(STEEL_DARK)
    r.fill("#ece4d0", r.box(0.18, 0.16, w - 0.18, h - 0.16))
    r.fill("#8c3a30", np.maximum(r.box(0.34, 0.3, w - 0.34, h - 0.3) - r.box(0.46, 0.42, w - 0.46, h - 0.42), 0))
    r.mottle(2.0, 0.5, 0.07)
    for _ in range(int(w / 2.5) + 2):
        r.drip(float(r.rng.uniform(0.3, w - 0.3)), h - 0.16, float(r.rng.uniform(0.4, h)), 0.14, "#7a6248", 0.3)


def steelwork(r, colour=STEEL_LIGHT):
    r.fill(colour)
    r.mottle(r.mw / 3, r.mh / 3, 0.12)
    for x in np.arange(0.2, r.mw, 0.6):
        for y in (0.07, r.mh - 0.11):
            r.fill(STEEL_DARK, r.box(x, y, x + 0.05, y + 0.05), 0.8)
    r.drip(r.mw * 0.3, r.mh, r.mh, 0.1, RUSTY, 0.45)
    r.drip(r.mw * 0.8, r.mh, r.mh * 0.6, 0.08, RUSTY, 0.4)


def ventface(r):
    """A roof fan housing's side: louvres under a dark hood."""
    r.fill("#8a9096")
    for y in np.arange(0.15, r.mh - 0.35, 0.22):
        r.fill("#2c3136", r.box(0.2, y, r.mw - 0.2, y + 0.09))
    r.fill("#33383d", r.box(0, r.mh - 0.28, r.mw, r.mh))
    r.light(r.box(0, r.mh - 0.06, r.mw, r.mh), "#c8d0d4", 0.4)
    r.drip(r.mw * 0.6, r.mh - 0.3, 0.9, 0.2, RUSTY, 0.5)


def vent(t, side, top, x, y, z, w=3.1, h=1.7):
    t.box((x, y + h / 2, z), (w, h, w), side, sides="SNEWU", per={"U": top})


def collar(t, iron, dark, wall, out, z, sides="SNUD"):
    """The open steel frame a conveyor bridge leaves through, 0.95 m proud of a wall at x = wall, looking out (+1 or -1)."""
    cx = wall + out * 0.475
    end = "E" if out > 0 else "W"
    for y, s in ((4.88, "SNUD" + end), (9.42, "SNUD" + end)):
        t.box((cx, y, z), (0.95, 0.24, 4.5), iron, sides=s)
    for pz in (z - 2.12, z + 2.12):
        t.box((cx, 7.15, pz), (0.95, 4.54, 0.28), iron, sides="SN" + end)
    t.face("east" if out > 0 else "west", z - 1.98, z + 1.98, 5.0, 9.3, wall + out * 0.05, dark, whole=True, ground=False)


def belt_mouth(r):
    """The dark opening inside a collar: the belt, its rollers and a few bottles gone by."""
    r.fill("#1c1d1f")
    r.shade(op.ramp(r.Y, r.mh * 0.5, r.mh), "#000000", 0.5)
    r.fill("#43484d", r.box(0, 0.5, r.mw, 0.85))
    for x in np.arange(0.3, r.mw, 0.55):
        r.fill("#7d858c", r.oval(x, 0.38, 0.14, 0.14))
    for x in (0.7, 1.15, 1.6, 2.9):
        r.fill("#3f7a5c", r.box(x, 0.85, x + 0.2, 1.4))
        r.fill("#3f7a5c", r.box(x + 0.06, 1.4, x + 0.14, 1.62))
        r.light(r.box(x + 0.03, 0.9, x + 0.07, 1.35), "#d0f0dc", 0.6)


def works_brick(r, colour, y0=0.0, y1=None, base=1.2):
    """A works wall's brickwork over its concrete base, up to y1."""
    y1 = r.mh if y1 is None else y1
    brickband(r, base, y1, colour)
    concrete(r, 0.0, base)


def stone_cope(r, y0, y1):
    r.fill("#d2cbbd", r.box(0, y0, r.mw, y1))
    r.shade(r.box(0, y0 - 0.25, r.mw, y0), "#2e1c14", 0.5)
    r.light(r.box(0, y1 - 0.1, r.mw, y1), alpha=0.5)


def factory_window(r, x0, y0, x1, y1, cols, rows, lit=True, day=False):
    """A wide steel-sash window on a stone sill, a few of its lights tipped open or patched."""
    r.shade(r.box(x0 - 0.2, y0 - 0.55, x1 + 0.2, y0 - 0.2), "#2e1c14", 0.45)
    r.fill("#cfc7b4", r.box(x0 - 0.15, y0 - 0.2, x1 + 0.15, y0))
    r.fill(STEEL_DARK, r.box(x0 - 0.08, y0, x1 + 0.08, y1 + 0.08))
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    op.pane(r, x0, y0, x1, y1, seed_x=x0, lights=lit and not day)
    if day:
        r.light(r.box(x0, y0, x1, y1), "#dceaf2", 0.55)
    for _ in range(2):
        a, b = x0 + cw * int(r.rng.integers(cols)), y0 + ch * int(r.rng.integers(rows))
        r.fill(("#8f978f", "#0f1418")[int(r.rng.integers(2))], r.box(a, b, a + cw, b + ch), 0.8)
    for i in range(cols + 1):
        r.fill("#424b52", r.box(x0 + i * cw - 0.05, y0, x0 + i * cw + 0.05, y1))
    for j in range(rows + 1):
        r.fill("#424b52", r.box(x0, y0 + j * ch - 0.05, x1, y0 + j * ch + 0.05))
    r.shade(r.box(x0, y1 - 0.25, x1, y1), "#0c1014", 0.45)
