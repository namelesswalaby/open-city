# The study of two games walaby owns: the sheet

*Written 2026-12-06 by Ada on the PC (Windows 41), for the PC's study item. **Nothing here was read from either game.** The session that was given the job could open neither game's folder nor the web (the DEVLOG entry says why), so this is the sheet the study is made from: what to read, what to look at, which of our numbers each answer is held against, and what it would change. A row's last column is empty until somebody has read the file or looked at the game. Techniques and measures only: no model, texture, map, name or picture of theirs goes into the repository.*

## Shot list, for walaby (Windows 45)

Record the game window only (Windows Game Bar, Win+Alt+R starts and stops), one short clip a question. Start the clip's name with its question (`J-1 old`, `B-4 new`: rename it in the capture folder), or say the question and which game aloud at its start. The PC's watcher cuts every new clip into contact sheets by itself, and queues a session to read them; nothing to run. A clip named for a D question is cut every half second, so keep those to 20 or 30 seconds; the others are cut where the picture changes, so length matters less. About ten minutes in all is plenty.

- **J-1**: on a roof or with the camera raised over a plain crossing of two town streets; hold still on one corner for 5 s.
- **J-2**: stand at that corner's kerb, the camera low and close, then walk round the corner along the kerb.
- **J-3**: drive up to that crossing and stop at the line; hold 5 s, looking ahead.
- **J-4**: back on the roof, look straight down at the middle of the crossing; hold 5 s.
- **J-5**: walk along the middle strip of a wide road to where a side street crosses it, and look at its end from both sides.
- **J-6**: from a bridge or a roof over a motorway, film a slip road leaving it, nose to where it joins; or drive along it slowly.
- **J-7**: find a slanted or five-way junction; slow turn of the camera from its middle, then from above if you can.
- **J-8**: in an ordinary car, creep into a kerb head on at walking pace, then at a slant.
- **J-9**: stand at a crossing with lights and turn slowly round, so every post and its distance from the kerb is in view.
- **B-1**: stand on a road bridge beside the rail, then park a car against it; look along the rail.
- **B-2**: from the side of the bridge's end, pan along the rail from the deck to where it stops on the approach.
- **B-3**: stand on the bank under the end of the deck and look up and along it.
- **B-4**: from the bank, the whole bridge side on, still for 5 s; then the same from the water's edge if you can.
- **B-5**: drive slowly from the foot of the approach over the crown and down; camera behind the car, low.
- **B-6**: walk across the deck from rail to rail, looking down at the surface and the kerb.
- **B-7**: drive into the rail at full speed at a slant; record from just before to a few seconds after.
- **D-1**: a hill or a tall roof at clear noon; turn slowly through a full circle over the city (20 to 30 s).
- **D-2**: the fastest aircraft, low and flat out along a long straight road, looking ahead (20 to 30 s).
- **D-3**: the same aircraft climbing to its ceiling over the city, then looking out and down (20 to 30 s).
- **D-4**: the same aircraft flat out in a straight line until something fails to keep up, or for 30 s.
- **D-5**: drive at motorway speed down a road with lamps, trees and parked cars; camera ahead (20 to 30 s).
- **D-6**: the D-1 roof at night; turn slowly through a full circle (20 to 30 s).
- **D-7**: stand in the middle of the longest straight street in the city and look along it, then the other way (20 s).

Our numbers are from Ada's design, Iteration 135 (parts 1 to 3, rules A, J and B), and are what each answer is held against.

Rulers for anything judged by eye: a standing person is about 1.8 m, a car about 4.5 m long and 1.8 m wide, a lane about 3.5 m.

## 1. The older game's plain settings files (to be read, not copied)

These are text files in the game's own folder. Read them where they are; write down numbers, never lines. The archives beside them are not opened.

**How they are read** (Windows 44): walaby runs a script himself, once, from the project's folder: `python .test/study/read_settings.py "<the older game's folder>"`. The script lives in `.test/study/`, outside the repository, and is never committed. It prints counts and measures only to `.test/study/numbers.txt`, and a session fills the "Found" column below from that file. Its test on a made-up folder of the same shape: `python .test/study/test_read_settings.py`.

