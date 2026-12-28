# Ideas

*Kept by Claudia (`docs/org/plan.md`, sections 5 step 9 and 6). Each of walaby's ideas, in his words, with the time from
the clock and one answer at the weekly plan: **now** (serves the current milestone), **next**, **later** or **no**, with
the reason. An idea becomes a queue item only when it is answered "now". walaby, 2026-12-09: "new ideas should have to survive a crucible": to be answered "now", an idea must name the milestone line it serves, its cost, and a check that can fail; most will wait, and that is the point. The items held on 2026-12-09 move here from
`NOW.md` (step 9, not done yet).*

## Unanswered

- **2026-12-27 10:34 · Free on Steam, with a paid Supporter Pack (soundtrack, County Atlas, retro extras) · verdict open.** walaby (10:32): "well the thing is that I pretty much knew I was going to go to steam eventually, but the game was always going to be free.  so maybe the paid version includes a downloadable soundtrack?" and (10:34): "record it, because we may have the token budget this week to knock it out."
  - **Model.** Open City is free on Steam. A paid Supporter Pack is attached to it as DLC. Gameplay, vehicles and mods stay free for everyone, and the code stays MIT.
  - **What could be in it.** (1) Lossless FLAC or WAV masters of walaby's soundtrack, with alternate takes and liner notes, kept outside this repository. (2) A PS2-era "County Atlas & Visitor's Guide" as a PDF, from the drawings in `art/map/plan_*.svg` and the 2030 lore. (3) High-resolution wallpapers, printable postcards, and optional Win98-style title-screen themes and icons, for looks only.
  - **Checked on 2026-12-27, in Steam's own documentation.** The fee is $100 for each product, not refundable, and comes back once the product has made $1,000. A new game waits 21 days after the fee is paid (a French page says 30), and its Coming Soon page has to be up for at least two weeks. So it cannot be on Steam this week. The pack's contents could be. Steam handles soundtracks as a kind of app of their own, not as DLC; whether that means a second fee was not found.
  - **To settle before it is built.** Steam asks about anything players see or hear that was made with AI tools, and that covers this game's art, writing and sound. Some of the radio's songs were made with Suno from walaby's riffs (`mods/namelesswalaby/README.md`): whether each may be sold has to be checked, or the pack holds only walaby's own recordings.
  - **Status.** An idea, recorded only. It waits for walaby's "build", and the January 1 release comes first.

- **Open City development museum · later** (walaby, 2026-12-19). “lets save the museum idea for later.” Preserve the idea of a place to hear Claude Radio's original broadcasts and see how the game grew. A listening exhibit at the Fen Museum on Ditch Walk is one possibility. The venue remains open. Claude Radio came off the dial on 2026-12-23; its files are kept in `mods/base/radio/claude_radio/`. No build is queued.

- **2026-12-18 15:38 · The quarantine needs a gate.** walaby: "we need to redo the quarrantine because there should be a gate where military vehicles come and go but no civilian vehicles unless they are exiled". The perimeter today has a spike strip at each road's end, a treeline warning and sentinels (`mods/base/scripts/perimeter.gd`, `rules/perimeter.json`). Wanted: one gate in the perimeter where military vehicles come and go, and no civilian vehicle passes it unless it is carrying someone exiled. A change to the perimeter and the map (a new place), so it waits for walaby's yes; to answer with it: where the gate stands, what a player who drives up to it meets, and how an exile is carried out through it (item 521: exile is the sentence; the cause of what is outside is open).

