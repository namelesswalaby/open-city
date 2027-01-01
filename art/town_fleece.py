"""Design 25. fleece."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_fleece", "One fleece worker", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#d99f7d", lean=3.5,
    body=dict(wide=1.12, deep=1.08, belly=.032, belly_at=1.046, arm=1.12, leg=1.09, hip=1.085, bust=1.35, neck=1.05, slope=.245),
    face=dict(wide=1.037, jaw=.07, cheeks=1.08, flesh=1.13, nose=1.04, mouth=.89, jowl=1.07, lines=.95, eyes="green", open=.0048, brow_colour="#998a82", blush=.97),
    hair=dict(style="man", colour="#cdcbd0", light="#fffefa", soft_curls=True, curly=.016, full=1.15),
    top=dict(kind="fleece", colour="#b29bce", hem=.874, loose=.055, foot=1.408),
    low=dict(kind="plain", colour="#565870", crease=True, cut=.005),
    shoes=dict(kind="work", colour="#483a49", toe="#675368", sole="#2c2431", welt="#473542"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
