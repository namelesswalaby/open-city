"""Design 36. cereal works line hand."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_mill", "One cereal works line hand", "woman"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#b87c51", lean=1.4,
    body=dict(span=.997, hips=1.045, wide=1.035, deep=1.025, belly=.018,
              hip=1.085, arm=1.12, leg=1.055, bust=1.13, neck=1.02, slope=.16),
    face=dict(wide=1.047, jaw=.082, cheeks=1.045, flesh=1.085, chin=1.14, nose=1.16,
              mouth=1.02, eyes="brown", open=.0055, blush=.96, lines=.38,
              glasses=dict(colour="#163d56", wide=.024, high=.0165, wire=.0018)),
    hair=dict(style="up", colour="#3a2922", light="#825f45", hat="cap",
              hat_colour="#d5e4ed", mesh="#8cb3c7", peak="#43728d"),
    top=dict(kind="utility", colour="#edeae0", dark="#a2adb1", thread="#527a94",
             button="#648ba3", rib="#c3d1d5", hem=.853, loose=.064),
    low=dict(kind="plain", colour="#424951", light="#74818c", cut=.006, hem_room=.012),
    shoes=dict(kind="steel", colour="#402d25", toe="#583d2f", sole="#211b18", welt="#ad8056"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
