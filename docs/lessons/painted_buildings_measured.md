# Painted buildings, measured

What old city games really spent, read from copies walaby owns, on 2026-12-22. It fills the "Not found" list in [painted_buildings.md](painted_buildings.md) and checks rule 5 and the budgets in [MODELLING.md](../../art/MODELLING.md).

Files were read where they sit, in memory. Nothing was copied, converted or added to the project, no lock was broken, and only numbers were kept.

**Finished 2026-12-22.** Every game on the list has been opened, or found locked and left alone. None of it has been tried in our game yet. Our own budgets are compared as they stood at 702a76676; Dave has changed some since.

**How to read it.** Plain numbers are measured from the files. **[P]** is published by others. **[W]** is watched in walaby's recordings. **[I]** is our inference. "a / b / c" means the low tenth, the middle and the high tenth. A *draw* is one surface sent to the graphics card.

## The short answer

- Rule 5 is right. A San Andreas building is **584 triangles**, and nearly everything above head height is paint.
- They look rich through **many small shared images**, not one good image each: 8 on a building, about 33 pixels a metre, borrowed by its neighbors.
- **Four of five have a far version**, about 86 triangles.
- For Oxgate, **try** swapping at about 90 m, not 140 m, on one shop first. 140 m is the middle of a whole state with towers in it. Small-town buildings swapped at 80 to 100 m.
- **A shop sign is paint on a flat board**, letters and all: 9 to 15 triangles each in San Andreas, 5 to 10 in GTA III. Ours were 29% of Main Street's triangles, by Dave's count.
- Far country is cheap when it is merged by **map square**. New Vegas draws each 234 m square of distant buildings as one mesh with one image. Sleeping Dogs and L.A. Noire do much the same.
- **Plain walls, cheap clutter.** Sleeping Dogs has the richest streets here, from a small kit of plain walls with air conditioners, awnings and pipes stamped on top.
- **Wear is loose patches**, not finer walls: about 1.4% of the triangles in Bully, 0.2% in Sleeping Dogs.
- **Drop small detail early, swap the building late.** Watch Dogs 2 simplifies most wall tiles at 15 to 35 m, but keeps a plain wall to 150 m.

## Which edition each game is

| Game | What it really is | Opened? |
|---|---|---|
| San Andreas | The original PC game, re-issued by its publisher (program built 2019). **Not** the mobile port; no mobile port was found on the PC. | Yes, in full |
| Bully: Scholarship Edition | The PC version, installed new on 2026-12-22 | Yes: the town, its images, people, cars and light settings |
| Sleeping Dogs: Definitive Edition | The PC re-release, installed new on 2026-12-22 | Yes: the city's models, placements, materials and image sizes. Compressed, not locked. |
| L.A. Noire | The PC version, installed new on 2026-12-22 | Mostly: models, cars and the distant city. Compressed, not locked. Image sizes on near buildings were not found. |
| Watch Dogs 2 | The PC version, installed new on 2026-12-22 | Mostly: 9,186 models with their swap distances, and the baked light. Compressed, not locked. How often each piece is placed was not solved. |
| San Andreas, Definitive Edition | The 2021 remake, in Unreal Engine 4 | Partly: 16 of the 35 buildings compared below |
| GTA III | The original PC game | Yes, in full |
| GTA IV | The Complete Edition | Models locked. The plain lists and tables were read; some lists are in locked files, so counts are low. |
| GTA V Enhanced | The 2025 PC edition | Locked. Published studies and recordings only. |
| GTA V Legacy | The original PC version, installed new on 2026-12-22 | Locked. All 179 archives are encrypted, file lists and all. The plain files beside them hold only mission names, icons and error messages. Published studies and older recordings only. |
| Red Dead Redemption 1 | PC release | Locked. Recordings only. |
| Red Dead Redemption 2 | PC release | Locked. One published study and recordings. |
| Fallout: New Vegas | Original PC game | Yes. Added for towns in open country. |
| BeamNG.drive | Current PC release | Yes, two maps. Added for streets. |
| Schedule I | Current PC release | Yes, sizes only. Added as a low-poly town. |
| Easy Delivery Co. | Current PC release | Yes, sizes only. Added as a tiny low-poly town. |
| Left 4 Dead 2 | Original PC game | Yes, 28 maps. Added for a rural mill town. |
| Just Cause 2 | Original PC game | Partly: file sizes, not triangles. |
| Batman: Arkham City | PC release | File names and sizes only. |

## San Andreas: 35 buildings

Triangles low down is the share in the lowest 5.5 m. Detail is pixels a metre up close. The last two columns are the far version, and the distance in metres at which the near one goes.

**Downtown** (13)

