# Reply 32 (the east end's concepts), checked by Claude on the PC, 2026-12-18, night

## Against the brief and the map

- **Four pictures, numbered, all four asked for.** Low-poly, no brand, plain sign words.
- **Where it is**: East–West ends at (9882, -392.6) and the country road `col_6_2` crosses it at (9571, -359), 311 m before the end (`mods/base/maps/region.json`). The pictures' "quarter mile out from the overpass" fits a sign about 400 m before that bridge.
- **Which ramps were kept** (picture 3): the western pair, the exit off the eastbound lanes and the entrance onto the westbound lanes. Traffic keeps right, so that is the right pair: a car arriving from the west leaves by the one, and a car from the country road goes back west by the other. The eastern pair and the deck beyond are cut.

## Where the four disagree (walaby picks one)

- **Where the cut is.** Picture 1 puts the barricades just before the bridge; picture 3 at the bridge, sealing the underpass, with the rubble beyond it; picture 4 has the blown edge *in front of* the bridge, with the bridge behind it. Picture 3 matches walaby's words best ("a 4 way that was hastily modified into a T").
- **Picture 2's road** has a double yellow center line between the lanes, which is an undivided road's marking, not a motorway's, and its blown deck stands on piers like a viaduct. Picture 4 has yellow lines between lanes too. The map's motorway is divided with a median.

## Signs (to check in panel words round 3)

- "END" on its own, and "END / ROAD CLOSED" as one panel (picture 4), are not MUTCD wordings as drawn: the closure sign is ROAD CLOSED (R11-2), and END is normally an auxiliary plate on a route marker or part of a phrase like END DETOUR. **Not checked** against the MUTCD text tonight; `USE_4_panel_words_round3.md` already asks for the east end's sign words.
- Amber lamps on the barricades (picture 4) are the MUTCD's warning lights on barricades; the kept ramp's streetlights still on fits walaby's "hastily" (nobody turned the power off).

## What it needs

The pieces are already in agy's pack: `kit_type3_barricade`, `kit_jersey_barrier` (with a worn part) and `kit_blast_edge`. NOW item 647 says a drawing first; with walaby's pick of these, Claude draws the map to it.