| # | What to read | The numbers wanted | Held against (ours) | What it would change | Found |
|---|---|---|---|---|---|
| S1 | The file of light, fog and far clip by weather and hour (`streaming.md` row 9, source [10]): one line a weather and hour, with a far clip and a fog start in metres among the colours. | For each weather: far clip and fog start at each hour. Then: the least, the middle and the greatest far clip on a clear day and in the worst weather; fog start as a part of far clip; whether city, country and desert differ; whether night is shorter than noon. | View `R` 800 m (160 to 1200); haze from `R / 4` to `R - 5`, thickest 0.8. | Whether our haze begins too early (a fog start that is a small part of the far clip says theirs began early too, and that is the "grey wall" of row 9); whether a map should give its own view by district, under `"stream"`. | |
| S2 | The streaming settings file (a few lines: memory for streaming in kilobytes, a second figure for a development machine, how many vehicle models at once). | The three figures. | Our loader's limit is time (2.5 ms a frame, 6 in a hurry), not memory. | Nothing in the code. It gives the size of what their distances were bought with: read with S1 and S3 it says how many models a view of that length held. | |
| S3 | The object definition files (one line an object: number, model, textures, **draw distance**, flags). | A count of objects by draw distance in bands (under 50 m, 50 to 100, 100 to 200, 200 to 300, over 300); the share over 300 m (the engine treats those as the far stand-ins); the median for small things (lamps, bins, fences) against buildings. Counts only: no model's name is written down. | Blocks appear whole at `R`; no per-thing distances yet. Row 13 gives car levels at 15, 30, 65, 130 m. | **The spread is the lesson.** If small things go at 50 to 150 m and buildings at 300, then a square's furniture and a square's shell want two reaches, and item 8's `reach` should not be one number for everything in a square. | |
| S4 | The same files' lines for things that change by hour (lit windows, night signs), which carry two more numbers: the hour they come on and go off. | The hours. | Night lighting is not built. | The hours for lit windows when it is (row 12). | |
| S5 | The list of map files the game loads at start, in order. | How many districts the map is cut into, and whether stand-ins are files of their own. Counts only. | One far-view mesh for the map; 100 m squares. | Whether far stand-ins by district (a few big meshes) beat one mesh, for row 10. | |

**The newer game has no plain settings worth reading.** Its tuning is inside its archives, which are not opened. Rows 10 to 13 of `streaming.md` already hold what the public record gives for it; the rest is looking (below).

What I remember of the public record for these files, **unchecked in this session and not to be built on**: the older game has eight hours a weather in S1; clear-day far clips run from several hundred metres to about 1,500 m and foggy ones are a few hundred; S2's streaming memory is in the low tens of megabytes; S3's ordinary objects stop at about 300 m and stand-ins go to 1,500 m and more. If the files say the same, our 800 m with 1,200 at most is the same order as theirs on a machine with a hundredth of the memory, and the answer to distance is not a longer `R` but rows 3, 10 and 11: a stand-in that is always there, merged, and a swap that fades.

## 2. Looking: junctions

To my knowledge neither game shows a junction or a bridge on its title screen or offers a free camera before play, so all of this needs somebody in the game. Each row is one picture, standing still, from the place named. Pictures go in `.test/study/` (not in the repository), named by the row (`sa_J1.png`, `v_J1.png`); an architect's session can then read them and fill the last column in words.

| # | Where to stand and what to look at | The question | Held against (ours) | Found |
|---|---|---|---|---|
| J-1 | A plain crossing of two ordinary streets in town, from above a corner (a roof, or the camera raised). | Is the kerb at the corner round or square? If round, its radius against a car's length. | J7: `corner_radius` 0, a sharp corner. | |
| J-2 | The same corner, at the kerb, a person standing in the picture. | The kerb's height against the ankle. Is it lowered where people cross? Is the pavement one flat sheet round the corner? | Kerb 0.15 m; J4 drops an end over 1.5 m; J3 fills the corner at kerb height. | |
| J-3 | The same crossing from a driver's seat, stopped at the line. | How far is the stop line from the crossing street's edge, and the striped crossing from both? In car lengths. | J5: crossing 0.7 to 3.3 m outside the mouth, wait line at 4.5 m. | |
| J-4 | The middle of that crossing, from above. | Do lane lines stop at the crossing's edge and leave a plain square of road? Does the through road's edge line carry on across the side road's mouth? | J2 and J5: lines end at the mouth; the edge line is left out across a mouth. | |
| J-5 | A wide road with a middle strip, where a side street crosses it. | Where does the middle strip end: at the crossing street's edge, or well back? Is its end rounded, painted, kerbed? | J5: the median ends at its own road's mouth. | |
| J-6 | Where a slip road leaves a motorway, from above. | What fills the nose between the two roads, and for how long: paint, a kerbed island, a barrier with an end piece? | J3: one surface and nothing between, as far as 150 m. | |
| J-7 | A junction where roads meet at a slant, or five meet. | Is there a big plain apron, or islands? How narrow is the narrowest angle between two arms? | J7: under 30 degrees is refused (but a slip). | |
| J-8 | Driving slowly up a kerb in an ordinary car. | Is the kerb a step the car jolts over, or a slope it rides? Does it stop a car at walking speed? | "Kerbs a car feels" (0.15 m, a body). | |
| J-9 | A crossing with lights. | Where do the posts stand: at the near corner, the far side, overhead? How far from the kerb? | J6: a block's things 0.5 m outside a way's outer edge. | |

