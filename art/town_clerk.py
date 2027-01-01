"""A woman of about fifty-five from the courthouse, out for lunch: a plum blazer over a cream blouse, black trousers, low shoes, a greying bob.

Run with:  python art/build.py town_clerk
Put together from art/lib/oc_wardrobe.py on the first woman's kit (art/town_woman.py). Invented: she is nobody.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_clerk", "One clerk", "woman"
kit = oc_wardrobe.dress(NAME, WHO, READS,
                        skin="#e0b39a", tall=.97,
                        body=dict(span=.96, hips=1.05, wide=1.14, deep=1.12, belly=.030, belly_at=1.06, arm=1.14, leg=1.08, bust=1.5, hip=1.10, neck=1.08),
                        face=dict(wide=1.05, cheeks=1.08, flesh=1.14, jowl=.85, lines=.45, eyes="green", lips=("#9c3f48", "#b05058", "#d58a8a"), glasses=dict(colour="#5a2434", high=.0135)),
                        hair=dict(style="bob", colour="#7d6450", light="#dcd2c2", full=1.03),
                        top=dict(kind="blazer", colour="#5c2f4e", open=(1.165, .36, .070), under="#efe6d4", under_foot=1.395, hem=.868, loose=.03, button="#c9a75c"),
                        low=dict(kind="plain", colour="#2a2a2f", crease=True), shoes=dict(kind="work", colour="#26201f", sole="#141110", toe="#4a403e", welt="#26201f"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
