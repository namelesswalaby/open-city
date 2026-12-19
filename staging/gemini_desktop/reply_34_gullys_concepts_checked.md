# Reply 34 (Gully's drive-through and kitchen), checked by Claude on the PC, 2026-12-18, night

## Against the brief

- Four pictures, numbered. Kept: the brick, the red roof, the gull with its fry, the red-teal-red board, the checkerboard floor.
- **The lane's direction is right**: counter-clockwise round the building puts the building on the driver's left, so a left-hand-drive car's window meets the serving window. Picture 1 and picture 2 agree on it.
- **The kitchen** (picture 3) has all five things asked: hood, grill and fryers, drink fountain (no brand), the pass, a back door.

## Faults in the pictures

- **Picture 4's board** reads "08 THE BAG"; the game's is 03. A drawing glitch.
- **Picture 2's sign** says "GULLY'S BURGERS & FRIES" on the front fascia; the game's fascia is checked against `art/oxgate_gullys.py` when built, not here.
- **Picture 4** puts a lit gas canopy behind Gully's. What stands across from Gully's on the strip is in `tools/make_oxgate_crossroads.py` (`oxgate_strip_3e`); whether a gas station is in view there is **not checked**. The reply's "lit strip signage" matches item 650's point (6), the strip's signs lit at night.
- **Picture 2's lot** is a new layout (split entrance, a queue loop, the bays moved). Gully's sits on a strip lot in Oxgate; whether there is room for a loop behind the building is **not checked**: the drawing for item 650 (7) measures it first.

## What it feeds

NOW item 650 (7), the drive-through built, and (1), the kitchen. The lane needs a curb, arrows, a speaker post and an outdoor menu board: those are new pieces, to be added to agy's pack or built here once walaby picks the layout.