- **2026-12-18 15:37 · A small Stewardship outpost at a corner of the perimeter, an easter egg.** walaby: "maybe on one corner we can have like a small planetary police outpost where like the infected keep trying to break thru the gate, but it would be small and not marked on the map so finding it would be like an easter egg". A small post of the planetary police (the Stewardship) at one corner of the region, where the infected have broken through the fence (walaby, 2026-12-18 15:38: "no not the gate, maybe like they broke the fence in one of the corners"); not on the big map, found only by going there. A new place, so it waits for walaby's yes, and the stage lock is his. To answer with it: which corner, what the player can do there (watch, help hold the broken fence, be turned away), and who the outpost's staff are on an ordinary day (Before You, After You). **Needs first** (walaby, 2026-12-18: "we dont have any models for infected either"): nobody outside the perimeter has a figure or a kind yet. `mods/base/npcs/` has the people, the police, the Stewardship's androids, enforcer, mech and the treeline sentinel, and nothing infected or feral (checked 2026-12-18). The infected are art first: Blender on the PC, or a job in Gemini's pack. What they look like waits on the open question of what changed outside (item 521). **2026-12-18 17:45, the corner is Stanehollow's** (walaby: "maybe the corner down by stanehollw is where the infected have broken thru and the planetary police are actively containing it"): the breach is south of Stanehollow, where Gemini placed its proposed gate (reply 15, three miles south, at the map's south edge), and the Stewardship is holding it, not just watching. **Outside, by day and by night** (walaby, the same message: "maybe if you're exiled in the day you can still wander but night time youre done for?"): an exile let out by day can wander the woods; after dark they are overrun from all sides. **Needs first**: ground beyond the edge to wander on. Today nothing past the perimeter is playable (the far forest, item 564, is models with no collider), and the game has no exile at all: it is setting only (Windows 339; no code in `core/` or `mods/` says "exile", checked 2026-12-18). **Kept for another use** (walaby: "wonder if we can retain it for something else"): reply 15's convoy lore, that the region still draws power and water from works beyond the perimeter and salvage comes back in under escort. Not placed yet. **The goal, whatever the means** (walaby, 2026-12-18 17:48: "well the point is they arent supposed to survive.  so however we do it thats the goal."): exile ends in death; by day and by night is one way to get there.

- **2026-12-10 16:03 · The perimeter, the ladder of seven, trials by machine and the prison** (it carries on the note below it). walaby, headed "Design Note: 2030 Perimeter, 1-7 Ladder, AI Trials & Prison (LOG ONLY - DO NOT BUILD YET)":

> **Context:** Future design notes for after the stabilization freeze and core RP jobs. Do not build or queue now.
>
> 1. **Hard Perimeter & Border Enforcement:**
>    - No idle border guards; triggers only near the map edge.
>    - Treeline / land border concept: getting past the treeline means getting devoured (keeps players inside the
>      world).
>    - Sea / air border concept: Planetary police intercept boats/aircraft (e.g., tractor beam from an air/space ship
>      pulling craft back inside the boundary).
>    - Toggleable via game rule for pure sandbox play.
> 2. **Wanted Ladder (1-7):**
>    - **1:** Local PD (nonviolent)
>    - **2:** Local PD (violent)
>    - **3:** Local SWAT
>    - **4:** County
>    - **5:** Federal / FBI
>    - **6:** Military
>    - **7:** Planetary (full containment lockdown)
> 3. **Level 7 Lockdown & Multi-Player Scoping:**
>    - Scoped to the wanted player's active area so distant players in other parts of the map keep their normal
>      scene.
>    - Civilian clear-out happens first to free physics/ENet budget, followed by Planetary units deploying in (out of
>      sight / tactical arrival) with near-unbeatable lethality-players can run and delay, not win a head-on fight.
> 4. **Instant AI Trials & Prison:**
>    - Hyper-surveilled 2030 setting where AI judges run immediate trials without requiring the defendant present,
>      routing busted players straight to prison.
>    - Prison site has a planned spot on the map, but building out the prison itself is deferred/empty for now.

  - What it settles of the points left open below: the thing past the treeline stays, and it devours; a boat or an aircraft is pulled back inside by the planetary police's ship, not turned or stopped; the ladder's seven rungs are named, so six is the military and seven follows it; the lockdown is the wanted player's surroundings only. Still open: what a car does at a shut gate beyond stopping, and what the bust itself looks like before the trial.
  - Against what is built and written: the ladder today has five rungs (one car; two cars; a van; armed officers in vans; soldiers in army trucks with androids among them, `mods/base/police/response.json`), so rungs 1 to 3 are near what is there and 4 to 7 are new forces. His ladder of 2026-12-07 had "state police" at four; this one says county. "FBI" is a real agency's name: in the game the federal force gets a name of its own, like everything else in the lore. Being caught today is a short arrest at arm's reach (`arrest_reach`, `arrest_time`); bail and breaking out are in the economy's design, which is iceboxed, and a trial with nobody present and no way out changes what that bail is for. A prison is already on the map's plan and in the lore, Wyrlstone State Prison, west of the city beside Megacorp's robot works: that is the planned spot, left empty as he says.
  - **2026-12-11 12:44, decided by walaby and queued** (items 479 to 481 in `NOW.md`, the stage lock lifted for them; Wyrlstone Prison is not queued):
    - Rung five's force is **SPI, Special Police and Investigations**: unmarked Borg 220s in `#0b0c0f` black, dark-suited agents with submachine guns. (He wrote "SUVs"; the Borg 220 is a pickup and no new model is made, so it is the pickup.)
    - Busts happen on rungs 1 to 6 only. At seven, the Planetary Directorate, there is no "or alive": no arrest check, the heat never cools, it ends only on death.
    - The trial needs no prison yet: witnessed crimes are counted a player through a wanted streak; on a bust a brief court terminal lists the charges, the arresting agency and an instant "GUILTY IN ABSENTIA" sentence, then the player is remanded to the police station.
    - The perimeter (`mods/base/rules/perimeter.json`, a rule that can be off, no cost until a player is within 120 m of the edge, no new models): roads have a closed barrier and a spike strip about 100 m in, and the strip cripples the vehicle's grip and raises heat two rungs, to at least three; off the road a warning at the treeline, then a lethal rush out of the trees; at sea and in the air a Planetary ship's beam (seen and heard) draws the craft 150 m back inside.
    - This settles what was open above: a car at a shut gate meets spikes; the bust is followed by the terminal.
  - View now: **now**, at his word, for the ladder, the trial and the perimeter; the prison **later**.

