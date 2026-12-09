"""Megacorp's own metro stations (the PC's item 332): art/metro_station.py's hall and stair, built
for the drop at Megacorp's stations (6.1 m, the land over the rails at both stairs' mouths at the
tower and at Wendwater, tools/make_region.py MEGA) and dressed in the company's colours: pale
polished stone, a navy band, brass nosings, edges and handrails, warm white light panels, navy
boards in brass frames, and the roundel at the stair's top in navy. The same shapes as the public
station, so every number core/lines.gd reads from the scenes (the markers, the stair) is the
public station's with this drop.

Writes mods/base/models/megacorp_station_hall.glb and megacorp_station_stair.glb, their records
in art/data/ and pictures. The scenes mods/base/blocks/megacorp_tower_station.tscn and
wendwater_station.tscn use them. Run: python art/build.py megacorp_station
"""
import os

STATION_NAME = "megacorp_station"
STATION_TITLE = "Megacorp's station"
STATION_DROP = 6.1
STATION_COLOURS = {
    "concrete": "#cfc8bb", "concrete_dark": "#8e8a82", "tile": "#e6e1d6", "tile_band": "#14213d",
    "floor": "#b9b2a5", "edge": "#c9a24a", "bed": "#2a2b2e", "sleeper": "#3a3d42",
    "board": "#0e1629", "board_frame": "#b08a3a", "bench": "#7a5a3a", "steel": "#b08a3a",
    "light": "#fff6e6", "step": "#d2ccc0", "nosing": "#c9a24a", "paving": "#c8c2b6", "rail_hand": "#b08a3a",
    "roundel": "#14213d", "ceiling": "#efebe2",
}
_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_HERE, "metro_station.py")
with open(_SRC, encoding="utf-8") as _f:
    exec(compile(_f.read(), _SRC, "exec"))
