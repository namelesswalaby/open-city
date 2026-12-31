# Outer South-West: Old Wyrlstone and the mile-road crossroads

Built from [`sw_spec.md`](sw_spec.md) sections 1.2 and 2.3. The squares are written by `tools/make_sw_rural.py`; do
not edit the scenes by hand. No square has streets.

## Old Wyrlstone (`i = -80..-76, j = 0..2`)

Open ground, farmed again: an orchard with a farm stand, a farmstead (house, elevator, shed), seed plots, three
mobile homes, a row of fence and pines as the buffer to the robot works, back pasture, the old concrete footings and
a chimney, a stock pond with a water tower, and a belt of trees before the motorway. Rows 3 and 4 are left empty:
their corners would come within 120 m of the motorway at z = 500.

## The crossroads

- **Outcrop A, "Park Road Crossing"** (`i = -49..-48, j = 15..16`, where `row_1_1` meets `col_-3_1`): the Omni Mart,
  a bus shelter, a gravel pull-off.
- **Outcrop B, "Co-op Corner"** (`i = -33..-32, j = 55..56`, on `col_-2_2`): grain elevator and silo, a filling and
  charging stop, an automated greenhouse cluster.

## Left as it is

- **The wild South Wend bluffs** (`i = -16..-2, j = 82..95`) have nothing on them; the maker's check holds that.
- **The two boat launches (spec 2.3) are not built.** The spec asks for a swim-out apron 1 m high or less at
  `(-1150, 3800)` and `(-1520, 7450)`. The banks there stand 2 to 4 m over the water, so a launch needs the ground
  cut down in the map maker, which is a terrain job of its own.
