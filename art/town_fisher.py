"""Design 27. fisherman."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_wardrobe

NAME, WHO, READS = "town_fisher", "One fisherman", "man"
kit = oc_wardrobe.dress(
    NAME, WHO, READS, skin="#bd825e", lean=3.6,
    body=dict(wide=1.045, deep=1.045, belly=.038, belly_at=1.06, back=.006,
              hip=1.045, arm=1.005, leg=1.025, slope=.235),
    face=dict(wide=1.023, jaw=.047, cheeks=1.065, flesh=1.105, jowl=.82, lines=.92,
              nose=1.26, mouth=1.13, eyes="green", open=.0046, blush=.91,
              brow_colour="#bdb5a6", white_beard="#e6e3dc"),
    hair=dict(style="thin", colour="#9d988f", light="#efece4", silver=True),
    top=dict(kind="fishing", colour="#315852", plaid=("#7e9b82", "#edce95"),
             fishing="#c6a36c", button="#594630", rib="#45665a", hem=.886, loose=.028),
    low=dict(kind="plain", colour="#514435", cargo=True, cut=.001, hem_room=.007),
    shoes=dict(kind="work", colour="#543928", sole="#292621", toe="#79533b", welt="#b5966b"))
kit.WHO, kit.READS = WHO, READS

if __name__ == "__main__":
    kit.main()
