# Example Weapon

The flamethrower uses the existing `example_weapon:rivet_gun` ID. Its slot value
ties the M4. The ID order puts the M4 on 3 and the flamethrower on 4 with the
shipped mods enabled.

Hold fire for a short jet. Each pulse checks the middle and six directions
around it out to 11 metres. Each ray stops at cover. A body takes one burn per
pulse even where several rays hit it. Releasing fire stops damage immediately.

A burn lasts (item 618). `"bleeds": { "rate": 3.0, "time": 5.0 }` keeps a person who
was hit losing 3 health a second for 5 seconds, the base game's cut (`core/combat.gd`,
`core/npc.gd`; the rule Bleeding scales it). `"scares": [5, 8]` sends anyone hit who is
not a robot running from the one who fired, for 5 to 8 seconds, fighter or not
(`core/npc.gd` `_burned_run`). Any weapon file may carry either.

`weapons/rivet_gun.json` sets the range, cone angle, pulse rate and damage.
The model comes from `base:models/flamethrower.glb`. The sound comes from
`sounds/flame.wav` here. Run `python art/build.py arsenal` to regenerate both.
The earlier pneumatic sound and its generator remain available to modders.

Run the `modweapon` host and guest check in `tools/sweep.json` to verify the
weapon order, assets, cover, damage and prediction.
