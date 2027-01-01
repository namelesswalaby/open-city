"""Design 34. a produce clerk."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_produce", "One produce clerk", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#77412f", lean=1.6,
    body=dict(span=.94, hips=1.03, wide=1.04, deep=1.035, belly=.017, hip=1.08,
              arm=1.09, leg=1.07, bust=1.17, seat=1.09, slope=.18),
    face=dict(wide=1.06, jaw=.046, cheeks=1.08, flesh=1.11, chin=1.02, nose=1.25,
              mouth=1.32, eyes="brown", open=.0058, blush=.94, lines=.33,
              earring="#f3ba76", brow_wide=[.0059, .0061, .0024]),
    hair=dict(style="up", colour="#37201c", light="#885136", full=1.12, bun=True, curly=.004),
    top=dict(kind="polo", colour="#efc581", dark="#ae733d", sleeve=.207, flare=1.13,
             hem=.848, loose=.032, apron=dict(colour="#194c3e")),
    low=dict(kind="plain", colour="#b69668", cut=.003, hem_room=.009),
    shoes=dict(colour="#52413d", toe="#795840", heel="#224e45", sole="#d2c7af", lace="#e1ceb0"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
