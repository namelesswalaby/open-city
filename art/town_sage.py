"""Design 18. woman in a sage tee."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_sage", "One woman in a sage tee", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#be8059",
    body=dict(span=1.005, wide=.95, deep=.985, hip=1.005, arm=1.065, leg=.97,
              bust=.88, seat=.97, slope=.165),
    face=dict(wide=1.046, jaw=.052, cheeks=.98, flesh=.92, chin=1.17, nose=1.06,
              mouth=.92, eyes="green", open=.0052, blush=.87, lines=.29, earring="#e5b478",
              brow_colour="#47281e"),
    hair=dict(style="long", colour="#512920", light="#a34e33", full=1.16),
    top=dict(kind="tee", colour="#85966a", rib="#b7bb8d", sleeve=.104, flare=1.03,
             neck=.016, hem=.889, loose=.018),
    low=dict(colour="#292c3a", light="#515767", cut=.002, hem_room=.009),
    shoes=dict(kind="work", colour="#644431", toe="#845944", sole="#342722", welt="#ac7951"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
