"""Design 42. home health aide in orchid scrubs."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_orchid", "One home health aide", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#935437", lean=1,
    body=dict(span=1.015, wide=.955, deep=.975, hip=1.015, arm=1.08, leg=1.02,
              bust=.93, seat=1.03, neck=.98, slope=.15),
    face=dict(wide=1.012, jaw=.019, cheeks=.965, flesh=.945, chin=1.12, nose=1.28,
              mouth=1.29, eyes="brown", open=.0059, blush=.92, lines=.21,
              brow_wide=[.0057, .0054, .0016], earring="#73c9bd"),
    hair=dict(style="up", colour="#241815", light="#6d3f29", full=1.18, curly=.0043),
    top=dict(kind="scrubs", colour="#876295", rib="#523c65", dark="#573759",
             sleeve=.239, flare=1.17, neck=.007, hem=.86, loose=.053),
    low=dict(kind="plain", colour="#26334a", light="#596882", cut=.006, hem_room=.008),
    shoes=dict(colour="#ccd8d6", toe="#f6f2de", heel="#327976", sole="#e8e7dc", lace="#fffaf1"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
