"""Design 19. a sun visor and wide trousers."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_marigold", "One woman in a sun visor", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#eab28e", lean=3.2,
    body=dict(span=.965, hips=1.07, wide=1.105, deep=1.105, belly=.054, belly_at=1.055,
              back=.009, hip=1.13, arm=1.12, leg=1.11, bust=1.37, seat=1.16, neck=1.09, slope=.218),
    face=dict(wide=1.055, jaw=.031, cheeks=1.095, flesh=1.13, chin=.91, nose=1.03,
              mouth=.94, eyes="blue", open=.0051, blush=1.09, lines=.82, jowl=.76,
              brow_colour="#846044", earring="#d75e43", glasses=dict(colour="#1e3947", round=True, wire=.0019)),
    hair=dict(style="up", colour="#ad8155", light="#f5daa3", grey=.54, grey_colour="#e4d8bc",
              full=1.09, hat="visor", hat_colour="#f0b245", peak="#dc8431"),
    top=dict(kind="tee", colour="#24212a", rib="#403342", sleeve=.221, flare=1.16,
             neck=.012, hem=.866, loose=.033),
    low=dict(kind="plain", colour="#a64550", light="#ef936b", cut=.016, hem_room=.013),
    shoes=dict(colour="#e4c59a", toe="#f5e2c6", heel="#9e4938", sole="#f7ecd8", lace="#ffefd7"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
