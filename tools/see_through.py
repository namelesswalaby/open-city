"""Is every wall a player meets inside a painted building drawn from where they stand?

A painted wall is drawn from one side only, so a room needs its own faces: without one you look out through a wall that stops
you. For each model named (default: Oxgate's painted buildings with big rooms) this puts an eye 1.6 m over every floor inside,
on a grid, and looks all round in three rings. It is a fault when the building's solid shape is met and the nearest face that is
drawn from that side is more than NEAR m behind it, or there is none. A spot is inside when a floor is drawn under the eye and a
ceiling over it, and it is not within a solid thing. Fewer than LEAST looks on one plane are let go (the slit at a corner).

It also goes through the openings in WAYS, at 1 m up: neither the solid shape nor the drawing may stand in one (the dealer's back
door was solid with parts racks, the mall's north docks were drawn 4.4 m from the hole). And where one picture is spread over
several walls (PICTURES), every piece must take its part from the same place, or the picture breaks at the corner.

    python tools/see_through.py [model ...]      one line a model, then SEE_THROUGH: PASS or FAIL
    python tools/see_through.py --break=wall     the tractor dealer with its showroom's east lining taken out: must FAIL
    python tools/see_through.py --break=rack     ...with its parts racks across the back door again: must FAIL
    python tools/see_through.py --break=picture  the movie palace with its front wall's picture 7.96 m along: must FAIL
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from drawn_steps import MODELS, triangles
from model_holes import accessor, mesh_nodes, read_glb

DEFAULT = ["oxgate_implement_dealer_painted", "oxgate_mall_painted", "oxgate_movie_palace_painted",
           "oxgate_row_five_painted", "oxgate_student_union_painted", "oxgate_mill_flats_painted",
           "oxgate_roller_rink_painted", "oxgate_lumber_yard_painted"]
EYE, NEAR, LEAST, TURNS = 1.6, 0.45, 12, 48         # m, m, looks (or one in 5000 in a big building), directions

WAYS = {"oxgate_implement_dealer_painted": [((-12, -12), (-12, -7), .4)],         # from, to, half the room wanted
        "oxgate_mall_painted": [((x - 2.2, 57 * s), (x - 2.2, 49 * s), 1.9) for x in (-56, 56) for s in (-1, 1)]}
PICTURES = {"oxgate_movie_palace_painted": [(13.22, 17.06)]}                     # the planes, across z, one picture is on (seen from the north)


def shoot(tri, o, d):
    """For every ray: how far the first face that looks at it is (inf: none), and which face."""
    n = max(1, len(o) // 4000)
    if n == 1:
        return _shoot(tri, o, d)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        got = list(pool.map(_shoot, [tri] * n, np.array_split(o, n), np.array_split(d, n)))
    return tuple(np.concatenate(g) for g in zip(*got))


def _shoot(tri, o, d, batch=200000):
    a, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    n = np.cross(e1, e2)
    far = np.full(len(o), np.inf)
    which = np.zeros(len(o), int)
    step = max(1, batch // max(1, len(tri)))
    for i in range(0, len(o), step):
        O, D = o[i:i + step, None], d[i:i + step, None]
        det = -(D * n).sum(-1)
        with np.errstate(all="ignore"):
            ao = O - a
            t = (ao * n).sum(-1) / det
            dao = np.cross(ao, np.broadcast_to(D, ao.shape))
            u, v = (e2 * dao).sum(-1) / det, -(e1 * dao).sum(-1) / det
            hit = (det > 1e-9) & (t > 1e-3) & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        t = np.where(hit, t, np.inf)
        k = np.argmin(t, 1)
        r = np.arange(len(k))
        far[i:i + step] = t[r, k]
        which[i:i + step] = k
    return far, which


def rooms(drawn, solid, grid):
    lo, hi = drawn.reshape(-1, 3).min(0), drawn.reshape(-1, 3).max(0)
    x, z = np.meshgrid(np.arange(lo[0] + grid / 2, hi[0], grid), np.arange(lo[2] + grid / 2, hi[2], grid))
    o = np.stack([x.ravel(), np.full(x.size, EYE + .1), z.ravel()], 1)
    flat = lambda tri: np.abs(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 1]) > 1e-6
    whole = solid
    drawn, solid = drawn[flat(drawn)], solid[flat(solid)]
    down, up = np.tile([0., -1, 0], (len(o), 1)), np.tile([0., 1, 0], (len(o), 1))
    floor, ceiling = shoot(drawn, o, down)[0], shoot(drawn, o, up)[0]
    top = o + np.where(np.isfinite(ceiling), ceiling - .05, 0)[:, None] * [0, 1, 0]
    held = shoot(solid, top, down)[0]                         # (from under the ceiling: the top of a counter or a rack is no place to stand)
    o = o[(floor < EYE + .4) & (floor > EYE - .6) & np.isfinite(ceiling) & (held > floor + ceiling - .6)]
    back = []                                                 # (nor is the middle of a wall: the backs of its faces are the nearest both ways)
    for way in ([1., 0, .01], [-1., 0, .01], [.01, 0, 1.], [.01, 0, -1.]):
        d = np.tile(way, (len(o), 1))
        back.append(shoot(whole[:, ::-1], o, d)[0] < shoot(whole, o, d)[0])
    return o[~(back[0] & back[1] | back[2] & back[3])]


def pictures(name, broke=""):
    """Where a picture's pieces do not take their part from one place: across it, how far along the picture is x = 0?"""
    faults = []
    for planes in PICTURES.get(name, []):
        doc, data = read_glb(os.path.join(MODELS, name + ".glb"))
        starts = {}
        for mesh in [n["mesh"] for n in doc["nodes"] if "mesh" in n and "colonly" not in n.get("name", "")]:
            for p in doc["meshes"][mesh]["primitives"]:
                v, uv = np.array(accessor(doc, data, p["attributes"]["POSITION"])), np.array(accessor(doc, data, p["attributes"]["TEXCOORD_0"]))
                for k in np.array(accessor(doc, data, p["indices"])).reshape(-1, 3):
                    q, w = v[k], uv[k]
                    n = np.cross(q[1] - q[0], q[2] - q[0])
                    if n[2] < -1e-4 and np.ptp(q[:, 2]) < 1e-3 and min(abs(q[0, 2] - z) for z in planes) < .01 and np.ptp(q[:, 0]) > .3:
                        m, c = np.polyfit(q[:, 0], w[:, 0], 1)
                        c += 7.96 * m if broke == "picture" and abs(q[0, 2] - planes[0]) < .01 else 0
                        starts.setdefault(round(float(q[0, 2]), 2), []).append((c / m, 1 / m))
        at = [s[0] for v in starts.values() for s in v]
        if len(starts) < len(planes) or np.ptp(at) > .1:
            faults.append("the picture on z = %s starts up to %.2f m apart" % (", ".join("%.2f" % z for z in planes), np.ptp(at) if at else 0))
    return faults


