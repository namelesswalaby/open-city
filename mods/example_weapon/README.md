# Example Weapon

The flamethrower uses the existing `example_weapon:rivet_gun` ID. Its slot value
ties the M4. The ID order puts the M4 on 3 and the flamethrower on 4 with the
shipped mods enabled.

Hold fire for a short jet. Each pulse checks the middle and six directions
around it out to 11 metres. Each ray stops at cover. A body takes one burn per
pulse even where several rays hit it. Releasing fire stops damage immediately.

`weapons/rivet_gun.json` sets the range, cone angle, pulse rate and damage.
The model comes from `base:models/flamethrower.glb`. The sound comes from
`sounds/flame.wav` here. Run `python art/build.py arsenal` to regenerate both.
The earlier pneumatic sound and its generator remain available to modders.

Run the `modweapon` host and guest check in `tools/sweep.json` to verify the
weapon order, assets, cover, damage and prediction.
