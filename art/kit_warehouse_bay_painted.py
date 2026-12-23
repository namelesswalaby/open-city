"""The Midwest kit's four-storey brick warehouse bay, painted. All of it is in art/lib/oc_bay.py.

Run with:  python3 art/build.py kit_warehouse_bay_painted
Writes two looks, in use and long empty (kit_warehouse_bay_painted_empty), each with a far copy. 20 m along x, repeating.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_bay as bay

bay.make(__file__, "kit_warehouse_bay", bay.warehouse_paint, bay.warehouse_model,
         "The Midwest kit's four-storey brick warehouse bay, painted; 20 m along x, made to stand side by side. _empty: long shut, "
         "panes broken or boarded and the roof patched.")