def check(name, broke=""):
    drawn, solid = triangles(name)
    if broke == "wall":                                     # (the lining: the face looking west, by the east wall, in the showroom)
        n = np.cross(drawn[:, 1] - drawn[:, 0], drawn[:, 2] - drawn[:, 0])
        mid = drawn.mean(1)
        drawn = drawn[~((n[:, 0] < -1e-3) & (abs(mid[:, 0] - 14.66) < .2) & (mid[:, 2] > -2))]
    if broke == "rack":
        x0, x1, y0, y1, z = -13.0, 3.0, .1, 2.5, -9.65
        solid = np.concatenate([solid, [[[x0, y0, z], [x1, y1, z], [x1, y0, z]], [[x0, y0, z], [x0, y1, z], [x1, y1, z]]]])
    wide = np.ptp(drawn.reshape(-1, 3), axis=0)
    eyes = rooms(drawn, solid, max(1.0, min(4.0, (wide[0] * wide[2]) ** .5 / 24)))
    if not len(eyes):
        return ["no room found"], 0
    a = np.linspace(0, 2 * np.pi, TURNS, endpoint=False) + .03
    d = np.array([[np.cos(q) * np.cos(w), np.sin(w), np.sin(q) * np.cos(w)] for q in a for w in (-.15, 0.02, .25)])
    o, d = np.repeat(eyes, len(d), 0), np.tile(d, (len(eyes), 1))
    (t, _), (s, face) = shoot(drawn, o, d), shoot(solid, o, d)
    faults = pictures(name, broke)
    for (x0, z0), (x1, z1), half in WAYS.get(name, []):
        a, b = np.array([x0, 1., z0]), np.array([x1, 1., z1])
        on = (b - a) / np.linalg.norm(b - a)
        side = np.cross(on, [0, 1, 0]) * half
        for what, tri in (("solid", solid), ("drawn", drawn)):
            met = shoot(tri, np.array([a - side, a, a + side]), np.tile(on, (3, 1)))[0]
            if met.min() < np.linalg.norm(b - a):
                faults.append("the way in from %.1f, %.1f: something %s stands in it, %.1f m along" % (x0, z0, what, met.min()))
    n = np.cross(solid[:, 1] - solid[:, 0], solid[:, 2] - solid[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    s = np.where(np.isfinite(s), s, 1e9)
    behind = np.where(s < 1e9, (t - s) * np.abs((d * n[face]).sum(1)), 0)      # m, straight into the wall
    which = np.nonzero(behind > NEAR)[0]
    planes = {}
    for r in which:
        p, a = o[r] + d[r] * s[r], int(np.argmax(np.abs(n[face[r]])))             # where, the way the wall looks, and the plane it lies in
        planes.setdefault(("xyz"[a], round(float(p[a]), 1)), []).append((*p, behind[r], *o[r]))
    for (a, at), ps in sorted(planes.items(), key=lambda q: -len(q[1])):
        if len(ps) >= max(LEAST, len(o) / 5000):
            lo, hi, far = np.min(ps, 0), np.max(ps, 0), np.median([p[3] for p in ps])
            faults.append("%s = %.1f, from %.1f, %.1f, %.1f to %.1f, %.1f, %.1f, seen from %.1f, %.1f: %s (%d looks)" % (
                a, at, *lo[:3], *hi[:3], ps[0][4], ps[0][6], "the nearest thing drawn is %.1f m behind it" % far if np.isfinite(far) else "nothing is drawn", len(ps)))
    return faults, len(eyes)


def main():
    broke = next((a.split("=")[1] for a in sys.argv if a.startswith("--break=")), "")
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or ({"picture": DEFAULT[2:]}.get(broke, DEFAULT[:1]) if broke else DEFAULT)
    bad = 0
    for n in names:
        faults, eyes = check(n, broke)
        bad += bool(faults)
        print("  %s: looked from %d places, %s" % (n, eyes, "nothing wrong" if not faults else "%d faults: %s" % (len(faults), "".join("\n    " + q for q in faults[:30]))))
    print("SEE_THROUGH: %s" % ("PASS (%d models)" % len(names) if not bad else "FAIL (%d of %d models)" % (bad, len(names))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
