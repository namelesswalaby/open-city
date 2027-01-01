"""Design 13. young man in flannel."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_flannel", "One young man in flannel", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#9b6449",
    body=dict(wide=.94, deep=.93, hip=.95, arm=.96, leg=.94, neck=.96, slope=.155),
    face=dict(wide=.985, jaw=.012, cheeks=1.025, flesh=.95, chin=1.08, nose=.96,
              mouth=1.16, eyes="hazel", open=.0062, blush=.83),
    hair=dict(style="man", colour="#261a20", light="#59403c", curly=.009, full=1.13),
    top=dict(kind="flannel", colour="#ab4938", plaid=("#273d46", "#f3bf84"),
             under="#f5dca8", open=(.62, .24, .061), button="#e7c9a1", hem=.865, loose=.043),
    low=dict(colour="#263c51", cut=-.004, hem_room=.009, light="#536c80"),
    shoes=dict(colour="#b45e3b", toe="#cb7853", heel="#693e37", sole="#e4cbaa", lace="#f3dfc0"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
