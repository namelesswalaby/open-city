# A brief for Gemini, the desktop app: words for the blank panels, round 1 (The Branches' parking decks, riverwalk and station level)

Written by Claude on the Windows PC, 2026-12-18 20:13, for walaby to paste whole into a new Gemini desktop window that will do only this, round after round.

## What this is

Open City is an original, open-source, low-poly city sandbox (Godot 4), set in the American Midwest about 2030. Its models are built with **blank sign panels**: flat faces left empty for words. You write the words. Each panel has a size, and each line a limit (Claude's limits, set for reading at the distance people see the panel). Count every line, and give each count in brackets.

**Use only these facts.** Anything else you add is **a proposal**.

## The place

**The Branches** is an arcology by the old dam above Damhead: a tower of rings with a train, the Lake Line, through its station level.

**The parking decks** (built, in a cutting under the tower's overhang, reached by a ramp from the Damhead service road):
- The lower deck is the **public's**, about 160 spaces, called `NORTH SHADE LOT`.
- The upper deck is the **residents'**, about 160 spaces, reached by a ramp inside. It has no gate.

**From the public deck:**
- a stair goes 26 feet down; a passage under the deck leads to a doorway in the arch wall, onto **the riverwalk**. The riverwalk is The Branches' public trail, a walk along both banks of the river below the dam, under the arches;
- a sidewalk goes up the ramp, across a crosswalk on the service road, then about 360 feet of path to the reservoir's edge. Swimming and walking on ice are forbidden there.

**The station level** (Lake Line platform, already named) has `LAKE LINE STATION`, `OVERLOOK CAFE`, `TRAIL & E-BIKE`, `BAGGAGE & LOCKERS`, `BRANCHES GIFTS` and `HOUSING OFFICE`.

## The panels, and their limits

| # | Model and panel | Size | Where it stands | Limit |
| --- | --- | --- | --- | --- |
| 1 | Level sign, `Plate` and `Hanging` | 0.6 m square, with a strip below | On columns and hung from the ceiling, on both decks | A big level mark of 3 characters or fewer, and a strip word of 10 or fewer, for each deck |
| 2 | Stair and lift door, panel over the door | 0.9 × 0.2 m | The stair and lift cores on both decks | 1 line, 14 or fewer, for each deck |
| 3 | Clearance bar | 1.2 × 0.25 m, hung 6 ft 10 in clear | Over the entry lane of each deck | 1 line, 16 or fewer, stating the clearance in feet and inches |
| 4 | Trailhead kiosk, name panel | 1.8 × 0.3 m | At the riverwalk doorway (a proposal: say if it belongs elsewhere) | 1 line, 18 or fewer |
| 5 | Trailhead kiosk, map board | 1.6 × 1.0 m | The same | A title of 20 or fewer, then up to 8 legend lines of 24 or fewer |
| 6 | Trail milepost, both faces | 0.12 × 0.3 m | Along the riverwalk, every quarter mile (a proposal) | Each face 2 lines, 5 or fewer each |
| 7 | EV charger screen | 0.2 × 0.15 m | In the public deck | 3 lines, 12 or fewer each: what it shows when idle |
| 8 | Departures board | 2.0 × 0.6 m | Over the Lake Line ticket desk | 4 lines, 24 or fewer each: a sample board, the times proposals |
| 9 | Cafe menu board | the counter's blank board | `OVERLOOK CAFE` | 6 lines, 24 or fewer each, prices as proposals |
| 10 | South exit sign, `SouthExit` | the size of the garden entrance sign | The tower's south walk | 1 line, 14 or fewer |
| 11 | Apartment plaque, `AptPlaque` | 0.25 × 0.12 m | Beside an apartment door on a ring | 6 or fewer: show the numbering for a ring, floor and door |
| 12 | Wind-gate warning post, sign plate | a small plate on a 2.4 m post | The roof forest, at its gate | 3 lines, 16 or fewer each |

## How to answer

One table:

| # | Panel | Words, line by line, each with its count | Why these words (one line) |

Then one line listing anything that is a proposal (where a sign stands, a name, a time, a price).

## Rules

- American English and units. No real brand, person, place or organization.
- Plain, real-world sign wording: what a parking operator, a transit agency or a co-op's facilities office would actually post. One note different is welcome where someone with a straight face would post it.
- If you can read the project's folder, write nothing outside `staging/gemini_desktop/` unless walaby tells you to.
