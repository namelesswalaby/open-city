"""Design 43. a truck driver."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_freight", "One truck driver", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#945c40", lean=1.7,
    body=dict(span=1.055, wide=.985, deep=1.04, belly=.013, hip=1.045,
              arm=1.08, leg=1.045, neck=1.05, slope=.165),
    face=dict(wide=1.038, jaw=.067, cheeks=.985, flesh=.97, chin=1.05, nose=1.09,
              mouth=1.22, eyes="green", open=.0057, blush=.87, lines=.27,
              brow_wide=[.0057, .0063, .0021]),
    hair=dict(style="man", colour="#352219", light="#6a4934", hat="cap",
              hat_colour="#243449", mesh="#d4c9ac", peak="#15283c"),
    top=dict(kind="utility", colour="#46523a", dark="#283426", thread="#a3a47a",
             button="#c4a46c", rib="#35402e", hem=.899, loose=.048),
    low=dict(colour="#394c65", light="#6f89a5", cut=.006, hem_room=.01),
    shoes=dict(kind="lug", colour="#593e2a", toe="#825b3c", sole="#201d17", welt="#a1754c"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
