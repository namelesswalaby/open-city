"""Design 37. factory assembly worker."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_assembly", "One factory assembly worker", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#e1aa82", lean=2,
    body=dict(span=1.08, wide=.99, deep=1.04, belly=.023, hip=1.055, arm=1.14,
              leg=1.06, neck=1.08, slope=.18),
    face=dict(wide=1.037, jaw=.12, cheeks=1.06, flesh=1.095, chin=1.04, nose=1.27,
              mouth=1.04, eyes="green", open=.0049, blush=.77, lines=.58, stubble=.21,
              glasses=dict(colour="#403e3a", wide=.023, high=.017, wire=.0018)),
    hair=dict(style="man", colour="#635141", light="#927a61", full=1.045, grey=.78, grey_colour="#c6bcb0"),
    top=dict(kind="shirt", colour="#728798", dark="#455768", thread="#b6c6d2",
             sleeve=.255, flare=1.12, foot=1.425, hem=.894, loose=.035),
    low=dict(kind="plain", colour="#343e4b", cut=.005, hem_room=.01),
    shoes=dict(kind="steel", colour="#513c2b", toe="#745235", sole="#201b19", welt="#a98450"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
