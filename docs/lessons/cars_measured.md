# Cars, measured

How older city games build a car, read from copies walaby owns, on 2026-12-22, and held against ours. It ends with a plan for one sample car, the sedan.

Files were read where they sit. Nothing was copied, converted or added to the project, no lock was broken, and no game was started. Our own figures are from 4811b50bd.

**How to read it.** Plain numbers are read from the files. **[P]** is published by others. **[I]** is our inference. "a / b / c" means the low tenth, the middle and the high tenth. A *draw* is one surface sent to the graphics card.

## The short answer

- **Our sedan has enough triangles.** It has 2,224. San Andreas's ordinary sedans have 2,652. What ours lacks is **paint**: San Andreas puts ten small pictures on a car and ours has none.
- **It costs too many draws for what it shows.** 49 surfaces, because each flat color is its own surface. One painted sheet brings that to about 24 without losing a single moving part.
- **Ours is a box where theirs is a curve.** Both spend about 920 triangles on painted bodywork. Theirs go into rounding the hood, roof and corners. Many of ours go into arch lips and raised strips on flat sides.
- **Most of what reads as detail is painted**: grille, lamp insides, spokes, tread, seats, dials, engine, underside and dirt.
- **Keep every separate part we have.** Our damage is better than theirs: panels dent in two steps, crack, and come off one by one.
- **The biggest saving is moving cars.** Our one-mesh far car works only for a parked, unhurt sedan. Every older game here simplifies cars in traffic too.

## Which games

| Game | Read? |
|---|---|
| San Andreas, original PC game | Yes: all 143 road vehicles |
| GTA III, original PC game | Yes: all 52 |
| Bully: Scholarship Edition | Yes: seven road vehicles |
| Sleeping Dogs: Definitive Edition | Yes: 78 bodies at up to three distances (boats and motorcycles among them), 45 wheels. Its image sizes were not matched to cars. |
| L.A. Noire | Partly: 122 vehicles, but near and far versions sit together in one file |
| Watch Dogs 2 | Opened, but its cars were not found. Only part of its archives was searched. |
| Vice City | Not installed |
| New Vegas | Skipped: nothing in it drives |
| GTA IV, V and Red Dead Redemption | Not installed, or locked |

## 1. Triangles, distances and pictures

| | Near | Middle | Far | Draws near | Draws far |
|---|---|---|---|---|---|
| GTA III, all road vehicles | 773 / 1,243 / 1,441, plus 110 a wheel | wheels only, 52 | 60 / 90 / 147 | 20 / 37 / 47 | 3 to 6 |
| San Andreas, all | 2,310 / 2,785 / 3,260 | none | 60 / 80 / 140 | 39 / 60 / 74 | 2 to 6 |
| Bully, seven | 1,408 to 2,889 | not found | not found | 22 to 32 | |
| Sleeping Dogs, body alone | 3,536 / 4,707 / 5,370 | 1,149 / 1,322 / 1,642 | 106 / 229 / 336 | 3 / 6 / 7 | 2 to 3 |
| Sleeping Dogs, each wheel | 762 | 258 | 38 | 1 | 1 |

The five kinds asked for:

| | San Andreas near / far | GTA III near / far | Ours near / far |
|---|---|---|---|
| Sedan | 2,652 / 60 | 1,219 / 84 | 2,224 / one mesh, same triangles, parked only |
| Pickup | 2,566 / 110 | 1,185 / 90 | 3,628 / none |
| Van | 2,581 / 55 | 1,287 / 88 | 1,080 / none |
| Police car | 2,816 / 70 | 1,358 / 160 | the sedan, repainted, plus lamps / none |
| Bus | 2,619 / 147 | 1,371 / 162 | 2,296 / none |

GTA III's figures leave out its wheels, which are kept in a separate shared file. San Andreas's include all four.

**Where they swap.** Modders' notes give San Andreas **70** units for cars, and 150 for trains and planes, on its normal setting [P]. A unit is a meter there. Ours swaps at 60 m. Nothing we could read gives the distances for the others.

**Pictures.** A San Andreas car has **two of its own** in the middle case: one 128 pixels square for the inside, one 64 for the wheel. It borrows about eight more from one shared set used by nearly all 143:

