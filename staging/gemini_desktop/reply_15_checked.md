# Reply 15 (the police helicopter; a gate in the quarantine), checked by Claude on the PC, 2026-12-18

## What was checked

- **Counts**: all twelve loudspeaker lines are 50 characters or fewer (the longest is 49), and the four airframe stencils and four gate signs are 18 or fewer. All the counts are right.
- **Rosters**: the helicopter's four crew cover every hour, with Diana Kolvik filling each regular's day off. The gate's two pods keep two people on post every hour, as Gemini says.
- **Against the game**: 45 m above ("150 feet") and arriving from about 300 m ("1,000 feet out") match `mods/base/police/response.json`'s `air`. So do levels 4 to 6 only, no gun, and a spare a minute after one is shot down.
- **Where the gate stands**: Stanehollow is squares 70 to 73 by 53 to 56 in `tools/make_region.py`. The map's south edge is square 103. Three miles south of Stanehollow lands about 200 m past that edge, which is roughly where the perimeter is. The placing works on the map as drawn.

## Where it does not fit what is built

1. **The pad**: Gemini puts the helicopter on a ground apron behind Oxgate County Hospital ("Circle 2"). `art/oxgate_hospital.py` already has **a rooftop helipad**, and no ground apron exists. Recommendation: use the built roof pad, and keep the ready shack as a small rooftop room or drop it.
2. **The weather and maintenance rules** (grounded in storms, no launch in fog, Tuesday and Friday 04:00 to 05:30 off) are new game rules. Today's helicopter flies at levels 4 to 6 in any weather. That is a change to `mods/base/scripts/police.gd` (the Mac's lane), so it is a proposal.
3. **Shooting it down raises the wanted tier**: a proposal. Not checked against what the game does now.

## For walaby to decide (Part B is all proposal)

1. **The gate itself**: on the Old Stanehollow Pike in a quarry cut, with the interstate past Exit 204 blocked for good. It has a sally port for the military, a public turnaround, a narrow exile door and a white Stewardship kiosk.
2. **A lore point in it**: the military convoys go out because the region still draws "forty percent" of its power and water from works beyond the perimeter, and salvage comes back in. This says crews outside come back unharmed when escorted, so it says something about the outside without explaining the infected. It is yours to keep or cut.
3. **How an exile is done**: a palm on the Ledger, a pack, sometimes a stripped hatchback with five gallons of gas, and one flat line from the commander. Not checked against how the game carries out an exile today.

## Not checked

- Every new name against real ones: "PRAIRIE EYE 4", "COUNTY AIR UNIT", the crew and the gate staff. Only Gemini's own word covers them. Name clashes with earlier replies: none found among the people (Grant Orveld, Wesley Cradveld and Howard Strelvik share first names with earlier people, but not surnames).
