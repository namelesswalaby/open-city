"""A nurse of about thirty on her way home: teal scrubs, a card on a clip, her hair up, white trainers.

Run with:  python art/build.py town_nurse
Put together from art/lib/oc_wardrobe.py on the first woman's kit (art/town_woman.py). Invented: she is nobody.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_nurse", "One nurse", "woman"
kit = oc_wardrobe.dress(NAME, WHO, READS,
                        skin="#8a5a3c",
                        body=dict(span=.93, hips=1.0),
                        face=dict(nose=1.12, mouth=1.18, cheeks=1.0, flesh=.96, eyes="brown", earring="#d9b45c"),
                        hair=dict(style="up", colour="#1d1412", light="#4a3529", bun=True, curly=.006),
                        top=dict(kind="scrubs", colour="#2f8f8c", foot=1.372, slope=2.0, sleeve=.205, flare=1.14, hem=.880, loose=.04),
                        low=dict(kind="plain", colour="#2f8f8c", cut=.007), shoes=dict(colour="#e6e4de", sole="#f2f0ea", toe="#f4f2ee", stripe="#58b0ac", lace="#ffffff"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
