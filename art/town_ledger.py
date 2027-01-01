"""Design 31. office worker in a teal tie."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_ledger", "One office worker in a teal tie", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#75432e",
    body=dict(span=1.075, wide=1.03, deep=1.045, belly=.009, hip=1.035, arm=1.13,
              leg=1.04, neck=1.07, slope=.14),
    face=dict(wide=1.015, jaw=.09, cheeks=1.02, flesh=1.04, chin=.95, nose=1.08,
              mouth=1.25, eyes="brown", open=.0056, lines=.37, blush=.85),
    hair=dict(style="man", colour="#231b18", light="#574338", curly=.004, full=1.015,
              grey=.32, grey_colour="#a99a88"),
    top=dict(kind="shirt", colour="#354d70", dark="#21354f", sleeve=.205, flare=1.11,
             tie=("#247f79", "#a6d4c1"), hem=.902, loose=.026),
    low=dict(kind="plain", colour="#273748", crease=True, cut=.002),
    shoes=dict(kind="dress", colour="#302326", toe="#543836", sole="#211b1e", welt="#563e34"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
