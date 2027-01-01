"""Design 22. sport."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_sport", "One sport worker", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#603d2c", lean=1,
    body=dict(wide=.89, deep=.91, arm=.91, leg=.91, hip=.96, neck=.94, slope=.21),
    face=dict(wide=.96, jaw=-.065, cheeks=.94, flesh=.91, chin=1.16, nose=.93, mouth=1.31, eyes="brown", open=.0057, blush=.72),
    hair=dict(style="man", colour="#161415", light="#3a3031", curly=.012, full=1.09),
    top=dict(kind="blazer", colour="#37373b", open=(1.185, .42, .068), under="#719fc9", under_shirt=True, under_foot=1.368, hem=.855, loose=.035, button="#191b20"),
    low=dict(kind="plain", colour="#b29c7e", crease=True, cut=.003, hem_room=.010),
    shoes=dict(kind="dress", colour="#30272c", sole="#191820", toe="#493b42", welt="#2b2423"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
