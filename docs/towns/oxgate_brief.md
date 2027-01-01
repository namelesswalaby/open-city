# Oxgate: the brief for the whole town

**Agreed with walaby on 2026-12-22.** Dave (manager) wrote it down from a night's talk with him. It is done when it covers "The whole town" (walaby).

**Build all of it** (updated 2026-12-22 08:12). The drawing is done and checked, and one block of Main is built. Dave had limited the night to that one block; walaby had asked for "a built oxgate", and the limit is off. "Building it" below replaces "Tonight".

![Oxgate, from the talk](oxgate_brief.png)

The picture is a sketch laid over the game's own map file, to show where things go. Its curves are not the design. Positions are ground metres, x east, z south. Where this differs from [the layout](oxgate_master_plan.md), this wins; the layout, the six signed drawings and [the slice](oxgate_slice.md) are brought up to date with it.

## His rules for the drawing

- **Not symmetrical.** "the more things dont feel symmetrical the more its going to feel like it was made by humans so just keep that in mind". Streets, plots, paths, the river and the shore do not come out even or mirrored. The worst offender today is the one unbroken grid of house streets.
- **It thins out.** The town is this big "because its supposed to spread out rurally": close streets in the middle, country at the edges.
- **It feels far from Port Accord.** The highway stays whole, with its motorway exit: it "would have been one of the first asphalt roads in the area". Nothing is closed to make the distance.
- **It is not the wealthy town.** That is Damhead.
- Every place answers: where do people park, who owns the building and who rents the rest, who lives here and in what (duplexes, fourplexes and apartments as well as houses), what is behind the street, and does anyone here need it. No storm drains, dumpsters or power poles.
- Draw from today's `region.json`, not an older map.

## What is in it

1. **The water, first.** The town stays where it is. A ring river leaves today's river on the east near (-1590, 7450), goes over the north of the town near z 4550 and comes down its west side at about x -8300, past the riverside park and Main's bridge. Open water runs along the south from about z 10010 and widens into today's river at the south-east corner. The main river **runs north**: from this water, through the capital, and out past Tolvermill. As sketched, no built square and no signed building is wet. The gorge stands (2026-12-21): the town stays up where it is.
2. **Home plots** (yellow, north and north-west, inside and outside the ring): "people with more than half an acre maybe not always seeable from the road", with trees between them, and interiors. One lane of five or six homes is drawn in full first, as the example.
3. **River homes** on the far bank south of Walaby's, between the river and the motorway, still called Oxgate: "maybe those are the boaters who like to go up to tolvermill once a year".
4. **The bridge on `row_3_1`** (z 4750) becomes a newer one, "so that folk who work at/shop at walabys don't have to drive all the way around to get to their shift".
5. **The theme park that was never built**, in the roadless gap west of the river: "some materials showed up but were never used, then aspiring players could make the area like a giant playground for physics fun". No half-built rides. Its place on the sketch is a guess.
6. **The students' path**, "a safe traveling method for the college students": from the second college along both sides of Main to Gully's, down past the mall, to the fairgrounds' gate, and back up the east side to the college. Kept from the cars by grass and trees, lit at night, bending but never far off the way, with a protected crossing at each road. It is the full path past Gully's and the mall too: "the design will have to adjust for it", so the strip's road, lots and driveways are redrawn round it.
7. **The railways.** The first carries people between downtown and Port Accord. The second stays, for freight only: no passenger train to the college. The first no longer has land to run south on: the drawing proposes where it ends.
8. **The parts never drawn**: the north side and the old village with the second shopping corner; the rail yards and the station; the grain elevator and the truck stop; the east side with its park, the cemetery and Main's far end; the south side, the fairgrounds (on dry land at the shore) and the college. To the detail of the six signed drawings: streets, lots, buildings, parking. Not shop by shop.
9. **A build order and a cost**, one section at a time, with something to play early.

**Not in it:** Tolvermill's dam and pond ("lets leave that redesign of tolvermill for another day"), any digging, and any building beyond the one block below.

## Building it (2026-12-22 08:12)

