"""A boy of seventeen from the high school: the school's maroon hoodie, loose jeans, curls, trainers.

Run with:  python art/build.py town_student
Put together from art/lib/oc_wardrobe.py on the first woman's kit (art/town_woman.py). Invented: he is nobody.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_student", "One student", "man"
kit = oc_wardrobe.dress(NAME, WHO, READS,
                        skin="#b98562",
                        body=dict(span=.99, wide=.90, deep=.88, arm=.90, leg=.90, hip=.92, neck=.90),
                        face=dict(wide=.97, jaw=-.03, cheeks=.97, flesh=.90, nose=1.0, mouth=1.1, eyes="brown", open=.0056, brow_wide=[.0054, .0052, .0018]),
                        hair=dict(style="man", colour="#241812", light="#5a3d2a", curly=.014, full=1.16),
                        top=dict(kind="hoodie", colour="#6e1f2c", hem=.875, loose=.08, letter=("#e3c368", "#f2ead6")),
                        low=dict(colour="#4c6486", cut=.010), shoes=dict(colour="#23252a", sole="#ece9e2", stripe="#ece9e2", toe="#34373d"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