| Height x width, m | Triangles | Low down | Draws | Images | Image kB | Detail | Far triangles / images | Swap |
|---|---|---|---|---|---|---|---|---|
| 152 x 130 | 2,285 | 35% | 14 | 12 | 293 | 16 | 191 / 6 | 150 |
| 79 x 103 | 1,253 | 12% | 11 | 11 | 346 | 33 | 50 / 3 | 130 |
| 142 x 41 | 1,130 | 26% | 6 | 6 | 245 | 9 | 116 / 3 | 150 |
| 100 x 65 | 1,007 | 32% | 8 | 7 | 186 | 20 | 112 / 3 | 150 |
| 293 x 66 | 837 | 0% | 4 | 4 | 133 | 41 | 262 / 3 | 220 |
| 95 x 62 | 779 | 0% | 10 | 10 | 226 | 39 | 141 / 3 | 150 |
| 118 x 66 | 738 | 8% | 3 | 3 | 106 | 41 | 203 / 3 | 150 |
| 219 x 64 | 693 | 4% | 8 | 7 | 210 | 31 | 171 / 4 | 150 |
| 22 x 106 | 641 | 27% | 22 | 22 | 623 | 26 | 30 / 2 | 150 |
| 261 x 62 | 617 | 50% | 7 | 6 | 197 | 23 | 193 / 3 | 180 |
| 34 x 44 | 236 | 16% | 12 | 12 | 383 | 41 | 36 / 2 | 120 |
| 30 x 34 | 212 | 31% | 12 | 12 | 328 | 23 | 29 / 4 | 120 |
| 51 x 63 | 199 | 25% | 6 | 6 | 184 | 20 | 23 / 2 | 130 |

**A neighborhood** (11)

| Height x width, m | Triangles | Low down | Draws | Images | Image kB | Detail | Far triangles / images | Swap |
|---|---|---|---|---|---|---|---|---|
| 11 x 21 | 808 | 78% | 9 | 9 | 100 | 42 | 111 / 1 | 70 |
| 7 x 61 | 716 | 89% | 20 | 20 | 217 | 64 | 130 / 4 | 60 |
| 10 x 21 | 692 | 98% | 9 | 9 | 188 | 15 | 86 / 2 | 60 |
| 9 x 49 | 588 | 48% | 8 | 8 | 172 | 17 | 28 / 1 | 90 |
| 10 x 26 | 531 | 69% | 11 | 11 | 216 | 33 | 96 / 2 | 60 |
| 8 x 17 | 524 | 80% | 12 | 12 | 329 | 65 | 90 / 1 | 80 |
| 9 x 68 | 464 | 65% | 13 | 13 | 266 | 30 | 71 / 2 | 100 |
| 6 x 14 | 422 | 96% | 10 | 10 | 289 | 50 | 64 / 1 | 80 |
| 8 x 45 | 385 | 65% | 15 | 15 | 240 | 27 | 57 / 2 | 70 |
| 5 x 13 | 225 | 100% | 6 | 6 | 71 | 63 | 34 / 1 | 80 |
| 5 x 13 | 122 | 100% | 6 | 6 | 37 | 26 | 34 / 2 | 80 |

**A small town** (11)

| Height x width, m | Triangles | Low down | Draws | Images | Image kB | Detail | Far triangles / images | Swap |
|---|---|---|---|---|---|---|---|---|
| 9 x 54 | 1,595 | 74% | 23 | 23 | 502 | 32 | 198 / 3 | 100 |
| 10 x 51 | 1,541 | 73% | 18 | 18 | 373 | 40 | 237 / 3 | 100 |
| 12 x 51 | 1,248 | 91% | 18 | 18 | 477 | 33 | 183 / 2 | 100 |
| 6 x 25 | 937 | 98% | 17 | 17 | 480 | 95 | 99 / 4 | 80 |
| 7 x 38 | 904 | 93% | 14 | 14 | 386 | 47 | 80 / 3 | 80 |
| 8 x 43 | 776 | 88% | 19 | 19 | 552 | 37 | 74 / 1 | 100 |
| 7 x 30 | 740 | 93% | 15 | 15 | 339 | 70 | 86 / 3 | 80 |
| 9 x 38 | 693 | 59% | 11 | 11 | 253 | 35 | 62 / 1 | 100 |
| 7 x 30 | 427 | 72% | 5 | 5 | 74 | 27 | 36 / 1 | 100 |
| 9 x 20 | 373 | 85% | 11 | 11 | 255 | 34 | 79 / 2 | 100 |
| 9 x 14 | 285 | 65% | 11 | 11 | 323 | 76 | 30 / 1 | 80 |

A one-story small-town building costs **as much as a downtown tower** (776 triangles against 738 in the middle), because you stand next to it.

**All 1,834 outdoor buildings:** triangles 198 / 584 / 1,535. Draws 3 / 8 / 17. Images 3 / 8 / 16. Detail 14 / 33 / 79 pixels a metre. Swap 80 / 140 / 250 m.

### Images

- Up close, mostly 256 or 128 square; only 1% are 512. The middle image is 11 kB. Far ones are 64 or 32 square, about 2 kB.
- A wall image repeats every 1 to 6 m on houses and shops, and every 6 to 20 m on towers.
- One 120 m block of 12 small-town buildings uses images 192 times but holds only **31**, in 0.8 MB, with 9,858 triangles. A neighborhood block: 12 buildings, 69 images, 1.4 MB. A downtown block: 5 buildings, 23 images, 0.6 MB.

### Modeled or painted