| Shared picture | Size | What it carries |
|---|---|---|
| Body sheet | 256 | grille, vents, engine, underside, chrome, plain white for paint |
| Dirt | 256 | road dirt, streaks and scratches |
| Lamps | 128 | headlight and taillight insides, lit and unlit |
| Tires | 128 x 64 | tread and side wall |
| Steering wheels | 128 | eight kinds |
| Dials | 32 | gauges |

GTA III does the opposite: about seven pictures of its own per car. The later game got richer cars by sharing.

## 2. Shape or paint

From San Andreas's sedan, drawn in plain shading so that only the shape shows:

| | Theirs | Ours |
|---|---|---|
| Door gaps | shape: a thin gap between real panels | shape, the same |
| Handles | shape, a shallow recess, about ten triangles | shape, two boxes |
| Side strips | paint and one crease | shape, raised boxes |
| Grille | one recessed box, **slats painted** | shape, slats modeled |
| Headlights and taillights | flat panes, **insides painted** | boxes in four plain colors |
| Wheel | round tire, **spokes painted** on a flat disc | round tire, spokes modeled |
| Badges, plates | paint | plate is a box, no badge |
| Seats, door linings, dashboard | simple boxes, painted: 177 triangles | plain boxes, no paint |
| Underside, engine | one painted panel each | plain dark |
| Window frames | shape | front and center only |

Where the triangles go, per car, over 18 San Andreas sedans: **bodywork 34%, frames, trim and underside 32%, wheels 22%**, inside 7%, lamps 3%, glass 2%. Ours: bodywork 41%, tires and hubs 23%.

## 3. Coming apart

| | San Andreas | Bully, GTA III | Sleeping Dogs | Ours |
|---|---|---|---|---|
| Separate pieces, near | 11 / 15 / 17 | 8 to 12 | body, wheels, a few doors | 19 |
| Panels with a damaged twin | up to 9: hood, trunk, doors, bumpers, windshield | the same, and front wings | not found | none needed |
| Triangles for the twins | 255 / 535 / 701 | 332 to 748 | | 0 |
| Dents | swap to the twin | swap | not found | the real panel is pushed in, two steps |
| Glass | swaps to a cracked picture | the same | | cracks, then bursts |

- **The twin costs memory, not drawing.** Only one of the two shows at a time. It adds about a quarter to a sedan's triangles.
- **Their twins show things ours cannot**: a torn hood with the engine under it, bare metal in a door.
- **Ours needs corners to dent.** Denting moves the corners a panel already has. Our hood is 36 triangles and theirs is 62, so ours can only fold in a few places. **Rounding a panel also makes it crumple better.**
- **A dented panel stops being shared**, in ours: each gets its own copy of the shape. Nobody has measured what a pile-up costs.

## 4. Color, dirt, rust, shine, and variety

- **Paint is a marked color.** San Andreas marks the bodywork with two special colors, and the game swaps in the real ones. The white parts of the picture take the paint, and its dark lines stay dark. Our painted walls tint a whole surface (`TINTED_ROLES` in `core/look.gd`), so a car with paint, roof and trim on one surface needs a small mask added first.
- **Colors are chosen, not random.** 127 colors in the whole game and up to **8 pairs per model**. Ours picks any hue, then ages it by district. Real streets are mostly white, gray, black and silver [I].
- **Dirt is one shared picture** over the lower body, the same one for 121 of 143 vehicles. Ours has no dirt.
- **Rust** had its own small picture in GTA III, on nine vehicles.
- **Shine** is a small painted reflection laid over the body, 128 pixels, not a real one. GTA V leaves cars and people out of its reflections altogether [P].
- **Variety is cheap extras.** 42 of the 143 have one to six optional pieces, such as a roof rack, of which the game picks some.

## What ours costs

| | Triangles | Parts | Surfaces | With one painted sheet [I] |
|---|---|---|---|---|
| Sedan | 2,224 | 19 | 49 | 24 to 30 |
| Pickup | 3,628 | 19 | 65 | about 21 |
| Van | 1,080 | 17 | 37 | about 22 |
| Our big pickup (`borg_220`) | 9,588 | 22 | 124 | about 32 |
| Bus | 2,296 | 14 | 35 | about 17 |

