# The west end of the Cutting · 557

[Editable scaled drawing, A04](west_cut.svg) · 16 December 2026 · approved by walaby and assigned to Codex on Studio for this item. Walaby wants both empty flyovers, a plain turn across the median and a visibly ragged end to the pavement. Keep the old paint right up to the torn edge. Most drivers will turn off earlier. Spend detail on the silhouette and readability at speed. Break the edge up by eye and move on. No close-up polish pass. The dimensions below locate the work. They do not prescribe a fracture pattern.

## Try the west approach

From the repository root in an imported Godot 4.7 project, start a solo drive with the normal traffic settings.

```sh
godot --path . -- --solo --map=base:region --west-cut
```

The van starts westbound shortly before the yellow one-mile board. Pass under the local bridge and both empty decks. After the overhead sign, slow down and check for eastbound cars before crossing the darker patch. To walk the stack, approach the foot from the grass south of the highway at X −9930, Z 696. Follow the unpainted concrete up to the crossing at X −9650, Z 553. The default spawn stays where it was.

## The trip

Driving west out of Port Accord, you get the usual one-mile warning. The road still feels like an interstate under four levels of concrete. Then there is a big **TURN AROUND** sign. A short patch of newer asphalt joins the two carriageways. Turn left across it and drive back east. Straight ahead, big concrete barricades span the road. The stripes stop at different distances. Broken shoulder, loose aggregate, saplings, then woods. Two bands of younger growth follow the lanes into the trees. No explanatory plaque.

Keep the flyovers unstriped. Walk up the lower one from its southwest end and look back at the former road. The original close viewpoint on the far side of the new break is retired. Keep the walk on the city side. Do not lead the player past the barricades.

## Fit to the game

Measured on 1bef950a. In the west reach of [the region](../../mods/base/maps/region.json), only the Cutting and the existing raised local road intersect the site. No sparse block, lake, rail line, river or canal intersects the footprint. The town planning limits grant no additional land. Use only the west end of the road section [east_west](../../tools/map_sections.json). The road and flyovers fit inclusive squares **[−100..−94, 3..7]**. The western approach warning is in **[−83, 5]**. Keep the local bridge, country road, country terrain, spawn, north station plan, The Stub and The Branches unchanged. No country turnout or landscaping outside the road corridor in 557.

Use metres along the original centreline from (−10000, 560), increasing toward town. The westbound lanes are north of it.

| From old end | Centreline X, Z | At the road |
| --- | --- | --- |
| 1,697.34 m | −8303.10, 521.37 | FREEWAY ENDS 1 MILE on the westbound approach |
| 350 m | −9650, 553 | Existing crossing. Keep the local bridge at Y 28.4 |
| 220 m | −9780.04, 555.61 | Large TURN AROUND facing town |
| 168 to 128 m | −9832.03, 556.65 to −9872.03, 557.45 | Pave 40 m of the 4 m median. Interrupt the divider and its collision here. Retain the six lanes and shoulders |
| 88 m | −9912.02, 558.25 | Existing closure line. Make the surface end irregularly just behind it, then start the woods immediately |

The region boundary lies 50 m west of the old endpoint. The west closure measures from the pavement end. Other approaches still use the region boundary. Preserve that reference and the on/off behavior. Coordinate the visible closure with the existing one. Avoid an extra gate, an invisible ledge, trees on usable asphalt, a route through the broken part or a second closure farther into town. Keep the road geometry, solids and traffic consistent when regenerated and reloaded. A separate systems change belongs with Claudia if required. Preserve the original road when the perimeter rule is off.

## Stack alignment from the reviewed plan

Each row gives one cubic Bézier in world X,Z. The two middle pairs are the control points. Deck ends are unfinished. Lower deck starts at grade, with a continuous walkable surface. Preserve the existing road under both. Teal and rust on the sheet identify levels only. Use weathered concrete in the world.

| Deck | Start | Control 1 | Control 2 | End |
| --- | --- | --- | --- | --- |
| Lower | −9930,696 | −9837,696 | −9710,643 | −9650,553 |
| Lower | −9650,553 | −9590,463 | −9558,393 | −9440,336 |
| Upper | −9875,339 | −9770,379 | −9720,475 | −9650,553 |
| Upper | −9650,553 | −9580,631 | −9500,696 | −9395,730 |

At the crossing, the surveyed ground is about Y 21.9. Proposed deck surfaces are Y 35.9 and 42.9. Start with 12 m deck widths. Check clearances, parapets, support placement and grades against the actual surfaces. Keep traffic off both flyovers. From the foot climb 88 m to (−9843.22, 683.09). Check the sightline from 1.60 m up and again higher on the ramp. The earlier view from 88 m resolved very little of the old pavement. Judge the new tree bands in the game and keep openings in the foreground if needed.

## Turn check and references

The illustrated rear axle travels on a 9 m radius semicircle centred 150 m from the old end. At 0.5° intervals the four body corners fit within the existing 31 m footprint for the sedan, van, Borg 220 and 11 m bus. Largest sampled lateral reach is 13.25 m with 2.25 m left to the shoulder edge. The 7.25 m option asks more steering than the Borg allows. The sheet traces both bus rear wheels. This is a low-speed drawing check. Drive the turn in the game, including a late arrival, an occupied return lane, and the longest vehicle. Use a surface patch rather than forcing a tight curve through ordinary road point spacing.

- [FHWA MUTCD §2C.22](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=211) informed the advance warning. [§2B.75 and §2C.73](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=183) informed the end markers. The oversized message and concrete closure are fictional game treatments. Check visibility before the driver commits.
- [NCHRP 1043, exhibits 9.27–28](https://www.nationalacademies.org/publications/27069) informed the vehicle envelope check only. There is no roundabout here.
- [US Access Board R302 and R304](https://www.access-board.gov/prowag/technical.html) informed the clear approach and flush transition. Check usable width, slopes and surface continuity on foot. No public crossing over the interstate.

## One playable trip

**Studio · east_west · 557.** Pass if a player in the reloaded region can drive west under the two empty decks, read the signs in sequence, turn the van through the median once without reversing or clipping, return east, then approach the lower deck on foot from the south and climb back down without entering a live lane. Verify the closure from the road and the regrowth from above. Require `python tools/check_section.py east_west` to pass, include local driver, walker and overhead pictures, the game check, DEVLOG and push. Leave the independent sweep and walaby’s play verdict open. Repeat the closure treatment east and south in separate items after this trip works. The stack is west only.

## Reproduce the checks

Run these individually with no game window open. The ordinary section check covers the underlying map. The driving check runs on the streamed region and switches the perimeter off and back on. The camera list includes the sign approaches, both walk views and the break.

```sh
python3 tools/check_section.py east_west
godot --headless --path . --fixed-fps 60 --quit-after 23000 -- --host --map=base:region --port=27557 --west-cut-check
godot --path . -- --host --map=base:region --port=27558 --shots --views=res://staging/chatgpt/west_views.json --out=west --reach=25
```

Expect `SECTION east_west: PASS`, `WEST CUT: PASS` and pictures in `.test/west/`. A controller steers the actual van and bus. The bus waits for a test sedan to clear the return lane and starts its turn 7 m later than the van. The walker goes all the way up to the local crossing and back. The short climb gives a view of the regrowth. The overhead camera shows the torn pavement most clearly.
