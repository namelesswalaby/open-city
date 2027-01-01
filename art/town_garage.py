"""Design 39. a mechanic in coveralls."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_garage", "One garage mechanic", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#c7805a", lean=2,
    body=dict(span=1.085, wide=1.015, deep=1.06, belly=.019, hip=1.04,
              arm=1.17, leg=1.095, neck=1.115, slope=.135),
    face=dict(wide=1.018, jaw=.135, cheeks=1.015, flesh=1.035, chin=1.18, nose=1.3,
              mouth=.91, eyes="hazel", open=.0051, blush=.92, lines=.48,
              brow_wide=[.007, .0068, .0027], stubble=.24, stubble_colour="#4b2c23"),
    hair=dict(style="man", colour="#45271d", light="#815537", full=1.025, curly=.0046),
    top=dict(kind="coverall", colour="#23324a", dark="#131d30", thread="#798b9d",
             sleeve=.284, flare=1.19, hem=.918, loose=.038),
    low=dict(kind="coverall", colour="#23324a", cut=.005, hem_room=.012),
    shoes=dict(kind="steel", colour="#34251e", toe="#694532", sole="#191615", welt="#ba8653"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
