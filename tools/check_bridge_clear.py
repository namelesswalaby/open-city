#!/usr/bin/env python3
"""What drives over a bridge of Oxgate's kit, and what sails under it, meets nothing: no part, seen or solid, is in the way.

Reads the built models from their .glb: no game, no Blender. Each bridge has clear spaces (SPACES, the figures its brief in
staging/gemini/PACK.md gives, in the model's own metres: x along the bridge, y 0 on the deck, z across). Every triangle, seen
and solid, is cut to each space: anything left of it is in the way. The models' own scripts looked at corners only, so a beam
with its ends outside the space and its middle across it passed (Codex on the 130 m railway bridge, 2026-12-23).

    python3 tools/check_bridge_clear.py             the six bridges; ends BRIDGE_CLEAR: PASS or FAIL
    python3 tools/check_bridge_clear.py --prove     a beam put across every space of every bridge, its corners outside, first
                                                    seen, then solid: each must be found (and the corners alone must miss it)
    python3 tools/check_bridge_clear.py --break     one such beam over the first bridge's track, seen: must FAIL
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_roof_solids as roofs

FAR, EDGE = 400.0, 0.002       # EDGE: a face that lies on a space's side is not in it
BOATS = lambda depth: ("boat", (-20.0, 20.0), (-60.0, -depth), (-FAR, FAR))


def road(half, length):
    # (from the slab's underside, which the game draws, up to the room a road is given: CLEAR_ROAD, tools/plan_oxgate_wend.py)
    return ("road", (-length / 2, length / 2), (-0.60, 5.00), (-half, half))


def train(half, length):
    # (from just over the rails up to CLEAR_TRAIN, tools/plan_oxgate_wend.py)
    return ("train", (-length / 2, length / 2), (0.20, 7.00), (-half, half))


SPACES = {
    "kit_bridge_rail_130": [train(2.40, 61), train(1.90, 130), BOATS(7.20)],     # (4.80 m inside the truss; the deck's width outside it, where a guard rail stands on its edge)
    "kit_bridge_rail_300": [train(1.90, 300), BOATS(20.70)],
    "kit_bridge_road_130": [road(3.80, 130), BOATS(4.00)],
    "kit_bridge_road_180": [road(3.80, 180), BOATS(9.40)],
    "kit_bridge_road_300": [road(3.80, 300), BOATS(12.10)],
    "kit_bridge_highway_150": [road(14.05, 150), BOATS(10.60)],
}


def inside(tri, space):
    """The part of a triangle that is in the space, as a list of corners (empty: none)."""
    poly = [tuple(p) for p in tri]
    for axis in range(3):
        lo, hi = space[1 + axis]
        for edge, sign in ((lo + EDGE, 1.0), (hi - EDGE, -1.0)):
            out = []
            for i, p in enumerate(poly):
                q = poly[(i + 1) % len(poly)]
                dp, dq = sign * (p[axis] - edge), sign * (q[axis] - edge)
                if dp > 0:
                    out.append(p)
                if (dp > 0) != (dq > 0):
                    t = dp / (dp - dq)
                    out.append(tuple(p[k] + t * (q[k] - p[k]) for k in range(3)))
            poly = out
            if len(poly) < 3:
                return []
    return poly


def corner_in(tri, space):
    return any(all(space[1 + a][0] + EDGE < p[a] < space[1 + a][1] - EDGE for a in range(3)) for p in tri)


def found(tris, space):
    """How many triangles are in the way, how many of those have no corner there, and the box they fill."""
    bits = [(t, inside(t, space)) for t in tris]
    bits = [(t, b) for t, b in bits if b]
    pts = [p for _, b in bits for p in b]
    box = [(min(p[a] for p in pts), max(p[a] for p in pts)) for a in range(3)] if pts else None
    return len(bits), sum(1 for t, _ in bits if not corner_in(t, space)), box


def beam(space):
    """A thin upright strip right across the space's narrow way, all its corners outside."""
    a, b = (0, 2) if space[2][0] < -50 else (2, 0)          # (over the boats' 40 m; over a road or a track)
    lo, hi = space[1 + a][0] - 1.0, space[1 + a][1] + 1.0
    y = space[2][1] - 0.5 if space[2][0] < -50 else (space[2][0] + space[2][1]) / 2

    def p(along, high):
        q = [0.0, high, 0.0]
        q[a], q[b] = along, 0.7
        return tuple(q)
    return [(p(lo, y - 0.1), p(hi, y - 0.1), p(hi, y + 0.1)), (p(lo, y - 0.1), p(hi, y + 0.1), p(lo, y + 0.1))]


def main():
    bad = 0
    for name, spaces in SPACES.items():
        model = roofs.triangles(os.path.join(roofs.ROOT, "mods", "base", "models", name + ".glb"))
        if not model or not model["drawn"] or not model["solid"]:
            print("BRIDGE_CLEAR: %s could not be read, or has no solid" % name)
            bad += 1
            continue
        if "--break" in sys.argv and name == next(iter(SPACES)):
            model["drawn"] += beam(spaces[0])
        for space in spaces:
            for kind in ("drawn", "solid"):
                n, hidden, box = found(model[kind], space)
                if "--prove" in sys.argv:
                    with_, hid, _ = found(model[kind] + beam(space), space)
                    ok = with_ == n + 2 and hid == hidden + 2
                    print("BRIDGE_CLEAR: %s, a beam across the %s's space, %s: %s" % (name, space[0], kind, "found, and no corner of it is in there" if ok else "MISSED"))
                    bad += not ok
                elif n:
                    print("BRIDGE_CLEAR: %s: in the %s's space, %s: %d triangles (%d with no corner in it), x %.2f to %.2f, y %.2f to %.2f, z %.2f to %.2f" % (
                        (name, space[0], kind, n, hidden) + box[0] + box[1] + box[2]))
                    bad += 1
        if "--prove" not in sys.argv:
            print("BRIDGE_CLEAR: %s looked at: %d seen and %d solid triangles, %s" % (name, len(model["drawn"]), len(model["solid"]), " and ".join(s[0] for s in spaces)))
    print("BRIDGE_CLEAR: %s" % ("FAIL (%d)" % bad if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
