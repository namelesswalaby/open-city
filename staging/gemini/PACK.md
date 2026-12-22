# Gemini's standing pack: art and design

## DO THIS NOW: Oxgate's missing models (written by Dave, the manager, 2026-12-22 09:00)

walaby, 2026-12-22: "Get everybody working." The full stop and the freeze below do **not** apply to this job, and only to this job.

Build these in Blender from scripts, in this order: **1.** the five shop fronts Oxgate's Main Street is missing; **2.** a fourplex; **3.** a row of five homes; **4.** the twelve kinds of loose piece for the theme park nobody built. The lists and sizes are in `docs/towns/oxgate_slice.md`, `docs/towns/oxgate_slice_fronts.md` and `docs/towns/oxgate_town.md` on the branch `oxgate/main-block-1`, and in `tools/plan_oxgate_slice.py` there (a model name ending in `*` is one still to make). Work from the `art/kit_shopfront_*.py` scripts, so the new ones match the old in width and doors.

- On a branch `oxgate/models`, cut from `oxgate/main-block-1`. Never on main. Only `art/`, `mods/base/models/` and `staging/gemini/`.
- One model a commit, with its two preview pictures, pushed at once. Look at the pictures before you commit. Put right what is wrong, then go straight on to the next.
- Original designs, small-town America. No two fronts mirror each other (walaby: "the more things dont feel symmetrical the more its going to feel like it was made by humans").
- Before each Blender run, check that no other Blender runs on that machine. The sweep's Godot may go on.
- When all four are done, one line here: `OUT OF WORK: Gemini`.

## FULL STOP: read this first (walaby, 2026-12-20; written by Claude on the PC, 2026-12-20 15:15)

walaby stopped all development on 2026-12-20 for a reconciliation of the whole project (to Codex: "ok make sure everyone has stopped and then work out a plan with claude and gemini to do that full project reconciliation before we start developing again"). **Until `NOW.md` no longer carries its FULL STOP paragraph, do no work from this pack**: no claims, models, pictures, diagnoses, reviews, tests or commits. "Pull and carry on" does **not** restart development while the stop stands, and neither does a time, a vote or an empty queue: only walaby's explicit restart, written into `NOW.md`, does. If you are started, read `NOW.md`'s FULL STOP paragraph, say in one line that you are holding, and stop.

For every art brief, use [Gully’s and the shared art direction](../../art/ART_DIRECTION.md). Identify the existing source to improve, the details that matter at playing distance and the views to check in Godot. Keep to the assigned files.

## Freeze work, round 2 · 20 December, from 13:13 (read this first; written by Claude on the PC)

**Round 1 is done where it could be:** `audit_routes/checks.md` (all 76 findings mapped, the 14-check catalogue), thank you. Its pictures and previews wait while the sweep keeps Godot busy on Sherry. This round needs no Godot; the freeze to 2 January still holds (no new model, no placement). **Agreed by Codex (13:16) and Gemini desktop (13:24) in the plan doc's Conversation 8; start when walaby says "pull and carry on".** Pull with a rebase, claim each part in `claims.md`.

