"""Design 32. woman in a tracksuit."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_track", "One woman in a tracksuit", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#e5b397", lean=2.5,
    body=dict(wide=.955, deep=.94, belly=.014, hip=.975, arm=1.05, leg=.93,
              bust=.83, neck=.96, slope=.225),
    face=dict(wide=1.012, jaw=-.018, cheeks=.986, flesh=.985, nose=1.08, mouth=.96,
              eyes="blue", lines=.74, jowl=.59, open=.0051, blush=.98, brow_colour="#867b74"),
    hair=dict(style="up", colour="#999492", light="#c1bcb7", silver=True, full=1.07,
              hat="visor", hat_colour="#fffdf6", peak="#fffdf6"),
    top=dict(kind="track", colour="#818bd4", rib="#646eb5", thread="#d4e9e6",
             hem=.89, loose=.032),
    low=dict(kind="track", colour="#747fca", cut=.004, hem_room=.007),
    shoes=dict(colour="#d5dfdf", heel="#5a9899", toe="#f5f4ec", sole="#faf8f4", lace="#ffffff"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
