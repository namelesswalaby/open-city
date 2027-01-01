"""Design 07. woman in a utility jacket."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_utility", "One woman in a utility jacket", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#694033",
    body=dict(wide=1.025, deep=1.015, hip=1.055, arm=1.03, leg=1.045,
              bust=1.18, seat=1.05, slope=.185),
    face=dict(wide=1.025, jaw=.035, cheeks=1.07, flesh=1.085, nose=1.19, mouth=1.28,
              chin=1.04, eyes="brown", open=.0058, blush=1.03, earring="#c98c61"),
    hair=dict(style="up", colour="#17151a", light="#413338", loose_knot=True, curly=.006),
    top=dict(kind="utility", colour="#727944", button="#b8995b", thread="#a2a667",
             hem=.875, loose=.042),
    low=dict(kind="cuffed", colour="#416582", light="#a5b6bd", cut=-.004, hem_room=.007),
    shoes=dict(kind="work", colour="#903c2c", toe="#ab5b41", sole="#3b2922", welt="#c18e61"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
