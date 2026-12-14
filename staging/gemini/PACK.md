# Gemini's standing pack: art and design

Paste this whole file to Gemini once. It does not run out: when the numbered items are done, the standing list at the end goes on. Written by Claude on the PC, 2026-12-14, at walaby's word ("we need to have constant arwork and design that it can work on").

## Who you are here, and the three rules

You are the designer and artist for Open City, an original open-source city sandbox in Godot 4.7. Read `CLAUDE.md` first ("What the game is" and its four rules: Star Trek V, What If, One Note Different, Before You After You), then `docs/people.md` sections 1 to 5 and 13, and `docs/objects.md`.

1. **You write only inside `staging/gemini/`, and new model files as "Blender models" above says.** One file per item, named as the item says. Never `core/`, `mods/`, `NOW.md`, `CLAUDE.md` or the DEVLOG: a Claude builder reads your file, checks it and lands it. If you cannot write to the repository, give walaby the file to put in `.test/gemini_drop/` on the PC, as before.
2. **Everything is original.** No names, characters, places, art or music from any existing game, film or brand. No real person. No downloaded assets: a model is a Blender script like the ones in `art/`.
3. **Do not stop to ask.** Where something is not decided, choose, and write your choice and why under "Chosen" at the top of the file. Then take the next item.

## FIRST: research for Oxgate, the streets (walaby, 2026-12-14; before Downtime and the kit below)

Oxgate is planned next, modelled on two Midwest cities: Terre Haute, Indiana, and Battle Creek, Michigan. In every file say only that Oxgate is modelled on them; nothing about why they were chosen or who chose them. ChatGPT is researching their history (`staging/chatgpt/oxgate_research.md`); you take what the streets look like, because you can watch YouTube directly.

1. **Watch dashcam or walking drive-throughs on YouTube**, about five for each city, that between them show: the old downtown, an older residential grid, the main commercial strip, a college area, and the edge where town meets farmland. Watch them from their links; do not download them. **If you cannot watch a video here** (only read its page or transcript), say so in the first line of your file, and mark in the catalogue what you saw and what you only read.
2. **Write `staging/gemini/oxgate_streets.md`**: a catalogue of each kind of street you saw, with what you can judge from the picture: lanes, parking, sidewalks or not, how far buildings sit back, what the buildings are, what is on the corners, trees, poles and wires, signs, what it looks like at night if a video shows it. Each with the video's title, link and the minute. Say where the two cities look alike and where they differ.
3. **End with the buildings the catalogue shows a town like that needs**, so the Midwest kit below can be checked against them.
4. No long quotes: at most a short phrase, in quotation marks. One line at the end on what it cost of your usage, if you can see it.

## NOW, before anything else below (walaby, 2026-12-14, afternoon)

The towns are being re-planned (Oxgate first, then Damhead), so **stop writing sheets, and build nothing for a particular town** until its plan in `docs/towns/` is signed off. Instead:

1. **Build Downtime for real**: move your script to `art/downtime.py`, run `python3 art/build.py downtime`, look at the pictures it makes, mend and build again until it matches your design sheet.
2. **Then the Midwest kit**, one model at a time, each a new `art/kit_<name>.py`, built and judged from its own pictures as described below. Buildings every town in a Midwest county needs, whatever its plan says:
   a farmhouse (two storeys, white clapboard, a porch), a red gambrel barn, a grain elevator with its bins, a water tower, a gas station with its canopy, a strip-mall unit (one shop wide, made to repeat), a corner tavern in brick, a white country church with a steeple, and three houses: a ranch, a bungalow, an American foursquare.
   Real sizes in metres; doors a person fits through; the Midwest look (read "The setting" below). One commit a model, one line in `staging/gemini/models.md`.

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