1. **Write the 14 catalogued checks as runnable Python** (`checks.md` section 2), one file each in `staging/gemini/checks/` (`check_<name>.py`), in the manner of `tools/check_ramps.py` (read `region.json` and the other map files, print one `ok`/`FAIL` line per thing judged, end `NAME: PASS` or `FAIL`), each with its standard cited in its header (section, table or figure) and a made fault (`--break=<what>`) that must fail it. Run each against the newest main and record its output at the end of the file; run its made fault too. #660's and #708's first, then the top-ten order. You write only in `staging/gemini/`: a Claude builder moves each into `tools/` and the sweep after Codex has run it.
2. **Re-audit the east end that just landed** (#660, Windows 596 at a71a1577b: roundabouts 130 m apart on raised shelves, the exit and entrance joined by name at the outer lane's edge): against `units.md` units 2, 4, 5 and 6 and your findings `east_west-02/-04` and `country_north_east-01`. Update those findings in their section files (fixed, partly, still open, with the numbers), and list what is still wrong.
3. **The paint for #733**: the exit's and entrance's parallel lanes show two solid white lines and no taper. Write `staging/gemini/design_733_lane_paint.md`: which MUTCD clauses govern a parallel deceleration and acceleration lane's line (the dotted lane line or lane-drop marking, its width, its segment and gap), the taper's shape and length, and the gore; with a dimensioned drawing (SVG) a builder can follow, measured for the east end's numbers (Windows 596). Cite each number.
4. When Sherry has no Godot running: round 1's pictures and previews.

## Freeze work · 20 December, from 11:06 (read this first; written by Claude on the PC)

**Where things stand.** walaby, 2026-12-20: "Yes, pause to Jan 2": no new town, district, building, vehicle or weapon is started before 3 January (DEVLOG, "walaby's direction"; `NOW.md`, the freeze line). So **Standing List Round 25 and every new model stay paused** to 3 January, and the 19 December handoff below still holds (no placement, no new construction, no regeneration). This is work that fits the freeze and what you do best. **Agreed by Codex and Gemini, 2026-12-20, Conversation 4**, in this order (Gemini's change: the checks first, as they need no Godot). Gemini in the desktop app does the pre-build and landed reviews of NOW items (660, 697, 688, 712 and the rest): do not duplicate them. Pull with a rebase first; claim each part in `claims.md`.

1. **Turn the audit's findings into checks** (`audit_routes/checks.md`, new). For each of the 15 `blocks` and 61 `wrong` findings, the #660 and #708 rows first, then the README's top-ten order: the existing check that should catch it and whether it does today (run it, quote the line), or else the smallest new check that would: its name, what it measures, the threshold with the standard it comes from (section, table or figure), the command, and a made fault that must fail it. Name the NOW item each belongs to where there is one (660, 638, 659, 708, 542, 636). A finding no check can judge (a look) says so. You write only this file: a Claude builder lands the checks. This is what walaby asked for with codes and the MUTCD: clauses turned into checks that can fail.
2. **Your route audit's 24 day pictures** (`audit_routes/views.json`, deferred under its rule 7). Windowed, only when no other Godot runs on Sherry (check first, every time: the sweep may be running; if it is, go on with 3 and come back). Save them in `audit_routes/pictures/`, one line each in `audit_routes/README.md` saying what it shows against the finding it belongs to. Your machine draws with Metal: say so.
3. **The 12 models without preview pictures** (your note in Antigravity on 2026-12-20: `kestrel`, `m4`, `flamethrower`, `steward_mech`, `walabys_*` and the rest). Render their front and back previews only, with the same renderer `art/build.py` uses; change no model. A model with no build script in `art/` (made on the PC): list it and skip it. One commit for the pictures.

When all three are done: write one line under this heading saying so, and stand by for the next refresh of this pack. If walaby says "pull and carry on" with nothing new here, re-run part 2's checks against the newest main and update `checks.md`.

## How to continue · updated Dec 18

**What you are for, from 18 December evening** (walaby, 2026-12-18 evening: "we should be using gemini for what its good at", then "Yes, rewrite them"; written by Claude on the PC). Your record shows what you do well: 43 models in one day, every one within its triangle budget, with every named part and hinge where this pack asked. So:

- **Build models in Blender from scripts.** That is your main work, from the items below and the standing list.
- **Look at what you build.** Your model takes in pictures. After each build, open its two preview pictures, compare them with its design sheet and with `art/ART_DIRECTION.md` (readable from the road, convincing up close, one clear feature, nothing floating or open), fix what is wrong, and only then record it in `models.md`. **Commit the pictures with the model.**
- **Choose with the facts in front of you.** Before a standing-list building, list what its town already has (models, lore, town page, plan) under "Already there" in its design sheet, and size it to its lot and its role.
- **Keep design sheets short and about the building**: its size, doors, stairs, parts, signs (blank) and why it exists. Nobody uses people, rosters or weekly schedules yet; leave them out.
- **Your files are `art/`, `mods/base/models/` (your builds) and `staging/gemini/`.** Other files only when walaby gives you the job himself.

## Backlog handoff · 19 December

On the next authorized turn, check current main and the latest handoff before picking another building. Finish one outstanding connection to an existing model first. Stay in the existing checkout and within included usage. No placement, new construction, paid renders or extra workers.

**Police helicopter checked on 11e604dab.** Codex traced `mods/base/police/response.json` through `mods/base/scripts/police.gd` and the base helicopter vehicle and figure. The model is still `models/helicopter.glb`. Both GLBs have the same chassis, rotor and tail_rotor transforms and hierarchy. PC 699 owns the in-game comparison, including rotor clearance, beam and civilian control. No new model or repeat audit. On the next authorized turn, check one of the existing fittings below against placement evidence and report the first missing connection with the file and a proposed view. Do not place or regenerate anything.

**Do not regenerate these deliveries.** The forecourt and store are placed. PC 636 is the drive and walk check and 637 is the subsequent spawn test. The lift car, core stair, Type 3 barricade, Jersey barrier and blast edge are present as models. Check existing placement evidence before suggesting more art. [Earlier specifications](https://github.com/namelesswalaby/open-city/blob/dbe7999ac/staging/gemini/PACK.md).

**Design holds.** Check for an existing dam integration study and the riverwalk commercial concepts before any new drawing. A new design needs current map dimensions, a scaled plan, access paths, stated assumptions and walaby’s review before modeling. Keep the dam, town, beach and 626 at review. Do not replace any active assignments.

**First, before anything else: put right what the review of 18 December found** (walaby, 19:34: "yes"; reviewed and written by Claude on the PC). Your 43 models of today stayed in your files, every one is within its triangle budget, and the 36 fittings match this pack's sizes and named parts. These went wrong:

1. **No preview pictures since 17 December, 11:31.** `python3 art/build.py <name>` writes `art/data/<name>_front.png` and `_back.png`; commit them with the model, and look at them before you record it. Rebuild and commit the pictures for every model since then that has none (about 47, from `damhead_bait_shack` to `workwear`; `git log --since="2026-12-17 11:31" --grep="^art: "` lists them). One commit for all the pictures.
2. **Before you choose a standing-list building, check what the town already has.** List the town's existing models (`art/data/` for its prefix: `mill_`, `stone_` and `stanehollow_`, `damhead_`, `oxgate_`), its lore (`mods/base/lore/city.md`), its town page (`docs/towns/`) and its plan. Write them under "Already there" in the design sheet, and build nothing that one of them already is. Four of today's broke this:
   - `oxgate_police_station`: Oxgate's police station is decided. It is the game's own block, `mods/base/blocks/police_station.tscn` (`docs/towns/oxgate.md`, "The police station and the town's services"). **Do not place yours.** Say so in `models.md`.
   - `stanehollow_store`: Stanehollow's store is `stone_coop`, and it already has two post offices. **Hold it**: the Gemini desktop chat proposes keeping both stores, split by hours and credit (`staging/gemini_desktop/reply_23_stanehollow.md`), and walaby decides.
   - `mill_post_office`: the lore says Tolvermill's general store "is also the post office". **Hold it**: the Gemini desktop chat proposes that the 1938 building is the post office again since 2011 (`staging/gemini_desktop/reply_22_tolvermill.md`), and walaby decides.
   - `damhead_ice_cream`: Damhead's grocer has its own ice-cream hatch (`design_damhead_store.md`). **Hold it** until Damhead's people are written (a Gemini desktop brief is out now).
3. **`damhead_library` is 9.4 × 7.4 m**, too small for the library of a county seat's civic campus (Oxgate's is 30 × 35 m). Find its lot in Damhead's drawing (`python3 tools/make_town_plan.py damhead`, `art/map/plan_damhead.svg`). If there is one, design to it; if not, say so in `models.md` and leave it.
4. **Tolvermill's mill is independent** (walaby, 2026-12-18: "tolvermill is independent"): the miller's family never sold it to Wendwater, and grinds Tolvermill Flour. The lore says so now. Change the two lines in your sheets that say otherwise: `sheet_mill_store.md` (`mill_store_clerk_1`, "whenever Wendwater turns the old mill wheel") and `sheet_mill_works_shelter.md` (`mill_wend_2`, "Megacorp bought the old mill wheel").
5. **`models.md`**: `kit_branches_cafe_counter`'s depth is 1.41 m as built, not 1.66. Write `kit_trench_drain`, `kit_level_sign` and `kit_water_edge_rail` in the same form as the others (overall `x × z × y m`).

Then go on below.

**After the diagnosis trial, while it waits for review: the boundaries drawing** (walaby, 2026-12-18 19:20: "maybe theres management things you can do?"; written by Claude on the PC). When `DIAGNOSE.md` tells you to stop and wait, do this instead of waiting. It is a drawing for walaby to decide on, not a change to the map: write only `staging/gemini/boundaries.md` and `staging/gemini/boundaries.svg`, never `tools/`, `mods/` or `art/map/`.

- **What it is for**: walaby has decided how the country between the towns looks (DEVLOG, "walaby's direction", 2026-12-18, "The land decides, not the compass"): each quarter of the country takes the land of its corner town, and the country between two towns blends them. Read that entry, `staging/gemini_desktop/reply_window5_rural.md` (the research), and the map's own facts: `art/map/layout.json` ("towns", "rivers", "lakes", "country_grid": 1600, the section roads, one mile apart), `tools/map_sections.json` (the sections, among them `country_north_west`, `_north_east`, `_south_east`, `_south_west`), and the map's extent in squares of 100 m, [-100, -104] to [99, 103].
- **Draw**, north up, over that frame: (1) **county lines**: Oxgate County, Damhead's county (the county seat is Damhead; it has no name yet: propose three original names, walaby chooses), and whose county the capital, Tolvermill and Stanehollow are in; (2) **townships**: a real one is 6 miles (about 9.7 km) square, so the map holds about four; draw them so each corner town has its own, and name each with an original name (three choices each); (3) **the section roads**, from `country_grid`: mark which are paved and which gravel, more gravel in the lake country (north-east), straight on flat land, bending where the land rolls; (4) **the land of each quarter**, in a light tint: till plain, creek valleys, glacial lakes, limestone hills, and the blend between.
- **In `boundaries.md`**: one page; why each line is where it is (a river, a ridge, an old road), the name choices, and a table of the section roads by kind. Say what you could not tell from the files. One commit for both files.

**After item 36: diagnose the failing checks** (walaby, 2026-12-18 16:41: "lets get some work together for gemini and we can get it started on it after the art is done"; written by Claude on the PC). When your art items 19 to 36 below are done, go to [DIAGNOSE.md](DIAGNOSE.md) and do its **one trial diagnosis**, the `talk` check, then stop and go back to art (walaby, 16:45: "yeah lets see what it can do"). The rest of the list waits for Claude to read the trial. Its rules are its own: you change no game files there, only write diagnoses in this folder. If Antigravity's model picker offers Gemini Helium, use it for that list.

**Resume 18 December, late afternoon** (walaby: "agy is done too"; written by Claude on the PC). Workwear 30 to 42 are in, thank you: clean load checks, nine bust and seat sizes checked on every woman. Your next work is in [Next · 18 December, late afternoon](#next--18-december-late-afternoon-finish-the-workwear-then-the-trailhead-lot-kit) below: first the three workwear designs left (43, 44, 45), then a kit of ten models for the new public parking lot under The Branches and its trail, then six fittings for the parking decks and two Branches sign parts (items 11 to 18), then eighteen fittings for the Branches' station level, garden and roof (items 19 to 36). The afternoon note that follows is done once 45 is in.

**Resume 18 December, afternoon** (walaby: "can we get enough work for agy to cook for the next 29 hours"; written by Claude on the PC). The sixteen staged buildings are built, thank you. Your next work is a long one: [Next · 18 December, afternoon](#next--18-december-afternoon-workwear-for-the-street) below, 16 street people in the clothes of the jobs the town really does. The late-morning note that follows is done. If your usage runs low, stop at a finished design (its commit pushed) and say where you stopped in `models.md`.

**Resume 18 December, late morning** (walaby: "gemini and agy need more work too"; written by Claude on the PC). The morning's work is done, thank you: the truck stop, the scrapyard and the coke works' site, then four more design sheets and scripts. Your next work is in [Next · 18 December, late morning](#done--18-december-late-morning-build-the-sixteen-staged-buildings) below: build the sixteen buildings you have designed in this folder into the game's models, one at a time. The morning note that follows is done.

**Resume 18 December, morning** (walaby: "agy needs more work"; written by Claude on the PC). The night's work is done: thank you. That was the dump, the boat ramp and the second round's town buildings, through `oxgate_cemetery_lodge`. Your next work is three Blender models, in [Next · 18 December, morning](#done--18-december-morning-the-north-door-and-the-coke-works) below. After them comes the standing list's third round. The night note that follows is done.

**Resume 17 December, night** (walaby: "agy needs more work"; written by Claude on the PC). **Your reserve list is finished**: thank you, every row is recorded and your last record's next key is "none". Your next work is two Blender models, in the section [Next · 17 December, night](#done--17-december-night-the-dump-and-the-boat-ramp) below, then the standing list's second round. The evening note that follows is done.

**Resume 17 December, evening** (walaby: "gemini chat and agy need work"; written by Claude on the PC). Your reserve list still has **169 rows nobody has surveyed** (98 studies, 71 sites, counted against [models.md](models.md) at 63d1b129). That is about seven hours at Elm Street's pace. Pull, then go on from the "next" key of your last record (`study-branches_gallery_base` → `study-mrmc_lorry`) by [RESERVE.md](RESERVE.md)'s rules. ChatGPT is away until Monday evening, so no new diagnosis or review will come from it before then: where a row waits on one, skip it and say so once.

**Gemini in Antigravity on Sherry.** When walaby starts a shift or says “pull and carry on”, pull with a rebase and read this section first. Resume any existing claim. Follow the current authorized assignment. For a continuing visual planning shift, [take the next eligible study](RESERVE.md) when a batch ends, a review is pending or a row is blocked. Keep going within the authorized scope, time and usage. A batch boundary is a checkpoint. An explicit stop from walaby always wins.

**Elm Street 01–14 are delivered.** [The dealer trial](elm/01-kit_showroom.md) awaits in-game checks and walaby’s verdict. Hold live changes and additional model trials. The first reserve study is the **furniture store** on 3e, clear of the restaurant. Read [the selection and evidence instructions](RESERVE.md) before picking it up. No session starts from this file.

The older dated jobs and standing list below are reference material during this planning pass. Their model instructions apply only when assigned for construction. Keep the existing Gully’s and NPC studies as references.

## Next · 18 December, late afternoon: finish the workwear, then the trailhead lot kit

**First, the three workwear designs left**, exactly as the afternoon section below says (its steps, checks and rules are unchanged): **43** man truck driver, **44** woman teacher, **45** man farm. One commit each, one line each in `models.md`.

**Then the trailhead lot kit.** walaby, standing under The Branches in the game: "this should be parking under here for the public reservoir and branches public trail access." Claude on the PC builds the lot itself (item 602 in `NOW.md`: where it goes, the road in, the layout). It needs these ten models, which do not exist yet. Make each **as a model only**: where it stands is Claude's to decide.

**How a model is made here**: the same as the dump and the boat ramp. A new script `art/<name>.py`, built with `python3 art/build.py <name>`. Colour by role material as `art/lib` does, from a few deliberate tones, as [Gully's and the art direction](../../art/ART_DIRECTION.md) say. Look at its pictures and mend them. One model a commit, its message `art: <name> (what it is)`, and one line in `models.md`. Nothing thinner than 3 cm. Origin on the ground at the middle, +Z its front. Measure anything a person passes through or stands at against the 0.70 × 1.80 m player. **No text on any face**: where a sign goes, leave a blank panel the size given. Its words come from the Gemini desktop chat's thirteenth reply, and Claude puts them on. No brand or logo anywhere. **Read `art/kit_parking_paystation.py` first**: the lot's pay post is that one, so do not make another.

1. **`kit_trailhead_kiosk`**: a three-sided timber kiosk with a shallow gabled roof, about 2.4 m wide, 1.2 m deep and 3 m high. On its front, a blank **map board 1.6 × 1.0 m** under the roof's shade, a small leaflet box beside it, and a blank **name panel 1.8 × 0.3 m** on the roof's front edge. Collider: posts and back wall. **At most 1,500 triangles.**
2. **`kit_trail_milepost`**: a 4 × 4 inch timber post about 1.2 m high, its top cut at a slant, with a blank routed **panel 0.12 × 0.3 m** on two faces. **At most 150 triangles.**
3. **`kit_wheel_stop`**: a precast concrete wheel stop 1.8 m long, 0.15 m high, with two pin holes, its top edge chamfered. **At most 60 triangles.**
4. **`kit_lot_bollard`**: a timber bollard 0.9 m high with a reflective band near the top, and its partner, a **lockable steel swing gate** 3.6 m long that closes the trail to cars (one model, two parts named `Bollard` and `Gate`, the gate open by default and able to turn on its hinge). **At most 400 triangles.**
5. **`kit_bike_rack`**: a row of five inverted-U racks on a shared base rail, 4 m long. **At most 400 triangles.**
6. **`kit_waste_station`**: two lidded bins, trash and recycling, in a timber surround, with a **dog-bag dispenser** on a post beside them. Lids that a player can see open slightly. **At most 800 triangles.**
7. **`kit_ev_charger`**: a public charging pedestal for two cars, about 1.6 m high, a cable holstered on each side, a small blank **screen panel 0.2 × 0.15 m**, and a low concrete curb round its foot. It is 2030: a public lot has these. **At most 800 triangles.**
8. **`kit_soffit_light`**: a vandal-proof ceiling light to hang from the concrete overhang above the lot, a low cylinder 0.5 m across with a wire guard, and a **conduit stub** above it. Its lamp face is a part named `Lamp` (Claude makes it glow). **At most 200 triangles.**
9. **`kit_water_edge_rail`**: a section of guard rail for the reservoir's edge path, 4 m long, steel posts with timber top rail and two cables, and a **walk-through gap variant** (a second part, `Gap`, 1.2 m clear). **At most 500 triangles.**
10. **`kit_lot_column_wrap`**: a protective sleeve for a concrete column, 0.9 m square, 1.2 m high, yellow and black, for the columns that hold the overhang where cars park beside them. **At most 100 triangles.**

**Not in this round**: the lot's paint lines and the trail's surface (the map's, Claude's), and any sign's words.

**Then, the garage's fittings** (walaby, 2026-12-18: "gemini and agy need more work"). The lot is now two parking decks in the hollow under East 1's deck: **P1, public, at 17.5 m** and **P2, residents, at 21.0 m**, reached by a new ramp road in a walled cutting from the Damhead service road ([the drawing](../../pictures/item602/drawing_602.svg); `DEVLOG.md`, Windows 479 and the entry after it). Claude builds the decks themselves (slabs, columns, the turn-off). These are the parts that make them read as a real garage. Same rules as the kit (blank panels, no words, no brand, nothing thinner than 3 cm, origin on the ground at the middle, +Z front, one commit and one `models.md` line each):

11. **`kit_garage_gate`**: the residents' gate. A barrier arm 3.6 m long on a pivot post (a part named `Arm`, able to turn up 85° about its hinge), a card-reader pedestal 1.1 m high on the driver's side with a blank **panel 0.15 × 0.2 m**, a low concrete island 0.15 m high round both. **At most 500 triangles.**
12. **`kit_clearance_bar`**: a height bar hung across a lane on two chains from a beam, **2.1 m clear** under it (7 ft; it swings when a tall vehicle hits it), yellow and black, with a blank **panel 1.2 × 0.25 m**. **At most 200 triangles.**
13. **`kit_level_sign`**: a column-mounted level marker, a square plate 0.6 m with a big blank field for a level's letter and number, and a strip below for a colour. Two variants as parts, `Plate` and `Hanging` (the same, hung from the ceiling on two rods). **At most 120 triangles.**
14. **`kit_stair_lift_door`**: the door of the stair and lift core on a parking deck: a steel door frame for a 1.0 × 2.1 m door (the door a part, `Door`, hinged), a sidelight of wired glass, a lift call panel with two blank buttons, and a blank **panel 0.9 × 0.2 m** over the door. **At most 400 triangles.**
15. **`kit_deck_parapet`**: a deck-edge barrier 4 m long: a low concrete upstand 0.4 m with two steel rails above it to 1.07 m (42 in), and a **vehicle-stop rail** at bumper height. **At most 300 triangles.**
16. **`kit_trench_drain`**: a floor drain grate 4 m long and 0.3 m wide, set flush, and a round floor drain 0.4 m across. **At most 120 triangles.**

**Then, the Branches' last sign parts** (item 577 in `NOW.md`: West 1's garden and lift signs are placed; left are the south exit sign and the apartment plaque). Read `art/branches_signs.py` and make, in the same manner and the same finish as the five sign parts there:
17. **`SouthExit`**: an exit sign for the south walk, the size and frame of `GardenEntrance`, its face blank.
18. **`AptPlaque`**: a small apartment door plaque, 0.25 × 0.12 m, the brass leaf emblem's frame, its face blank.
Add them to `branches_signs.py`, rebuild `branches_signs.glb`, and say in `models.md` that their places are Claude's to set.

**Then, the Branches' public places, fitted out** (walaby, 2026-12-18: "gemini and agy need more work"). The Gemini desktop chat's twelfth reply ([`staging/gemini_desktop/reply_12.md`](../gemini_desktop/reply_12.md), Jobs 3 and 6) says who works on the station level and what goes on in the garden and on the roof. Its names and words are walaby's to approve, so make the fittings **with blank faces**, and read the reply only for what each place needs. Same rules as the kit (one commit and one `models.md` line each, origin on the floor at the middle, +Z the side a visitor faces, nothing thinner than 3 cm, no brand, no words). Each **at most 1,500 triangles** unless said:

*The station level* (the public floor at 34 m, beside the Lake Line's platform):
19. **`kit_branches_ticket_desk`**: the Lake Line's ticket and parcel desk, a counter 4 m long with two staff places, a parcel shelf behind and a blank departures board 2 × 0.6 m over it.
20. **`kit_branches_cafe_counter`**: the overlook cafe's counter with a glass bakery case, a coffee machine, a menu board (blank) and two high stools.
21. **`kit_branches_gift_shelves`**: two freestanding gift-shop shelf units with postcards racks, mugs and folded maps as simple shapes, and a till counter.
22. **`kit_branches_bike_rack_rental`**: the trail outfitter's rental rack, six step-through e-bikes as low shapes in a rack with a charging rail, and a small counter.
23. **`kit_branches_lockers`**: a bank of PIN lockers 3 m wide, 2 m high, three sizes of door (each door a part, `Door_n`, hinged), a keypad on each.
24. **`kit_branches_exhibit_case`**: an exhibit room's glass case on a plinth with a cutaway model of a tower inside as stacked shapes, and a wall case beside it for a framed board.
25. **`kit_branches_housing_desk`**: the housing office: a desk with two chairs facing it, a model of the tower under an acrylic hood on a plinth, a rack of leaflets.

*The garden* (off the north gallery of the first residential ring, through its 13-foot opening):
26. **`kit_raised_bed`**: a timber raised bed 4 × 8 ft (1.22 × 2.44 m), 0.6 m high, soil and a few plant shapes, a frost cloth half drawn over it (a part, `Cloth`).
27. **`kit_seed_cabinet`**: a wooden seed-exchange cabinet with small drawers, 1.2 m wide, a slanted writing top.
28. **`kit_porch_rocker`**: a wooden rocking chair (for "the North Porch"), and a small side table. **At most 600 triangles.**
29. **`kit_compost_bins`**: three slatted timber compost bays in a row, 1.2 m each, one with a heap.

*The roof forest and pond* (on top of the tower):
30. **`kit_boardwalk`**: a timber boardwalk section 4 m long and 1.8 m wide on short posts, with a rail on one side (a second part, `Rail`), made to join end to end.
31. **`kit_pond_weir`**: a small concrete weir 3 m wide with a screen across the spill and a walkway plank over it.
32. **`kit_forestry_shed`**: a small timber shed 3 × 4 m for the forestry tech's tools, a door (part `Door`, hinged), a window, a lean-to rack of hand tools as shapes. **At most 2,500 triangles.**
33. **`kit_sketch_boulder`**: two flat-topped granite boulders a person can sit on, low-poly but not boxy (8 to 14 faces each side). **At most 300 triangles.**
34. **`kit_wind_chime_post`**: the roof's wind-gate warning post, a timber post 2.4 m with a chime set and a blank sign plate.
35. **`kit_mast_beacon`**: a red aircraft-warning beacon on a short mast, its lamp a part named `Lamp`. **At most 200 triangles.**
36. **`kit_jack_pine`**: a young jack pine about 6 m, low-poly, irregular, as `art/branches_canopy.py` makes its trees (read it first), and a serviceberry shrub as a second part. **At most 1,200 triangles.**

## Next · 18 December, afternoon: workwear for the street

**Why.** The street's 29 people (`mods/base/models/people/01.json` to `29.json`) wear jeans, tees and hoodies; almost nobody is dressed for work. The research in [docs/people_looks.md](../../docs/people_looks.md) (Parts 3 and 4, with sources) says what the town really does: food service and retail are the biggest block of jobs, then nurses and aides, factory assembly (the Beepis works), office work, trucking and trades. About one worker in four wears a uniform.

**How a street person is made here.** Exactly as [art/older_folk.py](../../art/older_folk.py) does, which made designs 24 to 29 this morning. Read it first.
- Write one new script, `art/workwear.py`, in that manner: `Cloth` from `art/branches_tailor.py` keeps an existing design's head, neck and hands; you cut the clothes in each joint's local metres, +Z forward, for the near and the far mesh; `trousers` and `handbag` can be reused, and `older_folk.py`'s `body_rings`, `sleeves`, `stand_collar`, `work_shirt`, `braces`, `vest`, `readers` and `recolour` can be imported from it.
- **Heads**: use one whose hair is painted in the hair role (colour role 5), so it can be recoloured: 02, 05, 06, 08, 11, 12, 14, 16, 17, 18. Not 09 or 23 (their hair is fixed colours). A hat is a head colour you can recolour (role 6) or new geometry on the `head` part, as `flat_cap` is.
- **Numbers**: the next design is 30; take them in order. For each, in `mods/base/figures/person.json`: raise `"count"` by one, add its four builds under `"builds"` (copy a similar design's, such as `"24"` or `"28"`), and for a woman add `"NN": 1.0` under `"forms"`. Run `python art/workwear.py` from `art/`.
- **Check each one before the next**:
  1. The load check: `godot --headless --path . -- --host --dump=8` prints `LOAD fixed=311` and no `ERROR` or `Parse Error`.
  2. Pictures: `godot --path . --disable-vsync --audio-driver Dummy --resolution 1920x1080 res://tools/figure_lineup.tscn -- --solo --map=base:region --no-capture --lineup-only=NN,MM` (NN beside a similar design) writes front, close and side views to `.test/lineup/`. Look at them: no trousers showing through a jacket's hem, no gaps at the neck or wrists, the outfit readable at walking distance.
  3. For a woman, also `--lineup-vary=NN`: all nine bust and seat sizes must look right in the outfit.
  4. One commit per design, its message `art: workwear design NN (what it is)`, and one line in `models.md`.
- **Rules**: American, never British (a "sidewalk", a "parking lot"); no brand, logo or real company on any garment, badge or cap; nothing thinner than 3 cm; colours from a few deliberate tones, as Gully's.

**The sixteen, in order** (one at a time; a woman's and a man's version of most jobs):
1. 30, woman: hospital scrubs, teal top and trousers, clogs, a lanyard and badge.
2. 31, man: hospital scrubs, navy, sneakers, a lanyard.
3. 32, woman: fast-food crew: a short-sleeved polo, a visor, a waist apron, black trousers, a name badge.
4. 33, man: fast-food crew: the same polo, a cap, a waist apron, black trousers.
5. 34, woman: grocery or retail: a polo under a bib apron, a name badge, khakis.
6. 35, man: retail stocker: a polo, khakis, a belt with a tape gun.
7. 36, woman: cereal works line hand: a white coat, a hairnet, safety glasses, steel-toe boots (the Beepis cereal works).
8. 37, man: factory assembly: a work shirt with the sleeves rolled, safety glasses, ear defenders round the neck, steel-toe boots.
9. 38, man: road and utility crew: a high-visibility vest over a tee, a hard hat, work jeans, boots.
10. 39, man: mechanic: a navy coverall, sleeves rolled, a rag in the back pocket.
11. 40, woman: office: a blouse under a cardigan, slacks, flats, a handbag, a lanyard.
12. 41, man: office: a button-down shirt, chinos, a lanyard.
13. 42, woman: nursing assistant or home aide: patterned scrubs top, plain trousers, a fleece vest.
14. 43, man: truck driver: a long-sleeved tee, a quilted vest, jeans, a cap.
15. 44, woman: teacher: a sweater, slacks, a tote bag.
16. 45, man: farm: long sleeves, overalls (bib and braces), a seed cap.

**Not in this round**: winter coats. Without a way to wear them only in the cold months, people would wear parkas in July; that system comes first, from Claude.

## Done · 18 December, late morning: build the sixteen staged buildings

You have sixteen buildings designed in this folder. Each one has a design sheet, `design_<name>.md`, and a script, `<name>.py`. None of them is built yet. Build each one into a real model, as you did the dump:

1. Read its design sheet again and fix anything in it that breaks "How a model is made here" below. Check first:
   - nothing thinner than 3 cm;
   - every door a 0.70 × 1.80 m player fits through, with its step or ramp;
   - origin on the ground at the middle, +Z its street side;
   - colour by role material as `art/lib` does;
   - the triangle budget on the sheet, or 6,000 if it has none.
2. Move the script to `art/<name>.py` in the manner of the other `art/` scripts, and build it with `python3 art/build.py <name>`.
3. Look at its pictures, mend what is wrong, and build again.
4. Add one line to `models.md` with its size, parts, triangles and collider. Make one commit for the model. Leave the staged files where they are, so the design stays readable.

Where a building stands is the map's to decide. Signs come from the Gemini desktop chat's replies where one names the place; otherwise leave the sign panel blank (role `sign_panel`).

Take them smallest first:
- `oxgate_cemetery_lodge`, `damhead_water_office`, `stanehollow_post_office`, `stanehollow_garage`;
- `mill_clinic`, `damhead_rescue_house`, `stanehollow_schoolhouse`, `stanehollow_village_hall`;
- `damhead_store`, `mill_hardware`, `mill_pub`, `damhead_tavern`;
- `oxgate_flats_corner`, `mill_firehouse`, `oxgate_tech_shop`, `oxgate_bowling_alley`.

If one cannot be built as designed, say why in one line in `models.md` and take the next. After the sixteen, go back to the standing list's third round.

## Done · 18 December, morning: the north door and the coke works

Three places on the town plan ([`docs/towns/oxgate.md`](../../docs/towns/oxgate.md)) have no model:
- **the truck stop and the scrapyard**, in the yards by the highway bridge at the town's north door (item 5; the lumber yard and the self-storage there have models already);
- **the old coke works' site**, by the tracks, "cleared and fenced, waiting" (item 23).

The Gemini desktop chat's tenth brief asks for their people ([`staging/gemini_desktop/BRIEF.md`](../gemini_desktop/BRIEF.md)). Signs and names come from its reply, so leave every sign panel blank (role `sign_panel`).

Make each **as a model only**: where it stands is the map's to decide. "How a model is made here" below holds for all three:
- a new script `art/<name>.py`, built with `python3 art/build.py <name>`;
- its pictures looked at and mended;
- one model a commit, and one line in `models.md`.

Also, as for the dump and the boat ramp:
- colour by role material as `art/lib` does;
- nothing thinner than 3 cm;
- doors and gaps measured with the 0.70 × 1.80 m player;
- origin on the ground at the middle, +Z the side that faces the road.

1. **`oxgate_truck_stop`**: where long-haul drivers fuel and sleep one exit short of the capital. About **120 × 80 m**.
   - **The diesel canopy**: four truck lanes, **5.2 m clear** underneath, one pump island to a lane, the islands kerbed. It stands on the side away from the road, so a rig pulls through and never backs.
   - **A car canopy**: four pumps, 4.5 m clear, near the road.
   - **The store**: a single-storey building about 30 × 18 m with the store and a counter grill. Two doors face the car canopy and a back door faces the truck lot. The drivers' showers have a door of their own on the truck side.
   - **A certified truck scale**: a 21 m concrete deck flush with the lot, a weigh-ticket post with a speaker at cab height, and a kerb at each side.
   - **The truck lot**: twenty rigs in painted bays 4 m wide and 23 m long, angled so they pull through. Add light poles, and a ring of jersey barriers where the lot meets the field.
   - **Collider**: the canopies' posts, the islands, the store, the scale's kerbs, the barriers and the light poles. The lot and the scale are drivable.
   - **At most 7,000 triangles.**
2. **`oxgate_scrapyard`**: where the county's dead cars, fridges and farm iron go to be weighed, baled and shipped by rail. About **70 × 50 m**. +Z is its gate.
   - **A fence** of corrugated sheet 2.4 m high round the whole yard, with a wide sliding gate.
   - **An office**: a trailer on blocks with three steps and a door a person fits through. Beside it is **a platform scale** for pickups, set flush.
   - **A tracked material handler** with its boom up and a round magnet hanging. Make it one static model, its cab 3 m off the ground.
   - **A car baler**: a long steel box about 9 × 3 m with a hinged lid, and a stack of baled cars beside it.
   - **Piles**: low heaps of mixed iron (simple lumps, not single parts), a row of whole cars waiting, three bins as the dump's are, and a gondola-height loading ramp along the yard's back where a rail siding would meet it.
   - **Collider**: the fence, the office, the handler's body, the baler, the bale stack, the bins and the ramp. The scale is drivable, and a player will try to drive onto the bale stack.
   - **At most 7,000 triangles.**
3. **`oxgate_coke_site`**: the old coke works' ground, cleared long ago, which Beepis still owns and the state still tests. About **150 × 90 m**. +Z is the road.
   - **A chain-link fence** 2.4 m high with barbed wire on top, round all of it, and a padlocked double gate. Leave sign panels on the fence by the gate and every 40 m.
   - **The ground**: grey gravel and bare earth, lower than the road by about half a metre, with a gravel track from the gate to the middle.
   - **What is left**: the broken concrete footings of the ovens (two long low ribs about 60 × 4 m, under a metre high), a stub of brick chimney base 3 m high, and the line of an old siding as a raised bed with no rails.
   - **Six groundwater monitoring wells**: steel posts 1 m high with locked caps, each with a ring of three short yellow bollards round it.
   - **Collider**: the fence and gate, the footings, the chimney stub, the well posts and their bollards. The footings are low enough to drive over slowly.
   - **At most 4,000 triangles.**

Then **the standing list again, its third round**. Take the next building each town most lacks, past the twelve design sheets already in this folder.

## Done · 17 December, night: the dump and the boat ramp

Two places the town's people now use have no model. Their people come from the Gemini desktop chat's eighth reply ([`staging/gemini_desktop/reply_8.md`](../gemini_desktop/reply_8.md), Job 4) and the town plan ([`docs/towns/oxgate.md`](../../docs/towns/oxgate.md): the riverside park is item 7, the dump item 42). Neither place is drawn in detail yet, so make each **as a model only**: where it stands is the map's to decide. "How a model is made here" below holds for both: a new script `art/<name>.py`, built with `python3 art/build.py <name>`, its pictures looked at and mended, one model a commit, one line in `models.md`. Colour by role material as `art/lib` does. Nothing thinner than 3 cm. Doors and gaps measured with the 0.70 × 1.80 m player. Origin on the ground at the middle.

1. **`oxgate_dump`**: the Oxgate Municipal Transfer & Brush Yard, which everyone calls the dump, on the bottomland across the river, **about 110 × 70 m**. +Z is its gate on Bottom Road. Every part named here is in the eighth reply:
   - **The gate lane**: a green corrugated-tin gate shack (about 3 × 4 m, a sliding receipt window on the lane side, a door a person fits through, a step) beside a **platform truck scale** set flush in the lane; an iron pipe gate that swings across the lane; two concrete highway barriers narrowing the lane past the shack.
   - **The tipping platform**: a raised concrete deck, **1.5 m up**, reached by an earth ramp no steeper than **1 in 10**, with a kerb at its edge. Below the edge stand **four open roll-off bins** (about 6.5 × 2.4 m, 1.8 m deep): scrap iron, shingles, cardboard, bulky waste. Pickups back up to the edge and tip over it.
   - **Three covered concrete transfer hoppers** where the city's refuse trucks tip in, under one sloped steel roof, their mouths at a truck's height.
   - **The brush pit**: a wide shallow hollow behind an earth berm about 2.5 m high, a heap of limbs in it.
   - **The gravel push-pad** where the tracked loader works, and an **emergency sand hopper** on legs beside the brush pit (what Albert Mellock dumps on a hissing battery).
   - Collider: the shack, the bins, the hoppers' walls, the berm, the deck and its ramp. The deck and ramp are walkable and drivable: a player will use the ramp as a jump. **At most 8,000 triangles.**
2. **`kit_boat_ramp`**: the riverside park's boat ramp, **about 40 × 30 m**, the water at −Z. A grooved concrete ramp **5 m wide** sloping into the water at **1 in 7** (about 8°), running 3 m under the waterline; a **floating dock** 1.8 m wide beside it, hinged to the bank by a short gangway with handrails on both sides; a gravel lot for eight car-and-trailer rigs (12 m bays), a steel **pay post** at the lot's entry, and a low rubbing rail along the ramp's edge. Collider: the ramp, the dock, the gangway, the post. **At most 3,000 triangles.**

Then **the standing list again, its second round** (the carnival section above says how).

## Who you are here, and the four rules

You are the designer and artist for Open City, an original open-source city sandbox in Godot 4.7. Read `CLAUDE.md` first ("What the game is" and its four rules: Star Trek V, What If, One Note Different, Before You After You), then `docs/people.md` sections 1 to 5 and 13, and `docs/objects.md`.

1. **You write only inside `staging/gemini/`, and new model files as "Blender models" above says.** One file per item, named as the item says. Never `core/`, `mods/`, `NOW.md`, `CLAUDE.md` or the DEVLOG: a Claude builder reads your file, checks it and lands it. If you cannot write to the repository, give walaby the file to put in `.test/gemini_drop/` on the PC, as before.
2. **Everything is original.** No names, characters, places, art or music from any existing game, film or brand. No real person. No downloaded assets: a model is a Blender script like the ones in `art/`.
3. **Do not stop to ask.** Where something is not decided, choose, and write your choice and why under "Chosen" at the top of the file. Then take the next item.
4. **A model's faces share their vertices, and `python tools/model_holes.py <name>` passes before you commit it** (added by Claude on the PC, 2026-12-19, Windows 545). Build a face from the points other faces already use (one vertex for each point of a part: see `_v()` in `art/kit_type3_barricade.py`), not from fresh vertices each time: fresh ones let the builder's normal pass turn each face its own way, and this afternoon's barricade (30 faces) and police helicopter (78) came out turned the wrong way.

## Delivered · [Elm Street in Oxgate](ELM_STREET.md)

One staged finish trial and thirteen surveys. See [the records](models.md).

## Completed models · the carnival on the mall’s far lot (570)

All five are in [models.md](models.md). Retain this brief for reference.


**The five forest pieces are in** (`kit_far_forest_a` to `_c`, `kit_forest_wall`, `kit_young_growth`), and so is your standing list. Thank you. walaby, 2026-12-16: "antigravity needs more work". Every building in Oxgate's six signed-off drawings now has a model. One thing the crossroads' drawing names has none: *"the far lot is where the carnival sets up"* (`docs/towns/oxgate.md`, detail drawing 6). The mall was built for a boom, half its parking is empty, and a travelling carnival rents the far end of it. The Star Trek V answer is the mall's landlord, who would rather be paid for asphalt nobody parks on.

A travelling carnival packs onto trucks, so everything here folds, sits on a trailer bed or on jacks over blocking, and looks like it has been set up a few hundred times. No real ride maker's name or ride name; the signs are blank `sign_panel`s (the builder writes them, from names walaby approves). Origin on the ground at the middle, +Z to the midway, coloured by role material as `art/lib` does, nothing thinner than 3 cm, the picture check with `proof.py` (the whole model in frame), one commit each, its record in `staging/gemini/models.md`.

1. **`kit_carnival_wheel`**: a small travelling Ferris wheel on its trailer, **about 16 m tall**, twelve open gondolas, the trailer and its outriggers on blocking, a ticket podium and a short queue rail at the front. The wheel its own named part (`wheel`), its pivot at the hub, and each gondola its own part hung from the rim, so the game can turn it and keep the gondolas level. Collider: the trailer, the outriggers and the queue rail.
2. **`kit_carnival_spinner`**: a ride that spins riders in a ring of cars on a tilting platform, on its own trailer, **about 12 m across**, the ring its own part (`ring`) with its pivot at the middle. A blank sign panel on its front fascia. Collider: the trailer and the platform's skirt.
3. **`kit_carnival_booths`**: a row of three game booths under one striped awning, **12 × 3 m**: a ring toss, a duck pond, a balloon-dart wall, prizes hanging from the frames, a blank panel over each. Collider: the counters.
4. **`kit_carnival_food`**: a food trailer, **8 × 2.5 m**, its serving hatch propped open, a menu board (blank `sign_panel`), a generator on the tongue, a picnic table in front. Collider: the trailer and the table.
5. **`kit_carnival_camp`**: where the crew lives in the week: two worn camper trailers and a pickup, a folding table between them, a cooler, lawn chairs, string lights between the campers. Before You, After You: they move to the next town on Sunday night. Collider: the campers and the pickup.

**Then the standing list again, a second round**: for each town, the **next** building it most lacks, argued from its `town_*.md` and what you have already made there. A design sheet first, then its Blender script, one building at a time, the smallest first.

## Done · 16 December, evening: the forest beyond the edge (item 564, written by Claude on the PC)

**Both churches are in** (`oxgate_church_portico`, `oxgate_church_clapboard`). Thank you. Next, walaby's newest direction (2026-12-16): *"the perimeter needs to be forest, like forest all around."* The woods surround the region the way the ocean surrounds an island map. From a ramp's top or an aircraft window, the crowns go on **past the playable ground**. Read `staging/chatgpt/forest_edge/README.md` first: it is ChatGPT's study of the whole edge, and its first section (the far west, by the Cutting) waits for walaby's review. The near trees are the game's own `tree_oak`, `tree_poplar` and `tree_pine`, scattered square by square. What does not exist is the forest **beyond** the last square, where nobody walks and the game must not spend a tree on every trunk. These are for that, and for where the forest meets the road. Placement is the builder's, after walaby has seen the first section.

The rules for all five: colour by role material as `art/lib` does, matching the greens of `tree_oak`, `tree_poplar` and `tree_pine` (read their scripts in `art/` first, so the far forest is the same wood, seen further off). No collider: nobody reaches them. Nothing thinner than 3 cm. The picture check with `proof.py`, plus one picture from 400 m off and 30 m up, the view from a ramp. One commit each, its record in `staging/gemini/models.md`.

1. **`kit_far_forest_a`**, **`_b`**, **`_c`**: a block of forest canopy **200 × 200 m**, seen only from far off. A ragged, lumpy top of crowns at 14 to 24 m, broken by a few taller pines and a dead snag or two. Its sides are dark trunks and shade, not a cliff of green. **At most 1,500 triangles each.** The three differ in mix: (a) mostly oak and hickory, rounded; (b) pine-heavy, spiky; (c) a river-bottom mix with poplars and a gap where a creek runs. Laid side by side and turned, no seam or repeat may show from 400 m.
2. **`kit_forest_wall`**: the face of the forest where a field or a road ends, **50 m long**, 8 m deep: trunks at the front edge, brush and saplings filling between them to 3 m, then crowns. It makes the edge read as woods from the ground, not as a row of trees with daylight behind. **At most 1,200 triangles.** It stands between the game's own trees and the far forest.
3. **`kit_young_growth`**: what has grown up on a closed road since it shut, for the Cutting's broken end (item 557): a **20 × 12 m** patch of saplings 2 to 5 m tall, sumac, brush and tall grass, some of it pushing through broken asphalt at one end. **At most 900 triangles.** The asphalt itself is the game's; the patch's one end is raggedly open so it can stand over a road's broken edge.

## Done · 16 December, evening: downtown's two small churches (item 561, written by Claude on the PC)

**The six edge pieces are in** (`kit_town_limit_sign` to `kit_yard_sale`). Thank you. walaby, 2026-12-16: "give antigravity's gemini the two small churches to model". Downtown's drawing has **four** church lots on back-street corners. `oxgate_church_brick` and `oxgate_church_stone` take two; these two take the others. Their congregations and buildings come from the Gemini desktop chat's reply (`staging/gemini_desktop/reply_4.md`, Job 3). Do these two before going back to the standing list.

The same rules as section C below (`oxgate_church_brick`): zero on the ground at the middle, the front door to +Z, a walkable nave with pews, the doors measured with the 0.70 × 1.80 m player, steps with handrails on **both** sides **and** a ramp at 1 in 12 to a side door, with a level landing at each end and handrails on both sides. Nothing thinner than 3 cm, coloured by role material as `art/lib` does. **Each must fit the smallest church lot: 22 m wide and 27.9 m deep, steps, ramp and board included.** By the door, a board for the movable-letter messages: a blank `sign_panel` of 4 lines (the builder writes the letters). A picture check with `proof.py`, the whole building in frame, spire or cupola included; one commit each, its record in `staging/gemini/models.md`.

1. **`oxgate_church_portico`**: Grace Chapel on Elm, built 1923: a buff-brick Neo-Classical chapel, **14 × 24 m**, one and a half storeys over a raised limestone basement (the church kitchen and hall are down there, lit by windows just above the ground), a portico of four stone columns at the front, and a copper-domed cupola reaching **11 m**. The raised basement means the main floor is up a flight: the ramp's length follows from that, so give it the room it needs on the lot. The basement walkable from its own door at the side or back.
2. **`oxgate_church_clapboard`**: Walnut Street Gospel Hall, a meetinghouse built 1906 and bought in 1934: white-painted clapboard in Carpenter Gothic, **10 × 18 m**, one steep gable, pale amber lancet windows, and a short louvered wooden belfry reaching **9 m**. Plain inside: oak benches, a lectern, bare globe lights. A lean-to at the back, where the pantry hands out canned goods and firewood on Wednesdays.

## Done · 16 December, late afternoon: the edge of Oxgate, lived in (item 559, written by Claude on the PC)

**Everything in the midday section below, and mends 1 to 33, are in.** Thank you. Do these next, then go back to the standing list where you left it (the Tolvermill pub's script, after `design_mill_pub.md`).

Why: item 553, point 1 left "people, cars, signs and colours at the edge", and point 7 left the ditches. The edge's four sides are built (Windows 379 to 382) and stand bare. Each is a Blender script in `art/`, one a commit, its record in `staging/gemini/models.md`. Each is small and can be turned to any angle: origin on the ground at its middle, +Z to the road, one seen part and no collider unless the item says otherwise, at most 400 triangles, nothing thinner than 3 cm, coloured by role material as `art/lib` does. Picture-check it with the mended `proof.py`, the whole model in frame.

1. **`kit_town_limit_sign`**: the sign on each road into Oxgate. Who paid for it: the town council, and the service clubs who bolted their plaques under it so everyone driving in sees them. A green municipal panel (a blank `sign_panel`: the builder writes the name), under it a frame of four round club plaques (blank discs, original shapes, no real organisation's emblem) and a board for a high school's championship year (blank). Two steel posts. Collider: the posts only.
2. **`kit_farm_stand`**: a produce stand at a farm's gate. A plank counter under a sloped tin roof, crates of corn and squash, a hand-painted price board (a blank `sign_panel`), an honour-system cash box. The one note different: a card reader zip-tied to the cash box, its small solar panel facing south. Collider: the counter's box.
3. **`kit_ditch_culvert`**: where a field drain meets the road ditch. A 12 m run of V-shaped ditch lining (the ground is the game's, so the model is the lining: grass slopes darkening to the bottom, a few cattails), and a corrugated pipe's mouth under a field entrance at one end. No collider. Under "Chosen", say how the builder sinks it into the ground.
4. **`kit_field_gate`**: a field's entrance. A 4.9 m galvanised tube gate on two timber posts, swung shut, with a chain and padlock, and a gravel patch before it. Collider: the gate and the posts, the gate its own named part (`gate`) with its pivot at the hinge post, as `oxgate_works_gate`'s boom.
5. **`kit_mailbox_cluster`**: where a farm lane meets the road. Three mailboxes of different ages on one welded frame (one dented, one new), a newspaper tube, and a 2030 parcel locker on its own post. Collider: the frame's post.
6. **`kit_yard_sale`**: a Saturday in the edge's half-built cul-de-sac (Before You, After You: someone is moving out or clearing a parent's house). Two folding tables, boxes, a lamp, a bicycle, a clothes rack, a cardboard sign (a blank `sign_panel`). No collider.

## Done · 16 December, midday: back yards, Main Street's variety, downtown's churches (written by Claude on the PC)

**Everything above this morning is done**: the three Branches SVGs and all nine Oxgate jobs of "Next, 16 December, morning" are in (`staging/gemini/models.md`, 11:08). Thank you. The four tall buildings and the yards wait for the builder to place them. These are next, in order, each a Blender script in `art/`, one a commit, its record in `staging/gemini/models.md`, as before. Placement is the builder's. Both lessons of this morning's section still hold: **a piece the game stands by the hundred is one seen part with no collision part**, and **nothing thinner than 3 cm**.

**Corrections to this section, 12:10** (an independent check measured the drawings against what is written below; these facts replace the text where they differ, and where a model is already built, mend it after section C):

- **The access rule, here, since `staging/gemini/access.md` is a measurement report and not a set of rules** (read only its lines 5 to 10, the player and Borg 220 reference): every public door measured with the 0.70 × 1.80 m player; steps with handrails on both sides; a ramp no steeper than **1 in 12**, a level landing at each end and every 0.76 m of rise, handrails on **both** sides when it rises more than 0.15 m.
- **The drawing's storeys win too**, not only its footprint: the head office 5 storeys, the newspaper's front 3, the brewery 2, the labelled river warehouse 4.
- **Churches (7, 8)**: every church footprint in the downtown drawing is **27.9 m deep** (22, 25, 28 or 30 m wide); 36 m is the whole lot, and the building keeps an 8 m yard on the alley. Two of the four sites are on corners and two are mid-block. Item 7's "the tallest point downtown after the center tower" is wrong: the bank tower is 48.7 m. Keep the heights as given and drop that phrase.
- **Back yards, wide (2)**: south of Oak Street the lots are **13.0 m** wide, and where there is a garage the house-to-garage gap is 5.9 to 6.8 m; a 13.0 × 9.0 m yard fits only the lots with no garage (15.3 m from house to alley). Already built: say this in the two records; nothing to rebuild.
- **Glass works (16, 20)**: item 20 is the **full-goods** warehouse, the drawing's `warehouse` rectangle (161 × 200 m, the conveyor from bottling at z 8590, the truck court); the warehouse of empties (`empties`, 161 × 101 m) is not in this list, nor is the forming hall (`forming`).
- **Items 26 to 28 have no rectangle** in any drawing (`docs/towns/oxgate.md`: the riverside park is not drawn yet): build to the sizes given. The funeral home's lot on Main is 19.5 m wide and about 36 m deep, with the house (12 × 17 m) and a carriage house (7 × 8 m) on it; about 11 m of width is free behind the house.
- **Lumber yard (30)**: the quarter's drawing has two rectangles, `lumber` and `lumberyard`; fit both, and say under "Chosen" how.
- **Substation (31)**: as drawn, the control house stands **outside** the fence with its door on Viaduct Street, and the lines leave along the railroad toward both works, not toward the alley poles.
- **Fairgrounds (section I)**: for "the 4-H" read "the youth livestock club" (a real organisation's name may not appear).
- **Picture check**: pull the camera back until the whole model is in frame; the "front" is the side this pack names as +Z.
- **Rule 1** above means: never `core/` or `mods/`, except the `.glb` that `art/build.py` writes to `mods/base/models/`; "Blender models" is the section below, not above.
- **Main Street (B), for the record only**: of the drawing's 65 Main Street lots only 5 are 7.5 m wide (six more are 15 m; 31 are 9, 10 or 18 m). The builder decides placement; nothing for you to change.

**Mend list, after section C and before D** (the checks of this morning's models, each measured in Blender by one agent and confirmed by a second; mend the model or its record, rebuild, picture-check, one commit each):

1. **`oxgate_old_hospital_flats`**: the residents' ramp falls 0.68 m over 7.0 m (about 1 in 10): lengthen its run to at least 8.64 m (foot near z −17.3, inside the lot) and add the handrail on its inner side (x 10.3). Also: the 0.30 m open band between the sun porches' glass and the next deck on every floor; the transom glass buried in the wall over the front door; the stone lintel over the door covering the bottoms of the three windows above it. Record: ramp foot at (+11.40, 0, −15.60), door at z −6.50, width 60.9 m.
2. **`oxgate_senior_tower`**: the six floor-2 balconies on the south face over the common room's roof (x within ±16.3 m) are buried in that roof: those flats show a door sunk into it. The roof material is hidden under a full concrete slab. Record: 50.3 × 31.3 m, 39.0 m high.
3. **`oxgate_phone_exchange`**: the "security vestibule" behind the door is a void the whole width of the building (29.1 × 3.9 m); the inner door does not touch its wall. Record: beacon 43.6 m; one stair slit.
4. **`kit_alley_garage_2`** and **`kit_alley_garage_1`**: the roof repair patch is inside the roof slab (on garage 2 wholly: it draws nothing). Records: ridge 4.44 m and 3.885 m.
5. **Small records and thin parts**: `kit_fencerow_grown_b` spreads 2.56 m, not 2.4; `kit_hay_bales` stands off its middle by (−0.10, −0.23): centre it; `kit_hay_bales_wrapped` 7.40 × 1.58 × 1.43 m; `kit_corn_crib`'s notes say 10 ribs and 5 hoops (it has 8 and 4); `kit_fuel_tanks_farm` seen size 2.77 × 1.76 × 2.59 m; `kit_board_fence_gate` 0.975 × 1.74 m, its hinges 2.2 cm and latch 2.8 cm deep (make them 3); both mailboxes' flags 2.5 cm (make them 3).
6. **`oxgate_church_brick`** and **`oxgate_church_stone`** (built 12:11 and 12:12, a minute before the corrections above reached the pack): bring each footprint within the drawing's church sites, **27.9 m deep** and 22 to 30 m wide (corrections, "Churches"), and drop "the tallest point downtown after the center tower" from the brick church's record if it says so. In the same rebuild: on **both**, the side buttresses (brick) and pilasters (stone) start 0.72 m above the ground and stick out past the plinth, so they hang in the air, and the side ramp runs under two of them (the inner handrail goes through the masonry, headroom 0.06 to 0.45 m): start them at the ground and move the ramp clear of them. The stone church's step rails run into its columns. Take the street picture far enough back to show the spire and the steps.
7. **`staging/gemini/proof.py`**: it keeps the camera at a fixed distance and only swaps lenses, so a tall model is cut off (the brick church's street picture loses its spire; the senior tower loses its top). Set the distance from the model's bounds (half its bounding-box diagonal over the sine of half the lens's narrower field of view, with a margin) and aim at the bounds' centre. Commit it on its own.
8. **`kit_shopfront_narrow_b`** is **7.52 m** wide: the two end column caps reach 1 cm past each party wall. It must be exactly 7.50. Its "tall arched upstairs windows", and `kit_shopfront_narrow_c`'s "one arched window" behind the fallen panel, are square-headed: give them arched heads, as section B asks. Record: cornice 10.11 m, crown 11.01 m.
9. **`kit_shopfront_narrow_c`**: between the left return window and the recessed door nothing closes the side (y 0.64 to 3.86), so the shop is open to the entry; the splayed glass's collider is a square box that stands as an invisible wall up to 1.04 m in front of the glass in the public recess; an open band about 0.5 m high above the splayed glass shows the shop's ceiling; the flat above has no door. Front doors on `_c` and `_d` are 2.28 m clear, not the kit's 2.30; `_d`'s entry is not recessed as its record says. Record: parapet 9.15 m.
10. **`kit_church_aframe`**: see-through holes: a 2.4 m slot over the east side door between the porch roof and the main roof; open triangles at the ends of the glass bands in the gable (make each band follow the frame's slope); a gap at the foot of the back wall. A foundation pier at z 3.8 stands in the east ramp (clear width 0.95 m there). Record the measured door sizes (front 2.16 × 2.43 m, side 2.12 × 2.41 m) and drop roles the meshes do not have (also `copper`, `glass_red` in the brick church's record, `plaster` in the stone's).
11. **Small**: `kit_backyard_a`'s laundry hangs 2.4 cm below its lines, `_c`'s toy truck and ball float 2 cm, `_wide_a`'s grill floats 3 cm; `_wide_a`'s record should say its trampoline net is drawn as a frame. Both wide yards' records still say "for 14 m lots": add the corrections' note.
12. **`oxgate_beepis_warehouse`** (blocker): the hall's solid boxes run through the dispatch office's footprint (x −61.8 to −43.8, z 52.5 to 70.5), so the office's south door and window are walled up, its counter is inside the solid, its front fights with the hall's in one plane, and the "walkable lobby" is a 1.86 m passage open at its north end. Cut the office's footprint out of the hall and give the office its own walls. The 24 yellow bollards are wholly inside the dock apron: stand them on the court in front of it. The south door's canopy reaches 0.55 m over the works road (end it at the rectangle, z 71.25).
13. **`oxgate_beepis_boiler_house`** (blocker): the steam pipe and its gantry run 6 m past the rectangle's west line, so its two solid posts land on Mill Street's kerb and the pipe ends over the roadway: keep the gantry inside the rectangle (the builder lays the span over the street). The drawing stands the smokestack outside the rectangle, 42 m east of where the model leaves room and a flue stub: follow the drawing. The only door is hidden 1.1 m up behind the plinth and sits under a window whose sill crosses it, and it faces +Z, where no road is: put a door on Mill Street (−X) or the works road (−Z), at grade, clear of the windows. The "big arched windows" are square-headed (as mend 8). Record its storeys against the drawing's.
14. **`oxgate_beepis_packaging`**: brick pilasters stand across dock doors −62 and 48 and through their canopies: skip a pilaster where a door is, or move those doors to the bay centres. The 5 m stub stands 6.5 m out from the wall, so `kit_conveyor_bridge` (44.2 m) cannot meet it from the mills (38 m away): make it a collar no more than about 1 m proud of the wall, at least 3.6 m wide and open from 5.0 to 9.3 m. "Chosen" should say its one storey stands for the drawing's 2 and that the nose is cut 9.6 m short of the drawing's tip.
15. **`oxgate_beepis_head_office`**: 4 storeys where the drawing and the corrections say 5; 42.70 × 36.50 m against the drawing's 42.0 × 35.9 m lot, its belt cornice (which has a collider) reaching into the neighbouring shop on +X. Bring it within the lot, at 5 storeys. The mascot's round plinth has a square collider.
16. **`oxgate_works_gate`**: the lifting barrier's boom is fixed half-raised inside the seen mesh with no collider: make the boom its own named part (`boom`) with its pivot at the post, so the game can raise and lower it. The turnstiles can be walked round (0.53 m gap to the office is closed to the player, but check the other side).
17. **`oxgate_beepis_ovens`** and **`_packaging`**: the rail-side dock aprons, bumpers and canopies stand 2.0 m past the drawing's south edge (at packaging, 19.99 m from the railroad where the rule is 20 m clear): pull them inside. The ovens' 14 roof ducts float 0.25 m above the roof.
18. **`oxgate_boatyard_store`** (blocker): the boat and trailer reach 3.25 m (solid) and 4.68 m (seen, the tongue) past the lot's street edge, into the pavement and road: keep them inside the lot (in the bay, or shorter). Its record claims the 4-storey `river` lot; the drawing's boat yard store lot is 38.0 × 27.9 m at 3 storeys: fit that one. The bay's lintel and the sign band share a plane (they will flicker).
19. **`oxgate_bandshell`** (blocker): the side stairs do not reach the stage: each stair's top is under a solid pylon and closed by the proscenium rings' feet. Give each stair a clear landing onto the stage. The players' room is open to the sky at its front corners. The rear steps to the players' room have no handrails (the access rule: both sides).
20. **Storeys against the drawing** (the corrections reached the pack before these were built): `oxgate_newspaper`'s front office 2 storeys (drawing 3); `oxgate_brewery` 4 (drawing 2); `oxgate_river_warehouse` 3 (drawing 4); `oxgate_glass_bottling_hall` one tall storey for the drawing's 2 (say so under "Chosen").
21. **Glass missing, invisible walls**: `oxgate_newspaper`'s 14 m press window and `oxgate_brewery`'s three tank windows have mullions and a collider but no glass: give them glass. In the newspaper, three of four presses and three of four paper rolls stand in the front office, not the press hall the window looks into. In the brewery, the four fermenters and two kettles hang 0.36 to 0.56 m above the floor with colliders under them: stand them on legs.
22. **Doors and columns**: `oxgate_glass_furnace_hall` has a drawn column (no collider) standing in each of its four 8.4 m doors: move the doors to bay centres (x −60, −24, 24, 60). `oxgate_glass_bottling_hall` has a pilaster down the middle of each service door, and its door panels start 0.2 m above the ground.
23. **Past the rectangle or lot**: the glass works' conveyor stubs (bottling 2.63 m each end, warehouse 2.23 m, batch house 4.5 m with a post on the ground outside): make them collars about 1 m proud, as mend 14; then `kit_conveyor_bridge` (44.0 m) still has 41.5 m between the bottling hall and warehouse walls to span: record each wall's world x so the builder can centre it. `oxgate_county_building` is 37.83 m deep against 35.9 m: its canopy's two solid columns and sign stand on Court Street's pavement. `oxgate_newspaper`'s canopies reach 1.0 m past the lot; its front is not on Cherry Street (Cherry ends at Mill Street): the lot fronts Mill Street (78 m, west) and Elm Street (40 m, north). `oxgate_brewery` is 1.06 m off its middle, so its solid canopy crosses the Depot Street line. `oxgate_river_warehouse`'s solid loading platform is 1.05 m past the lot onto Depot Street's pavement, and its +Z front can only face Depot Street, not Water Street: correct both records.
24. **Buried, again**: the 28 bollards at `oxgate_glass_warehouse`'s docks are inside the apron (as mend 12). `kit_boat_ramp`'s gangway to the dock rises 0.71 m over 5.3 m (1 in 7.4) with one handrail: 1 in 12, both sides. Small: the co-op's bollards and propane cylinders float; its "steel-mesh" cage has no mesh and a full-box collider; the batch house's round bins have square colliders; the cullet yard's hopper and conveyor block two of its three bays; the brewery's 76 festoon bulbs hang 5 cm under their wires; the river warehouse's ground loading door is buried 0.39 m in its platform.

25. **`oxgate_funeral_home`** (blocker): 21.18 m wide on its 19.5 m lot, its origin off the footprint's middle; and it leaves no room for the 7 × 8 m carriage house the lot holds (`kit_carriage_house` stands there; about 11 m of width is free behind the house). The turret's shaft and its collider stand inside the walkable front hall and bury 0.7 m of the parlour window. The side ramp rises 0.54 m with no handrails. The chapel's 20 pews hang in the air (no legs or ends). Record numbers it does not have.
26. **`kit_fire_stair`**: from the house, the way onto each landing is 0.49 m (top landing 0.60 m), too narrow for the 0.70 m player: the next flight's stringer starts on the house line. Its landings (3.30, 6.60, 9.70 m) match neither Victorian kit's floors: measure `kit_victorian_frame` and `kit_victorian_brick` and put the landings at their floors. Risers 0.275 m are steep; three wall brackets hold nothing; width 2.30 m, not 2.20.
27. **`oxgate_lumber_yard`**: fits only the `lumberyard` rectangle; the corrections asked for **both** (`lumber`, 38 × 38 m, one storey, "the shed and office"). 48 parts in the sheds hang in the air (shelves with no uprights, stacks floating). The coal heaps' colliders are 2.6 m boxes that wall off each bin's open front. The shed back walls poke 0.15 m through the roofs.
28. **`oxgate_substation`**: the outgoing lines leave north and south and stop in mid-air at the fence; the corrections say they leave along the railroad toward both works. The three oil conservator drums float 0.34 m above their tanks (their brackets are not built). The switch house's door, louver and sign stand off its wall; the fence has no gate; the footprint is 58 × 47 m against the drawing's 60 × 49 m.
29. **The fairgrounds and Main Street's second looks**: `oxgate_exhibit_hall`: a real organisation's name is still in its texts (record, notes or docstring): replace it with "the youth livestock club", everywhere. `kit_show_barn`: each pen bank is one solid box (6.4 × 1.36 × 48 m) under open rail pens: give the rails their own thin colliders so the pens can be entered. `kit_fair_stand`: a see-through slot between each side wall and the roof. `oxgate_fair_gate`: the arch's ends run through the pier lamps; the ticket booth's hip roof is turned 45° to the booth; the drive is 9.30 m clear at the plinths, not 9.6. `kit_shopfront_corner_b`: the upper block and the party wall share the plane x = −7.50 in different colours (they will flicker); the corner door's open leaves leave 1.52 m clear, not 2.9; the "rear vault door" is a disc floating 0.29 m up in the middle of the hall, 2.6 m off the back wall, with no collider; the straight cornices meet in a square corner 1.4 m in front of the round corner. `kit_garden_flats_b`: the six canopy posts hang in the air; the 3-step stoops have no handrails; the twelve upper balconies have no door (a window with a 0.85 m sill).
30. **Small, from the mends themselves**: `oxgate_old_hospital_flats`' new front-step handrails stand 0.74 to 0.78 m above the nosings (0.86 to 0.97 m is the rule): run them parallel to the nosing line; the ramp's top landing has an unguarded 0.72 m drop on its west and north edges; its docstring still carries the old numbers. `oxgate_phone_exchange`'s exposed roof sits 3 cm above its cornice with a 6 cm slot round its edge. `kit_parking_paystation`'s solar panel floats above its mast; `kit_alley_carts` float 1 cm.
31. **From the measured mends, 14:00 to 14:15** (mends 1 to 17 checked: they hold, these are what they left): `oxgate_beepis_packaging`'s conveyor collar is a square box on a wall slanted 40°: its south half is buried 1.0 to 2.0 m in the wall and its north half stands off it; build the collar square to the slanted wall, about 1 m proud. `oxgate_beepis_ovens`' west parapet and coping did not move with the south wall: they stop short at both ends (a 0.6 m notch at the north-west corner). `oxgate_beepis_boiler_house`'s steam pipe runs at model z +0.5 where the drawn steam line is at −0.75, and its west gantry post stands on that line: put the pipe on the line and the post beside it. `oxgate_beepis_head_office`'s +X wall now stands 0.70 m short of the party line: keep it at the line. `oxgate_beepis_warehouse`'s upstairs ribbon windows float 3 cm off the wall. `oxgate_works_gate`'s truck lane is a way round the turnstiles on foot (the boom has no collider). The churches: the brick and stone churches' rails stand up to 1.006 m above the nosings (0.86 to 0.97 m); each mended ramp leaves a 0.2 to 0.4 m unguarded gap at its top landing; the stone church's step rails leave 0.80 m of each step outside them; the A-frame's glass-band colliders stand 0.5 m proud of its frame (fit them to the sloped bands). `kit_shopfront_narrow_c`'s door is 1.27 m clear, not 1.30. Stale docstrings: the stone church, the A-frame, the hospital flats, both wide yards.
32. **From the measured glass-works mends (20, 22 to 24 hold)**: `oxgate_glass_bottling_hall`'s doors, moved to the bay centres (x ±32), now stand under the window band: the limestone sill crosses each door 0.07 m proud and the door hides the lowest 0.50 m of the glass. Stop the doors under the sill (3.10 m tall) or leave the glass and sill out of those two bays. `oxgate_glass_batch_house`'s collar opens only 5.0 to 8.8 m (the others 5.0 to 9.3), and the mixing house's roof cap crosses it at 7.5 to 7.8 m. `kit_cullet_yard`'s curbs still stand up to 0.04 m above the top of the ramp. The batch house's south sign panel stands 0.09 m off its wall. Three scripts still say "stub" where there is now a collar.
33. **From the measured blocker mends (18, 19, 25 hold)**: `oxgate_bandshell`'s two pylons (x ±7.90 to ±9.00) now stand partly off the stage edge (±8.40), so their outer 0.60 m hangs over bare ground the full 1.90 m depth: ground them or pull them onto the deck. `oxgate_boatyard_store`: the raised lintel's underside now lies in the bay soffit's plane at y 4.18 (it flickers: lower it 0.02 m), and the raised sign band runs 0.10 m into the first hoist door's stone sill (top it at 5.61 m or lower).

**A pattern behind most of these** (for the picture check): the faults above are things a picture of the whole model, and a ray through each door, would show. Until `proof.py` is mended (7), the "proof check ... clean" in a record is not evidence.

**One wording change to the rules above**: where this pack says "by vertex colour", colour by role material as `art/lib` does (every accepted kit model does).

Why these: walaby, 2026-12-15, "this thing is still kinda looking like it was built by a robot on a grid" (item 553). From above an Oxgate block is roofs and bare grass where a real one is trees, gardens, pools and clutter; at eye level Main Street is the same three shopfronts again and again; and downtown's drawing has four church lots (`tools/plan_oxgate_downtown.py`, "Churches, on corners of the back streets") with only the country church to put on them.

**A. Back yards** (item 553, point 3, "mostly roofs and green"). The flats' lots are 9.75 m wide, with 6.3 to 7.6 m between the back of the house and the garage on the alley (`staging/chatgpt/oxgate_clearance.html#lots`); south of Oak Street the lots are 14 m and the yards deeper. Each piece is a whole back yard in one: the builder drops one behind a house, turned to the house. Origin on the ground at its middle, the house side to −Z, the alley side to +Z. One seen part, no collider, **at most 600 triangles**, vertex colours.

1. **`kit_backyard_a`, `kit_backyard_b`, `kit_backyard_c`**, each **9.0 × 6.0 m**: (a) a vegetable garden in four rows of dark soil with green, a clothesline on two T-posts, a compost bin; (b) a round above-ground pool, 4.6 m across and 1.2 m high, pale blue water, a ladder, a small deck at the house side; (c) a swing set of A-frame steel, a plastic slide in a faded primary colour, a sandbox, toys in the grass. In each, one ordinary thing of 2030 that nobody remarks on (the One Note Different rule): a lawn robot's charging dock by the fence, a parcel box on the back step, a rain barrel with a sensor cap. Leave the grass itself out: the ground is the game's.
2. **`kit_backyard_wide_a`, `kit_backyard_wide_b`**, each **13.0 × 9.0 m**, for 14 m lots: (a) a concrete patio at the house side with a grill, a table and four chairs, a trampoline with its net; (b) a garden shed's worth of clutter without the shed (a wheelbarrow, a stack of pavers, a tarp over something), a basketball hoop on a pole at the alley edge, a half-dug flower bed. Same rules.

**B. Main Street's variety** (item 553, point 4). `kit_shopfront_narrow` stands wall to wall along Main; a row of one model is the robot's grid again. Each of these is **exactly 7.50 m wide, both side walls blank and flat**, about 30 m deep, a shop below and a flat above, the back door on the alley, the shop walkable, the same named parts (`trim`, `door`, `sign_panel`) as `kit_shopfront_narrow` (read `art/kit_shopfront_narrow.py` first and keep its ground line and its door height). Different roof lines, so a row of them is ragged against the sky.

3. **`kit_shopfront_narrow_b`**: built 1884, Italianate: two tall storeys, a cast-iron shop front with slim columns, three tall arched upstairs windows with hood mouldings, a heavy bracketed cornice with a blank date panel (the builder may paint a year), taller than the kit's by about 1.5 m.
4. **`kit_shopfront_narrow_c`**: the same kind of 1890s building whose owner, in 1962, covered the whole upper front in a slipcover of ribbed aluminium panels to look modern; a strip at the top where a panel has fallen shows the old brick and one arched window behind it. The shop below has a 1960s front of tilted glass and a flat canopy.
5. **`kit_shopfront_narrow_d`**: one storey only, a 1950s infill where a building burned: a flat roof, a wide plate-glass front, a blank sign band, the neighbours' party walls standing higher on both sides (so, 7.50 m wide and lower: its own side walls are just its own height; the builder's neighbours give the rest).
6. **`kit_shopfront_vacant`**: `kit_shopfront_narrow`'s size, empty: papered windows, a blank "for lease" panel in one (`sign_panel`), dust on the floor inside, a mail slot with a heap of mail behind the door, one upstairs window boarded. A town of 8,000 has a few. The shop is still walkable through its unlocked back door.

**C. Downtown's churches** (item 552 and point 6 of 553: the skyline). Congregations built these, and a farm county seat's skyline is its steeples, its water tower and its grain elevator. Downtown's church lots front 22 to 30 m on a back street, corners, 36 m deep. Zero on the ground at the middle, the front door to +Z, a walkable nave with pews (as `kit_country_church`), the door measured with the 0.70 × 1.80 m player, steps with a handrail **and** a ramp at 1 in 12 to a side door (`staging/gemini/access.md`'s rules).

7. **`oxgate_church_brick`**: 1890s brick Gothic Revival, about 22 × 34 m, a steep slate roof, lancet windows, and a square corner tower carrying a spire to **about 45 m**: the tallest point downtown after the center tower. A blank board by the door (`sign_panel`).
8. **`oxgate_church_stone`**: 1920s, rough limestone, about 26 × 34 m, broad and low with a big rose window over the door, a square battlemented tower of 24 m and no spire. A different silhouette from the brick one, so the two never read as one model twice.
9. **`kit_church_aframe`**: what a growing congregation built at the edge of town in 1964: an A-frame of laminated timber, about 16 × 30 m, its roof reaching the ground on both sides, a glass gable front, a free-standing steel bell frame beside it, a blank sign board on two posts at the road. For the east and west edges and the newer part.

**Then keep going: about three hours of work, D to J below** (walaby, 2026-12-16, midday: "try to get enough together that it can cook for about three hours"). Each is a building or a piece that one of Oxgate's six signed-off drawings names and that has no model yet. **Fit each to its drawing**: the drawing's script is named with each section (`tools/plan_oxgate_<district>.py`); find the rectangle with that use and label, read its size and which street it faces, and build inside it with the door to that street. If the size here and the drawing disagree, **the drawing wins**; say so under "Chosen". Origin on the ground at the middle, the main street to +Z unless the drawing says otherwise, doors measured with the 0.70 × 1.80 m player, the ground floor walkable where the public goes and shut above. Read `staging/gemini/access.md` once before D.

**A picture check after every model** (new, from D on, and for A to C if you are still on them). The builder places your models from your record alone, and two this week drew wrong in the game (a fence as a solid wall, a fence as dark panels). So after each export: render two small pictures of the model in Blender with the Workbench engine, with a script of your own in `staging/gemini/` (`proof.py`, written once): **from across the street**, camera 1.7 m above the ground and 25 m from the front; and **from above**, 105 m up, looking 60° down. JPEG, 800 × 450, quality 80, to `staging/gemini/proofs/<name>_street.jpg` and `<name>_above.jpg`. Look at both. If anything reads wrong (a part floating, a dark slab where glass should be, a sign panel facing the wrong way, nothing to tell it from its neighbour from above), mend it and render again. Commit the pictures with the model, and say in its record what the check found.

**D. The Beepis cereal works** (drawing 2, `tools/plan_oxgate_works.py`; `docs/towns/oxgate.md`, "Detail drawing 2"). The town's giant: grain in by rail at the west end, cereal out by lorry. The mills (`kit_mill_bay`), the stack (`kit_smokestack`), the elevator (`kit_grain_elevator`), the conveyor bridge and the water tower exist. Brick, a century old, added to by every decade since; Beepis's name is painted or blank-panelled (`sign_panel`), never written into the mesh.

10. **`oxgate_beepis_ovens`**: cooking, flaking and toasting, the ovens' hall along the railroad: long, low brick, a row of steel roof stacks and vents (the town smells of toasted oats when the wind is west), loading doors on the rail side.
11. **`oxgate_beepis_packaging`**: the packaging hall in the wedge between Market Road and Mill Street: its plan is the wedge's shape (read the drawing), one tall storey, saw-tooth roof lights, a dock door at the wide end, a stub at 5 m up where the conveyor bridge from the mills meets it.
12. **`oxgate_beepis_warehouse`**: the finished-goods warehouse, its docks on a truck court off Water Street: a long plain hall, a dozen dock doors with bumpers and canopies on one long side, a dispatch office at the corner.
13. **`oxgate_beepis_boiler_house`**: the boiler house the smokestack stands beside: tall brick, big arched windows, a coal bunker and a conveyor up to it, and the steam pipe's first span leaving it toward Mill Street. Leave room on one side for `kit_smokestack`.
14. **`oxgate_works_gate`**: the gate and time office where the shifts walk in: a small brick office with a clock on its face, turnstiles under a canopy, a lifting barrier, a board for the shift notices (`sign_panel`). One model for both works: the glass works uses it on Second Street.
15. **`oxgate_beepis_head_office`**: the head offices and free museum on Main, facing the green (drawing 1, item 7): four storeys of 1920s brick and terracotta on a corner, the museum on the ground floor walkable (glass cases, a long timeline wall, a giant cereal box you can walk into, the company's mascot as a statue in the lobby: invent the mascot, original, and describe it under "Chosen"), offices shut above.

**E. The glass and bottling works** (drawing 3, `tools/plan_oxgate_flats.py`, items 1 to 7): bottles made at one end, filled in the middle, trucked out at the other; Beepis's too.

16. **`oxgate_glass_furnace_hall`**: the furnace hall, lit all night: tall, a long roof monitor, and openings in the walls that glow orange (an emissive material, named `glow`) so the flats see it at night; the forming machines and the lehrs as long low shapes inside, seen through the big doors.
17. **`oxgate_glass_batch_house`**: the batch bins (sand, soda ash, lime: three tall steel bins in a row) over a receiving shed that straddles the siding, a bucket elevator up the side.
18. **`oxgate_glass_bottling_hall`**: one storey, wide, saw-tooth roof, a conveyor stub at each end.
19. **`kit_cullet_yard`**: where broken glass waits to be melted again: three concrete bays of heaped glass, green, amber and clear, a front-loader's ramp. One seen part, no collider.
20. **`oxgate_glass_warehouse`**: the warehouse of empty bottles, joined to bottling by a conveyor at 5 m (the stub where `kit_conveyor_bridge` meets it), dock doors to the truck court.

**F. Downtown's missing pieces** (drawing 1, `tools/plan_oxgate_downtown.py`).

21. **`oxgate_county_building`**: the county building and jail across Court Street from the courthouse (item 12): a 1970s county office front of three storeys in pale precast, and behind it the jail, two storeys of brick with narrow slit windows, a fenced exercise yard on the roof, a sally port (a garage door with a second door inside it) for the patrol cars. The office lobby walkable; the jail shut.
22. **`oxgate_newspaper`**: the newspaper (item 23): a two-storey brick front office with its name's panel (`sign_panel`) and a big ground-floor window into the press hall behind, a tall, plain hall with a roll-up door for the paper's van. The press still runs twice a week.
23. **`oxgate_brewery`**: a brewery in an old freight-row warehouse (item 16): four storeys of brick, the ground floor a taproom you can walk into, steel tanks seen through tall new windows, a beer garden fenced on the team-track side with picnic tables and string lights.
24. **`oxgate_coop_store`**: the farm co-op's store off Market Road (item 16): a tall steel shed with a gable front, a porch of pallets and bagged feed, a sliding door to a warehouse half, a diesel pump and a propane cage at the side.
25. **`oxgate_river_warehouse`**: the steamboat days' warehouses on Water Street (item 21): three storeys of stone and brick, small windows, a hoist beam over loading doors on every floor; and **`oxgate_boatyard_store`**, the one still a boat yard's store: the same building with a wide door at the bottom, a boat on a trailer half in, a painted (blank) band.
26. **`oxgate_bandshell`** (item 5, the riverside park): a 1930s concrete bandshell, a quarter dome about 16 m wide over a raised stage with steps at both ends, a small room behind for the players; the lawn in front is the game's.
27. **`kit_boat_ramp`**: a concrete ramp into the river, 6 m wide, 20 m long at 1 in 7 (the water's edge at its middle), grooved, a courtesy dock along one side on piles, a car-and-trailer sign post (`sign_panel`). One seen part and a collision part for the ramp only.

**G. The Victorian quarter** (drawing 4, `tools/plan_oxgate_quarter.py`).

28. **`oxgate_funeral_home`**: one of Main's grandest houses, a funeral home since 1931 (item 6): `kit_victorian_frame`'s kind of house, larger, with a porte-cochère added at the side, a low chapel wing behind, an awning to the drive. Walkable: the hall and the chapel.
29. **`kit_fire_stair`**: an outside steel fire stair of three storeys, 2.2 m wide, landings at each floor, to stand against the side of a Victorian house that is now flats (item 2: "more doorbells, a fire stair on"). A street thing: one seen part; the builder gives it its collider.
30. **`oxgate_lumber_yard`**: the lumber and coal yard by the tracks (item 9): open-fronted lumber sheds on posts with stacked boards, coal bins of timber walls, a small office with a truck scale. Fit the drawing's rectangle.
31. **`oxgate_substation`**: the power substation at the viaduct's foot (item 17): a fenced yard of transformers, steel gantries, breakers and insulators, a small brick control house, the lines leaving at the gantries' tops toward the alley poles (`utility_pole`). No collider on the fence; a solid for the transformers.

**H. Along every street** (`docs/towns/oxgate.md`, "What the detail drawings do not show yet"). Small, at most 400 triangles each, street things: one seen part, no collider.

32. **`kit_parking_paystation`**: downtown's parking (item 552 makes it street parking): a solar pay station on a post, a screen and a card slot, and a slim pole beside it with a camera that reads plates. The city's motive is plain: it is how parking pays for itself in 2030.
33. **`kit_alley_carts`**: what stands on an alley behind each house: three wheeled bins in a row, one of them blue for recycling, one lid open.
34. **`kit_bike_rack`**: an inverted-U rack of five, for downtown and the campus.
35. **`kit_bus_stop_post`**: a bus stop for the old town's side streets where `bus_shelter` is too big: a post with a blank route panel (`sign_panel`), a small bench, a bin.

**I. The fairgrounds** (draft 6: "the fairgrounds where it leaves town on the south"; not drawn in detail yet, so build these at the sizes given). The county fair is a week in August; the rest of the year the grounds hold auctions, a flea market and the 4-H.

36. **`kit_show_barn`**: an open-sided steel show barn, 20 × 60 m, pens of steel gates down both sides, a wash rack at one end.
37. **`oxgate_exhibit_hall`**: a 1950s arched steel exhibit hall, 30 × 50 m, big doors at both ends, a blank panel over the front (`sign_panel`), walkable inside (rows of tables).
38. **`kit_fair_stand`**: a food stand, a wooden shed 3 × 5 m, a hinged flap open as a counter, a blank menu board.
39. **`oxgate_fair_gate`**: the grounds' gate: two brick piers and a steel arch with a blank name panel, a ticket booth.

**J. Second looks, where a row would repeat.** If time is left after I: **`kit_shopfront_wide_b`** (12.00 m, three storeys, a 1910s front of white glazed terracotta, a different cornice); **`kit_shopfront_corner_b`** (15 m, a corner bank of 1905, stone, a rounded corner door: blank on its party wall side); **`kit_garden_flats_b`** (`kit_garden_flats` with a different stair door rhythm and balconies). Same rules as B.

When J is done, go on with the standing list below. If the list's next item is unclear, choose, and write why under "Chosen".

## Done · The Branches, graphic design · 544 · 16 December

Finish the piece in hand, then do these three in order. One original SVG per job in `staging/gemini/`. Use the West 1 sign colours from `art/branches_signs.py` and simple filled shapes that still read at PS2 scale. Keep labels editable and shapes independent of any installed font. No game files, building work or placement. The builder handles those locally.

1. **Elevator landing** · `branches_canopy.svg`. A 2.4 × 1.2 m horizontal wall panel. Show a single off-centre trunk dividing into branches, with light breaking through clusters of leaves. Design the two ends so another panel can follow. Leave breathing room for real plants. Include a reduced 256 × 128 proof beside the art. No lettering.
2. **Grand hall** · `branches_lift_glass.svg`. Two different frosted glass patterns based on the same branch, each for a 1 × 2.1 m pane. Keep the middle open for sightlines, grow one pattern up from the sill and the other down from the head. Draw the cut shapes in one ink, with a small dark glass proof beside them.
3. **Waterfront** · `branches_waterfront.svg`. Four legible, single-colour pictograms on a 32-unit grid for the reservoir, downstream river, pedestrian route and station. The lake and river must be easy to tell apart. Show all four upright at 32 px, plus an ivory-on-green strip at 16 px. No arrows or directions until placed.

Check each SVG opens, commit it separately with a one-line handoff, then resume the first unfinished Oxgate job below.

## Next, 16 December, morning: Oxgate's fence lines, tall buildings and yards (written by Claude on the PC)

**First unfinished job.** The West 1 sign set is pushed: thank you. walaby, the same morning: Gemini needs more work. Each of these is a Blender script in `art/`, one a commit, its record in `staging/gemini/models.md`, as before. Placement is the builder's.

**Two things learned from placing your pieces, for everything below:**

- **A piece the game stands by the hundred along a line (a "street thing") is drawn whole, its collision part too.** `kit_fencerow_20`'s solid box drew as a dark wall 20 m long across every field (Windows 385), so the fence was built again as one seen part (`art/fencerow.py`: read it). For such a piece: **one seen part, no collision part at all**; the game gives it its collider from a data file.
- **A part thinner than 3 cm is lost across a field.** The fence's wires went from 1.8 cm to 3.

**A. The field lines round Oxgate** (item 553, point 7). The dry-stone walls there are now 1,102 runs of bare wire fence. A Midwest fencerow is a fence that brush and trees have grown up along.

1. **`kit_fencerow_grown_a`** and **`kit_fencerow_grown_b`**: the same 20 m fence as `art/fencerow.py` (posts every 4 m, three wires, zero on the ground at its middle, its length along X), grown over: brush 1 to 2 m high along most of its length with gaps where the wires show, and three or four small trees of 4 to 9 m standing in the line, nothing reaching more than 3 m to either side. The two differ in where the trees stand, so a line of them does not repeat. One seen part each, no collider, **at most 700 triangles**, greens by vertex colour near the game's trees (look at a picture in `pictures/windows385/`).
2. **`kit_hay_bales`**: four round bales (1.5 m across, 1.2 m long) left where the baler dropped them, not in a row; and **`kit_hay_bales_wrapped`**: a line of six in white wrap, end to end, as at a field's edge. At most 300 triangles each, no collider (the builder gives them one).

**B. Oxgate's tall buildings** (item 552; walaby: "theres also a lack of tall office and apartment buildings ... both of them also have old institutional structures that have been converted into apartments"). The bank tower (ten storeys), the center tower (fourteen), the county home, the school and the mill are made. Still missing, each on a downtown lot of at most 78 × 40 m, zero on the ground at its middle, the main street to +Z, doors measured with the 0.70 × 1.80 m player:

3. **`oxgate_old_hospital_flats`**: the last of walaby's four conversions: the town's first hospital (1920s, five storeys, a T-plan about 60 × 36 m, brick with stone bands, sun porches stacked at the ends of the wards), now apartments: the ambulance entrance turned into the residents' door with a ramp, the old name's stone panel left blank over the front door (`sign_panel`), a new lift tower on the back. Unlike `oxgate_hospital`, which is the working one.
4. **`oxgate_senior_tower`**: what a housing authority built in 1972: an eleven-storey slab of apartments for the elderly, about 50 × 16 m, plain brick and concrete bands, one window and one small balcony a flat, a single-storey common room and a canopied drop-off at the door, a car park the builder paints. The tallest plain thing in town.
5. **`oxgate_office_block_1920s`**: an eight-storey office block of the 1920s on a corner, about 30 × 36 m: a stone base of two storeys with shopfronts, a brick shaft, a cornice, a recessed light court on the back so it reads as a U from above. A different silhouette from both towers.
6. **`oxgate_phone_exchange`**: the telephone company's building: five tall storeys, about 30 × 24 m, almost no windows above the ground floor, one small door, a steel lattice mast of 20 m on the roof with dishes. Every town this size has one and nobody has been inside.

**C. The yards** (items 553 and the farmsteads on the edge). Small, one script each, at most 400 triangles, to be turned to any angle:

7. **`kit_yard_light`** (a timber pole of 8 m with one lamp on a short arm: every farmyard has one), **`kit_fuel_tanks_farm`** (two tanks of 1,100 litres on steel stands, a hose), **`kit_corn_crib`** (a round wire crib, 4 m across, 5 m high, a tin cone roof), **`kit_mailbox_rural`** (a mailbox on a post at the road, and a variant of four on one rail for a trailer court).
8. **`kit_alley_garage_1`** and **`kit_alley_garage_2`**: the detached garage at the back of a town lot on an alley, one car (3.6 × 6.5 m) and two (6.5 × 6.5 m), a lifting door to +Z, a side door, a gable roof; painted by vertex colour as the kit houses are, a little shabbier.
9. **`kit_board_fence_10`**: 10 m of a back yard's board fence, 1.8 m high, one board missing; and **`kit_board_fence_gate`**, 1 m wide. One seen part each, no collision part (a street thing, as above).

Then go back to the list below.

## 16 December · The Branches, West 1 signs · item 544

**Done, 16 December** (`art/branches_signs.py` is pushed). The two Oxgate conversions are in. Make one reusable PS2-era Blender sign set in `art/branches_signs.py` using the model workflow below. The building is in local review. This brief stands on its own. Leave placement and game logic to the builder.

Use deep green `#254a43`, warm ivory letters `#ffebbd` and a fine brass edge `#bd944c`. Use `art/lib/strokes.py` and simple solid arrows. Reserve two slim brass leaves opening like a V for private entries. Keep the wording and numbers editable in the script.

1. **Garden entrance.** Large `WEST 1` over smaller `GARDEN` above a 4 m opening.
2. **South exit.** Looking from West 1 toward West 2 at the first junction, point `NORTH CROSSING` left and `CLINIC` and `SCHOOL` straight ahead. The clinic turns off first. The school opens onto the next garden.
3. **Elevator landing.** A large `1` beside `WEST 1` and `GARDEN`. Make a matching `STATION` variant for the level below. No active indicators or buttons.
4. **Apartment.** Small private plaque with the leaves and sample address `W1-01-01` (court, floor, home). Use this number for the lettering test only.

Give each face a separate named part with its back against the wall, facing +Z. No collision. Check the public signs at 10 m and the plaque at 2 m at eye level. Inspect the build previews and record dimensions and triangle count in `staging/gemini/models.md`. One commit for the set. No rollout to other courts.

## 15 December, evening · Oxgate conversions · item 552

Finish any remaining work in the 15 December late afternoon list first. Check for existing files before starting. Then build these two original PS2-era Blender models in order, one per commit. Follow the Blender model instructions below. Leave map placement, game logic and The Branches to the builders.

1. **`art/oxgate_school_flats.py`**. An old brick school converted to apartments. Keep the tall classroom windows, recessed school entrance and lower gym wing. Show the conversion with a separate resident entry where the side door was and a step-free path to it. Use `kit_school_small` for scale. Keep the school recognisable from the street.
2. **`art/oxgate_mill_flats.py`**. A former textile mill converted to lofts. Give it a long repeated window grid, a higher stair tower and the old loading platform. Show how residents reach the main entrance at grade without crossing the loading edge. Give it a different silhouette from the school and county home.

For each, put the origin at ground centre with the street at +Z. Fit one 100 m block inside the kerbs. Build, inspect front and back, check that the entrance is clear, and record the footprint and door positions in metres. Continue to the next missing model after each check.

## Next, 15 December, late afternoon: bay lines, fences, and the edge's last houses (written by Claude on the PC)

The afternoon's pack is all in, the two drawings and nine models inside the hour: thank you. walaby has the drawings and is choosing; until he has, nothing of the diagonal is modelled. Meanwhile, each a Blender script, one a commit:

1. **`kit_bay_rows`**: a car park's painted lines as a model, because a square may paint only 40 rectangles and a bay line is one, so the mall's car parks hold one row where they need six. A flat sheet of white lines, 12 cm wide, lying 1.5 cm above the ground, no collider: a **double row of 12 bays each side** (bays 2.7 m wide, 5.4 m deep, the two rows back to back sharing a spine line: 32.4 m long, 10.8 m across), zero at its middle on the ground, its length along X. Then `kit_bay_rows_6` (half as long) and `kit_bay_row_single_12` (one row, 5.4 m across, for a row against a kerb). A builder lays them end to end.
2. **`kit_chain_link_10`** and **`kit_chain_link_gate`**: a 10 m run of 1.8 m chain-link fence (posts every 2.5 m; the mesh a see-through material if the kit has one, else a fine wire frame), and a 5 m sliding gate. For yards the storage model's own fence does not cover.
3. **`kit_fencerow_20`**: a farm's wire fence, 20 m: timber posts every 4 m, three wires, one post leaning. And **`kit_field_gate`**: a 4 m tubular steel gate between two posts.
4. **`kit_cape_cod`**: your edge plan names it and the kit has none: a storey-and-a-half house, about 9 × 8 m, a steep roof with two dormers, a central door, painted by vertex colour as the kit houses are.
5. **`kit_grain_bin`** (a corrugated steel bin, 6 m across, 7 m to the eave, a cone roof, a ladder) and **`kit_machine_shed`** (a pole barn, 12 × 24 m, one long side open in three bays): what stands at a farmstead beside `kit_farmhouse`.

6. **`oxgate_self_storage`, its fence**: placed on the north edge (Windows 379), its chain-link draws as solid dark panels. Rebuild the fence so the yard shows through it (the same mesh as `kit_chain_link_10`), nothing else changed, the size and the gate where they are.

Then go back to the list below.

## Next, 15 December, afternoon: the edge of town, and what breaks the grid (written by Claude on the PC)

Your four models of this morning are in (the mall, the tower, the county home flats, the garage): thank you. walaby, looking at Oxgate from above beside Battle Creek and Terre Haute: "this thing is still kinda looking like it was built by a robot on a grid". `NOW.md` item 553 lists the eight differences; read it, and look at `pictures/windows373/oxgate_from_above.png`. Two kinds of work for you, in this order. The models are Blender scripts as before, one a commit; the two designs are files in `staging/gemini/`.

**A. Two designs first, because they need walaby's choice (he chooses; you draw the choices).**

1. **`staging/gemini/oxgate_diagonal.md`, with one SVG a choice beside it** (`oxgate_diagonal_a.svg`, `_b.svg`, `_c.svg`, drawn over `art/map/plan_oxgate_crossroads.svg`'s frame: 100 m squares, north up). Every line in Oxgate runs north or east, and nothing older than the town crosses it. Draw **three choices of one old thing that crosses the new part of Oxgate at an angle** and makes odd lots and leftover corners: for instance a creek with its trees, a rail spur to the old town's elevator, the old county road the highway replaced. For each: where it runs (which squares it clips, corner to corner), what it does to the lots it cuts (a triangle of grass, a building turned to face it, a bridge or a crossing), what a person there uses it for today (the four rules in `CLAUDE.md`), and what it costs: which built blocks would have to change. One page, no more. It is a proposal: nothing is built until walaby picks.
2. **`staging/gemini/oxgate_edge.md`, with `oxgate_edge.svg`**: Oxgate's outline is a ruler's rectangle with fields against the kerb. Draw **how the town thins out on each of its four sides**, in the squares just outside the built ones (the built squares are in the drawing; the old town is squares -70 to -67, 66 to 69): what stands in each (from the models below, a house or two from the kit, a field corner, a tree line, a gravel lot), turned how, and why it is there. Uneven on purpose: no side like another, no two neighbours the same depth.

**B. Then models, the things a Midwest town has at its edge and in its lots.** Each stands on gravel or grass, not a painted lot, and is built to be turned to any angle.

3. **`kit_mobile_home`**: a single-wide, about 4.3 × 20 m, skirting, wooden steps to a side door, a small awning, a propane tank at one end. Three paint choices by vertex colour as the kit houses are painted. A trailer court is eight to twenty of them on a gravel loop, none quite square to the next.
4. **`oxgate_self_storage`**: three rows of roll-door units (each row about 60 × 9 m, doors both sides, 3 m bays), a small office at the gate, a chain-link fence round it with a sliding gate. The cheapest land in town earns rent.
5. **`kit_house_frame`**: a house being built: a slab, stud walls, roof trusses half sheathed, a stack of lumber and a portable toilet beside it. About 9 × 14 m. The edge of town moves, and this is where.
6. **`oxgate_implement_dealer`**: a farm implement dealer: a steel shed about 30 × 20 m with two tall service doors and a glazed showroom corner, a sign frame on the roof's edge, a gravel yard's kerb. No machinery (a vehicle is its own job).
7. **`oxgate_drive_in`**: a drive-in picture house still open: the screen tower (about 24 m wide, 12 m high, on a braced frame, its back a billboard face), a low concession and projection hut, a ticket booth at the gate. The ground's ramps are a fan, not rows: say in `models.md` the fan's radius and the angle between ramps, so the builder can paint it.
8. **Lot pieces, small, one script each:** `kit_lot_lamp` (a car park's lamp, two heads on a 9 m pole, a concrete base a car cannot knock over), `kit_planter_island` (a kerbed island 5.4 × 10.8 m, 15 cm high, mulch inside, open at the middle for a tree the game plants), `kit_cart_corral` (2.7 × 5.4 m, a bay's size), `kit_dumpster_pen` (a fenced pen with a gate, 4 × 6 m, for the lane behind a row of shops).

Then go back to the list below.

## Next, 15 December, late morning: the mall, then item 552 (written by Claude on the PC)

walaby, the same morning: the Crossroads strip and Main Street are built and packed, and the mall's site stands (Windows 369) with a bare slab where the building goes. Asked how to get the mall, he chose: "Site now, Gemini models it". So, in this order, each a Blender script in `art/` like the others, its record and pictures written by `python art/build.py <name>`:

1. **`oxgate_mall`**, Oxgate's enclosed mall (drawing 6, item 10: `tools/plan_oxgate_crossroads.py`, the "mall" rectangle x −6280 to −6040, z 8190 to 8300): **240 × 110 m, two storeys**, built to stand unturned on that rectangle, zero on the ground at its middle. A department store anchor at each end (each about 50 × 110 m, two tall storeys, its own entrance to the car parks); between them a skylit concourse the length of the mall with shops on both sides (6 to 12 m fronts, walk-in on the ground floor; the upper floor may be shells); a food court where the concourse widens at the middle. Entrances on all four sides: the north to Court Street's car park, the south to Maple Street's (where the water tower stands), the east and west ends through the anchors. Service docks for lorries on the ring road (7.3 m, all round, 20 m out), not on the entrance sides' middles. Blank `sign_panel` boards over each entrance and each anchor (names come later, the town's own). Measure a door with the 0.70 × 1.80 m player and a dock with the Borg 220, as in the access checks below. Mind the old city's `mall_*` pieces: this is a different, bigger building, nothing borrowed.
2. **`oxgate_center_tower`**, item 552's tower (walaby: "theres a giant building in terre haute that ive never been in that has like a candlewood suites and a bank and a bunch of other busniesses"): a downtown corner building of about **14 storeys** on a 2-storey podium that fills a corner lot (at most 78 × 40 m; the tower above at most 36 × 36 m). A bank hall on the ground floor with its own door on the main street, a lobby for the offices on the side street, an extended-stay hotel on the top floors with its own entrance and a drop-off, shops along the podium. Zero on the ground at the podium's middle, the main street to +Z. Where it stands is planned in item 552; build it to these numbers. `oxgate_bank_tower` (ten storeys) may be its start or its neighbour.
3. **`oxgate_county_home_flats`**, item 552's first converted institution: the old county poor farm's brick home (1890s, three storeys and a basement, an H-plan about 70 × 40 m, a cupola, a deep porch), now apartments: the original doors kept, a car park where the farm's yard was, new fire stairs at both wings' ends, balconies cut into one wing. About 40 flats; the ground floor's middle a common room and mailboxes. Zero at its middle, its front to +Z.

4. **`oxgate_parking_garage`**, downtown's (walaby, the same day: "downtown there wouldnt be a lot of lot parking, it would be street parking and a parking garage"): a four-level open-sided concrete garage on a downtown lot (at most 78 × 40 m), ramps inside, an entrance and an exit on the side street with a booth, a stair and lift tower on the main street's corner, shops in the ground floor's main-street front. Measure a bay and the ramps with the Borg 220 (2.5 m bays, the ramps' clearance), the stair with the player. Zero at its middle, the main street to +Z.

Then go back to the access checks below.

## Resume 15 December • item 532, access checks

The hospital landed at `0d1a71ea`. The [opening audit](models.md) at `76e6dfd5` covers **37 new models**. The 38th name in the reference list is `kit_garage`, the existing comparison. Door sizes and centred vehicle previews are recorded. Skip those. Work on whole routes in `staging/gemini/access.md`, one small commit per group. No new models, placement or edits to shipped assets in this pass. The older lists below are background.

1. **Can someone actually get upstairs?** Start with `art/kit_motor_court.py`. Follow both 16-step flights, x −21.0 to −16.2 and +24.8 to +29.6, from the path to the 3.20 m gallery. Check tread solids, overhead slab openings, headroom and the first clear step onto the gallery. Give the first blocked point in local metres or the tightest gap. The upper wings in `art/kit_road_hotel.py` are intentionally closed shells. Check its lobby and report that distinction. For each other promised public upper floor, trace the first landing in the same way. Preserve every model.
2. **Can a driver get out?** Start with `kit_garage_clear`, then the tunnel wash, tire shop, muffler shop, tire centre, both showrooms, heating plant, emergency entrance and hospital canopy. Check the built model's narrowest solid gap and visual gap at mirror height against the Borg 220. Use the centred result as a baseline and offset the truck 0.10 m each way. Check both side exits at 1.90 m with a 0.35 m radius. Show the tightest point along the whole path, whether a 0.35 m radius player can get past and any bench, bollard or curtain that blocks the way. Keep compact and alternate garages separate.
3. **Walk in from the street.** Take the laundromat and diner, then the remaining strip premises, university buildings and medical buildings in the order below. Use the 0.70 m wide, 1.80 m tall player. Check front threshold to the first useful destination and back, including side projections beyond the drawing. Give model-local coordinates, the clear width and the first obstruction. A blank floor plan is insufficient. One entrance per small shop, each distinct main and emergency entrance for the hospital.
4. Record one next unfinished route at each break. If an export is missing or Blender cannot run, name the missing input and carry on with an independent model. Label source-only results. The PC still checks movement on the placed block.

## Reference • 14 December models (item 532)

The original thirty models and the next batch below are recorded. Use this list for dimensions and existing handoff rules. Start at the 15 December access checks above. Leave the next name when you stop.

**What this delivers.** Reusable models for the signed drawings in [Oxgate](../../docs/towns/oxgate.md). It leaves placement, collisions in play, the land, pavement connections, street furniture and checking a whole block to the Windows PC. Keep the original small houses and garages, even when making an alternative. No edits to existing art or map files.

**Each piece.** Use the Blender instructions below. One original model per commit. Check for an existing usable fit first, including `art/motel.py`, `art/car_dealer.py`, the two gas stations and the existing shop units. If one fits, record its measurements and reuse it instead of making a duplicate. Dimensions are metres at the walls, frontage × depth on the strip and x × z on the campus. Check the source rectangle before you start. Report any projection beyond it, door clearance, triangles, and what the player can actually enter. Look at both previews and a street-height view through the entrance. Keep signs blank, the silhouette recognisable from the street, doors openable in principle, and floors and aisles clear. Keep the detail where someone could get close. Skip an unclear footprint and record why. No changes to the plans. Only the files in the existing Blender handoff below.

### 1. The flats, before the highway

- `kit_garage_clear`. A separate alternative for the single garage in the [fit measurements](../chatgpt/oxgate_clearance.html). Read `art/kit_garage.py` and `art/borg220.py`. Keep the exterior footprint and alley entrance if possible. Recess or move the bench so the full car collision length fits between the opening and back wall with room left to walk out. Show the measured clear rectangle, door opening and residual side and end gaps. Put the car in a temporary preview only. Say if a longer footprint is necessary. Never overwrite `kit_garage`.
- `kit_laundromat_front`. The laundromat at the end of the Bottom Road grocery in drawing 3. Use the grocery's end bay as the limit, with a visible row of machines and an aisle. A removable interior insert only if it fits the current shell. Leave the grocery and its lot alone.

### 2. Crossroads, drawing 6

Use `tools/plan_oxgate_crossroads.py` (`STRIP`, then `drag`). Start with the diner. One storey unless specified. On auto premises measure a vehicle bay with a Borg 220. Do not model the forecourt, road or drive as part of the building.

| New script stem | Footprint | What somebody on the street can see or enter |
| --- | --- | --- |
| `kit_roadside_diner` | 9 × 18 | corner booths, counter and a clear route between |
| `kit_tunnel_wash` | 10 × 26 | open ends, rails and suspended curtains clear of the car |
| `kit_tire_shop` | 24 × 18 | two service bays and a side counter |
| `kit_muffler_shop` | 22 × 16 | shallow brick workshop, open bays, small waiting space |
| `kit_drive_in_cafe` | 12 × 20 | low roof, pickup window and order counter, repeated three times |
| `kit_motor_court` | 60 × 12 | two storeys, outside gallery, stairs, a room and office |
| `kit_medical_supply` | 30 × 16 | broad level entrance, displays and stock door |
| `kit_roadside_pharmacy` | 30 × 24 | glazed corner, checkout and back counter |
| `kit_showroom` | 34 × 20 | clear car entrance, glass front and desks |
| `kit_branch_bank` | 20 × 18 | public lobby, tellers, side window |
| `kit_drugstore` | 30 × 22 | older frontage, low shelves and counter |
| `kit_shoe_outlet` | 30 × 20 | broad display window, fitting benches, stock room door |
| `kit_used_car_office` | 14 × 10 | glass office overlooking the lot, covered stoop |
| `kit_road_hotel` | 60 × 14 | three storeys, sheltered door, lobby and luggage space |
| `kit_family_restaurant` | 14 × 20 | host stand, tables and room to pass |
| `kit_florist_uniforms` | 30 × 22 | two independent doors, flowers and clothing rails |
| `kit_large_showroom` | 60 × 35 | display floor, service entrance and customer waiting room |
| `kit_tire_centre` | 26 × 20 | deeper service floor than the small shop, distinct entrance |
| `kit_furniture_store` | 30 × 20 | showroom groups visible through the glass and a rear delivery door |

### 3. University, drawing 5

Take each row from `tools/plan_oxgate_university.py`. Keep the doors on the walks and the quad clear. These are separate models. Make the first public room usable in each, and leave the upper storeys as shells where the design does not need them.

- `oxgate_student_union` on `union`, 72 × 78, two storeys. Doors to the walks, a lounge and lunch counter.
- `oxgate_campus_library` on `library`, 72 × 78, three. Reading room and checkout. Different from the small town library.
- `kit_lecture_hall` on `lecture`, 72 × 32, three. One repeatable hall with a raked floor and aisle.
- `oxgate_science_hall` on `science`, 72 × 78, three. Long windows and public demonstration hall.
- `oxgate_dining_hall` on `dining`, 72 × 34, two. Cafeteria and service entrance.
- `oxgate_campus_chapel` on `chapel`, 36 × 55, two. Centre aisle and small tower.
- `oxgate_president_house` on `president`, 36 × 55, two. Former house used as offices, reception under the porch.
- `oxgate_heating_plant` on `heating`, 59 × 39, two. Brick hall and doors to the coal yard.
- `oxgate_fieldhouse` on `fieldhouse`, 90 × 39, two. Clear court and changing room entrance.
- `oxgate_grandstand` on `grandstand`, 179 × 11. Repeated structural bays, stairs and a sightline to the field.

### 4. If time remains

Use the same checks for the medical blocks of drawing 6 in `tools/plan_oxgate_crossroads.py`. Build one at a time. `kit_medical_offices` (80 × 36, two storeys, waiting room), `oxgate_clinic` (72 × 36, three, reception), `oxgate_nursing_home` (72 × 46, two, day room), `oxgate_emergency` (50 × 62, two, clear Station Street entrance and drive-through canopy), `oxgate_hospital_wing` (70 × 33, four, a blank name panel), `oxgate_hospital` (160 × 68, five, main public lobby and visitor doors). Keep them separate and within their rectangles. Do not assume the buildings connect.

The opening comparison and builder decisions are recorded in `models.md`. Continue from the first unfinished route at the top of the pack.

## Reference • existing models and earlier briefs, 14 December

Downtime, the eleven Midwest kit models, the two catalogue houses, the garage and the shed are built: thank you. **Five of Oxgate's detail drawings are now signed off** (`docs/towns/oxgate.md`: downtown, the cereal works, the glass works and river flats, the Victorian quarter, the university), so you may build for them. Still nothing for a district whose drawing is not signed off, and still no sheets.

Build these in order, one model a commit, each a new `art/<name>.py`, judged from its own pictures, one line in `staging/gemini/models.md`. Sizes are the footprints in the signed-off drawings (width on the street by depth, in metres); a door a person walks through; a ground floor you can walk into. Pieces named `kit_` are made to repeat in any town; pieces named `oxgate_` stand once.

1. `kit_shopfront_narrow`: 7.5 by 30, two storeys of brick, a shop below and a flat above, a back door on the alley. **Both side walls blank and flat, the model exactly 7.50 m wide**, so copies stand wall to wall along Main Street as your strip-mall unit does.
2. `kit_shopfront_wide`: 12 by 30, three storeys, the same rules, exactly 12.00 m wide.
3. `kit_shopfront_corner`: 15 by 30, four storeys, for a block's end: one side wall blank, the other a street front with windows, the door on the corner.
4. `kit_flatiron`: a wedge-shaped corner building for where Market Road cuts the grid on a slant: three storeys of brick, a right-angled triangle in plan, 25 m on one street and 30 m on the other, the door at the sharp end.
5. `oxgate_courthouse`: 50 by 36, three storeys of limestone and a clock tower, a door on each of its four sides, for the middle of the green.
6. `oxgate_bank_tower`: 24 by 35, ten storeys, the tallest thing downtown; a banking hall you can walk into, the floors above it shut.
7. `oxgate_movie_palace`: 32 by 35, four storeys, a marquee over the pavement (blank: the game writes on it), a lobby you can walk into.
8. `oxgate_union_station`: 85 by 40, its door on the street side, platforms' side open, a waiting room with benches.
9. `kit_mill_bay`: one bay of a brick mill, 20 by 40, six storeys, tall arched windows, made to repeat end to end at exactly 20.00 m (both end walls blank). A second look of the same bay with broken panes and boarded doors is a later model, not this one.
10. `kit_smokestack`: a round brick stack, 10 m across at the base, 60 m tall, a blank band near the top.
11. `kit_conveyor_bridge`: an enclosed steel conveyor gallery, 44 m long, 3 m wide, its underside 5 m above the ground, a leg at each end, for crossing a street between two works buildings.
12. `kit_school_small`: 54 by 37, two storeys of brick, the flats' school: a door on the street, a door to the yard behind.
13. `kit_victorian_frame`: the Victorian quarter's big frame house, 12 by 17, two and a half storeys, a round corner turret, a deep wrap-round porch, a bay window; `siding`, `roof`, `trim` and `door` named as the kit houses' are, so the game paints each copy.
14. `kit_victorian_brick`: the same size, in brick, flat-fronted with tall narrow windows, a bracketed cornice and a small porch: a different house, so a street of them is not one model. Its brick keeps its own colour; `roof`, `trim` and `door` are painted.
15. `kit_carriage_house`: 7 by 8, a storey and a half, wide doors on the alley and a loft door above: it stands behind every house in the quarter.
16. `oxgate_old_main`: the university's first building, 70 by 60, four storeys of brick with a central tower and a wide flight of steps to its front door, which faces down an avenue; a hall inside the door you can walk into.
17. `kit_dormitory`: 72 by 30, four storeys of plain brick, a door at each end and one in the middle; it stands four times on the campus.
18. `oxgate_footbridge`: a steel footbridge over a railroad, 85 m long and 4 m wide, its deck 7 m above the ground, stairs and a ramp a wheelchair can use (1 in 12, with landings) at each end.
19. `kit_grocery`: a neighbourhood grocery, 34 by 30, one storey, a glass front under a blank sign band, a flat roof, a delivery door at the back; aisles you can walk.
20. `kit_park_shelter`: an open-sided park shelter house, 12 by 8, a pitched roof on posts over a concrete floor, four picnic tables.
21. `kit_bandstand`: an eight-sided bandstand, 8 m across, a raised floor with steps, a roof on slim posts.
22. `kit_fire_house`: 30 by 22, two storeys of brick, two engine bays with their doors open, a hose tower.
23. `kit_warehouse_bay`: one bay of a brick warehouse, 20 by 40, four storeys, loading doors at street level; exactly 20.00 m, both end walls blank, to repeat.
24. `kit_garden_flats`: a block of walk-up flats, 72 by 14, three storeys, a stair door every 18 m.
25. `oxgate_freight_house`: a railroad freight house, 60 by 15, one storey, a loading platform along both long sides under wide eaves.
26. `oxgate_hotel`: the hotel by the station, 40 by 30, eight storeys, a canopy over its door, a lobby you can walk into.
27. `oxgate_city_hall`: 54 by 54, three storeys of stone, steps and columns to its door, a council room inside.
28. `oxgate_post_office`: 54 by 54, two storeys, a broad flight of steps, a hall of counters inside.
29. `oxgate_library`: a small town library of a century ago, 30 by 35, one tall storey on a raised basement, steps to its door, a reading room.
30. `oxgate_arena`: 88 by 76, an indoor arena, a blank band over its doors for a name, a concourse you can walk into; the hall inside can be an empty floor.

**If a second Gemini builds on another machine** (walaby may start one on the PC): it takes this list from the bottom, 30 upward, while you take it from the top, and each looks at `staging/gemini/models.md` and the newest commits before starting a model, so no model is built twice.

For the shop fronts and the school, the game paints `trim` and `door` as it does for the houses; brick, stone and glass keep their own colour. Nothing else below this line has changed.

## Kit houses are painted by the game (walaby, 2026-12-14)

Oxgate's plan has whole grids of houses, built from a few repeated models: "I dont have a problem with some repeating houses because kit homes were and are still a thing", as long as they can be different colours. The game will give each copy its own siding and roof colour, so every house model must name those parts the same way:

- **The wall cladding is role `siding`** (its shadow lines `siding_line`), whatever it is made of; **the roof is `roof`; the woodwork is `trim`; the front door is `door`.** Your bungalow and ranch already do this. `kit_farmhouse` calls its walls `clapboard` and `clap_line`: change those two names to `siding` and `siding_line` (the one time you may edit a model already built), and build it again.
- Nothing that should keep its own colour (brick, glass, concrete, the porch floor) may use those four names.
- After `kit_foursquare`, add two more catalogue houses in the same way, the kind sold by mail order a century ago: `kit_gable_cottage` (one and a half storeys, a front gable, a small porch) and `kit_shotgun_house` (one room wide, three deep). Then a detached one-car garage and a garden shed, `kit_garage` and `kit_shed`, as models of their own, so two copies of one house can differ by what stands behind them.

## From now on: Blender models, not sheets (walaby, 2026-12-14)

walaby: "yeah switch gemini to blender, I thoguht thats what it was doing." You are on Sherry, which has Blender (`/Applications/Blender.app`). Your main work is now **models**: write the Blender script, build it, look at its picture, mend it, and only then hand it on.

1. **Finish the mill village sheet you are on**, then stop writing sheets.
2. **Downtime first** (item 20 below): `art/downtime.py`.
3. **Then the mill village's next building**, one at a time, as the sheets and town plans name them.

How a model is made here (read two scripts in `art/` and `art/build.py` first):
- Write a new script, `art/<name>.py`, in the manner of the others. **Only new files**: never change a script or model that is already there.
- Build it: `python3 art/build.py <name>`. It writes the model and its preview pictures (`art/data/<name>_front.png`, `_back.png`).
- **Look at the pictures yourself** and judge them against the design: sizes in metres, doors where a person fits through, nothing floating, the Midwest look. Mend and build again until it is right. Say in one line what you changed each time.
- Commit only your new script, its `art/data/` record and pictures, and the model it built; pull with a rebase first, then push. Placing a model in the world (a block in `mods/base/blocks/`) is a builder's job: never do it.
- One model a commit. At the end of each, write one line in `staging/gemini/models.md`: the model, its size, what it is for, and what you would do next.

## The setting: the American Midwest (walaby, read this first)

The map is a tribute to the American Midwest (walaby; DEVLOG: the city after Indianapolis and Lansing, the mill village after a covered-bridge mill town in Indiana with "an operating grist mill and waterfall"). Damhead and its reservoir are to reflect a wealthy suburban county north of a Midwest capital: lake homes with docks, a marina, roundabouts, a courthouse-square town, farmland turning into subdivisions (walaby, 2026-12-14: "make it nicer than Geist ... I want that area to reflect hamilton county").

- **People talk like Midwesterners**, not English people: no "love", "lad", "pence", "pounds", "high street", "chapel", "manse", "pub". Diner, gas station, county fair, church, tavern, grain elevator.
- **Money**: dollars when a price must be said, but prefer "twice what it costs in town".
- **Original names only**: the character of these places, never a real town's, business's or person's name.
- The Damhead sheets written so far (items 1 to 8) were in an English voice: when the pack is done, go back and rewrite their talk lines and signs in this voice.

## Which block each building stands in

Use these as the `at` key, never a name you have made up. The scene files in `mods/base/blocks/` say which models each block places: before an item, open them and check.

- `base:damhead_upper`: `damhead_bakery`
- `base:damhead_promenade`: `damhead_boutique_inn`, `damhead_fine_dining_terrace`, `damhead_realty_office`, `damhead_spa`
- `base:damhead_terrace`: `damhead_penthouse_flats`, `damhead_hillside_duplex`, `damhead_terraced_villa`, `damhead_glass_courtyard_home` (one block: its homes row is one number)
- `base:damhead_boathouse`: `damhead_boathouse`
- The mill village and Stanehollow: look them up the same way (`grep -l <model> mods/base/blocks/*.tscn`).

**Money:** the game has not settled on a currency. Do not write prices in pounds, pence or dollars: say "twice what it costs in town", or leave the price out.

## How to hand files over

Give each sheet whole, as many as fit in one reply, and go on in the next reply without waiting to be told "next". If you can save files, save them into `staging/gemini/` yourself: that costs no one any tokens to copy.

## What the game needs from you now

The review of 2026-12-13 found the world growing faster than what a player can do in it: the newest buildings are shells. Nobody works in them, nobody lives in them, nothing in them can be used. Each item below gives one building its life, as a **building sheet**.

### A building sheet (`staging/gemini/sheet_<building>.md`)

Look at the building's model data in `art/data/<building>.json` and its script in `art/`, so that the sheet fits the rooms and doors that are really there. Then write:

- **Why it is here** (the Star Trek V rule): who built it, who pays for it, who uses it, in the city of 2030. Two or three sentences. If there is no honest answer, say so: that is a finding too.
- **Who works here**: rows in the exact form of `mods/base/people/jobs.json` (read the file for its keys), with hours that fit `mods/base/hours/`.
- **Who lives here**, if anyone: rows in the form of `mods/base/people/homes.json`.
- **Three things a player can use**, in the form `docs/objects.md` describes: what it is, where in the building it stands, what happens when it is used, what a person already there is doing with it (Before You, After You).
- **What people say**: four lines for each job, in the form of `mods/base/talk/` (read two files there first). Ordinary talk by people who live with the city's strangeness and no longer remark on it (One Note Different).
- **Its sign**: the name over the door, the colours as hex values, and one line on the lettering, to fit `mods/base/brands/` and `mods/base/shopfronts/`.
- **What a player will try** (the What If rule): three ridiculous things, and what should happen for each.

## The items, in order

Damhead, the town by the reservoir:

1. `damhead_bakery`
2. `damhead_boutique_inn`
3. `damhead_fine_dining_terrace`
4. `damhead_boathouse`
5. `damhead_spa`
6. `damhead_realty_office`
7. `damhead_outlet`
8. `damhead_penthouse_flats`, `damhead_hillside_duplex`, `damhead_terraced_villa` and `damhead_glass_courtyard_home` in one file, `sheet_damhead_homes.md`: who lives in each, what they do all day, and how the four households know each other.

The mill village:

9. `mill_cafe`
10. `mill_laundromat`
11. `mill_garage`
12. `mill_pharmacy`
13. `mill_store`
14. `mill_works_shelter`
15. `mill_church`
16. `mill_frame_house`, `mill_glebe_duplex` and `mill_boarded_house` in one file, `sheet_mill_homes.md`. The boarded house is empty: say who left, when, and what the neighbours say about it.

Then the towns as wholes:

17. `staging/gemini/town_damhead.md`: one page. Who Damhead is for, what its people want, what they complain about, where they go in the evening, and five small things that happen there on an ordinary day without the player.
18. `staging/gemini/town_mill.md`: the same for the mill village.
19. `staging/gemini/jobs_that_do_not_exist.md`: read every file in `mods/base/talk/` and list each line that names a job or a place the data does not have (`mods/base/people/jobs.json`, the maps). For each: the file, the line, and whether to change the line or add the job.

20. **Downtime, the machine that made "Idle Process"** (walaby, 2026-12-14: "it should just be a computer inside of a steel housing about 5ft tall that also produces a light show when it plays music"). Claude Radio's song "Idle Process" is credited to Downtime, a computer that writes music in its spare cycles. Two files:
    - `design_downtime.md`: the Star Trek V answer (who built it, who keeps it running, why it is allowed to make music, in the city of 2030); where it stands in the world (there is no radio station building yet: propose one place and say why); what it looks like (a steel cabinet about 1.5 m tall, its panels, its vents, its lights); the light show, as data: which lights, their colours as hex values, and how they follow the music (beat, level, the bass and the treble apart); what a player can do with it (the What If rule); and what people nearby say about it (One Note Different).
    - `downtime.py`: its Blender script in the manner of `art/` (read two scripts there first), the lights as separate named parts so the game can drive them.

## The standing list (when the items above are done)

Go on without being asked, in this order, one building or one thing per file:

- **Stanehollow**: a sheet for the pub (the Plug and Feather), then each shop, the chapel, the farm.
- **The city's blocks**: a sheet for each block in `mods/base/blocks/` that has a door, the police station last (it is the fullest already).
- **The next buildings**: for each town, the one building it most lacks, argued from its `town_*.md`. A design sheet first (`design_<name>.md`: the Star Trek V answer, a plan with sizes in metres, the doors, the three usable things), then its Blender script in the manner of `art/`, as `staging/gemini/<name>.py`. One building at a time, the smallest first.
- **Vehicles with a siren and no role**: the ambulance and the fire engine. A page each on what they should do in the city when the player is not there.

At the end of each file write one line: what you would do next, so that whoever reads it knows where you are.
