# The painted people

A second make of street person, chosen by walaby on 2026-12-31 to take over from today's: smoother bodies, painted
faces and clothes, real proportions. They come in a few at a time. Each one takes the place of one of the 45 street
designs, so names, voices and everything else a design carries stay as they were.

In the game: `town_man` (03), `town_woman` (16), `town_older_woman` (24).

## How one is made
`python art/town_man.py` with Blender's Python module (`bpy`) writes everything; no hand work, nothing downloaded.

- `art/town_woman.py` is the first woman and the kit the others use. A new person is a script that changes her tables:
  the body's cross sections, hair, face, clothes, and the paint on one picture (drawn at 512, saved at 1,024 so faces hold up in 4K).
- `art/lib/oc_body.py` has the shapes; `art/lib/oc_person_out.py` writes the files. `READS` is "man" or "woman".
- Out come `mods/base/models/<name>.glb` (eleven parts, for what falls off and what is held),
  `mods/base/models/people_painted/<name>.json` (one skin near, one far) and `art/data/<name>.json` (counts).

## How one gets on the street
One line under `painted` in `human_rig`, in `mods/base/figures/person.json`: `"03": {"name": "town_man", "tall": 0.99}`.
The number is the design it replaces, and must be one of the same sex (`reads` is checked). `tall` is its height beside
the old model's. A mod that has its own `figures/person.json` adds its own there the same way, with its skin in its own
`models/people_painted/`. If a skin is missing or damaged, that design keeps its old body and the log says so once.

A gun of their own goes on the same row: `"carries": {"gun": "base:shotgun", "share": 0.33}` gives it to that share of them,
in place of what anybody else would carry; the rest are armed as often as anyone. Spawn data that settles it wins.

A spoken line goes on the same row: `"says": {"draws": {"sound": "sounds/voice/older_woman_draws.wav", "gap": 30}}` is said
when they take out a gun, and not again by that person for `gap` seconds. `gain_db`, `loudness` and `far` may be given too.
Every player near them hears it. The older woman's was made by `tools/make_person_lines.py`; any recording may replace it.

- `core/painted_rig.gd` draws it. It moves on the same nineteen bones as everybody else, so any move made for one works on both.
- All of them are read while the game loads (`Figure.warm()`), so nobody's first appearance stops the game.
- A cut limb is cut from the painted skin itself.
- `--no-painted` gives everybody the old body, to compare.

## Checks
`tools/painted_people.tscn`: each is found, ready before play, the right height, feet on the ground. With a window and
`--painted-shots --painted-old` it pictures them beside the people they replace. `--limbmatch` takes one of each apart.

## Known limits
- Drivers, the player, officers and other uniforms still have the old bodies.
- No children: the nineteen bones are an adult's, and a child needs a smaller set.
- The crease between arm and body is paint and stays when the arm swings.

## Proportions

`python3 tools/body_sizes.py` measures every painted person against the US Army's 2012 body survey (`art/data/body_sizes.json`
says where the numbers come from and why they may be used). Run it after building anybody new. What sets the sizes: `span`
(shoulders), `wide`, `deep` and `belly` (trunk), `HAND` (the whole hand), `LONG` (its length alone; it is measured laid flat,
as the survey does, and hangs curled). The survey covers soldiers of 17
to 58; for people past 60 only height and waist are known here, so an older body's other sizes rest on the same range.

## Hands

Each skin carries its hands closed in five ways as well as hanging open (`HOLDS` in `art/town_woman.py`): `fist`, `trigger` (a gun's
grip), `fore` and `wide` (under a long gun's front) and `phone`. What is in the hand picks one by itself; a weapon's file says where the
hands go (`hands`, `mods/base/weapons/README.md`). A move asks for one with `human.closed(left, right)`, `""` for an open hand, and what
is held goes before it. Behind a long gun the chest turns and the gun is drawn back to the shoulder, or the front hand comes short.
A skin written without them keeps its hands open. `--painted-shots --painted-hands --painted-only=24` takes pictures of one person
with everything.

## Faces

Nobody looks ill unless they are meant to. The soft of the cheek runs from the cheekbone to the jaw (`flesh()` in `art/town_woman.py`;
`flesh` in a wardrobe face: about .9 lean, 1.0 usual, 1.15 round), so no face falls in under the bone. Keep the paint round the eyes light and
the blush warmer than the skin, and give each batch some leaner and some rounder faces. Look at every new one close up, in daylight, before it is committed.
