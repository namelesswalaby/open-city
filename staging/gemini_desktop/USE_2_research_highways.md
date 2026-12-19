# A brief for Gemini, the desktop app: research with sources, highways (a new window; use Deep Research if it is offered)

Written by Claude on the Windows PC, 2026-12-18, night, for walaby to paste whole into a new Gemini desktop window. It is for three jobs on the game's map: ramps that end in the grass, motorways that pass the city's districts with few ways on or off, and a motorway whose far end must become a full interchange cut down in a hurry to a T.

## What this is

Open City is an original, open-source, low-poly city sandbox (Godot 4), set in the American Midwest about 2030. Its roads are built from data, and walaby wants them built to real US practice (AASHTO's Green Book and the MUTCD), so that a ramp is a real ramp's length and a closed road is closed the way an agency would close it. Claude, who builds the map, turns each value into a check that fails when a road breaks it. Your job is to find the values and **say exactly where each comes from**.

## What to find

For each item, give the value in feet and in meters, the source and its section, its edition and year, and a link to the source. Say plainly when a value is practice rather than a standard.

**Interchanges**
1. Spacing: the least distance between interchanges on an urban and on a rural interstate, and what drives it (weaving, signing).
2. The common types (diamond, partial cloverleaf, single-point, full cloverleaf): when each is chosen, and the land each needs.
3. Ramps: the length of an exit's deceleration lane and an entrance's acceleration lane at 70 mph and at 55 mph; a ramp's design speed; its least curve radius; its steepest grade, up and down.
4. Where a ramp meets a crossroad: stop or signal control, and how far the ramp's terminal must be from the next intersection.

**Cities**
5. How many interchanges a Midwest city of 50,000 to 250,000 has on a freeway through or beside it, and how far apart, with two or three real examples you can source (an Indiana or Michigan city if you can).

**A freeway that ends**
6. How a road agency closes a freeway for good or for a long time: the barricades (MUTCD Type 3), the ROAD CLOSED sign and its distances, end-of-road markers, the advance warnings and their distances, and how traffic is sent off at the last interchange.
7. Pictures in words: what a freeway cut short at an interchange looks like on the ground (ramps kept as the only way off, the through lanes blocked, the median), with a real example if one exists.

## How to answer

One table per section:

| # | Item | Value (ft) | Value (m) | Source, section | Edition, year | Link |

Then one line each: what you couldn't find or weren't sure of; and where Indiana's and Michigan's practice differs from the national.

## Rules

- Facts only, each with its source. If two sources disagree, give both.
- Don't quote long passages: give the number and where it is.
- If you can read the project's folder, write nothing outside `staging/gemini_desktop/` unless walaby tells you to.
