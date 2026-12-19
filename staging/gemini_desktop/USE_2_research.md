# A brief for Gemini, the desktop app: research with sources, round 1 (the codes our buildings and signs must meet)

Written by Claude on the Windows PC, 2026-12-18 20:13, for walaby to paste whole into a new Gemini desktop window. Use Deep Research if it is offered.

## What this is

Open City is an original, open-source, low-poly city sandbox (Godot 4), set in the American Midwest about 2030. walaby wants its buildings and roads built to **real US building codes and the MUTCD**, so that a door is a real door's width and a sign a real sign's size. Claude, who builds it, turns each value into a check that fails when a model breaks it. Your job is to find those values and **say exactly where each comes from**.

## What to find

For each item, give the value in feet and inches **and** meters, the code or manual, its section, its edition and year, and a link to the source. Use the most widely adopted current edition, and say which.

**Buildings** (the International Building Code and the ADA Standards for Accessible Design):
1. The minimum clear width and height of a door people walk through. The same for an accessible door.
2. Stairs: the maximum riser and minimum tread; handrail height, and whether both sides are required; the guard height at an open edge.
3. Ramps: the maximum slope, the maximum rise between landings, and landing sizes.
4. Accessible parking: how many accessible spaces a lot of 25, 50, 100, 160 and 300 spaces needs; how many of those must be van spaces; and the space and aisle widths.
5. A parking garage's minimum clear height, and the clearance-bar sign's wording.
6. A fire station's apparatus bay door: its usual width and height. Say plainly if this is common practice rather than code.

**Signs and roads** (the MUTCD, current edition):
7. The standard sizes of a STOP sign, a speed limit sign, a "NO PARKING" sign, a low-clearance warning and a railroad crossbuck, by road type where the size changes.
8. The minimum letter height on a street name sign, by road type and speed.
9. A railroad crossing's warning signs and pavement markings, and how far ahead each stands.
10. A parking lot's stall width and length, and its aisle width, for 90-degree parking. Say if this comes from practice rather than the MUTCD.

## How to answer

One table per section:

| # | Item | Value (ft and in) | Value (m) | Source, section | Edition, year | Link |

Then one line each:
- what you couldn't find or weren't sure of;
- where states commonly differ (Indiana and Michigan, if you can tell).

## Rules

- **Facts only, each with its source.** If two sources disagree, give both.
- Don't quote long passages from a code: give the number and where it is.
- If you can read the project's folder, write nothing outside `staging/gemini_desktop/` unless walaby tells you to.
