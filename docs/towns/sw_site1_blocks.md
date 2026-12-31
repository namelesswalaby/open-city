# Outer South-West, Site 1: the converted-housing quarter

Built from [`sw_spec.md`](sw_spec.md) section 2.1. The squares are written by `tools/make_sw_site1.py`
(shared code in `tools/sw_common.py`); do not edit the scenes by hand.

## Where it stands

The spec's footprint is `i = -41..-26, j = 6..14`. The quarter takes a compact part of it, `i = -35..-32,
j = 12..14` (x -3550 to -3150, z 1150 to 1450), and leaves the rest open country.

**No road reached the footprint.** The carved map ends the mile road `row_1_1` at x = -4850, and the motorway and
its ramp to the north have no way down to the ground. So `join()` in the maker carries `row_1_1` 1.5 km east
along z = 1550 to x = -3350, and one street (`main_roads()`) runs from there up to the quarter. Row `j = 5` is
untouched. Site 2's north frame, which the spec takes to be `row_1_1`, is this same stretch.

The front of the quarter therefore faces **south**, not north to the ramp as the spec's "front gate" suggested.

## The squares (west to east, north to south)

| | i = -35 | i = -34 | i = -33 | i = -32 |
|---|---|---|---|---|
| j = 12 | West Court: two garden flats | North Walk: three fourplexes | North Row: two fourplexes | Social Services and Job Center |
| j = 13 | West Wing: converted mill flats, back yards | Garden Yard: beds, shelter, playground | Family Flats: county home flats | Community Clinic |
| j = 14 | South Wing: converted school flats, parking | Courts: two basketball courts, fourplex | Front Gate Bus Loop, welcome kiosk, Omni Mart | Community Food Pantry |

- The old perimeter masonry is a broken brick wall on the outside edges, in 11 m lengths, part of it taken down to
  garden height, with murals on some of the full-height lengths. No wire.
- Buildings are the painted kit and Oxgate conversion models. The three Omni Mart painted models and their
  `painted.json` night entries are copied unchanged from `port/nw-outcroppings`, so the two branches merge cleanly.

## Not done

- **Interiors are the models' own.** `walk_in` is set as Oxgate sets it; nothing new is furnished, so the clinic
  and job center do not meet the Gully's "no dead interiors" bar.
- No residents, staff or police are placed, and the bus loop has a parked bus but no route.
- No look pass in a window: the Mac's checks say it loads, not that it looks right.