- **2026-12-10 15:54 · The 2030 perimeter, and Level 7 as android containment.** walaby, headed "Design Note: 2030 Perimeter & Level 7 Lockdown (LOG ONLY - DO NOT BUILD YET)":

> **Goal:** Turn the map boundary and Level 7 into a hard, unsurvivable 2030-era stop to a crime spree with zero idle
> CPU/network cost (Rule P6).
>
> 1. **Zero-Cost Hard Perimeter (`mods/base/rules/perimeter.json`):**
>    - No idle border guards or standing patrols. Enforcement triggers only when a player enters the perimeter strip
>      (~100 m from map edge).
>    - Roads end at closed/automated checkpoint gates; off-road, water, and air trigger an 8-10 s turnback warning
>      before forced turnback or Level 7 escalation if wanted.
>    - Toggleable via game rule for pure sandbox sessions.
> 2. **Level 7 - Two-Phase Android Containment (`mods/base/police/response.json`):**
>    - **Phase 1 - The Clear-Out (10-15 s before arrival):** Ambient civilian and traffic spawning in active blocks
>      drops to zero. Existing nearby pedestrians immediately bolt/shelter and despawn out of sight; shops shutter and
>      local transit halts. Frees physics/ENet budget before units spawn.
>    - **Phase 2 - Android Deployment (Teleport-In, No Pathfinding Bloat):** A tight, capped squad of android
>      containment units (e.g., 4-6 units) teleports in out of direct line-of-sight (40-60 m away / around corners),
>      repositioning by teleport if the player outruns them.
>    - **Unsurvivable by Design:** Near-perfect accuracy and high durability-players cannot win a firefight against
>      them, only run and break sight to delay the inevitable. Units give a brief, distinct lock-on cue (audio/visual)
>      on spotting so deaths feel earned, not glitched.
>    - **End State:** Level 7 does not decay on a short timer; it ends only on player death or bust.

  - What is there today: the map simply ends (a person past its edge has no ways to walk); the police ladder has five rungs, the top one soldiers in army trucks with android officers among them (`mods/base/police/response.json`); robots are a kind of person (Iteration 507). The seven-star ladder of 2026-12-07 (item 252) is designed and not built, so there is no sixth or seventh rung yet for this to be.
  - What it changes in the ideas above it: the entry of 13:10 the same day had the heaviest force standing a gate at the border and warning people off. This note has no standing guards at all: gates that are shut and work themselves, and a force that arrives only for somebody who is there. Whether the horde past the treeline stays is not said; it is asked when this is planned.
  - What a builder will want settled before its jobs are written (none of it decided here): what "forced turnback" does to a car, a boat and an aircraft (turned round, stopped, or put back inside); what rung six is, or whether seven follows five; who a guest's clear-out is for when two players are far apart (the squares round the wanted one only); what "bust" by a unit that cannot be beaten looks like; and that every number (the strip's width, the warning's seconds, the squad's size, its distance, the cue) is in the two files he names. The 2030 year (item 426) is what the lore hangs it on.
  - First view: **later**, by his word (log only): a feature, behind the stage lock (the reds, then the people's jobs).

- **2026-12-10 15:46 · Stanehollow: a company town beside the Old Hole, and a works shuttle in place of the Quarry Branch's two stations.** walaby, headed "LOG ONLY, DO NOT BUILD YET": "The two-station Quarry Branch layout (village station + Old Hole Halt) is scrapped. Do NOT spend tokens fixing `quarry_station` in the red sweep-retire the check with a DEVLOG line instead." And: "When outlying-town map work unfreezes after stabilization, the target layout is: 1. Downtown (existing cross/town center). 2. A mining-company residential facility built up along the side of the Old Hole (worker housing, company shops, family doctor/clinic). 3. A separate, dedicated rail car/shuttle running between the residential facility and the mine-not the city metro emptying into the pit."
  - What is there today: the town at its cross; the Old Hole east of it (the gate, the weighbridge, the crusher, the crane, the Leap); the quarry branch of the city's railway with two stations, the village's and Old Hole Halt, whose check `quarry_station` is red and is now retired (item 432).
  - What changes, when its turn comes: the branch's two stations go; the housing, the company's shops and a family doctor's go up along the side of the pit; a small rail car of the company's own runs between that and the workings. How the town is reached from the city without the branch (road only, or a station that stops short of the pit) is not said yet: asked when the work is planned.
  - Nothing is built or taken out now. The map is the PC's lane and held; the lore of Stanehollow (the Merrocks' quarry) would be carried on to say whose company it is.
  - First view: **later**, by his word: when the outlying towns' map work resumes after the reds and the people.

