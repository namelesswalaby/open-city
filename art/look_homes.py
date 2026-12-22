"""Pictures of the kit's four small houses on the look test's street: today's beside the three paintings, then the far copy.

Run with:  OC_LOOK=cottage python3 art/build.py look_homes          (cottage, shotgun, cape, bungalow; all of them without OC_LOOK)
Writes art/data/<house>_painted_look.png and _far_look.png, as art/look_painted.py does for the others.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
import look_painted as P

HOMES = {      # name: (today's model, how far back it stands, the eye, what it looks at, field of view)
    "cottage": ("kit_gable_cottage", 12.0, (-8.0, 1.7, 5.0), (0.2, 3.0, -8.0), 48),
    "shotgun": ("kit_shotgun_house", 12.0, (-6.0, 1.7, 5.5), (0.2, 2.5, -7.0), 46),
    "cape": ("kit_cape_cod", 10.0, (-9.0, 1.7, 6.5), (-0.2, 3.3, -7.0), 48),
    "bungalow": ("kit_bungalow", 12.0, (-9.5, 1.7, 5.5), (0.0, 3.2, -8.0), 50),
}


def pictures(n):
    today, back, eye, at, fov = HOMES[n]
    p, near, wide = today + "_painted", (32.0, 1.7, 130.0), 9.0
    P.picture(p + "_look.png", back, [(today, "now", eye, at, fov)] + [(p + t, "painted" + t.replace("_", " "), eye, at, fov) for t in ("", "_b", "_c")])
    P.picture(p + "_far_look.png", back, [
        (today, "now 140 m", near, (0, 3, -back), wide), (p, "painted near 140 m", near, (0, 3, -back), wide),
        (p + "_far", "painted far 140 m", near, (0, 3, -back), wide), (p + "_far", "painted far 40 m", (-16.0, 1.7, 26.0), (0, 3, -back), 24)])


if __name__ == "__main__":
    want = os.environ.get("OC_LOOK", ",".join(HOMES)).split(",")
    for w in want:
        pictures(w)
    print("OC_BUILD look_homes: " + ", ".join(want))
