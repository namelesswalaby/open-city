# Example Car

One car, the Kestrel (`example_car:kestrel`), made from `mods/base/vehicles/README.md` alone: a
copy of the base sedan's file with a new name, colour and handling. It uses the base game's
saloon model (`"figure": "base:sedan"`), sounds (`"sounds": "base:car"`, pitched up) and driver
(`"model": "base:models/driver.glb"`), so the mod is two small files and no art.

Against the sedan (`--cartable=sedan,example_car:kestrel`): lighter (980 kg), a stronger engine and
more grip: 83.5 m/s top against 58.1, 0 to 20 m/s in 2.8 s against 4.3, a lap in 51.6 s against 60.4.

The check `modcar` in `tools/sweep.json` drives it on the runway every sweep and fails if it does
not load, does not finish a run, or has nobody at the wheel.
