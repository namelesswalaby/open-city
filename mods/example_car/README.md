# Example Car

The Kestrel (`example_car:kestrel`) is a lighter, quicker take on the sedan. Its vehicle file
uses the base game's Kestrel trim (`"figure": "base:kestrel"`), pitched-up sounds
(`"sounds": "base:car"`) and driver (`"model": "base:models/driver.glb"`). The mod still needs
no art of its own. Switch the figure to `base:sedan` to try the stock body on the same chassis.
See [the vehicle guide](../base/vehicles/README.md) and [the trim source](../../art/kestrel.py).

Against the sedan (`--cartable=sedan,example_car:kestrel`): lighter (980 kg), a stronger engine and
more grip: 83.5 m/s top against 58.1, 0 to 20 m/s in 2.8 s against 4.3, a lap in 51.6 s against 60.4.

The check `modcar` in `tools/sweep.json` drives it on the runway every sweep and fails if it does
not load, does not finish a run, or has nobody at the wheel.
