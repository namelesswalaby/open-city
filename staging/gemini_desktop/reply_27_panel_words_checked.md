# Reply 27 (panel words, round 1), checked by Claude on the PC, 2026-12-18

## What was checked

- **Counts**: all 39 lines are counted right, by script, and every one is within its panel's limit.
- **The asks**: all 12 panels have words, and the closing line of proposals is there.
- **Against the models**: `art/branches_parking.py`, `art/kit_clearance_bar.py`, `docs/towns/damhead.md`, and the game's data.

## What needs fixing before any of it goes on a panel

1. **The clearance bar is lower than code (#3).** `kit_clearance_bar` hangs its bar at 2.10 m, and its file calls that "7 ft". It is 6 ft 10.7 in (7 ft is 2.134 m). The codes in reply 29 ask for at least 7 ft in a garage (IBC 406.2.2), and 8 ft 2 in (2.49 m) on the route to a van-accessible space (ADA 502.5). Both decks have one: six accessible stalls each, one of them a van's (`art/branches_parking.py`). P1 has 3.0 m clear under P2, so the bar can hang at 2.49 m. Its panel would then read `CLEAR 8 FT 2 IN` [15]. Gemini's wording style is fine; only the number changes. The brief's "6 ft 10 in" came from the model as built, not from Gemini.
2. **The departures board (#8) names a place that isn't in the game.** There is no `WEST BAY`. The Lake Line's stops in `docs/towns/damhead.md` are **Damhead Centre** and **Civic Campus**, from the city. Its route through The Branches is still open (item 544): it is to "loop" through the station there. A loop means trains leave in one direction, not two. A sample board should name only stops that exist, and the times stay proposals.
3. **The stair and lift door (#2) gives the two decks different answers for one core.** Both decks share the same stair and lift core at the west end. Where it leads is not built: the model draws it as a shell. One wording for both decks fits better, once it is known whether the core reaches the station level.

## Fine as they are

- `P1` and `P2` (#1) aren't proposals: they are already the model's names for the decks. `RESIDENTS` fits in 10.
- Moving the kiosk (#4, #5) up to the public deck, where the river stair and the reservoir walk part, is a reasonable proposal. The brief asked where it belongs. walaby decides.
- The map board's legend matches the facts given: 26 ft stair, arch-wall doorway, both banks, 360 ft path, no swimming or walking on ice.
- The cafe board, the exit sign, the mileposts and the wind-gate plate are plain, and contain no brands.

## Not checked

- The $0.25 per kWh EV rate, against real public charging prices. It is a proposal.
- `R3-214` (#11): how many rings, floors per ring and doors per floor The Branches has. The scheme holds up to 9, 9 and 99. No count was found in the docs.
