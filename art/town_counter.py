"""Design 33. counter worker in a red cap."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_counter", "One counter worker in a red cap", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#ab7051",
    body=dict(span=.975, wide=.945, deep=.96, hip=.96, arm=.925, leg=.94,
              neck=.96, slope=.18),
    face=dict(wide=.98, jaw=-.042, cheeks=.96, flesh=.93, nose=.97, mouth=1.09,
              chin=1.07, eyes="hazel", open=.0061, blush=.91),
    hair=dict(style="man", colour="#2d1d19", light="#5a392b", hat="cap",
              hat_colour="#9e3231", mesh="#d97962", peak="#681e24"),
    top=dict(kind="polo", colour="#b43d36", dark="#71272a", foot=1.382, sleeve=.19,
             flare=1.14, hem=.88, loose=.045),
    low=dict(kind="plain", colour="#292a30", cargo=True, cut=.004, hem_room=.006),
    shoes=dict(colour="#242327", toe="#37363b", heel="#453433", sole="#1c1c21", lace="#54505a"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
