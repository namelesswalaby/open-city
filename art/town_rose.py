"""Design 10. young woman in a grey tee."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_rose", "One young woman in a grey tee", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#d99875",
    body=dict(span=.96, wide=.98, deep=1.005, hip=1.035, arm=.98, leg=1.015,
              bust=1.04, seat=1.08, slope=.18),
    face=dict(wide=1.032, jaw=-.08, cheeks=1.045, flesh=1.07, chin=.93, nose=.88,
              mouth=1.02, eyes="hazel", open=.0067, blush=1.22, brow_colour="#79523c",
              lips=("#934450", "#bc6470", "#ed9c9f")),
    hair=dict(style="bob", colour="#ca985c", light="#f6acb4", full=1.055),
    top=dict(kind="tee", colour="#929a9f", rib="#bc536e", sleeve=.168, flare=1.09,
             neck=.004, hem=.912, loose=.026),
    low=dict(colour="#587896", light="#99b3c6", cut=-.006, hem_room=.008),
    shoes=dict(colour="#3e3e4a", toe="#555461", heel="#c2536c", sole="#eae0d3", lace="#f4cbce"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
