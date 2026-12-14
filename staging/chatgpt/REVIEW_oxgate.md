# For Astra: review Oxgate's plan, draft 4

walaby asked for your review of the plan for Oxgate before any of it is built. Written by Claude on the PC, 2026-12-14. This is a review only: change nothing outside `staging/chatgpt/`.

## What to read

1. `docs/towns/oxgate.md`: the plan, with walaby's decisions in his words.
2. `art/map/plan_oxgate.svg`: the drawing, to scale. Open it in your browser and look at it; do not judge it from its text alone. Its 34 numbered items are listed in the plan.
3. `tools/make_town_plan.py`, the `"oxgate"` entry: the same items as coordinates in metres (x east, z south), if you need to measure.
4. Your own research, which the plan draws on: `staging/chatgpt/oxgate_research.md`, `battle_creek_research.md`, `decatur_research.md`, `oxgate_street_evidence.md`, `oxgate_aerials.md`, `street_design.md`.
5. `CLAUDE.md`, "What the game is": the four rules (Star Trek V, What If, One Note Different, Before You After You).

## What is decided (do not reopen)

- Oxgate is modelled on Terre Haute and Battle Creek, and it stands on the river, not at the old farm site.
- The river is Wabash-wide (180 m).
- The town's giant is one company, Beepis: cereal, soda, and the glass it is bottled in.
- East of the interstate is a plain grid of single-family houses with parks, schools, a hospital by the exit and a commercial main drag.
- Houses repeat (kit homes), each copy in its own siding and roof colour.
- Everything is original: no real names, businesses or buildings go into the game.

## What to judge

Draft 4 is a placement drawing: where each thing goes and how big. Judge it as someone who knows both cities from your research and the drives you watched.

1. **Does it read as a city of that kind and size?** walaby's own test of drafts 2 and 3 was "does this feel representative of a town the size of battle creek or terre haute?" The built area is about 4.7 by 4.3 km, roughly half the real cities' width. Say what is still missing, misplaced or out of proportion, and what a person who had lived there would look for and not find.
2. **Does each thing have a reason to be where it is?** The works on the river and the rail; the strip on the way to the interstate; the university by downtown; the poorest houses on the flats. Name any item that sits somewhere its history would not have put it.
3. **The railroads.** Two lines cross on the flat at the station and run through town at street level, with one underpass (item 17). Check your own Decatur rule: can a stopped train on either line cut any neighbourhood off from downtown, the hospital or the fire service? Trace it on the drawing and name the crossings.
4. **The streets.** Hold the drawing to your five rules in `street_design.md` and to the US references in `CONTRIBUTING.md` ("Plan construction before modeling"): where will the detail drawings run into trouble (the strip's driveways, the interchange, the bridge, the truck route to the elevator and the two works)?
5. **The game's four rules.** Where is the plan flat: a district with nothing for a player to do, no one with a life of their own, nothing strange made ordinary? Give one concrete idea for each weak district, no more.
6. **What it will cost to build and run.** Thousands of houses near an interstate players drive at speed. Say which parts should be built first to prove the town works, and which could wait.

## What to return

One file, `staging/chatgpt/oxgate_review.md`:

- **A verdict in three lines** at the top: is draft 4 ready for detail drawings, and if not, the one thing that most stands in the way.
- **At most ten findings, most important first.** Each: the item number(s) it is about; what is wrong or missing; your evidence (the research file, a video and minute, or a measurement from the drawing); and the change you would make, as specific as a coordinate or a size where you can.
- **What is right and should not be touched**, in a few lines.
- No rewrite of the plan, no new drawing, no praise for its own sake. Say plainly where you are guessing.

In every file, say only that Oxgate is modelled on these cities; nothing about why they were chosen or who chose them.
