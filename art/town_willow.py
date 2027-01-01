"""Design 26. older woman in a windbreaker."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_willow", "One older woman in a windbreaker", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#844c39", lean=5,
    body=dict(span=.99, hips=1.06, wide=1.115, deep=1.08, belly=.055, belly_at=1.06, back=.011,
              hip=1.12, arm=1.105, leg=1.07, bust=1.28, neck=1.07, slope=.25),
    face=dict(wide=1.07, jaw=.077, cheeks=1.11, flesh=1.15, chin=.86, nose=1.17,
              mouth=1.07, eyes="brown", open=.0045, blush=.92, lines=1.0, jowl=1.16,
              brow_colour="#92827b", glasses=dict(colour="#593638", high=.012, wire=.0016)),
    hair=dict(style="up", colour="#9b938e", light="#e5ddd3", silver=True, loose_knot=True, full=1.085),
    top=dict(kind="track", colour="#819377", rib="#536d56", thread="#c3cbb0",
             hem=.857, loose=.055),
    low=dict(kind="plain", colour="#283957", light="#465473", crease=True, cut=.005, hem_room=.008),
    shoes=dict(kind="work", colour="#3c2a25", toe="#5b4336", sole="#211919", welt="#866650"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