The whole town, piece after piece, from [the plan](oxgate_town.md) (it lands with the town's branch). **One piece finishing starts the next.** Nobody waits for a yes between pieces, and nobody holds because the list looks finished: it is finished when the town is.

- **THE VERTICAL SLICE COMES FIRST, ahead of the order below** (walaby asked for it on 2026-12-21 at 12:02; written here at 08:16). From Gully's, up the highway to the corner, and down Main toward the river, block after block from the highway: streets, shops you walk into, homes, parking, lights at night. Something he can play by **12:00 today**: whatever is joined up by then, from Gully's as far down Main as it goes, as a Windows build he can start, with pictures. Then carry on to the river and the park. The newer bridge and everything after it wait for that.
- **Where**: built on branches (`oxgate/town` and the others named in `NOW.md`), one place a commit, each pushed when its checks pass. **Onto main a finished piece at a time** (walaby, 2026-12-22, afternoon: "why not just modify the main map with changes so the update isnt so much at once"). A piece is finished when a player who walks or drives into it finds nothing half made: no road that stops in the air, no missing ground, no door that used to open and does not. It has passed the load check and its own checks, and somebody has driven and walked it in the game. The Design chat on the PC lands them, one at a time, pushed as soon as they pass; anything it breaks is mended or taken back out the same hour. Unfinished work stays on its branch, and every branch merges main after each landing. Order: Main Street painted; the 75 painted blocks off Main; the scars and lighter parked cars; the river's road, bridge, stair and park as soon as they join up; the college in its five parts, each whole by itself; then each new place as it is done. Painted models that nothing places yet go straight onto main once Main Street has landed (walaby, minutes later: "I think everything should be built and tested in the main").
- **Order**: (1) what the 490 extra draws on Main's first block are, mended before a second block; (2) the newer bridge; (3) the strip redrawn round the students' path, and the path from the hospital to the mall; (4) the rest of Main to the river, and the park; (5) Sawmill Lane; (6) the water, from the south shore on, each cut before the bridge over it (walaby's order, 2026-12-23: ground and water, then city pieces, then roads); (7) the highway's shops, the truck stop and the elevator; (8) the north side and the old village; (9) the south side and the fairgrounds; (10) the east side, outward from the hospital; (11) the second college and the last of the path; (12) the freight railway's part; (13) the river homes, then the other home plots.
- **Two at once, all the time**, on two pieces that do not meet, in two checkouts on the PC. Claude picks them.
- **Everyone builds.** Claude on the PC: the ground, streets, water and blocks, two at once. Mark: the systems in items 789 to 793 of `NOW.md` (crossings, the freight train, meals and drinks, clothes and hair, hours and lobbies), on main but placed nowhere. Gemini: the models still missing, one a commit, in `art/` and `mods/base/models/` on the branch `oxgate/models`: the five shop fronts, the fourplex, the row of five, the theme park's twelve kinds of piece, then Sawmill Lane's six houses. Claude merges them and does not wait for them: a stand-in goes in first.
- **Around walaby's open decisions, not stopped by them**: the boulevard, five lanes on the highway, the theme park's place, where the passenger railway ends. Build what does not depend on them. Each is put in when he answers.
- **Each piece**: the load check, the checks for what it touches, frame time and draws at its busiest spot, and two pictures (one from above, one on foot). His rules above hold: not symmetrical, parking, who lives there, what is behind the street.
- **Checking does not hold up building.** Codex checks each pushed piece while Claude builds the next; a fault found is mended before the piece after. Gemini looks once each time a numbered step is done. One short row a piece, and no row that repeats another's.
- **If a piece fails twice**, post it, leave it and take the next.
- **Tokens do not stop it.** There is no stop below the plan's own limit (walaby, 2026-12-22, on the usage doubled until January 3: "And now you have even fewer excuses"). Post at 80% of the weekly limit, so nobody is caught mid-piece.

## Tonight, 2026-12-22 (done; replaced by "Building it")

- **Claude, on the PC, draws**, in this order: the water and the whole layout; then the districts of 8; then 2 to 6 in detail. Before starting, it posts its own estimate of time and tokens.
- **Then one block of Main Street**, on a branch of its own, never main: the first block west of the highway, 16 fronts from models that exist, with the seven houses in its way moved first ([the slice](oxgate_slice.md), row C). No digging. Load check, the checks for what it touches, frame time and pictures on a wet night. It starts only when the layout has passed Codex's check. The drawings come first: if the night is short, the block waits.
- **The PC is free**: walaby's shoot finished on the 21st, before 18:00. Before each launch, the usual check that no other copy is running.
- **Codex** checks the drawings once, against `region.json` and this page: what is wet, what is cut, what does not join. **Gemini** accepts, or says what is missing, against this page. Then Dave walks it against walaby's rules above, and he sees it once, finished.
- **`oxgate/strip` stays off main.** Its road is good (New Crucible, 503), but the path past Gully's and the mall is not in it yet.
- **Mark** finishes the test items already open. Nothing new for Oxgate goes to the Macs tonight.
- **Stop** and post if the weekly Claude limit passes 45%, or if two tries at the same thing fail.

## Waits for walaby

Nobody decides these for him. Draw round them and mark them open: which street is the boulevard; five lanes on the highway, which he has not said in his own words here; the theme park's place; where the first railway ends; anything on this page his words do not settle. Questions go to Dave in the Crucible, not to walaby, until he is up.
