"""Main Street's brick Victorian and foursquare, old beside new, in the look test's street and light (art/look_painted.py).

Run with:  python3 art/build.py look_main_homes          every picture
           OC_LOOK=brick,brick_far python3 art/build.py look_main_homes
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bpy
import look_painted as P
import look_test as L

L.FONT.update({"s": "00000 00000 01111 10000 01110 00001 11110", "u": "00000 00000 10001 10001 10001 10011 01101", "h": "10000 10000 10110 11001 10001 10001 10001",
               "g": "00000 00000 01111 10001 01111 00001 01110", "l": "01100 00100 00100 00100 00100 00100 01110", "y": "00000 00000 10001 10001 01111 00001 01110"})
B, F = "kit_victorian_brick", "kit_foursquare"


def near(n, back, title):
    return (n + "_painted_look.png", back, [
        (n, "now", (-9.5, 1.7, 14.5), (0.0, 5.0, -7.0), 42),
        (n + "_painted", "painted " + title[0], (-9.5, 1.7, 14.5), (0.0, 5.0, -7.0), 42),
        (n + "_painted_b", "painted b " + title[1], (9.0, 1.7, 14.5), (0.0, 5.0, -7.0), 42),
        (n + "_painted_c", "painted c " + title[2], (-7.5, 1.7, 13.5), (0.2, 4.7, -7.0), 42)])


def far(n, back):
    return (n + "_painted_far_look.png", back, [
        (n, "now 140 m", (60.0, 1.7, 118.0), (0, 6, -8), 8.5),
        (n + "_painted", "painted near 140 m", (60.0, 1.7, 118.0), (0, 6, -8), 8.5),
        (n + "_painted_far", "painted far 140 m", (60.0, 1.7, 118.0), (0, 6, -8), 8.5),
        (n + "_painted_b_far", "painted b far 40 m", (-22.0, 1.7, 22.0), (0, 5.6, -8), 27)])


SETS = {"brick": near(B, 9.4, ("dentist", "students", "widow")), "brick_far": far(B, 9.4),
        "foursquare": near(F, 8.6, ("piano", "mender", "new baby")), "foursquare_far": far(F, 8.6)}
_load = L.load


def load(name, at):
    """Every painted copy, not only the first, drawn with its baked shade."""
    had = set(bpy.data.materials)
    new = _load(name, at)
    for m in bpy.data.materials:
        if m not in had and "_painted" in name and not name.endswith("_painted") and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b and b.inputs["Base Color"].links:
                L.shade_in(m)
    return new


L.load = load

if __name__ == "__main__":
    want = os.environ.get("OC_LOOK", ",".join(SETS)).split(",")
    for w in want:
        P.picture(*SETS[w])
    print("OC_BUILD look_main_homes: " + ", ".join(want))
