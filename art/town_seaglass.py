"""Design 20. a striped summer shirt."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_seaglass", "One woman in a striped shirt", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#b77754",
    body=dict(span=.99, wide=.935, deep=.95, hip=1.01, arm=.95, leg=.99,
              bust=.78, seat=1.05, neck=.95, slope=.205),
    face=dict(wide=1.009, jaw=-.072, cheeks=.965, flesh=.94, chin=1.19, nose=1.12,
              mouth=1.19, eyes="brown", open=.0064, shut=.0038, blush=1.05, lash=1.05,
              brow_wide=[.0046, .0051, .0018], lips=("#743235", "#a44946", "#d77c69")),
    hair=dict(style="long", colour="#1d171e", light="#53414e", full=1.025),
    top=dict(kind="tee", colour="#236e72", stripe="#f2e8c9", rib="#193e49",
             sleeve=.113, flare=1.04, neck=.021, hem=.921, loose=.015),
    low=dict(colour="#395579", light="#6d8caf", cut=.007, hem_room=.009),
    shoes=dict(colour="#de8045", toe="#f49b5a", heel="#964231", sole="#f3e2c8", lace="#fbecd8"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
