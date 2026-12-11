# Ad spaces: billboards and posters

Every billboard in Open City is one kind of thing: a **frame** of a given size that shows one
**poster** from a list. `core/ads.gd` reads every mod's `ads/` folder; nothing about a poster or a
frame lives in a script.

## Add a poster (a picture and a line of data)

In your mod, put the picture in `ads/` (or a folder under it) and one JSON file beside it:

    mods/my_mod/ads/posters/pizza.png
    mods/my_mod/ads/pizza.json

    { "picture": "posters/pizza.png", "fits": "wide", "weight": 2, "what": "Gino's pizza" }

- `picture`: a PNG, its path from your mod's `ads/` folder.
- `fits`: which frames it goes in. `"wide"` is a roadside billboard, 3 : 1 (960 x 320 pixels is
  plenty); `"tall"` is a shelter poster, 2 : 3. A frame kind names what it takes (below).
- `weight`: how often it is picked against the others that fit (the base game's are 1 or 2).
  0 means never.
- `what`: words for people reading the file.

That is all: start the game and your poster is among the ones the billboards show.

## Take the base game's posters away

Any file in your mod's `ads/` may list posters never to show, by their ids (`mod:file name`):

    { "off": ["base:bank_wide", "base:fair_wide"] }

The ids of the base game's are the file names in `mods/base/ads/` (`base:discord_wide`,
`base:mega_mart_wide`, ...). A poster file may carry `off` too.

## Frames

`mods/base/ads/frames.json` lists the frame kinds under `"frames"`. A mod's file with a `"frames"`
key adds kinds, or changes a base kind's numbers one by one (its later keys win):

    { "frames": { "roadside": { "every": 250.0 } } }        more billboards along the roads

A kind's keys: `size` ([width, height] of the picture, metres), `fits`, `change_hours` (game hours
between changes of picture), and where they stand: `along` (the map's way kinds a billboard lines:
`"motorway"`, `"avenue"`, ...), `every` (metres between them), `back` (metres off the road's edge),
`aim` (metres back along its side's carriageway to the driver the picture is turned square to, following
the road round a bend), `toe` (degrees more towards the road, so it reads from nearer too), `height` (the
board's foot above the ground), `over_road` (the least the board's foot stands over the road beside it, to
clear the barrier and verge),
`lit` (lamps on at night), `catwalk`, `seen_to` (metres it is built out to), `clear` (metres kept
from any road's edge) and `home_clear` (from a home in open country), `frame_colour`,
`post_colour`.

A roadside billboard never stands on a road, a pavement or a rail, in a square the map gives a block (where
the buildings and their doors are), by a home, or in water: a place that would is skipped.

## The shelter trial

The `shelter` entry in `frames.json` fits one existing bus shelter on `map` (base:region).
Set `shelter_at` to the shelter's centre in world metres [x, z]. The game looks for a
`base:bus_shelter` within 10 cm in that square. If it is missing, no panel appears.
The panel turns with the shelter. Its face sits at `panel_x` in the model's local coordinates,
just outside the closed end. The lower edge is `height` metres above the pavement.
The trial uses an 80 by 120 cm picture. Use a 400 by 600 PNG with `"fits": "tall"`.
The frame shares the roadside clock and poster cache. It has no lamps or extra collision.

## Who sees what

Which poster a frame shows comes from the frame's name and the game's clock (the shared day and
hour), so every player in a game sees the same picture with nothing sent, and it changes every
`change_hours` hours. Every machine in a game needs the same mods, as for everything else.

## The base game's posters

They are drawn by `tools/make_posters.py` (no font file, nothing downloaded: letters in strokes);
change the script and run it (`python tools/make_posters.py`) rather than editing its output. They
include "Join the Open City Discord" with the invite, `discord.gg/3XHWamdpqA`.

## The check

`tools/ads.gd` (the sweep's `ads`) stands a test mod (`tools/ads_testmods/ads_test/`) beside the
base game: its poster must be shown, the poster it takes away must not, every frame must show a
picture, a guest must see the same, and no roadside frame may stand in a road.
A8 checks that exactly one tall panel fits the shelter. `--ads-break=shelter` swaps its
width and height to demonstrate the failure.
