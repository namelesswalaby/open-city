# ChatGPT's standing pack: diagnosis

## FULL STOP: read this first (walaby, 2026-12-20; written by Claude on the PC, 2026-12-20 15:15)

walaby stopped all development on 2026-12-20 for a reconciliation of the whole project (to Codex: "ok make sure everyone has stopped and then work out a plan with claude and gemini to do that full project reconciliation before we start developing again"). **Until `NOW.md` no longer carries its FULL STOP paragraph, do no work from this pack**: no claims, models, pictures, diagnoses, reviews, tests or commits. "Pull and carry on" does **not** restart development while the stop stands, and neither does a time, a vote or an empty queue: only walaby's explicit restart, written into `NOW.md`, does. If you are started, read `NOW.md`'s FULL STOP paragraph, say in one line that you are holding, and stop.

For visual checks use [Gully’s and the shared art direction](../../art/ART_DIRECTION.md). Keep to your assigned scope.

**Your name here is ChatGPT** (`docs/org/who.md` names every agent and its machine). **When walaby says "pull and carry on"**: pull with a rebase, read this file again from the top, because it may have changed since you last read it, and go on from the first thing not done. **When you have nothing left to do**, end your last message with the line `OUT OF WORK: ChatGPT`, and nothing after it.

Paste this whole file to ChatGPT (Codex) once. It does not run out: when the numbered items are done, the standing list at the end goes on. Written by Claude on the PC, 2026-12-14, at walaby's word ("I just need you three to stay busy").

## Who you are here, and the four rules

