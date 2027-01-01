"""Design 04. black tee and honey-blonde hair."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_honey", "One woman in a black tee", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#d79b72",
    body=dict(span=.95, wide=.96, deep=.98, hip=1.04, arm=1.02, leg=1.03,
              bust=1.21, seat=1.06, slope=.19),
    face=dict(wide=1.015, jaw=-.045, cheeks=1.01, flesh=.98, chin=1.08, nose=.94,
              mouth=1.13, eyes="blue", open=.0061, blush=1.17, earring="#e4ad52"),
    hair=dict(style="long", colour="#b17b42", light="#f1cf85", full=1.04),
    top=dict(kind="tee", colour="#28252c", rib="#39333b", sleeve=.136, flare=1.06,
             foot=1.344, slope=1.28, hem=.895, loose=.012),
    low=dict(colour="#426b8d", light="#81a3bb", cut=-.003, hem_room=.008),
    shoes=dict(colour="#b96043", toe="#d17c57", heel="#6d3934", sole="#f1dbb4", lace="#fff0d6"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
