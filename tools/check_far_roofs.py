#!/usr/bin/env python3
"""A shop's far copy has its roof where the near one has it: from the air, nothing steps as the two change over
(mods/base/painted.json's "far" "at").

Reads the .glb files: no game, no Blender. Every painted shop front and strip-mall unit that has a _far beside it: the roof of
each is the highest flat level over LOW that covers more than half as much as the widest one; the two must be within NEAR.

    python3 tools/check_far_roofs.py               ends FAR_ROOFS: PASS or FAIL
    python3 tools/check_far_roofs.py --break=high  a made fault, must FAIL: the first pair's far roof 6 cm up
"""
import glob
import os
import sys

from check_roof_solids import ROOT, triangles

sys.dont_write_bytecode = True
NEAR, LOW = 0.05, 3.0
MODELS = os.path.join(ROOT, "mods", "base", "models")


def roof(tris):
    sums = {}
    for a, b, c in tris:
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        size = (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** 0.5
        if size > 1e-9 and n[1] > 0.999 * size and min(a[1], b[1], c[1]) > LOW:
            sums[round(a[1], 2)] = sums.get(round(a[1], 2), 0.0) + size / 2
    big = max(sums.values(), default=0.0)
    return max((y for y, area in sums.items() if area > 0.5 * big), default=None)


def main(argv):
    broke = "--break=high" in argv
    names = sorted(os.path.basename(p)[:-len("_far.glb")] for f in ("kit_shopfront_*", "kit_strip_mall_*")
                   for p in glob.glob(os.path.join(MODELS, f + "_far.glb")))
    bad, asked = 0, 0
    for name in names:
        if not os.path.exists(os.path.join(MODELS, name + ".glb")):
            continue
        near, far = (triangles(os.path.join(MODELS, name + end + ".glb")) for end in ("", "_far"))
        near, far = (roof(t["drawn"]) if t else None for t in (near, far))
        if broke and asked == 0 and far is not None:
            far += 0.06
        asked += 1
        if near is None or far is None or abs(far - near) > NEAR:
            bad += 1
            print("FAR_ROOFS off: %s: near %s, far %s" % (name, near, "%.2f" % far if far is not None else None))
    print("FAR_ROOFS: %s (%d pairs, %d off by more than %.2f m)" % ("PASS" if asked and not bad else "FAIL", asked, bad, NEAR))
    return 0 if asked and not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
