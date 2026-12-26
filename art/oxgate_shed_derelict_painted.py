"""Oxgate's cart shed, derelict, painted. All of it is in art/oxgate_shed_new_painted.py.

Run with:  python3 art/build.py oxgate_shed_derelict_painted
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oxgate_shed_new_painted as shed

shed.make(__file__, "derelict")
