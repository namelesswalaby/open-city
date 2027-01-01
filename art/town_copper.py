"""Design 15. copper hair and a dark jacket."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_copper", "One woman in a dark jacket", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#ebbb9e",
    body=dict(span=.96, wide=.97, deep=1.01, hip=.98, arm=1.02, leg=.95,
              bust=.96, slope=.21),
    face=dict(wide=1.01, jaw=-.025, cheeks=.98, flesh=.94, chin=1.13, nose=1.07,
              mouth=.95, eyes="green", open=.0059, blush=1.06, brow_colour="#733421",
              lips=("#873743", "#a54750", "#d48581")),
    hair=dict(style="long", colour="#9f371e", light="#e2783c", full=1.095),
    top=dict(kind="blazer", colour="#302837", dark="#1a1721", open=(1.125, .35, .072),
             under="#522e41", under_foot=1.345, button="#b48a65", hem=.865, loose=.035),
    low=dict(kind="plain", colour="#22212a", light="#40404a", cut=-.002, hem_room=.008),
    shoes=dict(kind="lug", colour="#302628", toe="#503739", sole="#1c171b", welt="#875747"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
