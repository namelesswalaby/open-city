"""Design 30. mail."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_mail", "One mail worker", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#a06244", lean=1,
    body=dict(wide=1.06, deep=1.035, belly=.013, arm=1.105, leg=1.12, hip=1.025, bust=1.14, slope=.19),
    face=dict(wide=1.003, jaw=.095, cheeks=1.03, flesh=1.065, nose=1.2, mouth=1.1, chin=.9, lines=.37, eyes="hazel", open=.0054, blush=.85),
    hair=dict(style="up", colour="#40251c", light="#75513a", hat="visor", hat_colour="#72b6da", peak="#72b6da", full=1.025),
    top=dict(kind="polo", colour="#3c7bb2", foot=1.389, hem=.886, sleeve=.213, flare=1.13, loose=.025, reflective="#b5c9d0"),
    low=dict(kind="plain", colour="#292e3b", cut=.002),
    shoes=dict(colour="#493b33", toe="#655241", heel="#a5653e", sole="#292320", lace="#d1bc9d"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
