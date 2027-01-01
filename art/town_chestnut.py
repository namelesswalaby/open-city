"""Design 29. older man in a red cardigan."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_chestnut", "One older man in a red cardigan", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#865338", lean=4,
    body=dict(span=1.035, wide=1.0, deep=1.08, belly=.042, belly_at=1.055, back=.006,
              hip=1.075, arm=1.06, leg=1.035, neck=1.09, slope=.24),
    face=dict(wide=1.04, jaw=.055, cheeks=1.075, flesh=1.12, jowl=1.04, lines=.94,
              nose=1.22, mouth=1.16, eyes="brown", open=.0048, blush=.83,
              brow_colour="#aca094", white_beard="#e1ddd4"),
    hair=dict(style="man", colour="#a9a198", light="#e3ded5", silver=True),
    top=dict(kind="zip", colour="#963f34", dark="#632b26", open=(1.22, .37, .063),
             under="#d9b98a", check=("#8c5137", "#574238"), hem=.865, loose=.034),
    low=dict(kind="plain", colour="#3e5369", crease=True, cut=.004, hem_room=.007),
    shoes=dict(kind="work", colour="#54382a", toe="#765039", sole="#29211d", welt="#a47e56"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