- **2026-12-10 15:04 · Damhead and the north-east are the wealthy part of the county; Oxgate is the farming community.** walaby, of Oxgate: "it was suposed to be a farming community over there"; of Damhead: it "was supposed to be the north east quadrant and be the wealthyh part of the county, like a beverly hills, or gangnam" (he named a third, smaller place of the same kind as well).
  - Oxgate already is that: the lore has it as the farmers' market town (a street wide enough to turn a herd in, the co-operative's silo, the sale yard, pick-ups outnumbering cars), and the map's district is `base:farm_town`. The farms round it are the open country's fields, which are thin today (held item 348, part 2).
  - Damhead is not that yet. The lore has it as an old hill village, then the dam builders' camp, then a resort (white boards, verandas, a promenade on Damhead Water); nothing says money. The town has a district file (`lake_town.json`) and no section on the map. Lakegate, the city's north-east, is written as 1950s tracts and an office park, also not rich.
  - What it would take, when its turn comes: the lore of Damhead and the north-east carried on from the resort to where the county's money lives (large houses in their own grounds on the hills over the water, gates, a club, a short street of dear shops), keeping what is written; then the place itself, a block at a time by his hand. Lore is the Mac's; the map is the PC's.
  - First view: **later**: a place, and no city or town work is queued before the people; the lore half is small and could go first if he asks.

