## MEND — The new bank lowers land inside the fairgrounds

`tools/make_oxgate_water.py:331–346, 578`  
`mods/base/maps/region.json:396–397`

Compared the committed heights with the parent commit against the fairgrounds polygon. Nine corners inside it dropped. At `(-6250, 9950)` the ground fell from 24.8 m to 19.58 m, a **5.22 m drop**.

The protection check passes because it compares the earthwork against heights the bench has already lowered.

After mending, check every protected corner against its height before the bench is applied. Confirm the fairgrounds remain unchanged and the bank stays within 27.5°.

## MEND — A submerged inland corner passes the complete check

`tools/make_oxgate_water.py:339–346, 480–482, 540`

In an in-memory copy, I changed the corner at `(-6650, 9950)` from 17.69 m to −4 m. The checker counted 94 bench corners instead of 95 and returned **PASS**. The damaged corner excludes itself from the expected bench because its stored height is already below 17 m.

After mending, repeat that 21.69 m drop and require a failure identifying the corner. Check the expected heights independently of the stored bench.

## NOTE — The slope check misses 150 m of the west bank

`tools/make_oxgate_water.py:679–688`

The west bank runs from z 10060 to 10450, a length of 390 m. The slope sampling starts at z 10300, leaving the southernmost **38%** unchecked. The separate bank check measures the top and foot there, which cannot establish the steepest point between them.

After mending, sample the full bank and introduce a steep section near z 10400 to prove the check catches it.

## CHECKED — Both water joins and the sampled bank

`tools/make_oxgate_water.py:637–656, 675–697`

The committed map passed the numerical checks using the committed plan data. All 507 samples at x −3400 and 234 at x −4900 measured −4 m. Piece 3's steepest sampled bank measured 26.6°, within the 27.5° limit.

After mending, retain both seam checks and repeat the slope measurements.

## NOT CHECKED

- Live rendering, collision, swimming, boat travel and distant terrain transitions.
- Host and guest agreement.
- Runtime cost of the two shoreline polygons growing from 308 to 397 points each.
- DEVLOG claims. This commit contains no DEVLOG change.
- Full plan-module initialization. The numerical review loaded the required plan definitions directly from the commit.
