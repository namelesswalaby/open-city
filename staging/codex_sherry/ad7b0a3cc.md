## MEND — The map check can miss a reef across the mouth

`tools/make_oxgate_arm.py:330–331`

The check considers only earthworks whose names start with `oxgate_` or `made_`. I added a 120 × 30 m fill named `bar` in memory. It raised the middle of the mouth to 2 m above water. The check still printed `OXGATE_ARM: PASS` and reported 2.62 m of water.

Check after mending that the same reef fails regardless of its name.

## MEND — The rounded end escapes the bank check

`tools/make_oxgate_arm.py:419–432` · `tools/oxgate_arm.gd:261–285`

Both checks measure across the arm. Neither follows the rounded bank around its end.

I added a fill in memory at the end. At x = −2085, the ground rose from 0.53 m to 9 m over 2 m, about 76.7°. The Python check still passed and reported 20.4° against the 27.5° limit.

Check after mending that both checks reject this fault and that a swimmer can climb out at the end.

## MEND — The river clearance check allows 5 m too little

`tools/make_oxgate_arm.py:413–414` · `docs/cards/R04_small-arm-mouth-and-walls.md:16`

The card requires 430 m. The check accepts 425 m, although its own message says 430 m. This landing measures 450 m and clears either limit.

Check after mending that 429 m fails and 430 m passes.

## MEND — The walk check can pass away from the intended bank top

`tools/oxgate_arm.gd:519–521`

A7 measures distance from the starting point in any direction. It also allows the player to finish 1.5 m below the intended top. A player travelling sideways far enough on similar ground can pass without reaching that top.

Check after mending that a sideways walk fails and a forward walk finishes on solid ground near the chosen top.

## NOTE — The DEVLOG measurements differ from the committed check

`DEVLOG.md:84364` · `tools/make_oxgate_arm.py:366–382`

Running the committed Python check against the committed map gave a maximum edge difference of **2.1 m** and minimum sampled depth of **2.62 m**, across 15 edge samples and 115 depth samples. The entry gives 2.8 m and 2.56 m.

Check after mending that the recorded figures match a fresh run against the landed map. State that the depth check stops 15 m short of the end.

## CHECKED — The stored mouth and surrounding map

`mods/base/maps/region.json:19` · `tools/make_oxgate_arm.py:238–246`

Compared with the parent commit, the only map changes are two earthworks sharing a 46-point outline. All previous earthworks and all other map fields are unchanged.

I reproduced the 43.5 m minimum sampled width, 450 m river clearance, 426 town squares and 1,179 m nearest town distance. The water closes about 21 m beyond the generator’s last point at z = 8000. My additional 2 m grid across the rounded end found a maximum sampled slope of 19.5°.

Keep these measurements passing after the mends.

## NOT CHECKED

- Live terrain, collision, water rendering and the distant view.
- Boat handling, swimming and walking in Godot.
- Host and guest agreement.
- Runtime cost and loading time.
- The lake’s separate regression checks and the full sweep.
