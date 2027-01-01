# Recorded moves

Each file here is one thing a person does, frame by frame: folding the arms, a call on the phone. `core/moves.gd` plays them
over the body's own standing and walking, so a mod adds a move with a file and one line, and no script.

| Move | What it is | From | Licence |
| --- | --- | --- | --- |
| `walk` | the everyday walk | Quaternius, Universal Animation Library (Standard), `Walk_Loop` | CC0 1.0 |
| `talking` | talking with the hands | the same, `Idle_Talking_Loop` | CC0 1.0 |
| `phone_call` | a call, the phone at the ear | Quaternius, Universal Animation Library 2 (Standard), `Idle_TalkingPhone_Loop` | CC0 1.0 |
| `fold_arms` | standing with the arms folded | the same, `Idle_FoldArms_Loop` | CC0 1.0 |
| `check_watch` | a look at the watch, done once | made for this game: a Gemini video of one of our own people, read by `tools/move_from_video.py` | MIT, as the game |
| `wave` | a wave hello, done once | the same way | MIT, as the game |
| `shrug` | a shrug, done once | the same way | MIT, as the game |
| `point_way` | pointing the way with the right arm, done once | the same way | MIT, as the game |
| `stretch` | a stretch, hands behind the head, done once | the same way | MIT, as the game |
| `scratch_head` | a puzzled scratch of the head, done once | the same way | MIT, as the game |
| `laugh` | a laugh that bends them double, done once | the same way | MIT, as the game |
| `argue` | arms thrown up, then a pointed finger, done once | the same way | MIT, as the game |
| `sip_coffee` | a drink from a cup in the right hand, done once | the same way | MIT, as the game |
| `smoke` | a drag on a cigarette, and the smoke let out to one side, done once | the same way | MIT, as the game |
| `check_pockets` | patting the pockets for something lost, done once | the same way | MIT, as the game |
| `read_map` | a look at a map held in both hands, and round about, done once | the same way | MIT, as the game |
| `shade_eyes` | a hand over the eyes, looking into the distance, done once | the same way | MIT, as the game |
| `hands_on_hips` | waiting, hands on the hips, done once | the same way | MIT, as the game |
| `tie_shoe` | down on one knee to tie a shoe, done once | the same way | MIT, as the game |
| `sit_down` | sitting down on a seat 45 cm high and standing up again, done once | the same way | MIT, as the game |
| `sit_back` | sitting leaned back, hands in the lap, over and over | made for this game, keys set by hand | MIT, as the game |
| `sit_forward` | sitting with the elbows on the knees, over and over | made for this game, keys set by hand | MIT, as the game |
| `sit_crossed` | sitting with one leg over the other, over and over | made for this game, keys set by hand | MIT, as the game |
| `sit_arm_over` | sitting with an arm along the back of the seat, over and over | made for this game, keys set by hand | MIT, as the game |
| `sit_upright` | sitting upright, hands on the thighs: the rare one, over and over | made for this game, keys set by hand | MIT, as the game |

The two Quaternius libraries are the free editions: the files that were downloaded are named Standard, and a `License.txt`
in each says CC0 1.0. The moves were read from `Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb` and
`Universal Animation Library 2 [Standard]/Unreal-Godot/UAL2_Standard.glb`, in the two zips OpenGameArt hands out (sha256 `18ff1a72...`
and `ec0e40d6...`, on 2027-01-01).

Each file says the same of itself in `source` and `license`. A move whose maker and licence are not known does not go in.

## Who does which

`"moves"` in the figure's file (`mods/base/figures/person.json`):

- `poses`: a shared pose's name, and the moves (`moves`, each person keeps one) those in it do. `share`: how many of them, 0 to 1;
  the rest keep the held pose. `walking`: also while they walk, with the arms and head alone.
  `both_hands`, `right_hand`: not for somebody with a bag or a stick in that hand; in any other move the arm that carries hangs.
- `stand`: the same for somebody with nothing to do, once they have stood still for `after` seconds.
- `walk`: the walk everybody has. `share`: how much of its trunk and arms is the recorded one, from the least to the most a person
  has; the rest is the walk `core/human_rig.gd` works out, so no two walk quite alike. `until`: the speed (metres a second) it is gone by.
- `sleeve` (in a pose, or in `stand`): metres across the forearm; anyone with thicker sleeves does not do it, as folded arms would go through
  each other. `bouts`: seconds in the move, then seconds out of it, over and over (talking, then listening).
