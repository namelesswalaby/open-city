# art/

Start with [Gully’s and the shared art direction](ART_DIRECTION.md) before making or revising an asset.

Scripts that build Open City's models in Blender. See [MODELLING.md](MODELLING.md) for the
rules, the helpers and the log of what was learned.

    python art/build.py            # build every model
    python art/build.py person     # build one

Output: `mods/base/models/<name>.glb` (what the game loads), `art/data/<name>.json` (the
numbers) and `art/data/<name>_front.png` / `_back.png` (pictures).

To add a model: copy `person.py`, change the measurements, run the build. To use it in the
game, name it from a data file (`"model": "models/<name>.glb"` on a prop, or a figure file in
`figures/` for a character).
