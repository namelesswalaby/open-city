# Reply 29 (codes, round 1), checked by Claude on the PC, 2026-12-18

## What was checked

- **The asks**: all ten items are answered, in feet and inches and meters, each with a section, an edition and a link, plus the two closing lines.
- **Against the models already built**, mainly The Branches' parking decks (`art/branches_parking.py`) and the garage fittings kit (`art/kit_clearance_bar.py`).
- **The values themselves have not yet been checked against the codes.** The common ones match what Claude already builds to (stairs 7 in and 11 in, ADA Table 208.2, the van space, the 98 in van clearance). Each value is read from its primary source before it becomes a check that can fail, not before.

## What it finds in the game

1. **The garage clearance bar is under code.** `kit_clearance_bar` hangs its bar at 2.10 m and says that is 7 ft, but 2.10 m is 6 ft 10.7 in. Item 5a asks for 7 ft (2.134 m) in a garage, and 8 ft 2 in (2.49 m) on the route to a van-accessible space. Both decks of The Branches have one van space. The fix is to hang the bar at 2.49 m over the decks' entries (P1 has 3.0 m clear), with the panel reading `CLEAR 8 FT 2 IN`.
2. **The 26 ft stair from the public deck has a guard lower than code, read from the script (not yet seen in a picture).** Its top rail is 0.95 m (37 in) over the nosings, with a second rail at 0.5 m. Item 2c asks for 42 in (1.067 m) on an open side outside a dwelling, and item 2b asks for a handrail 34 to 38 in high. The 0.95 m rail can be the handrail; a guard at 42 in is missing. The stair drops 8 m from the deck's edge.
3. **Already right**: six accessible stalls on each deck of about 160 (4a); stalls 2.75 × 5.5 m, which is 9 × 18 ft, and aisles 7.0 m (23 ft), within 22 to 24 ft (10); the stair's 7 in risers and 11 in treads (2a); P2's 3.0 m clear over P1 (5a). The van space's wider aisle (4b) is still not drawn, as the model says.

## Sources to treat with care

- Two links aren't the federal source: the "FHWA" Chapter 2C tables point to a California committee document, and `mutcd.fyi` is an unofficial copy. Check those values against `mutcd.fhwa.dot.gov` before relying on them.
- The note that UFC 4-730-10 was revised in November 2026 to raise the bay ceiling to 16 ft is not checked.
- The state lines are not checked: Michigan's building code dates, a 2025 Michigan MUTCD that "bars night speed limits", Indiana still on its 2014 code, and Indiana's 8 ft van aisle under IC 5-16-9-4. Indiana's rule matters if Oxgate is meant to be Indiana: a van aisle would then be 8 ft, not 5 ft.

## Not checked

- Whether the walk up the entry ramp from the public deck to the reservoir is no steeper than 1:12 (item 3a), if it is the accessible route.
