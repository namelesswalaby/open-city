"""Build the first work-shirt fitting with python3 art/build.py town_shape_heavy."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "lib")]
import oc_shapes

if __name__ == "__main__":
    oc_shapes.build("town_shape_heavy", "heavy", "work")