- **Modeled:** the outline, the roof, porches, steps, shop recesses, and what you can touch.
- **Painted:** bricks, trims, and nearly all upper windows. Above 5 m only 1 to 3% of wall area steps in or out. One downtown wall triangle up there covers about 39 square metres.
- Whole shop fronts are one painted image, with the door, the glass and the goods inside it.
- The wall figures come from the shapes. Small views of the candidate sign and shop images were looked at to sort them, then deleted.

### Light, day and night

- Each corner of the mesh holds two colors, one for day and one for night; the game blends them. 1,816 of 1,834 buildings have both. Almost none hold what a live light would need, so the light is all in the paint.
- Night is about 60% darker on average. In one building the darkest tenth is about 0.05 and the brightest 0.62 by day (0 is black, 1 is full). That spread, dark under eaves and bright on fronts, is most of the richness. [I]
- **Night windows** are separate thin meshes switched on by the clock, mostly 20:00 to 06:00. There are 147, about 148 triangles and one image each, seen to about 450 m. One mesh of 638 triangles, 387 m wide, lights a whole small town.

### Far versions

- 78% have one: 22 / 86 / 260 triangles, 1 / 3 / 6 images, about 2.5 pixels a metre. That is about 14% of the near triangles.
- One for each building, never merged. They stay in view to 400 to 1,500 m.

### Rooms

- A shop-sized room is 862 triangles in the middle, 8 images. Furniture is separate, about 160 triangles a piece, and shown only within 30 m. One small-town diner: 200 triangles of room, 1,428 of furniture.

### Roads, curbs and crosswalks

- A road piece is 95 to 240 m long and about 130 to 210 triangles, with 2 to 5 images: 5 or 6 triangles for each 100 square metres.
- Asphalt and lane lines are one 512 image repeating every 5 to 8 m. Sidewalks use one of 128 or 256, repeating every 4 to 6 m.
- The curb is a real step, **0.17 m** in cities and 0.15 m in the town. **No curb ramps.**
- **The crosswalk is part of the road.** One 512 x 256 image serves 285 road pieces in every city. The road mesh is cut to a strip about 5 m deep, and that strip wears the crosswalk image. Of 3,491 stripe triangles, 95% have no other surface over or under them, so nothing can flicker or clip.
- Far roads are about 31 triangles, drop the curb, and take over at 120 to 150 m.

- **Corners are short straight pieces.** In the cities the curb turns with 2 or 3 of them, at a radius of about 5 to 6 m. In the town it takes 2 to 4, at 6 m in the middle and 3 to 19 m overall. GTA III used 2, at 5 m.

### Shop signs and lettering

Counted by eye from the images on two San Andreas areas and two GTA III areas.

| | San Andreas town | San Andreas downtown | GTA III, area 1 | GTA III, area 2 |
|---|---|---|---|---|
| Different sign images | 17 | 11 | 45 | 48 |
| Signs placed | 17 | 14 | 118 | 192 |
| Triangles, all signs | 153 | 207 | 1,200 | 934 |
| Share of the area's triangles | 0.1% | 0.3% | 1.0% | 0.7% |
| Memory, all sign images | 321 kB | 176 kB | 382 kB | 565 kB |
| Pixels a metre, middle | 35 | 17 | 23 | 31 |

- **The letters are painted.** In San Andreas half the signs are just 2 triangles; the rest are mostly boxes or shaped boards wearing the image.
- The search went by image, so it would miss any sign whose letters are built as shapes.
- San Andreas signs are mostly **256 x 64**, a strip that fits a shop. GTA III's are 64 or 128 square.
- **One image often holds two or more signs**, stacked. GTA III cuts a long name in half, stacks the halves in one square, and lays them side by side on the wall.
- Town signs start 3 to 5 m up and are part of the building's own mesh, not separate objects.
- **At night most signs are only less dark than the wall.** In the town, walls fall from 0.20 to 0.09 and signs from 0.44 to 0.27.
- **A few signs really glow.** 19 sign models in the whole of San Andreas are switched on by the clock in the evening, at 0.56 to 1.0 brightness. These are the expensive ones, 32 to 1,212 triangles, and mostly large.
- GTA III has one set of light and no night set. In area 1, 12 of 59 sign uses are on models switched by the clock.

### How much of a street is one repeated image

Everything within 5.5 m of the ground, road and walls together, by area.

| | Images | The biggest one | The top three | Half the area is in |
|---|---|---|---|---|
| San Andreas downtown | 176 | 9% | 24% | 9 images |
| San Andreas homes | 229 | 13% | 26% | 12 images |
| San Andreas town | 257 | 10% | 28% | 11 images |
| GTA III, three areas | 179 to 284 | 8 to 14% | 19 to 33% | 7 to 12 images |

So no single image carries a street. **About ten do half the work**, and some 200 small ones make it look like a place.

### People and cars

A plain table sets the most allowed for each kind of area, every two hours. Business: 3 people at night, 20 at peak; 9 to 18 cars. Homes: 8 to 18 people, 12 to 15 cars. Countryside: 2 to 5 people, 6 to 9 cars.

## The same buildings in the 2021 remake

