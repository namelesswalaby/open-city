"""Design 40. office worker in a zipped cardigan."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_clover", "One office worker in a cardigan", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#e3ac8c", lean=3,
    body=dict(span=.952, hips=1.025, wide=1.075, deep=1.06, belly=.079, belly_at=1.06,
              back=.01, hip=1.12, arm=1.095, leg=1.08, bust=1.24, neck=1.055, slope=.235),
    face=dict(wide=1.055, jaw=.025, cheeks=1.085, flesh=1.145, chin=.87, nose=1.19,
              mouth=.93, eyes="blue", open=.0049, blush=1.04, lines=.83, jowl=.92,
              brow_colour="#795446", earring="#e5bf78", lips=("#914349", "#b05c5f", "#d58980")),
    hair=dict(style="pony", colour="#703d2b", light="#ac7052", grey=.87,
              grey_colour="#e2d0c0", full=1.045, tie="#3e3246"),
    top=dict(kind="zip", colour="#805763", dark="#533743", open=(1.235, .38, .064),
             under="#f1e3c6", check=("#d39c83", "#794950"), under_foot=1.51, hem=.865, loose=.046),
    low=dict(kind="plain", colour="#3d3b4a", light="#716b78", crease=True, cut=.002, hem_room=.007),
    shoes=dict(kind="dress", colour="#613e30", toe="#855943", sole="#352421", welt="#936846"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
