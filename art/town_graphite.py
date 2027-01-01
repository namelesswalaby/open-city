"""Design 21. young woman in dark frames."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_graphite", "One young woman in dark frames", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#bb7959",
    body=dict(span=.975, wide=.985, deep=.98, hip=1.075, arm=.97, leg=1.06,
              bust=1.09, seat=1.12, slope=.19),
    face=dict(wide=1.018, jaw=-.085, cheeks=1.09, flesh=1.055, chin=.89, nose=.92,
              mouth=1.17, eyes="hazel", open=.0066, blush=1.15, lash=.86,
              glasses=dict(colour="#24203b", wide=.022, high=.016, wire=.0021)),
    hair=dict(style="long", colour="#211820", light="#704455", full=1.135),
    top=dict(kind="tee", colour="#adb3b9", rib="#504659", sleeve=.148, flare=1.08,
             neck=.009, hem=.931, loose=.021),
    low=dict(kind="cuffed", colour="#383542", light="#847b86", cut=-.007, hem_room=.006),
    shoes=dict(colour="#773343", toe="#a34c57", heel="#38243a", sole="#e0d6c4", lace="#e6c5b7"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
