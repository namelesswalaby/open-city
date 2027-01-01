"""Design 17. mechanic."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_mechanic", "One mechanic worker", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#d79e76", lean=1,
    body=dict(wide=.99, deep=1.13, belly=.041, belly_at=1.055, back=.008, arm=1.22, leg=1.12, hip=1.11, neck=1.14, slope=.15),
    face=dict(wide=1.042, jaw=.12, cheeks=1.09, flesh=1.15, nose=1.23, mouth=1.05, jowl=.58, eyes="blue", lines=.32, stubble=.42, blush=.77),
    hair=dict(style="man", colour="#753c22", light="#b06e42", curly=.008, full=1.04),
    top=dict(kind="coverall", colour="#304562", foot=1.367, hem=.906, loose=.045),
    low=dict(kind="coverall", colour="#304562", cut=.006, cargo=True),
    shoes=dict(kind="lug", colour="#65412a", toe="#906449", sole="#29201c", welt="#b7834f"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