- **9 of the 16 are unchanged**, triangle for triangle, with the same draws.
- **7 got a heavier near model**, with the old one kept as the next step out. Five of those grew 4 to 9 times (738 to 3,752; 808 to 7,432). The other two went from 199 to 773 and from 464 to 580.
- **Images were the real cost.** The old middle image is 11 kB. The common new ones are 172 kB, 696 kB and 1.4 MB unpacked, and most colors gained extra images for bumps and shine. The outdoor set is about 16,600 images, 9.5 GB unpacked.
- The lesson: 584 triangles still served in 2021. They spent on images and light first.
- The other 19 could not be read reliably and are left out.

### What the remake lost: a checklist for our painters

walaby called our painted Main Street a "properly remastered ps2 game" (2026-12-22, passed on by Dave), and said the remake "was not properly lol". This is what to check our own work against.

**The likely root of it [I]:** the images grew about four times each way, from 128 or 256 to 512 or 1,024, and gained bumps and shine. But 9 of the 16 buildings kept their old shapes exactly. Sharp paint on a simple box makes the box show. Our shape and our paint must be drawn for each other.

The recordings are of the patched remake, and no two show the same spot at the same hour. So **[W]** here means "seen in each", not a matched test.

| | What the original did | What the remake did | What we do | Check |
|---|---|---|---|---|
| **Signs and lettering** | Letters painted at the size they are shown, about 35 pixels a metre. | Shipped with misspelled signs. Patches fixed some; a 2022 report says plenty stayed, and blames upscaling. [P] | Type every sign fresh from a list of words. Never enlarge or clean up an old one. | A second person reads every sign aloud against the list. |
| **Wear and grime** | Big soft marks: tire tracks, dark lanes, stains, streaked walls. They read from across the street. [W] | Even, fine grit over whole roads. Cracks and patches added, but walls and sidewalks look evenly clean. [W] | Paint the large marks first, where feet, tires and water would leave them. Grit last, and faint. | Shrink the picture to a quarter. If the wear is gone, it was only grit. |
| **Light and shade** | Shade painted into each corner of the mesh, darkest tenth 0.05, brightest 0.62. | New lighting, brighter and sunnier. [P] | Keep painted shade under eaves, in doorways and at the ground, with our real sun on top. | Turn the sun off. The street should still have shape. |
| **Sky color** | 20 outdoor weathers, each with 8 times of day, all set by hand. | Launched without the golden, murky sunsets. [P] A 2024 patch added a classic sky setting. [P] | Choose sky, haze and light together, for each hour. | Guess the hour from a picture with no clock in it. |
| **Haze and distance** | Haze starts within 100 m in most weathers and hides everything by 400 to 1,150 m in the cities, 1,500 m in the country. | Launched with none, so the whole map showed and felt small. [P] A ground haze came later as a setting, off by default. [P] | Haze that starts near and matches the sky at the horizon. Let it hide the far models. | From the highest roof, you should not see the far edge of the map. |
| **Rain** | Haze starts 5 m away, and the view drops to 650 m. The rain is in the air as much as in the streaks. | Hard white lines, some falling indoors; patched. [P] | Close the view in first, then dim the light, wet the ground, and add thin streaks last. | Turn the streaks off. It should still look like rain. |
| **People and proportions** | Angular, exaggerated figures that suit the simple city. | Corners rounded off, which reviewers called plastic. [P, said of GTA III's remake] | Keep edges and strong outlines. Add detail in the paint, not by smoothing. | Black out the figure. You should still know who it is. |
| **Plastic and clean** | 1,816 of 1,834 buildings carry painted light only, with nothing for a live light to shine on. | Smooth, soft highlights on things like a shop counter till. [W] | Matte by default. Shine only on glass, metal, wet ground and polished floors, broken up by dirt. | Circle everything that shines, and name what it is made of. |
| **Jokes and small details** | Made by people who knew the joke. | A badly rounded nut on a shop sign spoiled its pun; patched. [P] | Whoever paints a sign is told what it means. | Ask someone new to explain it. |

**What it did well, so we don't throw it out:** the later patches brought back haze and sky; car paint reflects street lights; and road cracks and patches are worth having, as long as the big soft marks come first.

Published sources: [GamingBolt](https://gamingbolt.com/grand-theft-auto-san-andreas-definitive-edition-graphics-analysis-whats-changed), [Kotaku](https://kotaku.com/grand-theft-auto-the-trilogy-definitive-edition-patches-1848920282), [PC Gamer](https://www.pcgamer.com/uk/rockstar-fixes-gta-trilogys-busted-nuts-and-bad-spelling-in-a-new-patch/), [TheGamer](https://www.thegamer.com/gta-san-andreas-update-fog-fix/), [Wccftech](https://wccftech.com/gta-trilogy-definitive-edition-patch-classic-lighting-mode/), [VGC](https://www.videogameschronicle.com/news/gta-trilogys-first-major-patch-fixes-over-50-issues-including-new-rain-effects/), and [Gamepressure on Digital Foundry](https://www.gamepressure.com/newsroom/gta-trilogy-definitive-edition-digital-foundry-criticizes-gta-3-r/zf3c7b). Some speak of all three remakes, not San Andreas alone.

## GTA III, for scale

508 buildings: 135 / 476 / 1,677 triangles, 9 images, mostly 64 and 128 square, 22 pixels a metre. One set of baked light, no night set. Far versions about 31 triangles, seen to 600 to 2,000 m. San Andreas added little shape in three years. It added detail in its images and a second set of light.

## Bully: a small town, up close

The nearest thing here to Oxgate: one school, a shopping street, a rich quarter, a works quarter and a junkyard, all walked rather than driven. Its units are meters (its people stand 1.87 m tall), so the numbers compare directly.

**Its models are pieces of a block, not single buildings.** So these are not "triangles a building".

| Quarter | Pieces over 4 m tall | Triangles, middle piece | Images on it | Pixels a meter | Seen from |
|---|---|---|---|---|---|
| Shopping street | 81 | 738 | 11 | 103 | 100 m |
| Rich quarter | 87 | 935 | 9 | 81 | 110 m |
| School | 84 | 656 | 4 or 5 | 103 | 90 m |
| Works | 107 | 595 | 5 | 92 | 90 m |

**What it teaches:**

- **Detail is its own layer.** Many blocks are a plain base piece plus separate detail pieces. 60 of the 160 detail pieces checked sit inside a base, and for 54 of those the base is seen farther: 150 m against 80 m in the middle. The block loses its trim first, and its shape last.
- **Only 8 far pieces for the whole town**, seen from 250 to 400 m. Each covers 190 to 370 m of town or cliff.
- **Paint is about three times finer than San Andreas**, near 100 pixels a meter against 33. The images are still small: 256x256 is the commonest, and the middle one is 22 kB. They repeat every 2 to 3 m.
- **Nearly every color image has a bump image**, and about half have a shine image.
- **Wear is loose patches laid on top.** Cracks, repairs, tire tracks, drains and litter come from about ten small images, and cost **about 1.4%** of the triangles in these quarters. Cracks and repairs alone cover about 8,600 square meters.
- **Signs are 0.1% of the triangles**: 508 triangles across 35 images. This counts images named as signs, so letters built as shapes would be missed.
- **Shade is painted into every piece.** Darkest tenth 0.21, middle 0.50, brightest 0.97.
- **Night is extra pieces on a clock.** Glow and light pieces appear at dusk, about 5 or 6 in the evening, and go at 7 in the morning.
- **Haze starts at the lens.** Every weather stops at 400 m, and its haze is set to begin 80 to 280 m behind the camera, so even near things carry a little.
- **Winter is a second set of images on the same models.** All 46 ground images change, but only 28 of 61 on the shops and 20 of 63 in the rich quarter. Walls mostly stay. Spring changes one or two.
- **Curbs rise 14 cm** in the middle, on a 256x128 image drawn very fine.
- **Very few people.** The town's table asks for 7 at once by day, 4 in the evening and 2 after curfew. It feels busier because each has something to do. [I]
- People are about 1,600 triangles, and cars 1,900 to 3,500.

**For Oxgate:** build a plain block and a separate detail piece that drops out at about 80 m, then lay the wear on top as loose patches. That is cheaper than fine geometry, and it is what our painters' wear row above is asking for.

## Sleeping Dogs: a dense city from a kit

The richest streets measured so far, and the most reused. The files are only compressed. Where each field sits came from notes [modders have published](https://github.com/matteo101man/sdmod); the numbers were read here. 372 neighborhoods were read, each about 180 m across, holding about 300,000 placed things. About 3% of the placed things name a model we didn't find, and pieces shown only at certain times or events are counted too.

**Buildings are a kit.** Pieces are named by width and height in meters or floors: a shopfront, a middle, a top, a corner, a tower. 744 pieces are over 4 m tall and 5 m wide, and they are placed 8,634 times: 4 uses each in the middle, 31 at the high tenth, and 207 for the busiest.

| One kit piece (744) | Low tenth | Middle | High tenth |
|---|---|---|---|
| Triangles | 54 | **347** | 1,601 |
| Images | 2 | 5 | 13 |
| Draws | 2 | 6 | 13 |
| Pixels a meter | 24 | 95 | 160 |

Even towers over 40 m are light: 46 / 190 / 718 triangles a piece.

**Where a neighborhood's triangles go.** The middle neighborhood has about 670 placed things and 136,000 triangles.

| Kind of thing | Placed | Share of triangles |
|---|---|---|
| Trees, bushes and plants | 60,093 | 27.2% |
| Buildings, all pieces | 16,891 | 10.8% |
| Railings, fences and barriers | 24,135 | 8.1% |
| Pipes, wires and ducts | 24,972 | 6.9% |
| Lamps | 20,442 | 4.4% |
| Shutters, balconies and laundry | 15,648 | 3.1% |
| Air conditioners | 16,528 | 2.4% |
| Awnings | 9,721 | 2.0% |
| Signs | 9,904 | 1.1% |
| Trash, grime and cracks | 10,798 | 0.2% |

The kinds were sorted by name, so the edges are rough. The rest is rock, street furniture, ground and one-offs.

**What it teaches:**

- **The walls are cheap and plain. The clutter is what looks rich.** An air conditioner is 59 triangles, an awning 122, a rack of laundry about 80, and each is stamped thousands of times over the same few walls.
- **Signs are 8 triangles** in the middle, and 197 images cover 690 of them. Only 111 of the 690 glow by themselves.
- **Grime is almost free**: 10,798 loose patches for 0.2% of the triangles, about 6 triangles each. One grime image is on 109 building pieces. Bully does the same thing with its wear.
- **Shared images.** 1,026 color images cover the kit, mostly 512x512 and 171 kB each. One concrete is on 166 pieces, one set of trims on 138, one window glass on 136.
- **Over half the kit can light up**: 569 of 1,018 pieces have a glow image for windows. There are also 30,511 real lights, very uneven: 3 in the middle neighborhood and 170 at the high tenth.
- **Each neighborhood folds into one distant model**: 2,382 triangles in the middle, 1 or 2 draws, and one image of its own, 1,024 or 2,048 by 256, at about 11 pixels a meter. That is 136,000 triangles down to 2,400.

**For Oxgate:** this is the strongest case yet for a small wall kit with clutter on top. Five or six kinds of clutter (air conditioner, awning, pipe, vent, wire, shutter), stamped with small turns and color changes, would do more for a street than more triangles in the walls. [I]

## L.A. Noire: every block built by hand, and what that costs

The opposite of Sleeping Dogs. The near city is 1,472 large pieces, each a stretch of block, with no small kit we could see behind them.

| | How many | Triangles (low / middle / high tenth) | Draws |
|---|---|---|---|
| A piece of the near city | 1,472 | 469 / **3,393** / 28,175 | 8 / **28** / 121 |
| A detailed shopfront | 666 | 345 / 1,182 / 2,867 | 9 / 12 / 17 |
| A street prop | 5,592 | 16 / 202 / 1,020 | 1 / 1 / 4 |
| A car | 122 | 23,177 / 30,224 / 33,147 | 82 / 112 / 138 |

These counts are everything in a file, which may include parts never drawn together.

- **Many small draws.** A draw in the near city carries 60 triangles in the middle. Triangles were not the cost here; the number of separate pieces was. [I]
- **The shopfront is its own model**, about 3 m wide, kept apart from the wall it sits in. One good shopfront can go into many plain walls.
- **The distant city is a plain grid**: 2,743 tiles, each 125 m square with one image of its own, 512x512 for most and 512x1,024 for 330. That is about 4 pixels a meter. They cover roughly 9.5 by 12.6 km.

**For Oxgate:** three games now agree on the distance. New Vegas folds far buildings into 234 m squares, Sleeping Dogs into about 180 m, and L.A. Noire into 125 m, and each square gets one image or close to it.

## Watch Dogs 2: a modern city still built from 4 m tiles

A 2016 city, and its ordinary buildings are still a kit. We read 9,186 of its models. Each one also says at what distance it swaps to a simpler version and when it disappears, which is the best evidence we have on distance.

**The wall kit.** 1,332 tiles in 47 building styles. A style has about 30 tiles: a ground floor, a main floor, a middle, a top and a roof edge. The commonest tile is 4 m wide and 4 m tall.

| | Triangles (low / middle / high tenth) | Used until (low / middle / high tenth) |
|---|---|---|
| Wall tile, close | 6 / **61** / 288 | 15 / **15** / 35 m |
| Wall tile, second version | 6 / 34 / 91 | 25 / 40 / 150 m |
| Wall tile, third version | 4 / 18 / 50 | 150 m, then gone |

- **One or two draws a tile**, and about 30 tiles make a whole style of building.
- **Beyond the tiles, merged buildings.** 49 large meshes each hold the buildings of an area about 380 m across, in the middle 8,515 triangles, or 3,725 in the simpler version, with 3 draws. They look like what takes over at 150 m, but only 375 of the 647 map squares with wall tiles also hold one, so that is likely and not proven. [I]
- **Signs** are 178 triangles in the middle, swap at 20 m and are gone at 150 m.
- **Murals and painted grime are flat**: 2 triangles each. Big murals stay to 1,000 m, small grime goes at about 100 m.
- **A car** is about 30,000 triangles close up and swaps at 20, 30, 45 and 90 m before going at 300 m.
- **Light is baked in squares too.** Each 128 m square has its own file of stored light, about 1.1 MB, 3.3 GB for the map. That is how shade under an awning looks right without a live light. We could store far less by painting only the soft shade that never moves, such as under an awning or in a corner, into the model. The sun's own shadow has to stay live.

These distances are the ones written in the files. The game's quality settings may stretch them.

**For Oxgate:** detail can fall away much sooner than we do it. Their walls lose half their triangles at 15 to 35 m, but the simple wall stays until 150 m. So two steps beat one: drop the small modeled parts early, and swap the whole building late.

## GTA IV: how blocks fold up

- **Three steps.** The near piece shows to about 100 m (building-sized ones 50 / 100 / 210). The far piece shows to 550 or 700 m. Then one piece stands for many, to 3,000 m.
- That last piece directly replaces **7** far ones in the middle case and 37 in the high tenth. It is about 230 m wide. 299 of them carry the skyline.
- A piece folds into its parent only when all its children do, so there is never a gap or a double. [I, from the links]
- Things under 3 m wide go at about 40 m. Cars lose fine detail at 20 m and drop to the plainest at 80 m; people at 15 m.
- **People and cars** are capped by area and hour, with a separate cap for people standing at something (a stall, a bench) and for parked cars. Busiest areas: 65 walking, 30 to 50 at something, 20 to 25 cars. Industrial: 5 to 10 walking, 6 to 10 cars.
- **What it costs to run.** Three results from the game's own benchmark were already saved on the Windows PC. Two full runs at 3840 x 2160 averaged **65.7 and 65.6 frames a second**, using 16% of the processor. The second had shadows and reflections turned up, and night shadows switched on, and lost nothing. So on this PC those settings were not what held it back. The likelier limit is one busy processor thread handing out draws. [I] These are averages only, with no slowest frames, and the texture filter and screen rate also differed between the runs. The third run stopped after 14 seconds and is left out.
- Its curbs, ramps and crosswalks are in locked files. Not measured.

## GTA V: how it stays smooth

- **[P]** One frame, 2015 study: 4,155 draws and 1,113 images. About 1,900 draws are the scene and 1,000 its shadows. A far district is one draw; far hills are one draw of 2,500 triangles. [Study](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study/)
- **[P]** Far lights are small glowing squares drawn all together. Swaps are hidden by a dotted cross-fade. Grass stops at a set distance.
- **[W]** Curbs are about 0.15 m. Corner ramps are cut into the sidewalk, with a yellow bumpy pad. The sidewalk stays one sheet, with scored bands around the ramp. Stripes start at the ramp, with the stop line behind them. Painted lines are worn, and patches and cracks do much of the work.
- **[W]** A street view holds only 5 to 10 people and 5 to 8 cars. Haze turns anything a few blocks off pale blue, which hides the simple shapes.
- **[P]** Flying is a special case. Planes are slowed on purpose, and models are drawn simpler while you fly, because the disk cannot keep up. A PC setting turns that off. [Study, part 2](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study-part-2/) Our players fly too, so test every swap from the air as well.
- **One street in both editions was not compared.** Both are locked, and no two recordings show the same spot.

## Red Dead 1 and 2: small towns and open country

Both are locked, so this is lighter evidence.

- **[W]** The town is small and the land does the work: low buildings along a wide dirt street, then scrub, with hills behind.
- **[W]** Bushes and grass are thick near the player and thin out fast. Farther off the ground is one flat color with a few tall plants standing up from it, and the hills are plain shapes in blue haze.
- **[W]** Seen from the air at night, a town in the second game is almost only its lights. The buildings are black.
- **[P]** The second game bakes its lamplight into one top-down image of the world. Most fixed lamps have baked shadows and make live ones only when the player is near. Four sun-shadow steps share one 1,024 x 4,096 image at medium settings. [Study](https://imgeself.github.io/posts/2020-06-19-graphics-study-rdr2)
- That study says nothing about trees, far land, draws or town buildings.

## New Vegas: the open-country numbers we could measure

- **Full detail is only 292 m square**, a 5 x 5 patch of 58.5 m squares around the player. Everything past it is merged.
- **Far buildings:** each 234 m square is **one mesh, one draw, one shared image**, 840 / 4,990 / 11,793 triangles. 295 squares cover the land; empty ones have none.
- **Far land:** also one draw a square, about 3,700 triangles, at four sizes: 234, 468, 936 and 1,872 m across. The triangle count stays level while the square doubles, so cost barely grows with distance.
- **Near is not cheap.** In an 80 m circle at 28 settlements: 389 things, 514 draws and 489,000 triangles in the middle case, before hiding what is out of view. The heaviest reaches 1.3 million. San Andreas is the better model up close, this one far away.
- The same circle in open land: 231 things, 283 draws, 296,000 triangles. Rocks and plants are most of it. [I]

## Streets in BeamNG

- Lines and crosswalks are strips laid **over** the road by the engine. One map has 12,731 strips, 5,674 of them lines, and 175 crosswalks. So both ways work; only San Andreas's cannot clip.
- Buildings are heavier: 108 / 2,668 / 5,860 triangles, 61 files on one map. One steps down 2,744, 1,408, 390, 126.
- No curb ramp was found by name. Its sidewalks were not measured.

## A low-poly town today: Schedule I

- The middle mesh is 65 triangles. The second level of detail keeps about half, the third about a quarter.
- The town holds about 62,800 drawable pieces and 10,500 groups with levels of detail. Many small pieces is its cost.
- One house is 88,285 triangles and 23 draws up close. A cheap look does not guarantee cheap models, so our build script should refuse one over budget.

## Easy Delivery Co.: one surface a building, shipped

The closest match to our rule 5.

- It has a set of 20 town buildings: 175 to 1,587 triangles, **508 in the middle**. **Every one is a single surface.**
- Its shared images are mostly 64, 128 and 256 square.
- A road piece is about 114 triangles. No mesh is named as a curb, sidewalk or crossing.
- An outdoor area still holds 4,300 to 7,600 drawable pieces. The props are the cost, not the buildings.

## Left 4 Dead 2: a rural mill town

- The whole town map is about **48,000 triangles** of ground and buildings, with about 400 materials. Props come on top and were not counted in triangles.
- About 1,720 props of 275 kinds. Half fade out, at 18 / 46 / 78 m.
- Shade is baked into images laid over the walls, one sample every 1.2 to 1.5 m, in under 5 MB for the map. Coarse baked shade is enough outdoors.

## Just Cause 2 and Batman: Arkham City

- **Just Cause 2** ships up to four levels for a model. By file size the second is about half the first, the third a third, the fourth a fifth.
- **Arkham City** cuts its streets into 648 files, 0.75 MB in the middle. **112 of them are only far versions**, so a district's far version loads without the district. Baked light takes 656 MB, against 1,367 MB for its main images.
- Cop Bastard was opened too. It is closed arenas, not a city, so it is left out.

## Against our rule 5 and budgets

Compared with MODELLING.md at 702a76676. Its closed-building and far rows were already changed today from the first of these numbers: 300 became about 600, and far versions went from only the heaviest buildings to nearly every one.

| Ours | Verdict | Why |
|---|---|---|
| Closed building about 600 | **Right** | Theirs 584. Let a corner or landmark in town reach 1,500: the three biggest small-town ones are 1,248 to 1,595. |
| Tower 1,000 | **Right** | 13 downtown: 199 to 2,285, middle 738. |
| 1 or 2 surfaces | **Right for us, stricter than theirs** | San Andreas used 8. Easy Delivery Co. ships town buildings in 1. To match San Andreas's detail in 1 or 2, one surface must reach many shared tiles. |
| Shop with rooms 2,500 | **Right** | About 600 outside, 860 of room, 1,000 of furniture. [I, a sum] |
| Rooms hidden past about 40 m | **Right; furniture sooner** | Theirs went at 30 m. |
| Far version about 100, on nearly every building | **Right** | Theirs 86, on 78%. |
| "San Andreas swapped at 140 m" | **Wrong for a town** | 140 is the middle of everything. Small town 80 to 100, homes 60 to 100, downtown 120 to 220. |
| Merged block 2,500 | **Right, but give it a size** | New Vegas spent about 5,000 on a 234 m square, four of our blocks. Say 2,500 for a square of about 120 m. |
| One 512 image for a building | **Wrong if it covers the walls** | Wrapped round 50 m of wall it gives 10 pixels a metre; theirs gave 33, and 27 to 95 in town. Keep it for the front, sign and windows. Tile the walls, as rule 5 now says. |
| Shop signs | **Paint the letters** | Theirs cost 5 to 15 triangles each. One 2,048 sheet holds 256 signs of 256 x 64. |
| "Paint shade, never sunlight" | **Right** | They painted sunlight because they had no live sun. |

## What to do, in order

1. **Paint Main Street's sign letters** onto flat boards, on one shared sheet. Signs are 29% of the street's triangles by Dave's count, and theirs were 1% or less.
2. **Try swapping Oxgate's buildings at 90 m** and towers at 150 m. Start with one shop: drive past it both ways, at noon and on a wet night, and see whether the open door and lit window still read (Codex's test, 2026-12-22). Watch Dogs 2 keeps simple walls to 150 m and drops wall detail at 15 to 35 m, so if 90 m shows, try hiding only the small parts early instead.
3. **A shared wall set for the town**, about 30 small tiles, that one surface can pick from face by face. This is the piece that makes 1 or 2 surfaces look like 8. Untested in our game.
4. **Shade in the mesh corners**: dark under eaves, in recesses and at the ground.
5. **Night windows on one thin mesh a block**, switched by the clock, seen farther than the buildings.
6. **Merge far buildings by map square**, about 230 m, from the far versions only, starting past about 550 m.
7. **Crosswalks in the ground surface**, never a layer above it.
8. **People and cars from a table**, by kind of area and hour. Small town: about 10 to 20 people and 10 to 15 cars. [I]
9. **Wear as loose patches**: about ten small see-through images (cracks, repairs, tire tracks, drains, litter), laid over roads and walls. Bully spends about 1.4% of its triangles on it. Untested in our game.
10. **Clutter as a kit**: five or six cheap models of 60 to 120 triangles, stamped over plain walls and drawn together. Untested in our game.

## Not checked

- Nothing here was tried in our game, and we timed no frames ourselves. The only frame rates are GTA IV's own saved averages.
- Draws in one frame of San Andreas, GTA III, GTA IV or New Vegas. The counts above are what is there, not what a camera sees.
- Watch Dogs 2's placement counts, its image sizes by use, and what takes over from its wall tiles at 150 m.
- L.A. Noire's near-building images, its signs, and the exact triangles in its distant tiles.
- Sleeping Dogs' people, cars, crosswalk images and swap distances. Nearly all its building surfaces also name one shared noise image that we didn't find, so it may be blank.
- Bully's scripts, which may add people beyond its table, and its traffic, which its table sets to zero.
- One street in both GTA V editions. It needs the same corner recorded in both.
- Curb ramp sizes in GTA IV and V, by number.
- Far land and trees in both Red Deads.
- Our own 29% for signs. That is Dave's number, not measured here.
- The remake's own sign images, and which signs are still misspelled.
- The same street in the original and the remake, at the same hour. The checklist's watched parts rest on different places.
- Triangles in Just Cause 2 and Arkham City, and prop triangles in Left 4 Dead 2.
- How Easy Delivery Co. lays out the image on its one-surface buildings.
