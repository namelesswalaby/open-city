"""Design 08. grocery."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_grocery", "One grocery worker", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#754832", lean=1,
    body=dict(wide=.97, deep=.96, hip=.99, arm=1.02, leg=.96, bust=.86, slope=.17),
    face=dict(wide=1.015, jaw=-.035, flesh=.97, nose=1.14, mouth=1.23, cheeks=1.04, eyes="brown", open=.0063, earring="#e7c98f"),
    hair=dict(style="pony", colour="#271917", light="#5b3a2a", tie="#c8913e"),
    top=dict(kind="polo", colour="#4b9548", foot=1.395, sleeve=.184, flare=1.15, hem=.859, loose=.045, apron=dict(colour="#bd853e")),
    low=dict(colour="#22232a", cut=-.003),
    shoes=dict(colour="#c9bfa9", heel="#554839", toe="#e1d7c4", sole="#f2e9db", lace="#f4ece1"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
