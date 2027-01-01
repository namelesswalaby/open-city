"""Design 01. college student."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_college", "One college student", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#c68560",
    body=dict(wide=.94, deep=.91, hip=.95, arm=1.05, leg=.985, bust=.92, slope=.215),
    face=dict(wide=.955, jaw=-.06, cheeks=1.02, flesh=1.04, nose=.91, mouth=1.06,
              eyes="brown", open=.0065, blush=1.12, glasses=dict(colour="#ad8655", round=True, wire=.00085)),
    hair=dict(style="long", colour="#332224", light="#735042", full=1.09),
    top=dict(kind="college", colour="#a7a6a4", rib="#878584", letter="#773541",
             thread="#e6d5bc", loose=.13, hem=.846, laid=.018),
    low=dict(kind="plain", colour="#453044", cut=-.013, hem_room=.017, light="#533e51"),
    shoes=dict(colour="#8e374d", toe="#ac5764", heel="#c37b70", sole="#ededdf", lace="#f9e5dd"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