- **2026-12-10 15:01 · Spawn in a different town, and work there after the people.** walaby: "also I want to start spawning in a diffetnt town so once youre done with npcs we can start working there.  ill let you pick where."
  - Claudia's pick: **Oxgate, the market town** (`base:farm_town`, south-west of the city). Why: it is the one town whose section passes every map check today (item 377, at 0.533), so he starts on sound ground; it is the smallest and plainest, one wide market street, a sale yard and paddocks, which suits detailing a block at a time; and a market street is a good place to watch people once their behaviour is worked on. Against the others: Stanehollow has more to play with (the quarry, the Leap, its stations) but carries a red (`quarry_station`); Tolvermill's houses are not on the map yet; Damhead has no section yet.
  - What it would take: a house or a room in Oxgate to begin in, the spawn moved there in data, and the checks that count from the spawn (the load check's 389 lines, the first-minutes checks) measured again. A kept world keeps where its player was.
  - First view: **next**, in his order: the list in hand, then the people, then the spawn moves and work starts in Oxgate. He details the blocks himself; the team frees a block from its generator when he picks it.

- **2026-12-10 13:51 · Scars belong on a person's medical history, not on the skin.** walaby: "dont think we need physical scars as much as we need them onmedical history.  lets eat whats on our plate first."
  - What is there: health by body part (Iteration 506) gives each wound a chance to scar; the scars are counted and shown nowhere.
  - What it would add (Claudia's reading): a record kept for each person of what has happened to their body: wounds by kind and part, scars, limbs lost, times downed. In data, so the player, the game's people and a mod can read it.
  - Drawing scars on the body is not planned unless he asks for it.
  - First view: **next**: it belongs with the work on people's behaviour, after the list in hand (items 420, 421, 422, 424). Nothing is queued for it now.

- **2026-12-10 13:10 · The map's far border: a guarded gate, and a horde past the treeline.** walaby: "what if we enforced the furthest border of the map with some whatever I called the level 7 law enforcement holding a gate, recommending nobody go beyond it because on the other side once you clear the treeline you just get wrecked by a zombie horde".
  - What is there: the map simply ends; the police ladder has five rungs, the top one soldiers in army trucks with android officers among them (`mods/base/police/response.json`); guards who stand a post (the police station's yard); a crowd of people with moods and breaks. His "level 7" is the **planetary police**, the seventh star of his seven-star ladder (DEVLOG, "walaby's direction", 2026-12-07 22:25; item 252, designed but not built, held in `docs/archive/now_2026-12-10.md`): they hold the gate, so the border waits on that ladder.
  - What it would add: a gate on the last road out with the heaviest force standing it and warning people off (they advise, they do not stop you); a treeline beyond; past it a horde that kills whoever goes on, which is the map's edge made into something you can test yourself against instead of an invisible wall. A horde is many cheap bodies, so it leans on the crowd and gore work already done.
  - Claudia's first view, for the weekly plan: **next**, after the first steps of people's health. It answers a real question (what is at the edge of the map) with a toy, and the guards and the horde are both people mechanics, which is where the work is going. Smallest first step: the gate and its guards with their warning, and beyond the treeline a plain death; the horde itself second.

- **2026-12-10 12:07 · Claude Construction, Megacorp's android building firm.** walaby: "lol we should have a construction company called Claude Construction, the android consturction wing of megacorp lol".
  - What is there: Megacorp as the city's big company, with its tower and its own metro line; Claude Radio, whose host is a robot voice; hoardings and billboards that carry the city's brands.
  - What it would add: a brand in data (name, colours, a logo made for it), android workers as a kind of person, and building sites where they work: hoardings, scaffolds, a site hut, vans in its colours. A joke with a use: a site is an honest thing to show where the map is still unfinished.
  - Claudia's first view, for the weekly plan: **next**. A new brand is outside the current milestone (it lists every new brand as out for now), so not before the reds and the speed work. Smallest first step: the brand file and one hoarding with its name on a plot that is empty today.

- **2026-12-09 20:02 · People's health: physical, mental and social, shaping who they are and what they do.** walaby: "lets que it for next week. I just wanted to start rolling out these [colony-sim] style systems that determine their personalities and behavior. the physical, mental, and social health stuff." (A real game named as the kind of system, left out here: ours is our own.)
  - What is there: traits (nerve, temper) set in data; moods made of small dated thoughts weighed by those traits, and a break when a mood falls past a person's line (item 318, `core/mood.gd`, `mods/base/people/moods.json`, `docs/people.md`); the "who" card (`core/person_card.gd`). That is the start of the mental part.
  - What it would add: **physical** (wounds that last past the fight, tiredness, hunger or illness, each slowing or changing them), **mental** (more traits, and moods that last longer than a scene), **social** (opinions of other people and of the player, friends, grudges, and who they go to when they break). Each as data a mod can change, worked out only near a player as moods are now.
  - Claudia's first view, for the weekly plan: **next**, asked by walaby for next week. Ada first: one short design for the three parts and how they feed the mood that is there, cheap enough for the city's crowd; then Bea items, one part at a time, physical first (bodies already come apart, so lasting wounds have the most to stand on).

- **2026-12-09 16:37 · Delivery gigs, a framework for missions.** walaby: "you know what we could do, we could do like delivery
  jobs like a ups or amazon gig. then maybe the modders could use that framework for missions idk." (Real companies
  named only as the kind of work: ours would be an original courier, as Omni Mart and Borg are original.)
  - What is there: `mods/base/economy/work.json` already holds work picked up at its place and paid from a till,
    "never handed out as missions" (the armoured van's round); `docs/economy.md` plans "a delivery for pay" (a crate
    from one shop to another, paid by the distance) and "work in a vehicle". A courier's day of parcels, by van or
    bike, drop after drop, is that form grown up.
  - Why it fits: a job, not a mission (walaby, 2026-12-09: missions are for modders). Made as a general kind of work
    (a pickup, a list of drops, a clock, pay), it is the means a mission maker needs: a goal set, watched for, and
    paid, from a mod's own data.
  - Claudia's first view, for the weekly plan: **next**, as the start of the economy milestone walaby wants before
    Steam; built as data a mod can extend, and checked by Ada's idea 3 (a mod's mission made on it, `core/` untouched).

- **2026-12-09 16:38 · Police work: simple raids.** walaby: "maybe we could have really simple police missions like swat raids".
  - Claudia's reading: police work as a kind of job, like the courier's (sign on, a target address, clear it, paid),
    not a scripted mission, so it keeps to "missions are for modders". It reuses the delivery framework (a place, a
    goal, pay) and the police and interiors already in the game.
  - First view: **later**, after the delivery gigs prove the framework; then it is a second kind of work on it.

- **2026-12-09 16:38 · The robot player's data for NPCs.** walaby: "we're about to use a script to make a bot player right, maybe
  it can also train on that data for npcs."
  - Claudia's reading: the robot player (Ada's idea 1, `docs/org/milestone.md`) is a script with rules, not a learner.
    Training a model on its runs would be costly, hard to check, and not moddable as data.
  - The better half of the idea: **build the robot as an NPC's brain driving the player's body**, so the same code
    makes people walk, drive and flee, and every fix to one is a fix to the other. Its logs (where it got stuck, where
    traffic jammed, where it fell) then tune the NPCs' routes and numbers, which stay in data files.
  - First view: **now, folded into the robot player** when it is built after M1's reds: one brain for both.

