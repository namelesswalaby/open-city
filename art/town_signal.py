"""Design 38. road crew worker."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_signal", "One road crew worker", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#8b5238",
    body=dict(span=1.09, wide=1.03, deep=1.065, belly=.011, hip=1.04, arm=1.19,
              leg=1.09, neck=1.13, slope=.14),
    face=dict(wide=1.045, jaw=.085, cheeks=.96, flesh=.96, chin=.99, nose=1.14,
              mouth=1.34, eyes="brown", open=.0055, blush=.82, lines=.22),
    hair=dict(style="man", colour="#211713", light="#554032", curly=.0035, hat="cap",
              hat_colour="#f2c431", mesh="#97672a", peak="#d99d1e"),
    top=dict(kind="tee", colour="#555c62", sleeve=.187, flare=1.06, hem=.878, loose=.028,
             vest=dict(colour="#c6dc34", trim="#f37a32")),
    low=dict(colour="#3d5674", light="#708aa3", cut=.004, hem_room=.011),
    shoes=dict(kind="lug", colour="#805832", toe="#a47a49", sole="#27211e", welt="#bd965f"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