- `more`: a move, and how many times further its arms go about their middle place: 1.5 is livelier than it was recorded.
- `rest`: metres from the camera, and seconds between two drawings of somebody standing in a move. Anything that happens to them is drawn at once.
- `ease`: seconds into a move and out of it. `near`: metres from the camera; farther off people keep the held pose.
- `glance`: things done once, now and then, by somebody who stands waiting: about `every` so many seconds, each at their own time by the
  city's clock, by a `share` of people, `after` seconds of standing. `moves`: which, each in turn, and the hands it takes (`l`, `r` or
  `lr`): somebody with a bag in that hand leaves it out.
- `gestures` (in a pose with `bouts`): the same kind of list. Every `gesture_every` turns at talking, one of these in place of the talking move.
- `few`: moves that only some people do, and how many of them, 0 to 1 (not everybody smokes). Theirs for good, by their own number.
- `whole`: moves the legs and hips go with too, such as going down on a knee. In any other the feet stay where they stand. Never on a stair.
- `props`: what a move is done with: the `model` (built by `art/carried_things.py`), where it is in the right hand (`at`, metres; `turn`,
  degrees), `level` for one that must not spill, or `both` for one held open between the hands (`wide` as modelled; folded away
  when they are more than `apart` metres from each other), and the `grip` a painted hand takes. `at_mouth`: from
  which second to which it is at the lips, and `lip`, the place on the thing that meets them: the arm reaches the rest of the way, whoever it is.
- `sit` (among the `poses`): `ways`, each way to sit and how common it is; everybody takes another about `every` so many seconds. Those under `back`
  want a seat with a back, those under `room` nobody beside them, and only those under `aboard` are done on a train or a bus. `down`:
  the `move` they let themselves down with, `from` and `to` in its seconds. People of the city only: a player sits as before.
- `said`: what somebody says aloud (an `event` of `mods/base/talk/`, such as `greeting`), the `move` that goes with it, once, and its `hands`.
- `phone`: for a move with a phone in it, the `hand` (`l` or `r`); where the phone is (`ear`) and the wrist (`wrist`), in metres
  out, up and forward from the head's joint; how far the phone leans from ear to mouth (`lean`, radians);
  and the colours of the phones (`cases`), one for each person.

Everything here follows from what each machine knows already: the shared pose, each person's number and the city's clock. So a guest
sees the same people in the same move at the same place in it. Only the easing in and the wait before standing about begin when
that machine first sees them stand.

## Standing and walking

The figure's `gait` (see `figures/person.json`) describes how people carry their weight.
`full_step` is the speed in m/s at which a foot takes a full step (default 1). Omit
the gait for the old sway and even steps. In the street, the same person number picks the
body, pace and carriage on every machine. The host's private mood can change independently.

- `stand` sets the time between chances to shift weight (`every`, seconds, at least 3),
  the time a shift `takes` in seconds, the sideways `shift` in meters, the hip `tilt`
  in radians per meter and the small motion between shifts (`quiet`, a fraction of a shift).
- `walk` sets the sideways error at landing (`uneven`, meters), the share of the hip rise
  taken from the recorded steps (`tall`), and the fraction of leg length to reach with the
  knee bent (`knee`). `fall` is the forward pitch in radians each step. `lean` adds pitch
  per meter per second squared of acceleration. `arms` gives the two swing multipliers
  and `vary` the fraction by which they can change each stride.
- In `carriage`, the `sad` and `angry` shares are fractions of the street population.
  The rest walk normally. `speed` multiplies walking pace, `arms` multiplies the swing,
  and `head`, `chest` and `elbow` add angles in radians. With no share the pose is unused.
  The base pedestrian starts at 1.33 m/s, with a personal multiplier from 0.88 to 1.12.
  The older designs (14, 24, 25 and 26) take another factor of 0.8.

## A move's file

`length` in seconds, `loop`, `hips` (where they are, in leg lengths above the ankles' height), and `turns`: for each of the sixteen
joints a list of turns `[x, y, z, w]`, as many as `hips` has. +Y is up, +Z the way they face, +X their left; no turn at all is an arm
or a leg hanging straight down. A walk has `feet` too. `face` is four
numbers for each of the same frames: smile (below 0 the mouth turns down), mouth open, brows up (below 0 down), eyes narrowed; only a painted
face moves. A move with a joint nobody has, or one bent further than a body goes, is
refused, with the reason in the log.

`python tools/move_from_glb.py` makes one from an animation in a `.glb`. `tools/move_show.tscn` films it on people without the city,
and `tools/check_npc_anim_clips.tscn` checks them all.
