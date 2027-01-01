"""Design 05. bank."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_bank", "One bank worker", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#b67c58", lean=1,
    body=dict(wide=1.015, deep=.99, belly=.016, arm=.98, leg=.97, hip=1.01, slope=.185),
    face=dict(wide=.99, jaw=.04, flesh=1.03, nose=1.16, mouth=.95, cheeks=.99, lines=.55, eyes="hazel", glasses=dict(colour="#4b3932", round=True)),
    hair=dict(style="thin", colour="#4a352a", light="#887767", grey=.65),
    top=dict(kind="shirt", colour="#f5f3ec", sleeve=.233, flare=1.09, hem=.895, tie=("#475e78", "#d5dbe0")),
    low=dict(kind="plain", colour="#72747a", crease=True, cut=.004),
    shoes=dict(kind="work", colour="#3b2721", toe="#594035", sole="#1f1716", welt="#4b3427"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
