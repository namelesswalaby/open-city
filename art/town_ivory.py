"""Design 09. ivory tee and brass glasses."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_ivory", "One woman in brass glasses", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#9d6046", lean=2,
    body=dict(span=.98, hips=1.04, wide=1.09, deep=1.08, belly=.024, belly_at=1.055,
              hip=1.1, arm=1.15, leg=1.1, bust=1.32, neck=1.06, slope=.175),
    face=dict(wide=1.04, jaw=.048, cheeks=1.09, flesh=1.14, nose=1.13, mouth=1.24,
              eyes="brown", open=.0057, blush=.96, lines=.24, earring="#dfac60",
              glasses=dict(colour="#e2b65a", round=True, wire=.0017)),
    hair=dict(style="pony", colour="#2e1d21", light="#aa5e3b", full=1.07, tie="#49a69f"),
    top=dict(kind="tee", colour="#f5eddb", rib="#dfcdae", sleeve=.16, flare=1.1,
             foot=1.38, slope=1.56, hem=.877, loose=.034),
    low=dict(colour="#243d46", light="#46616b", cut=.002),
    shoes=dict(colour="#286d69", toe="#428983", heel="#c2804b", sole="#e8d9b9", lace="#f8e9cd"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
