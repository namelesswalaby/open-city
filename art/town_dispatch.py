"""Design 41. an office dispatcher."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_dispatch", "One office dispatcher", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#bd8969", lean=2.8,
    body=dict(span=1.02, wide=.965, deep=1.015, belly=.029, belly_at=1.06,
              hip=1.02, arm=.985, leg=.98, neck=1.035, slope=.21),
    face=dict(wide=1.025, jaw=.016, cheeks=1.065, flesh=1.085, chin=.91, nose=1.16,
              mouth=1.1, eyes="blue", open=.0048, blush=.84, lines=.74, jowl=.69,
              brow_colour="#6f594a", glasses=dict(colour="#182d49", wide=.021, high=.014, wire=.0019)),
    hair=dict(style="man", colour="#766151", light="#c0ab98", full=1.08, grey=.91, grey_colour="#ded9cc"),
    top=dict(kind="shirt", colour="#a6cee1", dark="#648ba7", thread="#e2f1ed",
             hem=.906, loose=.03, tie=("#782537", "#e7b886")),
    low=dict(kind="plain", colour="#9e865d", crease=True, cut=.003, hem_room=.006),
    shoes=dict(kind="dress", colour="#543123", toe="#77503a", sole="#2c1f1c", welt="#6a432e"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
