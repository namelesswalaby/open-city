# The rest of the cars, after the sample sedan

A plan, from reading our own files at 4811b50bd on 2026-12-22. Nothing was built and no game was started. It follows [cars, measured](cars_measured.md). **[I]** is our judgment.

**Two things to settle first**
1. **The Borg 220 is in traffic by mistake, and it is the dearest car we have.** The log entry that added it (Windows 215) says it is "not in traffic (no `traffic_share`)". But a file with no `traffic_share` counts as 1, the same as the sedan. By the rules it is 31% of cars downtown and 33% at the capitol, at 124 surfaces against the sedan's 49. What keeps a vehicle out is `"no_ambient": true`, which its file does not have. That one line would take the average downtown car from 71 surfaces to 47, with no art. If walaby likes seeing it on the road, a small share does nearly as much.
2. **One sheet needs a paint mask.** Our painted shader tints a whole surface at once, and only for the role `wall`. A car's body needs its paint, its roof color and its untinted trim on one surface. That is a small shader change with a mark on each corner, and it belongs in the sample.

## Every road vehicle

Placed is how many times our block, map and set files name it. Traffic is its share downtown, by the rules.

| Vehicle | Model | Triangles | Surfaces | Parts | Seen | Budget: triangles / surfaces |
|---|---|---|---|---|---|---|
| Sedan | its own | 2,224 | 49 | 19 | 43% of traffic, 300 placed | 2,200 to 2,600 / 24 |
| Borg 220 | its own, with the pickup's cab | 9,588 | 124 | 22 | 31%, none placed | 3,500 / 28 |
| Van | its own | 1,080 | 37 | 17 | 20%, 23 placed | 1,800 / 22 |
| Pickup | its own | 3,628 | 65 | 19 | 6%, but 68% in the farm town, 152 placed | 2,400 / 21 |
| Police car | sedan | 2,224 | 49 | 19 | patrols, level 1 and 2, 4 placed | the sedan's |
| Bus | its own | 2,296 | 35 | 14 | on its route | 2,400 / 17 |
| Police van | van | 1,080 | 37 | 17 | level 3 | the van's |
| Ambulance | van | 1,080 | 37 | 17 | calls, 2 placed | the van's |
| Fire engine | van | 1,080 | 37 | 17 | calls, 2 placed | the van's |
| County cruiser | Borg 220 | 9,588 | 124 | 22 | level 4 | the Borg's |
| SPI car | Borg 220 | 9,588 | 124 | 22 | level 5 | the Borg's |
| Army truck | pickup | 3,628 | 65 | 19 | level 6 | the pickup's |
| Switchback | its own | 2,716 | 59 | 19 | special, 1 placed | 2,600 / 24 |
| Ridgeback | its own | 2,500 | 50 | 17 | special, none placed | 2,400 / 20 |
| Ridgeback Trail | its own | 3,612 | 51 | 17 | special, none placed | 2,600 / 21 |
| Motorcycle, dirt bike | their own | 496, 472 | 15 | 4 | special, none placed | 600 / 6 |

**Four models cover eleven of the seventeen**: sedan, van, pickup and Borg. Police lamps and signs are added by the game and are not counted. Every one also gets a far shape of 100 to 250 triangles on one surface.

## The shared sheet

**It fits 512 x 512**: 51 pieces fill 66%, checked by laying them out with no overlaps. That is 171 kB on the graphics card, once, for every vehicle. At 256 each piece is half the size, and a wheel face would be 32 pixels.

| Piece | How many | Size |
|---|---|---|
| Body paint, white, clean at the top to dirty at the sill | 1 | 128 x 128 |
| Underside | 1 | 128 x 128 |
| Wheel faces: 2 sedan, van, pickup, Borg, bus, trail, bike | 8 | 64 x 64 |
| Headlights: square, split, round, truck, bus, bike | 6 | 64 x 32 |
| Taillights, indicators, reversing lamps | 8 | 32 x 32 |
| Grilles | 4 | 128 x 32 |
| Vents | 2 | 64 x 32 |
| Seats: cloth, vinyl, bus | 3 | 64 x 64 |
| Door linings | 2 | 64 x 64 |
| Dashboards: car, truck | 2 | 128 x 64 |
| Dials | 2 | 64 x 32 |
| Engine, pickup bed | 1 each | 64 x 64 |
| Tread: road, off-road | 2 | 128 x 32 |
| Plates | 2 | 64 x 32 |
| Beacons | 2 | 32 x 32 |
| Chrome, black trim, rubber, bare metal | 4 | 32 x 32 |

The steering wheel is left out because it belongs to the driver's model. **The third that stays empty is room for later cars.**

## What each needs of its own

| Vehicle | Its own |
|---|---|
| Sedan | one 256 sheet, as in the sample, for badge, strips and soft shadows |
| Police car | a 128 door shield and stripe over the sedan |
| Van | a 128 panel: ribs, rear door seams. The company badge stays as it is. |
| Police van, ambulance, fire engine | one 256 sheet between them: stripes, cross, lettering, painted lockers |
| Pickup | tailgate and badge, 128. The army truck needs a stencil only. |
| Borg 220 | 256: tailgate lettering, badges, cladding, wheel spokes |
| County cruiser | the tan and brown split, and a shield, 128 |
| Bus | a 256 side: belt, door seams, inside panels. Its route signs stay as they are. |
| Switchback, Ridgebacks | a 128 badge and stripe each |

**A fire engine is a red van today.** A real one, with a ladder, would be a new model, and no new vehicle is started before January 3. Painted lockers and a painted ladder are what fits before then [I].

## The order

| | Do | Why here |
|---|---|---|
| 0 | Take the Borg out of traffic, or give it a small share. Give the van, pickup and Borg the sedan's far mesh. | No art. The pickup's far mesh is already the next item after 799. |
| 1 | The shared sheet, the paint mask and the sample sedan | Everything waits on it |
| 2 | Police car | The sedan with a shield: the cheapest car on the list |
| 3 | Van, then its three liveries | One model, four vehicles, and the plainest shape we have |
| 4 | Pickup | 152 placed. Its cab is also the Borg's, so this does part of the next one. |
| 5 | Borg 220, then county and SPI | The largest saving a car: 124 surfaces to 28. **Goes to second if it stays common in traffic.** |
| 6 | Bus | One at a time on the road, and already the cheapest for its size |
| 7 | Switchback, Ridgebacks, bikes | Rarely seen |

With steps 1 to 5 done, the average car downtown goes from 71 surfaces to about 25 [I].

**For each**: keep every part's name and joint, look at 5, 15 and 58 m in play, ram it, take a part off, and check a guest sees the same. One vehicle, one commit.

## Not checked

- Traffic shares are worked out from the files, not counted in a running game. Patrol cars come on top.
- A block used twice on the map is counted once.
- Surfaces after painting are counted on paper. No frame time was measured.
- The triangle budgets are judgment, from San Andreas's 2,300 to 3,300 a car.
- How a player comes by the Switchback, Ridgebacks and bikes was not traced.
- The 512 picture sizes have not been looked at in play.
