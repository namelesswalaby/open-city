"""The Lake Line's arch over the outflow (Damhead, Option C): a lit deck on twin steel arches.

    python art/build.py lake_arch

Built along the line itself (tools/lake_line_route.json), 184.75 m to 296.75 m on from West 1's
stop, where the line draws nothing of its own (tools/make_region.py LAKE_BARE). Zero is the
middle of square [64, -53] at sea level; x east, y up, z south. The deck stretches either side
are the generic ones of core/ways.gd, so nothing is drawn twice.
"""
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art/lib"))
sys.path.insert(0, str(ROOT / "tools"))
import oc_build as oc
from check_earth import Land
from oc_game import Build, bl

ORIGIN = (6400.0, -5300.0)
FROM, TO = 184.75, 296.75          # metres on from West 1's stop
CROWN = (FROM + TO) / 2.0
COLOURS = {"green": "#214e49", "jade": "#43756a", "brass": "#c4994f", "slate": "#4c5552",
           "stone": "#dfd1b3", "steel": "#858d88", "pier": "#ada78f", "sleeper": "#393a32",
           "lamp": "#ffe0a2", "turquoise": "#4fd8cf"}


def route():
    """(at(s) -> the rail floor's point s metres on from West 1, and the unit across there)."""
    R = json.loads((ROOT / "tools/lake_line_route.json").read_text(encoding="utf-8"))
    run = R["run"]
    along = [0.0]
    for a, b in zip(run, run[1:]):
        along.append(along[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    zero = along[next(s["at"] for s in R["stations"] if s["name"] == "west1")]

    def point(s):
        d = zero + s
        n = next(i for i in range(1, len(along)) if along[i] >= d)
        t = (d - along[n - 1]) / max(along[n] - along[n - 1], 1e-6)
        a, b = run[n - 1], run[n]
        return (a[0] + (b[0] - a[0]) * t - ORIGIN[0], a[2] + (b[2] - a[2]) * t, a[1] + (b[1] - a[1]) * t - ORIGIN[1])

    def at(s, up=0.0, out=0.0):
        p, q = point(s - 1.0), point(s + 1.0)
        dx, dz = q[0] - p[0], q[2] - p[2]
        n = math.hypot(dx, dz)
        c = point(s)
        return (c[0] - dz / n * out, c[1] + up, c[2] + dx / n * out)

    return at


def arch(s):
    """The arch's height under the rail floor."""
    half = (TO - FROM) / 2.0
    return -4.1 - 20.0 * ((s - CROWN) / half) ** 2


def pieces(step):
    n = max(1, int(round((TO - FROM) / step)))
    return [(FROM + (TO - FROM) * i / n, FROM + (TO - FROM) * (i + 1) / n) for i in range(n)]


def build():
    with (ROOT / "mods/base/maps/region.json").open(encoding="utf-8") as f:
        land = Land(json.load(f))
    oc.reset()
    mats = {k: oc.mat(k, v) for k, v in COLOURS.items()}
    b = Build("lake_arch")
    at = route()

    def band(role, a, c, up, out, width, height, solid=False):
        b.beam(at(a, up, out), at(c, up, out), width, height, mats[role], solid=solid)

    # The deck, its girders and parapets, and the two tracks.
    for a, c in pieces(4.0):
        band("slate", a, c, -0.57, 0.0, 9.35, 0.82, True)
        for k in (-1, 1):
            for j in (-1, 1):
                band("steel", a, c, -0.07, 1.8 * k + j * 0.72, 0.154, 0.14)
            band("green", a, c, -1.73, k * 3.37, 0.63, 1.86)
            band("jade", a, c, -2.62, k * 3.37, 1.0, 0.17)
            band("stone", a, c, -0.52, k * 4.58, 0.31, 1.12)
            band("brass", a, c, -0.30, k * 4.765, 0.08, 0.15)
            band("turquoise", a, c, -0.92, k * 4.76, 0.06, 0.07)          # the thin accent along each edge
            for h in (0.33, 0.95):
                band("green", a, c, h, k * 4.46, 0.085, 0.087)
            for s in (a, (a + c) / 2.0):
                b.box(at(s, 0.47, k * 4.46), (0.12, 1.0, 0.12), mats["green"])
            b.hit(at((a + c) / 2.0, 0.55, k * 4.46), (1.0, 1.1, 1.0))
        b.beam(at(a, -1.7, -3.4), at(a, -1.7, 3.4), 0.4, 1.0, mats["jade"])
    s = FROM + 0.3
    while s < TO:
        for k in (-1, 1):
            b.beam(at(s, -0.155, k * 1.8 - 1.23), at(s, -0.155, k * 1.8 + 1.23), 0.24, 0.1, mats["sleeper"])
        s += 0.625
    # Warm lamps on the parapet, both sides, every 14 m.
    s = FROM + 7.0
    while s < TO:
        for k in (-1, 1):
            b.box(at(s, 1.35, k * 4.46), (0.09, 0.8, 0.09), mats["green"])
            b.box(at(s, 1.85, k * 4.46), (0.34, 0.22, 0.34), mats["lamp"])
            b.box(at(s, 2.0, k * 4.46), (0.44, 0.08, 0.44), mats["brass"])
        s += 14.0
    # The twin arches, their posts up to the deck and the ties between them.
    for k in (-1, 1):
        for a, c in pieces(4.0):
            b.beam(at(a, arch(a), k * 3.0), at(c, arch(c), k * 3.0), 1.02, 1.9, mats["green"], solid=True)
            band_up = 0.91
            b.beam(at(a, arch(a) + band_up, k * 3.0), at(c, arch(c) + band_up, k * 3.0), 1.27, 0.19, mats["jade"])
            b.beam(at(a, arch(a) - band_up, k * 3.0), at(c, arch(c) - band_up, k * 3.0), 0.12, 0.08, mats["turquoise"])
    s = FROM + 8.0
    while s < TO - 4.0:
        for k in (-1, 1):
            top, foot = -2.0, arch(s)
            if top - foot > 0.5:
                p = at(s, (top + foot) / 2.0, k * 3.0)
                b.box(p, (0.65, top - foot, 0.65), mats["green"], solid=True)
        b.beam(at(s, arch(s), -3.0), at(s, arch(s), 3.0), 0.62, 0.56, mats["jade"])
        s += 8.0
    # The two great piers the arches spring from, down into the ground or the river bed.
    for s in (FROM, TO):
        b.beam(at(s, -3.55, -4.37), at(s, -3.55, 4.37), 3.6, 1.7, mats["stone"], solid=True)
        b.beam(at(s, -3.1, -4.56), at(s, -3.1, 4.56), 3.7, 0.25, mats["green"])
        for k in (-1, 1):
            top = at(s, -4.0, k * 2.44)
            base = land.at((top[0] + ORIGIN[0], top[2] + ORIGIN[1])) - 3.0
            high = top[1] - base
            b.box((top[0], base + high / 2.0, top[2]), (4.0, high, 3.2), mats["pier"], solid=True)
            b.box((top[0], top[1] - 0.6, top[2]), (4.4, 1.13, 3.6), mats["stone"])
            b.box((top[0], base + 2.8, top[2]), (6.0, 2.2, 5.0), mats["stone"], solid=True)
    oc.export("lake_arch", [b.seen, b.solid], notes="Twin steel arches and lit deck over Damhead's outflow; the Lake Line's two tracks.")


if __name__ == "__main__":
    build()