- **Parked sedan**: 49 draws up close and drawn again for its shadow, then **1** past 60 m. On Oxgate's Main that took 734 draws off the frame (Iteration 826).
- **Driven sedan**: 49 draws at **every** distance, plus 11 for the driver out to 140 m. So are all pickups, vans, police cars and buses, parked or not. A pickup drops its cab detail at 30 m, which leaves 44.
- **The far mesh keeps all 2,224 triangles.** It saves draws, not triangles.
- **`borg_220` alone costs two and a half sedans.** 612 of its triangles are lettering on the tailgate, and that is a job for paint.
- `art/MODELLING.md` still says a car is 600 to 1,000 triangles. Three of the five are well past it.

## The sample: one sedan

**The aim**: the same car, at the same size, with the same 19 parts and joints, that costs half the draws and looks twice as made.

**Budget**

| | Now | Sample |
|---|---|---|
| Triangles, near | 2,224 | 2,200 to 2,600 |
| Surfaces, near | 49 | **24** |
| Far, past 60 m, parked **or driven** | 1 surface, 2,224 triangles, parked only | 1 surface, 100 to 250 triangles |
| Pictures | none | one 256 sheet of its own, one 256 sheet shared by every car |

**The 24 surfaces**: chassis and its glass (2), hood, trunk, two bumpers (4), four doors and their glass (8), windshield and rear window (2), four lamps (4), four wheels (4). Lamp surrounds and grille belong to the chassis sheet.

**Model it**
- A rounded hood, roof, trunk and shoulders: two or three more rows across each, shaded smooth.
- Nose and tail corners that turn, not a square edge.
- Window frames all the way round, and a real gap around each door.
- Wheel arches as an edge in the panel, not a strip laid on top.

**Paint it**
- Its own sheet: seats, door linings, dashboard, grille slats, badge, strips, a soft shadow under the sills and in the gaps.
- The shared sheet: lamp insides, tire tread, three or four wheel faces, dials, plates, engine, underside, dirt.
- Take the modeled slats, wheel wedges, side strips and dial boxes away. That pays for the curves.

**Keep apart**, because the game moves or breaks them: hood, trunk, four doors, both bumpers, windshield, rear window, four lamps, four wheels. Keep the names and joints exactly, since the police car uses the same figure. Keep `paint` and `roof` recolorable, and glass and lamps on their own surfaces, since the game makes one see-through and the other glow.

**What a player would notice first** [I]: the wheels and lamps, then the rounded hood in low sun, then the inside through the glass, then dirt along the sills.

**In this order**
1. Build the shared sheet and the sedan's own, drawn by us in the painter the buildings use.
2. Repaint the sedan as it is. Compare in play at 5, 15 and 58 m.
3. Then round the panels, and ram it until the hood folds.
4. Build the simple far shape, and let driven, unhurt cars use it past 60 m, with their lamps still lit.
5. Only then the police car, the pickup and the van.

**It passes if** the sedan is at 24 surfaces or fewer, both paint colors still change, every part still dents and comes off, a guest sees the same, and nobody spots the swap at 60 m.

## Not checked

- Nothing was built or tried. Surface counts for a painted sedan are counted on paper.
- What any of this saves in milliseconds. Draw counts are from the Mac's census, not a timed run on the Windows PC.
- Whether a rounded panel dents well at the present depth of 6 cm a step.
- Swap distances in GTA III, Bully and Sleeping Dogs, and any far car in Bully.
- L.A. Noire's cars hold 23,000 / 30,000 / 33,000 triangles a file with all distances together. The near car alone was not separated.
- Published triangle counts for GTA IV, GTA V and Red Dead Redemption cars: two searches found none worth trusting.
- How San Andreas steps through its dirt levels.

**Published sources [P]**: [car draw distance](https://wiki.multitheftauto.com/wiki/SetVehiclesLODDistance), [color pairs](https://gtamods.com/wiki/Carcols.dat), [GTA V's reflections](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study/).
