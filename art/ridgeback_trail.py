"""Build the lifted Trail trim with python art/build.py ridgeback_trail."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ridgeback import build

build(trail=True)
