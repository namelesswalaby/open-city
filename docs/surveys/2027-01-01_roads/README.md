# Road audit and rural symmetry survey, 1 January 2027

A survey: nothing in the game was changed. Measured by Codex from `mods/base/maps/region.json` at 7105611ec, checked by Claude.

- `hard_corners.md`: every road that turns a hard corner with no other road joining. `hard_corners_open_road.csv` is the short table, `hard_corners_full.csv` all 161 bends under the minimum radius.
- `rural_symmetry.md`: why the countryside looks too regular, with a map. `rural_symmetry.csv` is the table, `rural_symmetry_codex.md` the original report with its sources.
- `tools/`: the measuring scripts. They read an extract of the game's text files in a folder called `src` two folders above `tools`, with the map also copied to `src/region.json`.
