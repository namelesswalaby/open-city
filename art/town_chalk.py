"""Design 44. teacher in a striped crewneck."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_chalk", "One teacher in a striped crewneck", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#edb99d", lean=1.8,
    body=dict(span=.946, wide=1.025, deep=1.015, belly=.01, hip=1.045,
              arm=1.04, leg=.98, bust=1.06, seat=1.02, slope=.21),
    face=dict(wide=1.029, jaw=-.022, cheeks=1.015, flesh=1.015, chin=1.04, nose=1.11,
              mouth=.98, eyes="green", open=.0056, blush=1.08, lines=.46,
              brow_colour="#69452b", glasses=dict(colour="#173748", round=True, high=.016, wire=.0017)),
    hair=dict(style="bob", colour="#744523", light="#d59c5a", full=1.095),
    top=dict(kind="tee", colour="#bd7433", stripe="#dfaa64", rib="#f2dfbd",
             dark="#8a4a24", neck=-.004, hem=.872, loose=.058),
    low=dict(kind="plain", colour="#293c4b", light="#566d7a", crease=True, cut=.009, hem_room=.009),
    shoes=dict(kind="dress", colour="#48291f", toe="#744530", sole="#231918", welt="#966142"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
