"""High-water mark on a racked, boarded Toad Hop house. The steps are gone."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_bottoms_house as home
import west_ox_bottoms_build as w

if __name__ == "__main__":
    w.build(__file__, 852, lambda p: home.paint(p, True), lambda m: home.model(m, True))
