# Example Weapon

One weapon, the Rivet Gun (`example_weapon:rivet_gun`), made from `mods/base/weapons/README.md`
alone: a copy of the base SMG's file with a new name and its own numbers, drawn with the base game's
SMG model (`"model": "base:models/smg.glb"`) in its own colour, and a stand-in sound of its own.

- `weapons/rivet_gun.json`: the numbers. Against the SMG: 9 harm a hit against 12, 7 shots a second
  against 11, 35 m of reach against 60, a wider spread (2.4 degrees against 1.8), a softer shove, and
  quieter (heard 30 m away against 55). Its rounds never take a limb off and barely go through one.
- `sounds/rivet_gun.wav`: a pneumatic thunk, 0.2 s, made from numbers by `sounds/make_rivet_gun.py`
  (`python3 mods/example_weapon/sounds/make_rivet_gun.py` writes it again). Put your own recording in
  its place, under the same name or one you write into `"sound"`, and the game plays that instead.

It sits on key 3 after the SMG (both have `"slot": 3`, and then they go by id). The check `modweapon`
in `tools/sweep.json` starts a host and a guest, has each fire it at the other, and fails if it does
not load with its file's numbers, its sound or model does not load, or either's shots are not taken
as the Rivet Gun's and do not hurt.
