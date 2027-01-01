"""A man of about seventy-five out for his paper: a tan zip cardigan over a checked shirt, pressed grey trousers, a flat cap, glasses.

Run with:  python art/build.py town_grandfather
Put together from art/lib/oc_wardrobe.py on the first woman's kit (art/town_woman.py). Invented: he is nobody.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_grandfather", "One old man", "man"
kit = oc_wardrobe.dress(NAME, WHO, READS,
                        skin="#d9ab92", lean=4.0,
                        body=dict(span=.98, slope=.24, wide=.97, belly=.028, belly_at=1.04, arm=.94, hip=1.0),
                        face=dict(lines=1.0, nose=1.18, jaw=0, jowl=.9, cheeks=.96, flesh=1.0, eyes="blue", brow_colour="#b9b2a8", glasses=dict(colour="#3a2d25"), open=.0044),
                        hair=dict(style="thin", colour="#c9c4bc", light="#ebe7e0", hat="flat", hat_colour="#6a6152"),
                        top=dict(kind="zip", colour="#a88b62", open=(1.215, .42, .058), under="#dcd9cf", check=("#7f93ab", "#8c4a42"), hem=.870, loose=.03),
                        low=dict(kind="plain", colour="#5d5f63", crease=True, cut=.004), shoes=dict(kind="work", colour="#4a3022"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
