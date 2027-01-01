"""Design 28. man in a canvas jacket."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_canvas", "One man in a canvas jacket", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#805237",
    body=dict(wide=1.030, deep=1.085, belly=.021, hip=1.075, arm=1.18, leg=1.115,
              back=.005, neck=1.12, slope=.135),
    face=dict(wide=1.051, jaw=.105, cheeks=1.035, flesh=1.02, nose=1.15, mouth=1.22,
              chin=1.12, eyes="brown", open=.0053, lines=.39, stubble=.33, blush=.74),
    hair=dict(style="man", colour="#231c1b", light="#4a3932", hat="cap",
              hat_colour="#bd6732", mesh="#eed3ad", peak="#b75c2c"),
    top=dict(kind="canvas", colour="#a0814a", dark="#73593c", thread="#d5ba83",
             under="#85868a", open=(.61, .19, .068), button="#44372b", hem=.9, loose=.036),
    low=dict(kind="plain", colour="#3c453c", cut=.002, hem_room=.007),
    shoes=dict(kind="steel", colour="#42342b", toe="#554032", sole="#211e1a", welt="#967655"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
