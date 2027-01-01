# Recorded moves

Each file here is one thing a person does, frame by frame: folding the arms, a call on the phone. `core/moves.gd` plays them
over the body's own standing and walking, so a mod adds a move with a file and one line, and no script.

| Move | What it is | From | Licence |
| --- | --- | --- | --- |
| `walk` | the everyday walk | Quaternius, Universal Animation Library (Standard), `Walk_Loop` | CC0 1.0 |
| `talking` | talking with the hands | the same, `Idle_Talking_Loop` | CC0 1.0 |
| `phone_call` | a call, the phone at the ear | Quaternius, Universal Animation Library 2 (Standard), `Idle_TalkingPhone_Loop` | CC0 1.0 |
| `fold_arms` | standing with the arms folded | the same, `Idle_FoldArms_Loop` | CC0 1.0 |

Each file says the same of itself in `source` and `license`. A move whose maker and licence are not known does not go in.

## Who does which

`"moves"` in the figure's file (`mods/base/figures/person.json`):

- `poses`: a shared pose's name, and the moves (`moves`, each person keeps one) those in it do. `share`: how many of them, 0 to 1;
  the rest keep the held pose. `walking`: also while they walk, with the arms and head alone.
  `both_hands`, `right_hand`: not for somebody with a bag or a stick in that hand; in any other move the arm that carries hangs.
- `stand`: the same for somebody with nothing to do, once they have stood still for `after` seconds.
- `walk`: the walk everybody has. `share`: how much of its trunk and arms is the recorded one, from the least to the most a person
  has; the rest is the walk `core/human_rig.gd` works out, so no two walk quite alike. `until`: the speed (metres a second) it is gone by.
- `ease`: seconds into a move and out of it.
- `phone`: for a move with a phone in it, the `hand` (`l` or `r`); where the phone is (`ear`) and the wrist (`wrist`), in metres
  out, up and forward from the head's joint; and how far the phone leans from ear to mouth (`lean`, radians).

Everything here follows from what each machine knows already, so a guest sees what the host sees.

## A move's file

`length` in seconds, `loop`, `hips` (where they are, in leg lengths above the ankles' height), and `turns`: for each of the sixteen
joints a list of turns `[x, y, z, w]`, as many as `hips` has. +Y is up, +Z the way they face, +X their left; no turn at all is an arm
or a leg hanging straight down. A walk has `feet` too. A move with a joint nobody has, or one bent further than a body goes, is
refused, with the reason in the log.

`python tools/move_from_glb.py` makes one from an animation in a `.glb`. `tools/move_show.tscn` films it on people without the city,
and `tools/check_npc_anim_clips.tscn` checks them all.
