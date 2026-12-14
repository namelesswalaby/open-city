**Oxgate draft 4 — hold district detail drawings.**<br>
The footprint is big enough to read as a regional city. The drawing gives the west bank no clear route to the hospital when a train blocks Main.<br>
Prove a public route around each blockage before fixing building lots.

## Findings, highest priority first

I inspected the [rendered sheet](../../art/map/plan_oxgate.svg) and all 34 [placements](../../docs/towns/oxgate.md) at `08afe33b`. Coordinates are (X east, Z south) in metres. I intersected [draft centre lines](../../tools/make_town_plan.py#L58-L165) with [region.json](../../mods/base/maps/region.json) segments. A coloured grid suggests blocks. It cannot establish a public road through a plant. Detours below assume the proposed bridge and street connections exist. Distances are plan measurements. Train lengths, clearances, response times and runtime costs are unmeasured.

### 1. The hospital trip fails the stopped-train test · 2–4, 6, 8, 12, 14–17, 27, 30

| Close one crossing | What a driver can still do |
|---|---|
| **14 at Main**, near (−958, 7940) | From village 30, cross the bridge and reach the courthouse. The train blocks the direct hospital trip. The southern tick (−1150, 8550) is on the glass works boundary with no drawn public street. Underpass 17 stays west of 14. There is no demonstrated way across. The flats have no named exit either. |
| **15 at county road** `col_0_2` (−50, 7460) | From the elevator, go north past 14 at (−50, 6588), east on `row_4_2` past 14 at (150, 6350), south on `col_1_2` across 15 at (1550, 7294), then west on `row_5_2` to the hospital and Main. Both crossings of 14 must work. |
| **15 at the east-side crossing** (1550, 7294) | Take `row_4_2` to `col_2_2`, cross 15 at (3150, 7169) and return on `row_5_2`. Those two crossings are 1,605 m apart along the track. Only count this if the same train cannot occupy both. |

**Test a second public crossing of 14** near (−1305, 9150). Connect the bridge landing down the river side of the glass works through the flats, then east to `col_0_2`, north to Main and east over the interstate. Only about 33 m separate the nominal bank and works at Z 8330. Reserve the road outside the gate. The map’s fire station is at square (1, −2). Oxgate has no fire base drawn. Try a local bay near (−200, 7750) and trace the reverse trips. Pass only when each neighbourhood reaches the green and emergency entrance and an engine can reach that neighbourhood, with each intended train length stopped in the worst position on either line separately.

### 2. The sheet misplaces existing roads and blocks · 4, 5, 8, 14, 15, 29

[Map coordinates](../../tools/make_region.py#L17-L64) put height **third**. The [plotter](../../tools/make_town_plan.py#L363-L391) uses the last value for Z. It sends 27 bridge points off the sheet. Rows 4, 5 and 6 actually cross the motorway. For example, (341.7, 7950, 38.2) belongs on the interchange bridge. Plot the first two values. Centre existing squares on their coordinates instead of shifting them 50 m east and south. Draw crossing ticks last, label them and distinguish bridges from level crossings. Later layers obscure all four ticks. The two motorway intersections with 14 and 15 near (326, 6057) and (335, 7397) each need an explicit over or under route. The northern tick at (150, 6350) is just 3.3 m into an existing bridge profile, so a line crossing on paper proves no clearance.

### 3. The diagonal runs through the store and the proposed arena · 3, 4, 13, 14, 16, 21, 24

At Z 5500, rail 14 is at X 804, four metres from the centre of [Walaby’s 96 × 76 m store](../../art/data/walabys_store.json) in (8, 55). Keep the northern approach west of X 550 alongside that property, clear of the motorway, until past the forecourt. This leaves the distant connection open. At the arena the track enters the north wall at X −999 and leaves the south at −1027. Try moving the arena 100 m east, trimming the Victorian edge there. The south-east corner of office 13 at (−960, 7940) is only 2.4 m west of the track centre at that Z. Pull the office west towards the green. Clip the flats to the river side of 14. At Z 9550 the track is at −1367, leaving 247 m of the labelled flats on the wrong side. The lower ground fits the story here, with map corners at 7.9 m at X −1450 and 25.3 m at −450.

### 4. Give the underpass a north end · 2, 9–11, 15–17, 19

The two lines meet about 2 m from the station marker. But 17 at (−1000, 7540) has just 20 m north to the mill boundary, then 470 m of works including the dark wing. A driver from the north has no drawn approach. Reserve a continuous public street through the mill parcel at X −1000, including both ramp lengths, or shift the public alignment and the mill edge together. Keep the station forecourt and campus walk out of the ramps. Use the [Battle Creek drive at 5:33](https://www.youtube.com/watch?v=auKrHclmwHs&t=333s) and [aerials](oxgate_aerials.md) for the approach. Keep a pocket of houses and low shops in front of the silos.

### 5. Give freight a route all the way to the door · 5, 10, 12, 18, 23, 32

The six-lane motorway centre runs at X 328–330 through the elevator box and 357–372 through the fairgrounds. Both extend to 380. Trim both and the warehouse parcels to the actual road reserve. Try X 280 as a first eastern limit for receiving. Take trucks from `col_0_2` into the [sample, weigh, unload and exit loop](decatur_research.md). Give staff a separate crossing and door. From the loop, test a westbound industrial street near Z 7000 crossing 14 at X −535, just north of the yards, into the cereal works. For glass, use a southern approach from the county road to the old coke frontage, with a separate plant crossing near Z 8550. Keep the queue inside the gate. Trace a trailer's rear wheels and its exit at each site. Neither trip should require the green or the school gate.

### 6. Protect the exit before counting shop driveways · 8, 22, 27–29

[The street comparison](oxgate_street_evidence.md) shows how little frontage an old shop needs. The west strip ends at X 80, just 21.7 m from the ramp junction. East-side shops start 68.3 m past the other ramp at X 581.7. Neither gap guarantees queue space. Keep the tall signs and irregular forecourts from [Terre Haute at 5:58](https://www.youtube.com/watch?v=OEK_SqxcAcI&t=358s). Use shared entrances with rear access between lots near the ramps. Feed the emergency entrance from a cross street along the hospital's east edge at X 950, independent of the retail queue. Check both approach views before the lane choice. Use [MUTCD §2E.23](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2er1.pdf#page=26) for advance guidance and [§8D.09](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part8r1.pdf) where signals interact with trains. The circle at 29 marks an interchange.

### 7. The river plan needs a continuous dry walk · 1, 6–9, 13, 15, 30

Keep the 180 m river. At Z 7950 the river centre is X −1568, so the nominal banks are near −1658 and −1478. Park 7 spans X −1508 to −1450 there. About half its width is water. Fit the walk landward of the actual bank and reserve bridge landings before placing the bandshell. The [terrain generator](../../tools/make_region.py#L45-L48) uses heights for water. Widening an SVG stroke cannot settle the grades. Trace the canal trail across rail 15 near (−1381, 7540), through the park and across Main to the green. Show waiting space and both path ends. Face the green with shop doors and museum access, putting the parking gaps farther back. Apply [MUTCD §§3C.02, 4I.07](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf#page=629), [Part 9, p. 8](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part9r1.pdf#page=8) and [PROWAG R302, R304–306](https://www.access-board.gov/prowag/technical.html) to markings, timing, priority, clear width, slopes, surfaces and curb transitions.

### 8. The city has enough blocks but too few familiar corners · 2, 4, 19–21, 25, 26, 28, 31, 33, 34

The east grid runs 25 blocks across and 43 deep. Its continuous 2.5 km shopping frontage dwarfs the 550 m downtown. Keep the grid and main drag. Group the busiest businesses at the exit and mile roads with lower-intensity stretches between. A resident would look for a short walk to a corner shop and a recognisable route home from school. At 20, draw the converging streets that explain the [streetcar shops](oxgate_research.md), including a diagonal from the station. Keep 31 as an older burial ground that growth surrounded and 33 beyond the houses. Move farm 34 at (1550, 6000) outside town. It sits on a school edge. The same county road crosses that school and the big park. Shift their occupied portions east of it. Continue footpaths through any closed car streets. If 20 becomes a roundabout, deflect every entry, yield on entry and sweep the largest vehicle per the [project references](../../CONTRIBUTING.md#plan-construction-before-modeling) and [Guide for Roundabouts](https://www.nationalacademies.org/publications/27069). See the [five street tests](street_design.md).

### 9. Give the quiet districts one routine each · 3, 4, 11, 25, 26

These are suggestions under the [four game rules](../../CLAUDE.md#what-the-game-is-settled-by-the-owner). No missions.

- **Flats.** A shift worker cycles to the glass gate. Park across the shortcut and she takes the long way. Move the car and she rides straight home after shift.
- **East side.** A caretaker opens a schoolyard cut-through for the afternoon ball game. A player can use it until the caretaker locks up after the last family leaves.
- **Dark wing.** Beepis pays an attendant to switch on the empty wing’s lights for each factory tour. Hold up the bus and the attendant waits. The lights go out the moment it passes.

### 10. Prove one busy drive before filling 43 rows · 2, 4, 5, 14–19, 22, 27–29

After access approval, test the station, mill street, bridge and hospital route with simple geometry and a stopped train first. Then repeat one furnished east-side kit block across a short test strip beside the interchange. At the motorway’s 31 m/s the camera advances one square every 3.2 seconds. A hundred [foursquares](../../art/data/kit_foursquare.json) at full detail contain 702,000 triangles before garages. Visibility determines the actual load. Share meshes, seed roof and siding colours by lot, and [keep distant buildings visible](../../docs/lessons/streaming.md) until their replacements load. Drive both ways cold, exit, turn back, and compare host and guest colours, worst frame gap, median cost, missing collisions and visible swaps. Apply the [4,000 draw-plus-shadow ceiling](../../tools/sweep.json) to the sample and the [cost regression rule](../../tools/cost_tour.py) against a matched baseline. The existing tour does not visit Oxgate or measure GPU time. Defer the other rows, full mill interiors and fairground detail until that drive passes.

## Keep

Keep the 4.7 by 4.3 km span. Oxgate is modelled on Terre Haute and Battle Creek. Keep the village, river crossing, green, bend and campus in that order. The [two campuses](oxgate_research.md) show where town ended in two different eras. [Battle Creek’s factory neighbourhood](battle_creek_research.md) explains why the same name appears behind the porches and on a hospital wing. Keep the station at the crossing, the two distinct works, the closed wing and the plain east grid with varied kit homes.
