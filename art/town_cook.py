"""A cook of about thirty-five on his five minutes outside: a white tee under a dark green apron, black trousers, a short beard.

Run with:  python art/build.py town_cook
Put together from art/lib/oc_wardrobe.py on the first woman's kit (art/town_woman.py). Invented: he is nobody.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_cook", "One cook", "man"
kit = oc_wardrobe.dress(NAME, WHO, READS,
                        skin="#d3a17c",
                        body=dict(span=1.02, wide=1.0, belly=.010, arm=1.02),
                        face=dict(wide=1.03, nose=1.05, cheeks=1.0, flesh=1.08, eyes="brown", beard=True, beard_colour="#1f1917"),
                        hair=dict(style="man", colour="#1a1514", light="#4a403c"),
                        top=dict(kind="tee", colour="#e4e1d9", dark="#a8a49a", sleeve=.200, flare=1.12, hem=.850, loose=.02, apron=dict(colour="#274a38")),
                        low=dict(kind="plain", colour="#2b2b2e", cut=.003), shoes=dict(kind="work", colour="#1f1d1d", sole="#121111", toe="#3a3736", welt="#1f1d1d"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