- **2026-12-09 17:17 · Family farms across Tolvermill's covered bridge, against the machines' farms by the works.** walaby,
  looking round the mill: "there really should be something on the other side of the covered bridge. maybe a farm was
  tehre back in the day and thats why the mill still stands. lots of land over there, could be a couple of family farms
  left competing against android agriculture that is going on around the factory".
  - It fits the lore already written (`mods/base/lore/city.md`): Tolvermill grew round a grist mill where farmers
    brought their grain; the mill stopped grinding in 1962 when the farms sent their grain to the big mills; Megacorp's
    works opened in 2004 on farmland north of the city, on the old road to Tolvermill. So the farms across the bridge are
    the ones that once fed the mill, and the machine-worked fields round the works are what is left of the rest.
  - The map and blocks are the PC's lane. It joins the held 348 part 2 (the open country's land, fields and walls).
  - 2026-12-09 17:19, more from walaby: "this spot directly on the other side should be like a fairground or something, then the mill town itself is like a tourist attraction. then a neighborhood nearby of the people who work there." So, from the bridge out: a fairground on the near ground across the bridge, the farms beyond it; Tolvermill as a place visitors come to (the lore already has Wendwater turning the mill's wheel for visitors); and a small neighbourhood of the people who work the fair, the mill and the farms.
  - First view: **later**: a place, so out of M1; a strong candidate for a country milestone after the Circle.
- **Dirt and damage shown by colour alone, on every vehicle** (walaby, 2026-12-11 09:14, to the PC's chat): "could dirt just be like brown on top and then damage could just cause whatever panel to go further greyscale until its broken? that might be cheaper and still communicate the same message to the player." Instead of crumpling, scratches or dent pictures.
  - What is built already (`core/vehicle.gd`): wear a part (`_wear`), a hit landing on the nearest part, three looks a part (clean, dented 1, dented 2), glass that cracks and goes, parts that come off, all shared with guests as `marks`. The cars have no painted textures (no UVs; the paint is one colour from the car's file), so a picture of a damaged door would not work, and none is needed.
  - The idea: in the cars' shader, dirt blends the paint towards a dusty brown, heaviest at the sills (one number a car, rising with distance, faster off the road; rain could wash it off); damage fades a panel's paint towards a fixed mid primer grey and takes its gloss away as its stage rises. Grey alone would not show on a black, white or silver car (his Borg 220 is gloss black), hence the fixed grey and the lost gloss.
  - Cost: a few lines of colour in a shader the cars already use; the stages are already sent, dirt is one more number a car. No pictures to make.
  - Separate and not yet asked for: damage a part that changes how the car drives (a burst tyre pulling, a dead radiator overheating).
  - First view: **later**: a new feature, behind the stage lock; walaby: "lets save it for when that limit resets". One small item on one car first, the look judged on the PC, then the rest come with the shader.
- **Fuel in the tank, deciding how a car blows up** (walaby, 2026-12-11 09:17, to the PC's chat): "what about a fuel system that maybe determines how car explosions react, is that too much?"; asked whether to keep it beside the dirt and damage note: "yes thank you".
  - What is built already (`core/vehicle.gd`): a car catches fire, bursts and burns out (`fire`, `_burst`), and a hit lands on a part.
  - The cheap piece: one number a vehicle, the fuel in its tank, its size in the car's file. The burst's size follows the fuel left (a full tanker a big one, a nearly empty hatchback mostly burns out); a hit on the tank starts a leak, so the blast shrinks the longer it leaks; traffic and parked cars start with a random amount. One number a car, sent when it changes much.
  - The dear piece, a second step of its own: fuel trails on the ground that can be lit and burn back to the tank (puddles, fire spreading, clearing up, what a guest sees).
  - His to decide: whether driving uses fuel. Claude's suggestion: a rule in the rules panel, off by default, so fuel matters only for explosions unless a player or a mission maker turns the rest on; if it is on, it needs somewhere to fill up (whether the map has a filling station was not checked).
  - With the note above and damage a part that changes how the car drives, three small pieces of one set, each one builder item.
  - First view: **later**: a new feature, behind the stage lock.
- **Boxy cars replaced, other than the Borg** (walaby, 2026-12-11 11:43, to the PC's chat, by name only: "log the boxy car replacements and Tolvermill boat festival in docs/org/ideas.md"). The cars that are still boxes get models of their own, as the Borg 220 did (`art/borg220.py`). Which cars, and in what order, is his to say. First view: **later**: new art, behind the stage lock; one car an item.
  - 2026-12-11 11:49, the detail, from walaby. The fault: the Borg 220 (`art/borg220.py`) has sculpted proportions, while the traffic's `base:sedan`, `base:van` and `base:pickup` are still slab-sided two-box figures.
  - The rule for every one: the physics envelope in `mods/base/vehicles/*.json` is kept exactly, so the drawn wheels stay on the physics wheels and the variants that share the figure (emergency, livery) do not break.
  - (a) the sedan (4.2 m by 1.8 m, wheel base 2.6, wheel radius 0.34, track 1.6; shared with the police car): slight swells at the wings, a nose and tail that taper seen from above, a sloped rear pillar, recessed pockets for the grille and lamps.
  - (b) the van (4.9 m by 1.9 m, wheel base 3.2, wheel radius 0.37, track 1.7; shared with the ambulance, the police van and the fire engine): a softly sloped cab nose, flared wheel arches, recessed lamps; the cargo sides stay flat for the Megacorp mark.
  - (c) the pickup (4.9 m by 1.9 m, wheel base 3.1, wheel radius 0.40, track 1.68; shared with the army truck): a single-cab mid-size work truck, clearly not the 5.9 m extended-cab Borg 220, with sculpted arches and a tapered bonnet.
  - Later, each its own item: a civilian estate car and a box lorry for the traffic.
  - Reference drawings are being made outside the repository (side, front and rear of each, low-poly): the builder models from them. The sizes above are as given and are checked against the vehicle files when an item is written.
  - One car an item, the sedan first; its look is judged on the PC before the next.
  - 2026-12-11 13:31: draft Blender scripts for these exist outside the repository, in the bridge folder (`to_claude/`): a pack with `art/sedan.py`, `art/van.py` and `art/pickup.py` restyled and new `hatchback` and `coupe` scripts with their data, and drafts of `art/box_truck.py` and `art/wagon.py`. Nobody here has read or run them. walaby: parked until items 480 and 481 and the reds are done; then a builder reads each one through before building from it (as item 459 does for the Borg 220), one car an item.
- **A boat festival at Tolvermill** (walaby, 2026-12-11 11:43, by name only, with the line above). Nothing more is written down yet; it joins the note above on the fairground, the farms and Tolvermill as a place visitors come to. First view: **later**: a place and an event, behind the stage lock.
  - 2026-12-11 11:49, the detail, from walaby: on the mill pond and the Wendwater's banks at Tolvermill; a boat show and festival that comes round every Thursday to Saturday, on the water and on the bank.
  - Buildings of the river trade along the bank: old homesteads put to new use, with covered boat slips, on brick and timber foundations of wharf shops.
  - Three boats to begin with, more as it matures: a passenger river ferry, a flat-bottomed aluminium skiff, a classic wooden runabout. (A ferry and a runabout have art in `art/data/` already; whether they are these is to be checked when it is queued.)
  - It is a place, an event on the calendar and vehicles: three kinds of work, so three or more items when its time comes, the map's part one section at a time.
- **Walaby's, one very large travel centre on the highway** (walaby, 2026-12-11 13:13, to the PC's chat: "I explicitly authorize using my handle/mascot name \"Walaby's\" in the public repo, plus logging a single massive \"Walaby's\" highway travel center destination").
  - One place, not a chain: a destination off the motorway. What its billboard promises (`mods/base/ads/walabys_tacos_wide.json`, in the game now): kangaroo meat tacos, 80 pumps, fireworks, jerky, open 24 hours, exit 204; its mascot a cartoon wallaby.
  - It would be the map's first filling station, which the fuel idea above wants if driving is ever to use fuel.
  - The name is his public handle and nothing else of him; the mascot is the game's own.
  - **Walaby's Kangaroo Ranch** (walaby, 2026-12-11 13:15): "rural high-fence paddock supplying the travel center via Walaby's box trucks. Ramming the fence releases a 50 km/h bounding herd onto county roads; startled bucks deliver ragdoll kick knockbacks to players and police, and poaching/rustling triggers County Sheriff heat."
    - What it needs that is not built: an animal as a kind of creature (there are none in the game yet), a fence that breaks, and the box lorry (a drawing of one is in `docs/art/concepts/`). The county force is rung four of the ladder (Iteration 631).
    - First view: **later**, with the travel centre: a place, a creature and a vehicle, so several items.
  - First view: **later**: a place, behind the stage lock; the map's lane, one block as a scene, in one section.

- **STATIC** (2026-12-12 03:38, walaby on the PC). "omg these trip hop tracks are so good, we might have to make them an actual band in the lore" and "why not just static".
  - **Band profile.** STATIC are a trip-hop duo from South Ditch. They recorded their debut, *Everything We Lost in the Signal*, in the room above a shuttered pawn shop. Word spread well beyond the neighbourhood. The duo are on indefinite hiatus, but Low Light 100.7 FM still plays their mix of trip-hop, downtempo and experimental electronica late at night.
  - **Art direction.** Set the name as distressed lowercase *static* on sleeves and posters. Use grainy monochrome photography, analogue TV interference, washed-out teal and touches of cigarette yellow.
  - **First scene to aim for.** At two in the morning a driver hears STATIC's *Pistachio Blues* on Low Light just as the headlights catch a faded billboard for *Everything We Lost in the Signal* in South Ditch. The record label paid for the board when the album came out. Nobody has bought the space since.
  - **Other possibilities.** Old gig posters near the pawn shop, a sleeve in a record shop, a fan wearing a tour shirt, a local mural or a studio the player can walk into. A presenter could speculate about why the duo stopped playing. Leave the reason open.
  - **Signature song.** *Pistachio Blues* is the planned title for STATIC's smash hit, currently listed on Low Light as *Longing for Pistachios*. See [STATIC's profile](../music/README.md#static) for the later recordings. Keep the real music credits intact.

## Answered "no"

- **2026-12-18 16:49 · People answering in their own words from a local model (Ollama) · no, out of scope.** Offered by Claude on the PC: an optional mod sending what the talk system knows of a person (name, job, mood, what they saw, what they remember of the player, the hour, the street's lore) to a model on the host's own machine and showing its one-sentence answer, the written lines as the fallback. walaby: "we would have to cap it and limit it so tight that it could operate only inside the game with game knowledge, and light enough to not compromise other systems.  this sounds a little too optimistic for our scope." Then, of a custom model of our own: "yeah maybe if it becomes necessary for another feature later on cuz it sounds like we dont need it". So: not needed now; it comes back only if another feature needs it, and not to be proposed for talk alone. (A custom model would be a fine-tune of someone else's open model, which clashes with the rule against downloaded assets: his to decide then.) (Ollama is installed on the Windows PC with no model downloaded; nothing was downloaded.)

- **2026-12-18 18:29 · Skills that grow by doing, later.** walaby: "lungs that grow by swimming design wise is indicative of other skills growing, we can put that on the backburner for now." Breath under water is already a number (`mods/base/movement/on_foot.json`, "breath": 45 s; `core/player.gd`); swimming could raise it toward a cap, and driving could improve handling the same way, once the steering itself is right (item 628). Whether a grown skill can be kept between sessions is not checked. **Not wanted** (the same message): gang wars and turf, "organized crime is unlikely to exist in this scenario".

- **2026-12-19 02:14 · Glass, charring, and people you can read.** walaby, on a Gemini review: glass that breaks on a building with no interior and still blocks the way in, and things that burn and keep a charred look "til the player left and came back"; and "the idea was to make npcs like in rimworld". The review found: `core/windows.gd` already breaks procedural windows that way but skips hand-built scenes' glass; `core/prop.gd` frees a destroyed prop instead of leaving a burnt one; the person card hides mood, thoughts and traits ("Nothing of their character", `mods/base/scripts/people.gd`, `card_for`; walaby's item 643 asked to see the rain on it). Each is a new feature: they wait for walaby's yes and the stage lock. The review itself was pasted, not filed.
