"""Design 45. orchard hand in a denim bib."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_orchard", "One orchard hand in a denim bib", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#91573b", lean=3.4,
    body=dict(span=1.075, wide=1.015, deep=1.07, belly=.043, belly_at=1.055, back=.007,
              hip=1.08, arm=1.145, leg=1.085, neck=1.1, slope=.205),
    face=dict(wide=1.04, jaw=.095, cheeks=1.035, flesh=1.065, chin=1.13, nose=1.24,
              mouth=1.08, eyes="hazel", open=.0047, blush=.88, lines=.88, jowl=.79,
              brow_colour="#675143", brow_wide=[.0065, .0062, .0028]),
    hair=dict(style="man", colour="#72665b", light="#c3b49e", grey=.82, grey_colour="#d5cfc1",
              hat="cap", hat_colour="#305c42", mesh="#a6b791", peak="#193b2c"),
    top=dict(kind="tee", colour="#9f4231", rib="#672d26", dark="#6b3026",
             hem=.846, loose=.034, apron=dict(colour="#344f69")),
    low=dict(colour="#344f69", light="#718ba3", cut=.008, hem_room=.012),
    shoes=dict(kind="lug", colour="#67472b", toe="#966943", sole="#251d17", welt="#bd8951"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
