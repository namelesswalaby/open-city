# Orders for the cars after the sample sedan

Written on 2026-12-22 at 13:14, from the sample at b1803e0fd (`oxgate/car-sedan`), `oxgate/town` and main. Nothing was built and no game was started. **None of these starts until walaby has said yes to the sedan.** The plan behind them is [the rest of the cars](cars_rest_plan.md); where the two differ, this one is right.

**Two jobs come first, and one shape decision changes the counts.**

1. **One hand on the shared sheet.** The 512 sheet and the tools that build a painted car (`Panel`, `spot`, `materials`, `write`) live inside `art/sedan_painted.py`, and running it builds the sedan. Move them to `art/lib/oc_car.py` and paint all the new pieces below in that one commit. Otherwise four builders repaint one picture. Only the police car can start without this.
2. **The far shape has to be wired.** `core/far_car.gd` makes a far car by melting the near one down to its flat colors. On a painted car that throws the picture away and keeps all 2,338 triangles. It must load `<model>_far.glb` instead. Item 833 does not name this.
3. **Dials that light stay surfaces of their own.** The game lights `needle` and `marking` in the pickup and the Borg, and `lamp` in the bus, by surface name. So the pickup is 23 surfaces, the Borg 31 and the bus 19, not the 21, 28 and 17 I planned.

## For every car