## 3. Looking: bridges

| # | Where to stand and what to look at | The question | Held against (ours) | Found |
|---|---|---|---|---|
| B-1 | On a road bridge, a person beside the rail and a car beside the rail. | The rail's height against the person (knee, waist, chest) and the car (wheel, window). Solid wall or open rail? | B6: 0.9 m or more, no gap over 0.3 m. | |
| B-2 | The end of the same bridge, from the side. | Does the rail carry on past the deck's end along the approach? How many car lengths? What ends it (a slope down, a post, a turn into the bank)? | B7: while the ground is a metre under the road, 8 m at the least. | |
| B-3 | Under the end of the deck, from the bank. | What holds the end: a wall, an earth slope, the deck running into the hill? Can a person walk under? How high is the deck over the bank there? | B3: ends 3.0 m over the water, 10 m back from its edge. | |
| B-4 | From the bank, the whole bridge side on. | Is it higher in the middle than at its ends? Height over the water in the middle, in person heights. Where do the piers stand, and how far apart? | B4: 4.5 m over the middle half; a slab 0.6 m thick; no piers ruled yet. | |
| B-5 | From a driver's seat at the foot of the approach. | Does the crown hide the road beyond? How long is the climb, in car lengths, for how many person heights? | B5: 1 in 12 at the steepest; Part 1, 7 (a crown closes the view). | |
| B-6 | On the deck, across its width. | Is there a pavement on the bridge, and a kerb between the cars and the rail? Does the road's surface change at the joint (a seam, another colour)? | B6 puts the rail at the outer edge; no joint is drawn. | |
| B-7 | A car driven into the rail at motorway speed, at a slant. | Does it stay on the bridge, ride up, or go over? | `--bridges`: 20 m/s at 30 degrees stays on. | |

## 4. Looking: distance

| # | Where to stand and what to do | The question | Held against (ours) | Found |
|---|---|---|---|---|
| D-1 | A hill or a tall roof, clear noon, looking over the city. | The furthest thing in full detail, the furthest stand-in, and where there is nothing. Is the haze the sky's colour at the horizon? | `R` 800 m; haze thickest 0.8 at `R - 5`. | |
| D-2 | The fastest aircraft, low, along a long road. | What appears first ahead: road, buildings, small things, cars, people? How many seconds ahead at top speed? Does anything ever appear in clear air? | A2: never under three seconds ahead. | |
| D-3 | The same aircraft, high. | Does the haze thin with height? Are the far city's roads drawn? | Part 1, 4: haze to `3 R` from 200 m up; the far view's ways. | |
| D-4 | The same aircraft, flat out, anywhere. | Is there a place it outruns the loading? What is seen then: no road, a rough road, a road with nothing to stand on? | A3: the square underneath is always built and solid. | |
| D-5 | Driving at motorway speed towards a lamp, a tree, a parked car. | At how many car lengths does each appear, and does it pop or fade in? | Row 11: every swap hidden; S3's spread. | |
| D-6 | The same hill at night. | Are far street lamps and car lights seen as points? How far? | Row 12. | |
| D-7 | The longest straight street in the middle of the city, from the ground. | How far can be seen before a building, a bend or a rise closes the view? | Part 1, 7: a view closed at 300 m needs no haze. | |

## 5. What I expect, before anybody looks (so that the looking can prove it wrong)

[inferred, all of it] The three answers most likely to change our rules:

1. **J-1: corners are round.** If both games round every kerb at a corner by a few metres, `corner_radius` 0 is the first number to move, and J3's corner point becomes the middle of an arc. It is a look's number (`ways_look.json`), so the cut does not change.
2. **S3 and D-5: small things have a short reach of their own.** Then a square's furniture is built and woken at a nearer distance than its shell, which is a saving the loader's design (A5, the budget) has not taken.
3. **B-2 and B-3: the rail and the bank are one thing.** If the rail always runs on to where the bank is level with the road, B7's "8 m at the least" is too short for a high bridge, and the abutment wants a wall of its own in the look.
