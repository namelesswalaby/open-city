"""Oxgate newer 615 m river bridge: the 20.00 m steel plate-girder and cycle-path deck span.

The same span as art/oxgate_newer_bridge_span.py (its build() makes this one), 20.00 m long, so that joints
fall where the grade changes: thirty-metre spans alone cannot make the level 280 m. Measured in game axes
(length along X = -10.00 .. +10.00 m, +Y up, +Z south), zero on the roadway crown at the span's middle, the
girders' underside at y = -2.00 m. Three stand on z 4750:
  * two level at 11.00 m over the water, x -1240 .. -1220 and -1220 .. -1200;
  * one at the foot of the east approach, x -810 .. -790, tipped 1 in 25.
Its lamp stands at x = +4.50 m as the long span's does.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oxgate_newer_bridge_span as span

if __name__ == "__main__":
    span.build(
        name="oxgate_newer_bridge_span_20", LX=20.00, bays=7, patch=(2.10, 5.20), drains=(-5.60,), lamp_x=4.50,
        notes=(
            "The 20.00 m deck and steel plate-girder span of the 615.0 m newer river bridge (20.00 x 14.50 m, "
            "roadway crown at y = 0.00 m, girder soffit strictly at y = -2.00 m), the 30.00 m span's section and "
            "parts, so that joints fall at both grade changes. Three stand on z 4750: level at 11.00 m from x "
            "-1240 to -1220 and from -1220 to -1200, and tipped 1 in 25 from -810 to -790. Solid shape: solid-colonly."
        ),
    )
