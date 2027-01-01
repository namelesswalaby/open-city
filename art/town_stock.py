"""Design 35. retail stocker."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_stock", "One retail stocker", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#d09a72",
    body=dict(span=1.04, wide=.96, deep=.97, hip=.985, arm=1.03, leg=.98,
              neck=.99, slope=.155),
    face=dict(wide=1.02, jaw=-.045, cheeks=1.025, flesh=.99, chin=1.14, nose=1.06,
              mouth=.98, eyes="blue", open=.0058, blush=.89, brow_wide=[.005, .0054, .0021]),
    hair=dict(style="man", colour="#573420", light="#a4653a", full=1.19),
    top=dict(kind="polo", colour="#326b8a", dark="#1d405a", sleeve=.221, flare=1.08,
             foot=1.398, hem=.903, loose=.042),
    low=dict(kind="plain", colour="#b49b72", cargo=True, cut=.003, hem_room=.008),
    shoes=dict(colour="#373d43", toe="#52595d", heel="#93432d", sole="#d7d4c8", lace="#e2dfd6"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
