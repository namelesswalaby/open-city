`3dc5cdfd1` changes only `DEVLOG.md` and `project.godot`. The water implementation is already in its parent. The findings below concern the landing as stored in this commit.

## MEND — A boat can pass through visible land

`core/city.gd:3568–3650`, `mods/base/maps/region.json:9,406`

The playable squares end at z 10350. Beyond them, the scenery has no collision. At (-8614, 10400), its two neighbouring heights are 17 and -4 m, 200 m apart. Interpolation puts the picture **13.22 m above water**, while the lake cut puts the queried bed 4 m below water. W1 samples this very spot and accepts it.

After mending, check that a boat heading south here sees open water and that the drawn shore agrees with the solid shore across the entire west end.

## MEND — The boat check misses the most dangerous three seconds

`tools/oxgate_water.gd:710–741`, `tools/oxwater_guest.gd:392–420`, `DEVLOG.md:84536`

At x -8645 the driver brakes for 3 seconds and stops measuring clearance and grounding. That skips about 180 physics steps immediately beside the bank. Both host and guest checks have this gap. The reported zero grounded steps cannot cover the whole trip.

After mending, record every braking step and make a shallow patch just beyond the stopping point fail the check.

## MEND — The town check cannot detect an already lowered building corner

`tools/make_oxgate_water.py:515–519,630–634`, `DEVLOG.md:84532`

The check starts with the stored heights and compares them with another application of `lower()`. Protected corners are skipped. For example, lowering the furnace corner at (-8050, 9950) from 26.7 to 17 m in the stored map leaves a measured change of zero. It remains dry, 105.1 m from the line.

After mending, compare against heights independently generated before the lake cut. Make that 9.7 m fault fail.

## MEND — The steepest-bank walk takes a different path

`tools/oxgate_water.gd:585–605,811–845`

W9 finds the reported steepest point near (-6805.90, 10064.11). W7 snaps it to (-6796.4, 10064.4), **9.51 m away**, and chooses another direction. Halfway down the 66 m face, the two paths are 10.69 m apart.

After mending, carry W9's actual point and direction into W7. A narrow obstruction on that measured climb should fail the walk.

## MEND — The far-view check measures a different surface

`tools/oxgate_water.gd:500–522`, `core/city.gd:3497–3527`

W4 blends four corner heights. The renderer draws two flat triangles. At (-7087.5, 10312.5), W4 calculates **-1.05 m**, whereas the drawn triangle stands **3.88 m above water**. I found six sampled places in piece 4 where the two methods disagree about wet versus dry.

After mending, use the renderer's triangle diagonal and repeat the 260 m shore-error check.

## NOTE — All five new swimmer tests can be skipped

`tools/oxgate_water.gd:52,772–807`

There are 22 candidate starts, including five on piece 4. A missing start is skipped, and six successful swims anywhere suffice to pass. The other 17 candidates could therefore pass with zero swims on the new shore.

After mending, require the five intended piece 4 starts individually. Removing their deep water should fail W6.

## NOTE — The road named beside the west end is wrong

`DEVLOG.md:84538`, `mods/base/maps/region.json:62–63,66`

Measuring point-to-segment distances from (-8700, 10060), `row_6_1_west` passes **510 m** away. `row_6_1` and `col_-5_1` both end 826.2 m away. The entry omits the nearest road and assigns its distance to another.

After mending, check the west face from all three roads within 1 km.

## NOTE — Two copies of the long shoreline add work across hundreds of squares

`tools/make_oxgate_water.py:450–457`, `core/earthworks.gd:103–112,139–145,262–272`, `core/city.gd:3442–3451`

The cut and roll each carry the same 496-point line. I counted 480 open-country squares in the western 20-column strip of the cut's bounding box. Each uncached plan scans both lines, at least 476,160 segment visits across those squares. The far-ground skirt also asks for 100 height samples per affected square.

After mending, compare load time and square-building time with shared shoreline calculations. Preserve the two different face widths.

## CHECKED — The stored seam is open

`mods/base/maps/region.json:19,405–407`, `tools/make_oxgate_water.py:693–711`

I reconstructed the 286 seam samples at x -6700. The nearest is 164.65 m inside the boundary, comfortably beyond the 66 m face. The six surrounding stored corners are all -4 m. The version also agrees at `project.godot:14` and `DEVLOG.md:84521`, both 0.1.897.

After any mend, retain those depths and confirm the artificial seam reef still fails.

## NOT CHECKED

- Live rendering, collision, swimming, driving or boat handling.
- Host and guest behaviour in a running session.
- Actual load times, frame costs or memory use.
- The recorded test runs and fault results through execution.
- Doors, steps and building models. This landing adds none.