- **The mask.** Corner alpha 1 takes the car's color, 0.5 the roof's, 0 keeps the picture's own. It is one value a face. **A white door or a yellow stripe on a colored body needs faces of its own at 0**, or the body's color stains it.
- **Surfaces by name**: `paint` (the car's own sheet), `fittings` (shared), `glass`, `headlight`, `taillight`. The game finds them by these names, to color, light, crack and wet them.
- **Keep** every part's name, its parent and its joint, the overall size, the front, and the wheels' places. The parts are listed in `art/data/<name>.json`.
- **New files beside the old**: `<name>_painted.glb`, `<name>_painted_far.glb`, their records, sheet, guide and layout. The old model stays until walaby has seen the new one in play.
- **Far shape**: 100 to 250 triangles, 1 surface, on the car's own sheet.
- **Must still work**: `crash`, `cardamage`, `farcar`, `carnight`, `vehicles` and `wreck`, seen by a guest too.
- **Pictures to show**: front corner and back corner; side on beside the old one, in the same light; doors and bonnet off; the driver's view; near and far at 58 m; three body colors in a row, to prove the mask. Then the same car in play, by day and on a wet night.
- **One car, one commit.**

**The shared sheet's fifteen places never move again**: wheel, tread, headlamp, tail lamp, seat, back seat, dashboard, dials, engine bay, underside, carpet, roof lining, wheel housing, dark plastic, seat cloth. The bottom, from row 352 down, is empty. It holds, and is full with:

| New piece | Pixels |
|---|---|
| Wheels: van, pickup, Borg, bus | 104 x 104 each, in a row |
| Headlamps: van and pickup, Borg, bus | 96 x 40 each, under them |
| Tall tail lamp, on its side | 120 x 40 |
| Bus seat; bus floor | 56 x 72 each, down the right edge |

## 1. Police car

- **Budget**: 2,400 triangles, 24 surfaces, far 140. The lamps on the roof are the game's and not counted.
- **Who drives it**: patrols, wanted level 1 and 2.
- **Make it** from the sedan's own script, with a switch for the livery. No new shape.
- **Files**: `police_car_painted.glb`, its far shape, and a figure of its own, `figures/police_car.json`: the sedan's figure with the new model named. Today the patrol car borrows `base:sedan`.
- **Parts and joints**: the sedan's 19, untouched.
- **Shape**: only the cuts between colors. The four doors become faces at alpha 0.
- **Paint**: a 256 sheet with the sedan's layout. White doors with a shield of our own and POLICE; a unit number on the boot and the front wings; plain steel wheels are not possible, since the wheel is the shared one.
- **Color**: body `#1f2a44` and roof `#e8e8e8` come from its file and stay there. So the bonnet, wings and boot stay at alpha 1, the roof at 0.5.
- **Lettering on the wings and boot** is on the tinted body: give it a small face of its own at 0.
- **Shared pieces**: every one the sedan uses, nothing new.
- **Keep clear**: the roof between x -0.65 and 0.65 at z -0.2, where the two lamps sit at 1.63. Do not raise or lower the roof.
- **The far shape** needs the white doors too: they are what says police at 58 m.
- **Must still work**: siren and lamps, the map mark, the wreck. A burnt patrol car's white doors must go black with the rest: at alpha 0 the game's tint does not reach them. Ask item 833 for it.
- **Extra picture**: beside a dark blue sedan at 15 and 58 m. If you can't tell which is the police, it is not done.

## 2. Van, and its three liveries

- **Budget**: 1,800 triangles, 22 surfaces, far 120. One shape, four sheets.
- **Who uses it**: the van (20% of downtown traffic), police van, ambulance, fire engine.
- **Files**: `van_painted`, `police_van_painted`, `ambulance_painted`, `fire_engine_painted`, a far shape each, and three new figures copied from `figures/van.json`. All four borrow `base:van` today.
- **Parts and joints**: 17: chassis, bonnet, four doors (two at the front, `door_bl` and `door_br` at the back), two bumpers, windscreen, four lamps, four wheels.
- **Shape**: rounder nose and roof edge, wheel arches, a proper step and mirrors, a dash and two seats, the bare ribbed load space behind.
- **Paint**: ribs, the sliding door's rail and seams, rear door hinges, handles, the sill's dirt.
- **Sheet**: 512 x 256 each. Its tall flat sides do not fit 256 at the sedan's sharpness.
- **Livery**: a whole sheet each, same layout. My plan had one sheet between them laid over the van; that would add a surface to every part.
- **Police van**: navy body from its file, white doors at alpha 0, POLICE, the car's shield.
- **Ambulance**: its body is near white, so a red band can be painted straight on. AMBULANCE; a cross of our own and never a red cross on white, which is protected.
- **Fire engine**: red from its file; white band and lettering on faces at 0; lockers and a ladder **painted**. It is still a van.
- **Shared pieces**: seat, dashboard, dials, tread, carpet, wheel housing, dark plastic; the new van wheel, truck headlamp and tall tail lamp.
- **Keep clear**: on the plain van, a flat empty square 1 m wide on each side, centered 1.25 up and 0.6 behind the middle, no further out than 1.0. The Megacorp badge is stuck there.
- **Keep** the roof's height: the liveries' lamps sit at 2.13 to 2.18.
- **Must still work**: the `livery` check; both back doors open and come off; the fire engine's hose.
- **Extra picture**: all four in a row, side on, and the plain van with the badge.

## 3. Pickup

- **Budget**: 2,400 triangles, 23 surfaces (19 past 30 m), far 160. Today 3,628 and 65.
- **Who uses it**: 152 placed, 68% of the farm town's traffic, and the army truck.
- **Files**: `pickup_painted`, `army_truck_painted` and a figure for it, a far shape each.
- **Parts and joints**: 19: chassis, bonnet, two doors, tailgate, two bumpers, windscreen, rear window, four lamps, four wheels, `cab`, `steering_wheel`.
- **The cab is where the saving is**: 2,092 triangles on 19 surfaces. Make it about 700 on 3: `fittings`, `needle`, `marking`. The dashboard's face is paint, its hood and glovebox shape.
- **Dials**: the faces are paint. Leave the painted needles out, and keep the real needles and tick marks as shapes, or they won't light blue at night.
- **Steering wheel**: today 340 triangles. 120 will do. It uses dark plastic.
- **Shape**: the bed, open, with its wheel boxes and thick sides; arches; the step in the roof; mirrors.
- **Paint**: bed ribs and scratches, tailgate lettering, door seams, rust at the sill.
- **Sheet**: 256. The army truck has its own, the same layout: dull, a stencil number, no chrome.
- **Shared pieces**: seat, dashboard, tread, underside, engine bay, roof lining, dark plastic; the new pickup wheel, truck headlamp and tall tail lamp.
- **Keep clear**: the bed's floor at 0.78 and 1.64 by 2.1 inside. Things ride in it, on the game's own boxes.
- **Must still work**: `cab` and `steering_wheel` vanish past 30 m; the driver's hands meet the wheel; a load stays in the bed; `cabin_lights`.
- **Extra picture**: the driver's view at night, dials lit, and the bed from above.

## 4. Borg 220, county and SPI

- **Budget**: 3,500 triangles, 31 surfaces (27 past 30 m), far 200. Today 9,588 and 124.
- **After the pickup**: it has the same cab. Take the pickup's finished one, stretched to 1.88 m long.
- **Files**: `borg_220_painted`, `county_cruiser_painted` and a figure for it. **SPI needs nothing**: it is this truck, black and unmarked, on purpose.
- **Parts and joints**: 22: the pickup's 19, plus `grille`, `door_rl` and `door_rr`. The rear doors hinge at the **back**.
- **Where the triangles go now**: the four wheels take 2,832, the chassis 2,080, the tailgate 612, the grille 516. A wheel should cost about 200, the tailgate 40, the grille 60.
- **Shape**: the big outline: flares, winch bumper and its two rings, bonnet scoop, step bars, the badge's shield on the grille.
- **Paint**: bolts, lugs, spokes, vents, grille mesh, light bars, dark metal band, tailgate lettering.
- **Lettering and badge** come from `art/lib/borg_badge.py`, so the truck matches the billboard.
- **Sheet**: 256. The dark band and lower armor are at alpha 0, the body at 1.
- **County**: tan `#c2b08e` with the brown `#3b2f20` that its file already gives as the roof color. Paint the lower body at 0.5 and it comes out brown with no new color. SHERIFF and a star of our own on the doors, on faces at 0.
- **Shared pieces**: seat, back seat, dashboard, tread, underside, engine bay, dark plastic; the new Borg wheel, Borg headlamp and tall tail lamp.
- **Fog lamps and the high brake lamp** are `headlight` and `taillight` surfaces today and light up. Keep both.
- **Keep clear**: the grille at x 0.5 either side, 0.78 up. SPI's two small lamps sit there at z 2.93. County's sit on the roof at 1.94.
- **Must still work**: `check_borg.py`, read against the new record; 30 m for the cab; `cabin_lights`.
- **Not yours**: how many drive in traffic. That waits for walaby.
- **Extra picture**: the three in a row, and the badge close up beside the billboard.

## 5. Bus

- **Budget**: 2,400 triangles, 19 surfaces, far 150. Today 2,296 and 35: this one is for looks, not speed.
- **Files**: `bus_painted` and its far shape. Same figure.
- **Parts and joints**: 14: chassis, windscreen, `door_f`, `door_m`, two bumpers, four lamps, four wheels. **No bonnet, no mirrors that come off.**
- **Shape**: the shell, window openings on both sides, arches, seats, poles, the driver's cab, a roof pod. A smoother front.
- **Paint**: panel seams, the mustard belt, skirt vents, door rubbers, floor, ceiling, handrail ends, dirt along the skirt.
- **Sheet**: 512 x 256. An 11 m side does not fit at the sedan's sharpness. Paint one window bay and repeat it, then the front, the back and the door bay on their own. **The two sides differ**: the doors are on one only.
- **Color**: body `#2f6d9e` at 1, roof and window surround `#e8e4d8` at 0.5, belt, doors and skirt at 0.
- **Surfaces beyond the usual**: `lamp` for the ceiling lights, which the game lights at night.
- **Shared pieces**: dashboard, dials, tread, dark plastic; the new bus wheel, bus headlamp, tall tail lamp, bus seat and floor.
- **Leave dark and flat**: the two route boards, 1.9 wide at the front, 2.78 up, and 1.1 at the back, 2.45 up. The game writes the route's name 2 cm in front of them.
- **Keep** the floor's top at 0.45, the twelve seats and the two doorways where they are. People sit and stand at fixed places.
- **Glass**: the game's own `#8fb4c84a`, clear enough to see the riders through.
- **Must still work**: `bus`, `busdoor`, `busside`, `buscrowd`; both doors vanish when open.
- **Extra picture**: at a stop with the doors open and people aboard, by day and at night.

## Not checked

- Nothing here was seen in the game. How the 104 pixel wheels look close up is a guess from the sedan's 168.
- The budgets are my judgment, from the sample and from San Andreas's cars.
- Each model carries its own copy of the shared sheet, about 171 kB on the graphics card. With eleven models that is under 2 MB. One shared copy would need a change in `core/look.gd`; it is not worth waiting for.
- Whether item 833 blackens the parts at alpha 0 on a burnt car. Its text names the body and the roof only.
