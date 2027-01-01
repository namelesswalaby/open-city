"""A road mender in his thirties: a work vest over a grey tee, his arms bare, work trousers, boots, a cap.

Run with:  python art/build.py town_road_worker
Put together from art/lib/oc_wardrobe.py on the first woman's kit (art/town_woman.py). Invented: he is nobody.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_road_worker", "One road mender", "man"
kit = oc_wardrobe.dress(NAME, WHO, READS,
                        skin="#a8714d", tall=1.0,
                        body=dict(span=1.06, wide=1.03, deep=1.05, arm=1.12, leg=1.04, belly=.012, neck=1.10, slope=.19),
                        face=dict(wide=1.03, jaw=.08, flesh=1.06, nose=1.10, eyes="brown", stubble=.55, lines=.25),
                        hair=dict(colour="#1b1513", hat="cap", hat_colour="#2f3d55", badge="#e0812c"),
                        top=dict(kind="tee", colour="#6f7478", sleeve=.215, flare=1.08, hem=.885, loose=.02, vest=dict(colour="#c8e03a", trim="#e8702a")),
                        low=dict(kind="plain", colour="#7a6748", cargo=True, cut=.008), shoes=dict(kind="work", colour="#8a5f38", sole="#2c241d", toe="#a67a4c"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