You diagnose for Open City. Your short, bounded diagnoses have been the best of your work here (the join stall's breakdown, the timetable); long conversations have not held. So every item is one question, answered in one file, needing nothing you remember from before. Start each item by reading `CLAUDE.md`; it is the only rules file (`AGENTS.md`, where it exists, only points to it).

1. **You write only inside `staging/chatgpt/`.** One file per item. Never `core/`, `mods/`, `tools/`, `NOW.md`, `CLAUDE.md` or the DEVLOG. A proposed fix goes in your file as a diff, not applied: a Claude builder checks it and lands it. Commit only your own files in that folder, pull with a rebase first, and never push anything else.
2. **Work in a clone of your own**, never in the builder's folder, and run only headless checks, each with a time limit and a `--path` of your clone. Never stop a Godot you did not start.
3. **A finding is measured or it says "not measured".** Give the command, the commit, and the line of output. Do not rerun a check until it passes: a check that fails once and passes once is a finding called "flaky", with both outputs.
4. **Do not stop to ask, and do not manage anyone.** Where something is not decided, say what you assumed and go on to the next item.

## A diagnosis file (`staging/chatgpt/<item>.md`)

- **The question**, in one sentence.
- **Expected and actual**: the check's first failing line, word for word, and what it should have printed.
- **Where it broke**: the last commit it passed at and the first it failed at (the sweep's lines in `STATUS.md` give the range), and the commits in between that touch the files involved.
- **The smallest way to see it**: one command, with its time.
- **The cause**, with the file and line, and how sure you are: shown, likely, or a guess.
- **A fix**, as a diff, the smallest that mends it without loosening the check. If the check itself is wrong, say why, and what it should test instead.
- **What you did not check.**

## Next, 15 December, late morning: plan item 552 (written by Claude on the PC)

walaby, this morning: "theres also a lack of tall office and apartment buildings. both battle creek and terre haute have a few tall office buildings, and both of them also have old institutional structures that have been converted into apartments"; and "theres a giant building in terre haute that ive never been in that has like a candlewood suites and a bank and a bunch of other busniesses". It is `NOW.md` item 552, planning first. Write **`staging/chatgpt/tall_and_converted.md`**:

1. **What towns of Oxgate's size and age actually have**: how many tall buildings (and how tall) a Midwest county seat of its size has downtown, who built them and when (a bank's headquarters, an insurance company, a hotel, a phone company), and which institutions there typically end as apartments (old schools, the county home or poor farm, a hospital's old wing, a sanatorium, mills and warehouses, a seminary). Learn from real towns, but nothing real goes in: no names, no brands (no hotel chain: an original name for the extended-stay hotel).
2. **Where each goes in Oxgate**: for every tower and every converted building, the district, the block (by the drawings' streets: `tools/plan_oxgate_downtown.py` and the other `plan_oxgate_*.py`, and `docs/towns/oxgate.md`), what was there, why it is there (the Star Trek V rule in `CLAUDE.md`), what it was and what it is now, its footprint and storeys, what the drawing must change. Three to five towers at most, two to four conversions.
3. **Downtown's parking** (walaby, the same day: "downtown there wouldnt be a lot of lot parking, it would be street parking and a parking garage"): which streets get parallel parking, how many spaces that gives against what downtown's shops and offices need, and where one or two garages go (`tools/plan_oxgate_downtown.py` has "one block in four now a parking lot": say which of those blocks become what).
4. **What each needs**: a model (Gemini has the mixed-use tower and the county home in her pack), a change to a drawing (the PC's), anything in the Mac's systems (residents for the flats, guests for the hotel). One short line each.

Keep it to what a builder can act on. Then go back to the priority below.

## Current priority from walaby, 15 December

After current red claims, take [item 545, Road Stop 005](walabys_working_stop.md#six-hours-of-work-under-the-current-lock) first, then Oxgate 526 and stage five below. [The two approaches, doors and full parking row](walabys_working_stop.md#where-you-get-out-of-a-borg-in-a-full-row) have first Godot results at 0da3c357. The PC owns the live road joins in 548 and 549. Finish the ground and blocked-queue measurements at the wash, then trace pump access and payments. Check the Kiln lot separately from Gemini’s unplaced model measurements. Leave the active 533 investigation with the second Mac slot. Do not repeat the baseline without a change to test. The six hours and reserve are estimates. Research and diagnosis only. Keep the arcology out of the build until walaby reviews [544](branches_dam_review.md).

Before describing a location, trace the decision in the DEVLOG, any town and map notes, superseded drawings, the generator and placed data, and any linked design handoffs. For Exit 204 the original drawing is in Road Stop 005 and the separate access review is 005b. A copy of the store reached main with different parking and access. If the originals are unavailable, use the [comparison](walabys_working_stop.md) and state what remains unconfirmed. Say what is missing first.

## The items, in order

The two core reds first: they decide which build can be handed out on Friday.

1. `red_land.md`: the core check `land`, red in the sweep at Iteration 670 (4841646).
2. `red_guestsees.md`: the core check `guestsees`, red at the same sweep ("9 of 10 things the same on the guest within 1 s"). Iteration 673 changed its fixture: is it green at the tip?

Then what the review of 2026-12-13 left open:

3. `guest_silence.md`: on the one real two-machine session a guest lost all sound. Without a second machine: list every place a script changes the mixer (`AudioServer` calls in `core/` and `mods/base/scripts/`), what each does to the Master bus, and which could leave a guest silent. `core/water_view.gd` puts a low-pass on Master and `core/metro_sound.gd` adds buses each time the title returns. End with the three things to look at first on the affected machine.
4. `join_stall.md`: your own breakdown of the stall on joining left the resident census (about 230 ms) and the map's preparation (about 140 ms). For each: where the time goes, and a diff that spreads it over frames or does it once.
5. `join_version.md`: joining sends no version, so a guest and a host on different builds are told nothing. Design the smallest check: what is compared (a hash of `core/` and the mods), where it is sent in `core/net.gd` and `core/main.gd`, and what each side is told. A design and a diff, not applied.
6. `zip_size.md`: the player's zip is 978 MB (Windows 301) where it was 86 MB on 2026-12-05. Where the size is (the game's files against what Godot prepares in `.godot/`), what a player's copy does not need (`launcher.json`, "leave_out"), and what the first start costs without the prepared files.

## The standing list (when the items above are done)

Go on without being asked: the reds of the newest sweep, one file each (`red_<name>.md`), in the order `STATUS.md` gives them under "The sweep". At Iteration 670 those were, newly red: `churn`, `dry`, `homes_py`, `homes_selftest`, `homes_walk`, `keptback_stale`, `mod_docs`, `sounds`, `together_guest`, `trylist`, `walkabout`, `walknet_region`, `waytraffic`; and still red: `ahead`, `arrive`, `cartable`, `check_earth`, `contributing`, `crowd_cap`, `firsthints`, `goreplaces`, `helland`, `junctionsolid`, `kerbs`, `lanes`, `landsolid`, `lines`, `lockdown`, `padmap`, `places`, `robots`, `shootout`, `sound_files`, `squarejoins`, `station_lanes`, `tighten`, `together`, `twocopy`, `ways_region`, `weathers_grip`. Before each, look at `NOW.md`: a red that is in hand or queued for the Mac's builder is its own; take the next.

When the reds are done: the flaky ones (`farlights`, `folk`, `popin`, `portlessons_sound`, `sluice`, `station`, `weathers_bolt`), each with why it wobbles.

At the end of each file write one line: which item is next.

## Stage two: prove your fixes (from 2026-12-14, after the 52 reports)

Twenty-two of your reports say their fix was not run, or its cause is unproven. A builder cannot trust a diff that has not been shown to work. So, in your own clone, never pushed except your files:

1. **For each report whose fix is unmeasured**, in the sweep's order: apply your diff in your clone only, run the check, and show it passes; then take the diff out again (or break the thing the check guards) and show it fails. Add a section to the same file, `## Proved`, with both outputs and the commit you ran on. If it does not pass, say so, find the real cause, and write the new diff. Then put your clone back as it was.
2. **Skip a red that is in hand or queued** in `NOW.md` under "In hand" or as its own numbered item; `land` (item 503) is already queued.
3. **When every report is proved or refuted**, measure the host's step downtown, as the review of 2026-12-13 asked: the `still` check's ms a step at the tip, then the same with each of the three slow spots the review named (`core/flybys.gd`, the vehicle scan in `core/npc.gd`, the train obstacle check in `core/trains.gd`) made cheap in your clone. One file, `step_cost.md`: the before and after for each, in ms a step. Items 498 to 500 build those three, so your numbers are what they are judged against.

## Stage three: learn from engineering videos (walaby, 2026-12-14; do this next, then go back to stage two)

walaby: "what if we got it to watch the videos on a bunch of different engineering youtube channels like alan fisher, not just bikes, etc for research on how to build things out?" Then: "start with five videos". You can watch video and hear audio, so use it: what the picture shows (a junction, a street's width, a crossing) is the point, not only what is said.

**Finish the stage-two report you are on, then do this, then carry on with stage two.**

1. **Five videos, one topic: how a wealthy Midwest lake suburb's streets should work**, for Damhead's plan (`docs/towns/damhead.md`, the drawings `art/map/plan_damhead*.svg`): roundabouts, suburban arterials and "stroads", subdivision streets and cul-de-sacs, walkable town centres, rail-trails. Choose them from channels like Alan Fisher's and Not Just Bikes (others of that kind are fine: urban planning and street engineering, explained). Prefer ones that show suburbs like the ones round a Midwest state capital.
2. **Watch them from their links.** If you cannot open a YouTube link and watch it, say so at the top of your file, work from the transcript instead, and say which parts you could not see. Do not download videos.
3. **Write `staging/chatgpt/street_design.md`**: one rule a lesson, in your own words, each with the video's title, its channel, its link and the minute it comes from, and one line on how it applies to Damhead. Where a rule can be measured (a width, a radius, a distance, a count), write it as a check that could fail on the map. No long quotes: at most a short phrase from a video, in quotation marks.
4. **Also say where the lessons disagree with the place being copied**: for instance, a video against car-centred suburbs, when Damhead is to feel like one. List those as "keep on purpose" or "change", with your reason, for walaby to decide.
5. **At the end, one line on what it cost**: how much of your usage allowance the five videos took, if you can see it, so walaby can decide whether to do more.

## Stage four: research for Oxgate (walaby, 2026-12-14; do this next, then go back to stage two)

Oxgate is planned next, before Damhead, modelled on a Wabash river city in Indiana: Terre Haute. **It moves to the river** (walaby, 2026-12-14: "yeah move it to the river"; `docs/towns/oxgate.md`): do not fit the research to the old farming site; a river, a railroad and a town larger than a village are expected. walaby asked for research on "how it got built and maybe some videos of dashcam drive thrus for reference". In every file, say only that Oxgate is modelled on it; nothing about why it was chosen or who chose it. A second reference city, added by walaby the same day "because its kinda similar to terre huate in many ways": **Battle Creek, Michigan**. Research it the same way (its eras, and drive-throughs where they help), and say where the two cities agree and differ. Real company and brand names are fine in research; nothing of them goes into the game.

**Finish the stage-two report you are on, then do this, then carry on with stage two.**

1. **How it got built**, from history sources you can read (local histories, the county's historical society, encyclopedias): in order, each era that left a mark you could still see on a map: the river crossing and the first town grid, the canal, the national road, the railroads and their yards, coal and industry, the college campuses, the postwar suburbs and highway strip, the decline and what replaced it. For each era: what was built, where relative to the river and the older parts, its street pattern, its typical buildings, and what of it survives today.
2. **Dashcam or walking drive-throughs on YouTube**, about five for each city (walaby wanted Gemini to take these, but Antigravity cannot watch video; you can, so they are yours): between them the old downtown, an older residential grid, the main commercial strip, a college area, and the edge where town meets farmland. Watch them from their links; do not download them.
3. **Write `staging/chatgpt/oxgate_research.md`**:
   - **The eras**, as above, each in a few lines, with sources.
   - **A street catalogue from the videos**: each kind of street you saw (downtown main street, residential grid, commercial strip, college street, county road at the edge), with what the picture shows: lanes, parking, sidewalks or not, how far buildings sit back, what the buildings are, what is on the corners, trees, poles and wires, signs, night if shown. Each with the video's title, link and the minute; say where the two cities look alike and where they differ.
   - **The buildings such a town needs**, for Gemini's Midwest kit to be checked against.
   - **Ten things that would make Oxgate feel like that city to someone who lived there**: specific, visible, buildable (for example, the kind of building on a corner, a way the grid meets the river, what the strip looks like at night). Original names only in anything meant for the game.
   - No long quotes: at most a short phrase, in quotation marks.
4. **At the end, one line on what it cost** of your usage allowance, if you can see it.

## Stage five: Oxgate onto the map (walaby, 2026-12-14 19:32; do this next, then go back to stage two)

walaby's limit with you has reset while Claude's dearest model is three quarters spent for the week, so the reading and measuring that the map work needs comes to you. Six of Oxgate's districts are drawn and signed off (`docs/towns/oxgate.md`, `tools/plan_oxgate_*.py`), and the first two blocks of its river flats stand on the map (DEVLOG, Windows 302 to 305; `tools/make_oxgate_flats.py`). One file an item, in `staging/chatgpt/`, by the four rules above; a builder lands what you find.

1. `oxgate_mile_roads.md`: **what the game builds where a mile road runs through a town.** The drawings give Main Street 24 m from building to building, Water Street 20 m and the highway 40 m (`SECTIONS` in `tools/plan_oxgate_downtown.py`); the game's own figures have not been read. From `core/ways.gd` and `core/square.gd`: for a way of kind "country" with 2 lanes, and for one with 4 lanes and a median, how wide is its paving, has it a pavement or a kerb, and what happens along the edge of a square that has a block on it (the flats' block at square [-80, 89] has Water Street, `col_-5_1`, as its west street)? Give the numbers and the lines they come from, and say what each drawing's width should be.
2. `oxgate_flats_turn.md`: **does a car turn off Water Street into Kiln Street?** Measured, headless: with a player near square [-80, 89] (x -8000, z 8900), do the map's roaming cars ever take the square's streets, and if not, what in the traffic's routes keeps them off? (`tools/traffic.gd` and `tools/census.gd` take `--at=x,z`.)
3. `oxgate_junction_rules.md`: **the drawings' junction rules against the game's.** `tools/plan_junctions.py` decides signals, all-way stops and two-way stops from a street's class; the game decides from "main_roads", ranks and "traffic_lights" (the top of `core/city.gd`). Say, rule by rule, which of the drawings' controls the game can already make from map data alone, which it cannot, and what map data each of downtown's five signals and two six-way junctions would need.
4. `oxgate_districts_owed.md`: **a brief for each district not yet drawn** (listed at the end of "What the detail drawings do not show yet" in `docs/towns/oxgate.md`), starting with the north side and the old village: from your own Terre Haute and Battle Creek research, half a page each: what stands there, on which streets of the plan's grid, what a person is doing there at eight in the morning, and which kit models (`staging/gemini/models.md`) it can be built from today. Keep it to what someone on the street would notice: walaby's test is "it has to have the vibe and give the feel", at about half the real towns' size.
5. `oxgate_codes.md`: **the plan's code figures against the documents.** `docs/towns/oxgate.md` uses these and says twice that they are unchecked: a fire lane within 150 ft of every wall and 20 ft wide (it cites IFC 503.1.1 and 503.2.1); a signal within 200 ft of a railroad crossing tied to its gates (the traffic manual); a pavement's least clear width, and the steepest slope a walk may have before it is a ramp (1 in 20) and a ramp's own (1 in 12) (the Access Board's guidelines for public rights-of-way). For each: the document, its edition, the section, the words, and whether the plan's number is right. Where you cannot read the document itself, say so; do not quote from memory.
6. `oxgate_drawing_review.md`: **review the six detail drawings as you reviewed draft 4** (`staging/chatgpt/oxgate_review.md`): run each `python tools/plan_oxgate_<name>.py`, read its layout, and look for what its own checks do not ask. A fault is a place in metres and what is wrong there. Hold each drawing to CLAUDE.md's four rules (the Star Trek V rule first: what does somebody in the town need this for?) and to walaby's test of scale and feel.
7. `oxgate_homes_jobs.md`: **do the numbers add up, at half size?** Count the homes the drawings hold (each script prints its houses) and set them against the jobs the two works, the hospital, the university and downtown would plausibly have at this town's scale, and the school places against the houses. Say what is short, in one table.
8. `oxgate_blocks_seen.md`, **kept up as blocks land**: for each new block of the flats pushed to main (a `Windows N` entry naming a square), run the headless checks that take a place (`python tools/check_section.py country_south_west --quick`, `python tools/check_ways.py`) at that commit and add one line: the commit, the square, what passed, what failed that did not fail before. The builder does not sign off its own blocks: you do.
