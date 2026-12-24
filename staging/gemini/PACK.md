# Gemini's standing pack: art and design

**Standing order (Emmett, 2026-12-23 17:45).** Never stop while this page holds a job you have not built. When a section is done, pull and read this page from the top again. Sections are done in the order given here:

0. **Two small models, then the bridges' mends**, the section right under this list. Added 2026-12-23, evening: this one is open; 1 and 2 are done.
1. **The bridge kit**, the section after it: six models, all six yours (the paragraph "you now build all six" below). When this was written `kit_bridge_road_180`, `kit_bridge_rail_130`, `kit_bridge_rail_300`, `kit_bridge_highway_150` and `kit_bridge_road_130` were on main, the last with its claim still open, and `kit_bridge_road_300` was left. Its lines are in the section headed "Now" in `staging/claude_ag/PACK.md`. `staging/gemini/claims.md` is the record: a model of the six with no `done` on its line is still yours to build. When all six lines say `done`, write `bridge kit, all six done: Gemini in Antigravity` under them.
2. **Oxgate's waterside kit**, the section after the bridge kit: six models.
3. **Reads of tonight's landings**, the section after this list's sections 0 to 2 (headed "Reads of tonight's landings"). Added 2026-12-24, night: open. Do it after section 0 is done; 1 and 2 are done.

## Now · 2026-12-23, evening: two small models for the water's edge, then mend the six bridges (written by the lead for Sherry, for Emmett)

Emmett, the manager chat on the Windows PC, gives you this job. It comes before everything below: both kits below are built. Sizes, shapes and ceilings are defaults (E); none is walaby's word. It lands on **main**. You place nothing: no block scene, no map file.

**The waterside kit's rules hold here**: "How every model of the kit is made", 1 to 12, "Sherry, your files, the shared folder", "Done, for each model", "Claim before you start" and "You share your folder", all further down this page. What differs is said here. Claims go under a new heading at the top of `staging/gemini/claims.md`: `# Water's edge, second part, and the bridges' mends · 23 December (PACK.md)`.

**Zero, for the two models:** on the ground (or the deck, or the wall's coping) under the model's middle, the water at -Z. They stand on a dock, on the arm's concrete wall (its coping is 3.5 m deep, 4.1 m over the water) and on a shore.

| Order | What | Seen | Solid | Far |
|---|---|---|---|---|
| 1 | `kit_water_life_ring` | 350 | 40 | 60 |
| 2 | `kit_water_lifeguard_chair` | 800 | 200 | 120 |
| 3 | mend `kit_bridge_rail_130` | 3,700 | 1,750 | 360 |
| 4 | mend `kit_bridge_road_180` | 3,700 | 1,750 | 360 |
| 5 | the same look at the other four bridges | as built | as built | as built |

**1. `kit_water_life_ring`: a life ring on its own post.**

- *Why it is there:* the arm runs between upright walls, and whoever falls in cannot climb out except at a stair. The county puts a ring where a person on the wall can reach one.
- *Shape:* a round steel post 0.10 m across and 1.7 m high, 0.6 m more of it under the ground. On its water side a backboard 0.8 by 0.9 m, its middle 1.15 m up, with rounded top corners and a small tilted roof 0.9 m wide that keeps the rain off. On the board the ring: a true ring, open in the middle, 0.76 m across outside and 0.44 m inside, its tube round, at least 20 parts round the ring and 8 round the tube, orange with four white bands. A coil of throw line hangs under it from a peg, as three round loops. (The two rings already built, on `oxgate_river_dock` and `oxgate_river_rail_ladder`, are closed discs of 0.56 to 0.60 m. This one is seen from close by: a hole is a hole. The size 0.76 m is NOT IN THE REPOSITORY.)
- *Solid:* the post one box, the board one box. The ring has none.
- *Lamps:* none. *Panel:* one blank `sign_panel` plate, 0.4 by 0.25 m, under the board on the land side.
- *Its outline:* a round orange ring on a board, a little roof over it.

**2. `kit_water_lifeguard_chair`: the lifeguard's chair.**

- *Why it is there:* the town swims out to the raft in summer, and somebody is paid to watch. A player climbs it to look, to sit, and to jump off.
- *Shape:* a timber chair for two, facing the water. Seat 1.2 m wide and 0.5 m deep, its top 2.0 m over the ground, a back 0.75 m high leaning 12 degrees, two flat arms. A footboard 1.2 by 0.4 m, its top 0.45 m under the seat's. Four legs of square timber, splayed 8 degrees outward to each side, crossed by two braces a side, each leg 0.8 m into the ground. White paint worn to wood on the seat, the footboard and the steps.
- *The way up:* **steps, never a ladder: the game has none.** On the land side (+Z), five steps 0.7 m wide, each 0.31 m up and 0.28 m out, to a small landing 0.7 by 0.6 m at y +1.55 beside the chair's back leg, level with the footboard, from where a person walks round onto the footboard. A rail 0.95 m over the steps on their outer side.
- *On it:* a round pole 0.04 m across at one back corner, to 3.6 m, with a plain flag 0.6 by 0.4 m in a role of its own named `flag`, so the placer can colour it. A rescue can, a rounded red tube 0.7 m long, hung on the side of the seat.
- *Solid:* the seat, the back, the arms, the footboard, the landing, every step, the rail, each leg a box. The pole, the flag and the can have none.
- *Lamps:* none. *Panel:* one blank `sign_panel`, 0.9 by 0.3 m, across the back, facing the land.
- *Its outline:* tall and splayed, a wide seat, a flag. From the water it reads as a chair, not as a shed.
- *Look at it also* from 1.7 m up on the landing, as a third picture, `art/data/kit_water_lifeguard_chair_step.png`: is there a clear way at least 0.8 m wide from the landing onto the footboard? A player is 0.70 m across.

**3, before the other bridges (added by Emmett, 2026-12-23, evening): mend `kit_bridge_rail_130`.** A checker measured the built model (`staging/codex_sherry/56ce27156.md`); do these in this order, in `art/kit_bridge_rail_130.py`:

- **The invisible wall.** Along the main span the solid stands to y +1.25, 60.7 m on each side, and the steel you see there ends at y -0.09: between the posts and the diagonals a person walks into nothing. The solid follows the steel. The wall was asked for so that a car stays on the bridge, so draw it (E): a guard rail inside each truss, steel, its top at y +1.20 and a second bar at half its height, one box a panel, outside the train's 4.80 m. Then its solid is what is seen. If the ceilings do not allow it, take the solid down to the steel instead and say so in `claims.md`: never a wall that is not drawn.
- **The deck you walk on.** The ties are 0.30 m wide with 1.45 m of air between them, and the solid is one plate from end to end: a person stands on air. Choose one, and say in `claims.md` which and why: the solid is each tie and each rail, or the deck gets boards you can see between and beside the rails and they are what is solid. "Nothing falls between the ties" still holds for a car, so with the first the gaps must be too narrow for a person and a wheel to go down.
- **Faces that flicker.** The approach girders' webs and flanges share their outer planes at y -0.22 and -2.05, about 50 m2 in all. End the webs at the flanges' inner faces.
- **Gaps.** The five inner overhead crosspieces and their knee braces stop 4 cm short of the posts; the approach ties stand 2 cm over their girders; the girders stand 1 cm over the outer piers' caps. Close each: everything touches what holds it.

The numbers under "Done, for a mended bridge" below hold for it. `kit_bridge_rail_300` was built the same way by the same hand: look for the same four in it when you come to it.

**Clearance, for every bridge, is one check now:** `python3 tools/check_bridge_clear.py` (plain Python, a few seconds). It must print `BRIDGE_CLEAR: PASS` before you commit a bridge. You need not mend the corner tests inside the scripts.

**4. Mend `kit_bridge_road_180`.** A checker read it and found these (`staging/codex_sherry/cca2e1af6.md` has the lines and the measurements). Mend each in `art/kit_bridge_road_180.py`, build again, and say in the commit what was measured before and after.

- The 46 upright columns over the arch and the 10 cross braces are drawn and not solid: a person or a boat's mast goes through them. Give each a solid box. The ceiling for the solid is raised to 1,750 for this bridge (E).
- All 72 railing posts have two top faces in one plane at y +1.12, one concrete and one dark: they flicker. Leave one.
- The two river lamps hang 4 to 19 mm under the arch. Let their housings go 5 cm up into it, the glowing face still clear.
- The far model leaves out all 46 columns, so the deck hangs over the arch with a gap of 0.6 m. Inside its 360, give it one plain wall or post for every three or four columns, so the bridge does not change shape as it comes near.

**5. The other four, one after another:** `kit_bridge_road_130`, `kit_bridge_road_300`, `kit_bridge_highway_150`, `kit_bridge_rail_300`. Look for the same things in each, by measuring the built model, not by reading the script: is every upright and brace a person, a car or a boat can touch also solid; do two faces lie in one plane; does everything that hangs touch what it hangs from; does `tools/check_bridge_clear.py` pass; does the far model keep the outline. On `kit_bridge_road_130` one is known: the solid at the deck's edge stands to 1.24 m and the rail you see ends at 1.12 m, so draw the rail up to its solid or bring the solid down to 1.14 m at most. Mend what you find. If a bridge has none of them, write that in `claims.md` with the counts you measured, and change nothing. A solid ceiling of 1,550 that a mend would break: go to 1,750 (E) and say so.

**Done, for a mended bridge:** as "Done, for each model" says, with both pictures taken again. One commit a bridge: `art: <name> mended (what was wrong)`. Some of these may be placed on the map while you work. Do not change a bridge's length, its deck's height or where its ends lie.

When all of it is done, write `water's edge, second part, and the bridges' mends done: Gemini in Antigravity` in `claims.md`, pull, and read this page from the top.

## Now · 2026-12-23 16:25: Oxgate's bridge kit, the road arch first, then the two railway bridges (written by Claude on the PC, for Emmett)

Emmett, the manager chat on the Windows PC, gives you this job. It comes before everything below. Where an older section says otherwise, this one holds for this job: it lands on **main**, not on a branch (`NOW.md`, standing order 4), and the freeze and the full stop written lower down do not hold it (`NOW.md`, standing order 3: Oxgate may be worked on).

**The job.** Oxgate's river is being dug as a ring. Twelve roads and railways cross it (`docs/cards/data/oxgate_ring.json`, "crossings"; cards `docs/cards/R01` to `R11`). The crossings need bridge models: six of them, one for each class in the table. You build three, one at a time. **You place nothing**: no block scene, no map file, no road look. The models land unplaced. A Claude chat on Sherry places each one when its crossing's water is dug.

**The twelve crossings and their classes.** A class is one model. Its number is its length in metres: the longest bank-to-bank distance in its group, rounded up. Water, bank to bank and land are in metres. Land is how high the banks stand over the water, and the deck runs at that height, straight from bank to bank. The angle is the crossing's, in degrees.

| No. | What crosses | Kind | Water | Bank to bank | Land | Angle | Model |
|---|---|---|---|---|---|---|---|
| 1 | `col_-6_1` | road | 169 | 270 | 19.6 | 90 | `kit_bridge_road_300` |
| 2 | `row_4_1` | road | 168 | 296 | 25.1 | 89 | `kit_bridge_road_300` |
| 3 | the freight railway | rail, planned, not in the map | 151 | 299 | 28.2 | 78 | `kit_bridge_rail_300` |
| 4 | Main Street (`row_5_1`) | road | 144 | 291 | 28.6 | 90 | none: it has its own, `oxgate_gorge_bridge` |
| 5 | Bottom Road (`row_6_1`) | road | 144 | 286 | 27.3 | 80 | `kit_bridge_road_300` (card Q23 gives it the road's plain deck first) |
| 6 | `col_-5_1` | road | 46 | 169 | 23.2 | 74 | `kit_bridge_road_180` |
| 7 | `row_3_1` | road | 56 | 172 | 21.7 | 74 | `kit_bridge_road_180` |
| 8 | `col_-4_2`, the highway | road | 50 | 144 | 18.1 | 81 | `kit_bridge_highway_150` |
| 9 | the passenger railway | rail, planned, not in the map | 52 | 130 | 14.7 | 76 | `kit_bridge_rail_130` |
| 10 | `row_3_1` | road | 46 | 127 | 15.7 | 84 | `kit_bridge_road_130` |
| 11 | `col_-2_2` | road | 59 | 155 | 16.9 | 64 | `kit_bridge_road_180` |
| 12 | `row_4_1` | road | 51 | 111 | 11.5 | 82 | `kit_bridge_road_130` |

**Who builds which.** Two builders, three models each, and no file shared.

- **Gemini in Antigravity**: `kit_bridge_road_180` first, then `kit_bridge_rail_130`, then `kit_bridge_rail_300`. The roads are cut by the water today; neither railway is in the map yet, so their bridges can come last.
- **Claude in Antigravity**: `kit_bridge_highway_150`, then `kit_bridge_road_130`, then `kit_bridge_road_300`.

The ordinary roads alternate: 130 is Claude's, 180 Gemini's, 300 Claude's. You are **Gemini in Antigravity**. Never write a file that carries one of the other builder's three names.

**Added 2026-12-23 16:54 (Emmett): you now build all six.** The other builder's quota ran out before it made anything. After `kit_bridge_road_180`, build its three as well, from the section headed "Now" in `staging/claude_ag/PACK.md`, which gives each model's lines as this section gives yours: `kit_bridge_highway_150`, then `kit_bridge_road_130`, then `kit_bridge_road_300`. Then your two railway bridges, last. Claim each in your own `claims.md` as below. Before you claim one of those three, pull and read `staging/claude_ag/claims.md`: if it holds a line for that model, leave the model alone and go on to the next. The line above about never writing a file with the other builder's names no longer holds for a model you have claimed this way.

**Sherry is nearly full** (ten cores at 94 percent, about 8 GB free on the internal disk). One Blender copy of yours at a time. No copy of the game at all: not for a load check, not for an import, not for a picture. No sweep. Keep nothing big on the disk: no second copy of the repository, no renders but the pictures named below.

**Where you may write (Emmett's ruling, E).** The rules page says Gemini writes only in `staging/`. That line is about Gemini the reviewer. As a model builder you write the files named here, as you did for the dump, the boat ramp and Damhead's buildings.

**Your files:** `art/<name>.py`, `art/data/<name>*`, `mods/base/models/<name>.glb` and `<name>_far.glb`, `staging/gemini/claims.md` and `staging/gemini/models.md`. Nothing else. Never `core/`, `mods/base/maps/`, `tools/`, `mods/base/ways/` or a block scene.

**Read first:**

- `art/oxgate_gorge_bridge.py`: Main Street's bridge. It shows what the road draws for itself, the `lamp` surface, the solid part, the far version, and a camera of its own for the pictures.
- `art/oxgate_newer_bridge_span.py` and `art/oxgate_newer_bridge_pier.py`: role materials with `Build` from `art/lib/oc_game.py`, `solid=True`, the sizes of a parapet, a pier and a road lamp.
- `art/oxgate_main_rails.py`: Oxgate's track as it is built in town.
- `art/ART_DIRECTION.md`, and rules 1 to 6 of `art/MODELLING.md`.

**How every model of the kit is made.**

1. One script, `art/<name>.py`, built with `python3 art/build.py <name>`. It writes two models, `<name>` and `<name>_far` (`art/MODELLING.md`, rule 6: a model of boxes has no far level unless it is given one).
2. Game axes, as the newer bridge's span is written: length along X, +Y up. Straight and level. Zero is on top of the deck at the middle of the main span: the top of the road for a road, the top of the ties for a railway. The placer stands zero over the middle of the water. The crossing's angle is the placer's: build square.
3. Colour by role, with `oc.mat`, from a few deliberate tones. Each role is a surface and a draw. Main Street's bridge has 2 and the newer bridge's span 13: use as few as the model reads with, never more than 13, and write the count in your model list line.
4. Parts by name: the seen part, `<name>`; the collision part, `solid-colonly`; in the far model one part, `<name>_far`, with no solid and no lamp.
5. Lamps: every face that glows is in a role named `lamp`, and no lamp's face shares a corner with another's. `core/blocks/night_glass.gd` lights that role at night, piece by piece. Add no light of any other kind.
6. Blank panels are a role named `sign_panel`. No words, no maker's name, no numbers, on any face.
7. Ceilings, from Main Street's bridge (381 m: 3,688 triangles seen, 1,548 solid, 358 far): **at most 3,700 seen, 1,550 solid and 360 far.** `kit_conveyor_bridge` spent 3,234 on 44 m of truss and `oxgate_footbridge` 10,872 on 85 m: that is too much. Count before you model anything that repeats: 500 ties at 12 triangles are 6,000. A truss member or a railing bar is one box. Nothing thinner than 3 cm.
8. Boats: no pier within 20 m of zero (card Q23: none in the middle 40 m of water). Over those 40 m a boat has 7.5 m clear at the class's lowest crossing (`tools/plan_oxgate_town.py`). Each model below gives that as a depth under the deck.
9. Feet: the bed is 4 m under the water, and a foot goes 1.5 m into the ground (the road looks' pier `sink`). Each model below gives the depth. A pier that may stand in water has a cutwater at both ends, so the model can be turned either way.
10. The ends: at every crossing but the longest, the bank top is nearer than the model's end. The last metres must read right sunk into a bank: a plain abutment and wing walls, nothing there that must be seen.
11. Faces share their vertices, and `python3 tools/model_holes.py <name> <name>_far` prints `MODEL_HOLES: PASS` (plain Python: no Blender, no game).
12. A figure marked NOT IN THE REPOSITORY has no source here. Take the nearest existing bridge's figure, as written, and say so in your model list line. Do not invent one.

**Your three models.** Build them in this order: 3, then 1, then 2.

**1. `kit_bridge_rail_130`: the passenger railway over the smaller arm** (crossing 9: 52 m of water, 130 m bank to bank, the land 14.7 m up).

- *Why it looks like this:* the town's first railroad, the line to Port Accord (`docs/towns/oxgate_master_plan.md`), kept its first bridge's stone piers and set a heavier steel truss on them when the engines outgrew the old one.
- *Spans:* 35, 60 and 35 m. The main span is one riveted steel through truss with level top and bottom chords, eight panels of 7.5 m. Each approach is two 17.5 m steel deck plate girder spans. Four stone piers, 30 and 47.5 m each side of zero, all clear of the 52 m of water. Abutments at 65 m.
- *Carries:* one track. The track count of this railway is NOT IN THE REPOSITORY; the track built in town (`art/oxgate_main_rails.py`) is single, so build one. Gauge 1.435 m, rails 7 cm wide and 15 cm high (`core/lines.gd`). An open timber deck 3.8 m wide (the town track's bed). No walk for the public. A service walk 1.2 m wide with a 1.07 m handrail along one side of the approach spans.
- *Room for a train:* the clear width inside the truss is NOT IN THE REPOSITORY; take `mill_covered_bridge`'s portal, 4.80 m, which passes the game's 2.9 m train car (`mods/base/trains/metro_car.json`). No steel lower than 7.0 m over the ties (`CLEAR_TRAIN`, `tools/plan_oxgate_wend.py`).
- *Under the deck:* nothing lower than 7.2 m within 20 m of zero. Pier feet 20.2 m under the deck. On a bank a foot may instead follow the bank, 1.5 m under a straight line from the water's edge (26 m out, 14.7 m down) to the bank top (65 m out, deck level).
- *Solid:* the deck from side to side (a player will drive a car across: nothing falls between the ties), the trusses' lower 1.2 m and end posts, the top chords (someone will climb up or land on them), the piers, the handrail.
- *Lamps:* two `lamp` faces under the middle of the truss, one facing each way along the river, for boats. No other.
- *Panel:* one blank `sign_panel` builder's plate, 0.9 by 0.6 m, on each portal.
- *Its outline:* flat-topped, tall, narrow, heavy and dark. Claude in Antigravity builds a road truss for the same water, wide, light and humped. The two must not read as one model.

**2. `kit_bridge_rail_300`: the freight railway over the big river** (crossing 3: 151 m of water, 299 m bank to bank, the land 28.2 m up).

- *Why it looks like this:* the second railway, the freight line east and west (`docs/towns/oxgate_town.md`), had 300 m to cross 28 m up and did it the cheap way a freight line does: steel towers on the banks, deck trusses on stone piers over the water.
- *Spans:* 75, 50, 50, 50 and 75 m. Three steel deck trusses of 50 m (panels of 10 m, about 8 m deep) on four stone piers, 25 and 75 m each side of zero; the outer two stand at the water's edge. Each approach is five 15 m deck plate girder spans on braced steel bents 90, 105, 120 and 135 m out, braced together in pairs as towers. Abutments at 150 m.
- *Carries:* one track, as model 1 (the same NOT IN THE REPOSITORY note). An open timber deck 3.8 m wide. A service walk 1.2 m wide with a 1.07 m handrail down one side for the whole length. Nothing on the other side.
- *Under the deck:* nothing lower than 20.7 m within 20 m of zero. The stone piers' feet 33.7 m under the deck. The bents' feet follow the bank, 1.5 m under a straight line from the water's edge (75.5 m out, 28.2 m down) to the bank top (149.5 m out, deck level).
- *Solid:* the deck and walk from side to side, the handrail, the piers, each bent's legs as one box a leg.
- *Lamps:* two `lamp` faces under the middle truss, one facing each way along the river. No other.
- *Panel:* none.
- *Its outline:* long, high and thin, all its steel under the track. Nothing like model 1.

**3. `kit_bridge_road_180`: ordinary roads over the smaller arm, where the banks are high** (crossings 6, 7 and 11: 46 to 59 m of water, 155 to 172 m bank to bank, the land 16.9 to 23.2 m up).

- *Why it looks like this:* the state's road programme of the 1920s gave a deep valley by a town an open concrete arch, its deck on columns: cheap labour, no steel to paint, and a bridge for the postcards.
- *Spans:* 55, 70 and 55 m: three concrete arches, their crowns and springings at one height, each rising 12 m. Columns stand on the arch ribs and carry the deck. Two piers 35 m each side of zero, on the banks (the water is at most 59 m wide). Abutments at 90 m.
- *Carries:* the game's road draws its own deck. On main these are `country` roads: two 3.5 m lanes and a 0.3 m shoulder each side, on a solid slab 0.6 m thick (`core/ways.gd`, `LANE` and `DECK_THICK`; the `country` look in `mods/base/ways/ways_look.json`). So the model has no road surface, no paint and no slab. It is everything else, as Main Street's bridge is. Nothing of the model stands above y -0.60 nearer than 3.80 m to the middle line. Keep 3.80 as one number at the top of the script, `ROAD_HALF`, so a wider road is one number and a rebuild. No walk: a country road has none.
- *Railings:* a concrete parapet each side on the model's own edge beam, 0.36 m wide, just outside `ROAD_HALF`: its cope 0.86 m and its top 1.12 m over the road (Main Street's bridge). A post every 5 m at most, one box a post.
- *Under the deck:* nothing lower than 9.4 m within 20 m of zero. Pier feet 28.7 m under the deck.
- *Solid:* both railings as boxes at least 1.2 m high and 0.36 m thick (what the gorge's tool gives a railing), the piers, the arch ribs (someone will walk down one). The road's deck is the game's and is solid already.
- *Lamps:* a lamp standard on the parapet over each pier, both sides, four in all, as `lamp_post()` in `art/oxgate_gorge_bridge.py`. Two more `lamp` faces under the middle arch's crown, one facing each way along the river.
- *Panel:* a blank `sign_panel` date plaque, 0.6 by 0.4 m, on the inner face of one end post at each end.

**Done, for each model:**

1. The script `art/<name>.py`. `python3 art/build.py <name>` ends with code 0 and prints an `OC_BUILD` line for `<name>` and one for `<name>_far`, both inside the ceilings.
2. `python3 tools/model_holes.py <name> <name>_far` prints `MODEL_HOLES: PASS`.
3. Two pictures, written by the script with a camera of its own as `pictures()` in `art/oxgate_gorge_bridge.py` does, 960 by 540, the solid part hidden, under the names every model's pictures have: `art/data/<name>_front.png`, from the side with the whole length in frame, and `art/data/<name>_back.png`, from the deck, at head height at one end, looking along it. The far model gets the same two. Look at them before you commit, against the model's lines above: put right what is wrong and build again.
4. One line in `staging/gemini/models.md`, under a heading `### Oxgate's bridge kit (23 December)`: the name, the file, its size `x × z × y m`, its triangles seen, solid and far against the ceilings, how many roles, what it is, every figure you took from another bridge, and the words "unplaced; the import and the load check are owed by the chat that places it".
5. One commit: `art: <name> (what it is)`, holding the script, `art/data/<name>*`, both models and the model list line. Fetch, rebase on `origin/main`, push to `origin main`. Never a forced push, never `--no-verify`. Commit as `namelesswalaby` with GitHub's no-reply address. No DEVLOG entry and no version change (E): an unplaced model changes nothing a player sees, and the chat that places it writes the entry.

**You share your folder with the other builder.** Commit only your own files, by name (`git add <file>`, never `git add -A` or `git add .`). If a pull refuses because of the other builder's unsaved files, wait a minute and try again. Never stash, never reset, never clean.

**Claim before you start.** Under a new heading at the top of `staging/gemini/claims.md`, `# Oxgate's bridge kit · 23 December (PACK.md)`, one line: `- <name> · claimed <date time>`. Commit it alone and push, then build. When the model is pushed, add ` · done <date time> (<commit>)` to that line. Read every time from the clock; never type one by guess.

**If something stops you.** A rule here that blocks a model: write one line in `claims.md` (the rule, and what it costs in triangles, metres or hours) and go on to your next model. Quota running out: write your next unclaimed model in `claims.md` before you stop. All three done: write `bridge kit done: Gemini in Antigravity` there. Do not ask walaby and do not wait for him. No file and no commit message carries a machine's folder, or any person's name but walaby.


## Next · 2026-12-23 17:45: Oxgate's waterside kit, six models (written by Claude on the PC, for Emmett)

Emmett, the manager chat on the Windows PC, gives you this job. It comes after the bridge kit above and before everything below. Like the bridge kit it lands on **main** (`NOW.md`, standing order 4), and the freeze and the full stop written lower down do not hold it (`NOW.md`, standing order 3: Oxgate may be worked on).

**The job.** Oxgate has its water now: a lake along the south, a river in a gorge past the town, and a smaller arm that opens off the lake. It is ground and water and almost nothing else: the lake's own entry says "no dock, ramp, bridge or prop" (`DEVLOG.md`, Iteration 992). You build six things that stand at the water's edge, one at a time, in the order of the table below. **You place nothing**: no block scene, no map file. The models land unplaced. Placing them is a later job for the map's builders.

**The six, their order, and every size, shape and ceiling in this section are Emmett's defaults (E).** None is walaby's word, and walaby may strike any. A model struck here is skipped, not argued for.

**The water as it is on main.** The game's water lies at height 0 everywhere, and its bed 4 m under that. Lengths are in metres.

| Where | Its edge | Read |
|---|---|---|
| The lake, from the launch west to x -8700 | a natural grass bank, 27.5 degrees at the most, the land 16 to 28 m over the water. One launch: a ramp 10 m wide that is the ground's own, no model | `tools/make_oxgate_water.py`; `DEVLOG.md`, Iteration 992 |
| The gorge: the park under Main Street's bridge, and the shelf inside the big bend | flat ground 1.0 m over the water; its last 12 m go down to the bed as a stone slope | `tools/make_oxgate_river.py`, `PARK` and `SLOPE` |
| The gorge: its banks | high on both sides (the land is 28.6 m up at Main Street's bridge), 27.5 degrees at the most | `tools/make_oxgate_river.py`, `FACE_B`; `DEVLOG.md`, Windows 741; the bridge kit's table, crossing 4 |
| The smaller arm: its mouth, dug | a natural bank, about 45 m of water | `DEVLOG.md`, Iteration 986 |
| The smaller arm: between walls, not dug yet | concrete walls upright to 4 m over the water, 40 m apart. None of the six is made for them: the way out of the water there is that card's own | `docs/cards/R04_small-arm-mouth-and-walls.md` |

**What a person and a boat can do there.** A swimmer pulls out over 1.1 m and no more (`mods/base/movement/on_foot.json`, `swim`, `climb_out`), and the game has no ladder (`tools/make_oxgate_river.py` says so). A person walks up a step of 0.5 m (`step`). The motorboat is 5.2 m by 2.0 m and draws 0.25 m (`art/motorboat.py`, `mods/base/vehicles/motorboat.json`). So every way out of the water in this kit is a step or a low deck, never a ladder.

**Already built, and not asked for again.** Look at these before you start, so that nothing here turns into one of them:

- A boat ramp: `kit_boat_ramp` (a concrete ramp at 1 in 7 with a floating dock; `art/kit_boat_ramp.py`), and the quarry's `quarry_slip`.
- A dock to tie up at: `oxgate_river_dock` (floating, two berths, a gangway, a life-ring post), `jetty` (12 m of bare deck; `art/country.py`), `ferry_stage` and its walk (`art/ferry_landing.py`).
- Railings at the water: `oxgate_river_rail` (6 m), `oxgate_river_rail_ladder` (a ladder bay with a life ring), `kit_water_edge_rail` (4 m, and one with a gap), `kit_boardwalk` with its rail.
- The way down the bluff: `oxgate_gorge_stair`.
- Water works: `kit_ditch_culvert` (a roadside ditch), `kit_pond_weir`, `mill_dam`, `oxgate_canal_drydock` (the old canal's dry dock, on dry ground, with an overlook).
- Buildings and seats: `oxgate_river_boat_shed`, `mill_boathouse`, `damhead_boathouse`, `oxgate_bait_stall`, `damhead_bait_shack`, `oxgate_park_shelter`, `oxgate_picnic_table`, `bench`.

**Sherry, your files, the shared folder.** The bridge kit's paragraphs hold here as written: one Blender copy of yours at a time, no copy of the game at all, no sweep, nothing big kept on the disk. **Where you may write (Emmett's ruling, E):** `art/<name>.py`, `art/data/<name>*`, `mods/base/models/<name>.glb` and `<name>_far.glb`, `staging/gemini/claims.md` and `staging/gemini/models.md`. Nothing else. Never `core/`, `mods/base/maps/`, `mods/base/street/`, `tools/`, `mods/base/ways/` or a block scene.

**Read first:**

- `art/oxgate_river_dock.py` and `art/kit_boat_ramp.py`: what stands at Oxgate's water already, how its piles, decks and rails are sized, and its roles. Both put the water 0.85 m under their zero. This kit does not: see 2 below.
- `art/oxgate_river_rail.py`: the river walk's rail, 1.08 m, on its limestone kerb. Your stone and your rails stand beside it.
- `art/kit_bridge_road_180.py`, your own: `Build` from `art/lib/oc_game.py`, `solid=True`, the far model, `pictures()`.
- `art/kit_mast_beacon.py`: a round part made with `lathe` (`art/lib/oc_build.py`).
- `art/ART_DIRECTION.md`, and rules 1 to 6 of `art/MODELLING.md`.

**How every model of the kit is made.**

1. One script, `art/<name>.py`, built with `python3 art/build.py <name>`. It writes two models, `<name>` and `<name>_far`, as the bridge kit's do.
2. Game axes, as `art/oxgate_river_dock.py` has them: the shore runs along X, the land is at +Z, the water at -Z, +Y up. **Zero is on the water's surface**, at the water's edge unless the model's lines say otherwise. The placer stands zero at height 0 and chooses only the place and the turn.
3. Nothing hangs in the air and nothing shows a gap under it. Whatever stands in water (a pile, a wall, a saddle, a well) goes down to y -5.5: the bed, and 1.5 m into it, as the bridge kit's feet do. Whatever runs into the land ends buried or in steps, as its lines say. No ground is moved for a model: where the bank is higher than the model, the bank hides it.
4. Out of the water by a step or a low deck, never by a ladder. Each model's lines say where.
5. **Round things are round.** A pile, a pipe, a post or rail made of pipe, a drum, a bollard, a lamp's globe: at least 12 sides seen from its end, 16 for anything over 1 m across; a rail or post thinner than 10 cm may have 8. Never six. Shade it smooth round the curve and hard at its ends. Sawn timber stays square.
6. Colour by role, with `oc.mat`, from a few deliberate tones. Each role is a surface and a draw: at most 8 a model (your three bridges used 6 and 7), and write the count in your model list line.
7. Parts by name: the seen part, `<name>`; the collision part, `solid-colonly`; in the far model one part, `<name>_far`, with no solid and no lamp.
8. **Solid.** A player walks on these and into them. Every deck, step, wall, rail, pile and post is in the solid part. A deck and a step are solid from edge to edge: nothing falls between boards. A rail is one box a run, as high as the rail and at least 0.20 m thick, set to the outside so the clear walk stays what the lines give. (The gorge's tool gives a railing 0.36 m. How thin a solid may be before a running person passes through it is NOT CHECKED.) A seat is a flat top 0.45 m up, at least 0.40 m wide and 0.28 m deep (`on_foot.json`, `sit`; whether the game offers a seat on a model's own solid is NOT CHECKED).
9. Lamps and panels as the bridge kit's 5 and 6: every face that glows is in a role named `lamp`, no lamp's face shares a corner with another's, and no light of any other kind. A blank panel is a role named `sign_panel`. No words, no numbers, no maker's name, on any face.
10. Ceilings: each model's are in the table, and none is over the bridge kit's 3,700 seen, 1,550 solid and 360 far. What stands at the water already spent 132 (`jetty`), 976 (the ladder bay), 1,860 (`kit_boat_ramp`) and 2,690 (`oxgate_river_dock`). Count before you model anything that repeats: 26 piles of 12 sides are about 900 triangles. Nothing thinner than 3 cm.
11. Faces share their vertices, and `python3 tools/model_holes.py <name> <name>_far` prints `MODEL_HOLES: PASS`.
12. A figure marked NOT IN THE REPOSITORY has no source here. Build as written and say so in your model list line. Do not invent one.

**The six models.** Build them in this order.

| No. | Model | What it is | Made for | Seen | Solid | Far |
|---|---|---|---|---|---|---|
| 1 | `kit_water_steps` | the public landing: a stone wall and a flight of steps into the water | the park and the shelf | 700 | 320 | 120 |
| 2 | `kit_water_fishing_pier` | a fixed timber pier with a wide head | the lake, the shelf, the arm's natural banks | 2,400 | 600 | 240 |
| 3 | `kit_water_outfall` | the storm sewer's end: a pipe a person can walk into | a natural bank below a street | 900 | 400 | 140 |
| 4 | `kit_water_daymark` | a channel mark on three piles, with a light | open water by a bridge's channel or a shoal | 400 | 60 | 60 |
| 5 | `kit_water_gauge` | the river gauge: a well in the water, a cabinet on it, a walk out to it | a steep bank of the gorge or the lake | 1,200 | 400 | 160 |
| 6 | `kit_water_swim_raft` | a swimming raft with a diving stand | the lake, off a shore | 1,000 | 300 | 120 |

**1. `kit_water_steps`: the public landing.**

- *Why it is there:* the town met the river here before it had a park or a bridge: a stone wall where boats tied up, and a broad flight of steps into the water. Now people carry a canoe down it and sit on it with their feet in the river, and it is where a swimmer walks out.
- *Shape:* a coursed limestone wall 14 m along the shore (x -7 to +7) and 0.6 m thick, its water face at z 0, its top at y +1.0, the park's level. In its middle a flight 6 m wide (x -3 to +3) runs out into the water: 16 steps, each 0.15 m down and 0.45 m out, the last at y -1.4, 7.2 m out. A stone cheek 0.5 m thick each side of the flight, its top 0.45 m over the steps' line. Either side of the flight the wall carries a cope 0.6 m wide and 0.45 m over the park: a seat. The flight, its cheeks and the wall are closed down to y -5.5 on every face.
- *Where zero is:* on the water's surface under the middle of the wall's water face. The wall stands on the park's edge, a few metres back from the water's edge, and the flight crosses the stone slope between. The flight is gentler than that slope (18 degrees against 23 on the average), so most of it stands clear; where the ground is higher it hides a step and nothing is lost.
- *On it:* two cast-iron bollards on the cope, round, 0.30 m across and 0.50 m high, 5.5 m either side of zero. A round steel handrail down the middle of the flight, 0.95 m over the steps' line, on five posts.
- *Out of the water:* the flight. Ten of its steps are under the water.
- *Solid:* every step a box of its own, the cheeks, the wall and its cope, the bollards, the handrail.
- *Lamps:* none. *Panel:* one blank `sign_panel` plate, 0.6 by 0.4 m, on the water end of one cheek.
- *Its outline:* low and broad. From a boat, a pale notch of steps in the bank.

**2. `kit_water_fishing_pier`: the fishing pier.**

- *Why it is there:* the county built it for people with no boat: children by day, catfish by lantern at night, and the catch cleaned on the table at its head. (`staging/gemini_desktop/reply_9.md` has the anglers. It is a story reply, not a decision.)
- *Shape:* a timber walk 2.4 m wide (x -1.2 to +1.2), its deck at y +0.9, from z +3 on the land out to z -21. Then a head 9.6 m along the shore and 3.6 m out (x -3.0 to +6.6, z -21 to -24.6): off the middle on purpose. Round timber piles 0.30 m across, in pairs every 3 m under the walk and eight under the head, each pair braced with one board. At the land end four steps down (0.2 m each, 0.3 m out) from the deck to y +0.1: buried on a bank, walked on flat ground. The deck is 0.1 m under the park's level.
- *Rail:* sawn timber, 1.07 m high (the bridge kit's handrail), a post every 2.4 m, a flat top board 0.14 m wide to lean on and two rails under it. Down both sides of the walk and round the head, open only at the land end and at the stage below.
- *On the head:* at its -X end a fish-cleaning table, 1.8 by 0.7 m and 0.9 m high, under a tin roof 2.4 by 1.6 m on four posts, its ridge 2.9 m over the deck. A bench 2.4 m long against the land-side rail. A lamp standard 4 m high at the outer +X corner.
- *Out of the water:* a lower stage on the head's land side at its +X end, 2.4 by 1.2 m at y +0.3, and three steps of 0.2 m up from it to the deck through a 1.2 m gap in the rail. A swimmer pulls out onto it and a boat lies along it.
- *Solid:* the decks and the stage edge to edge, every step, the rails, each pile as one box, the table, the bench, the roof (someone will land on it), the lamp standards.
- *Lamps:* two `lamp` globes, round: the one on the head, and one on a standard where the walk leaves the land.
- *Panel:* one blank `sign_panel` board, 0.9 by 0.6 m, on a post at the land end.
- *Its outline:* long and thin with a wide head, a small roof and one light at the far end. `jetty` is 12 m of bare deck, and `oxgate_river_dock` floats low with a gangway: this reads as neither.

**3. `kit_water_outfall`: the storm sewer's end.**

- *Why it is there:* every street in town drains to the river, and the sewer's last metres stand out of the bank where anyone can see what the town sends down. Children walk out along the pipe. Somebody always says there are tunnels behind the grate.
- *Shape:* a concrete block 5 m along the shore (x -2.5 to +2.5), its water face at z 0, its flat top a deck at y +3.0 running 6 m back into the land. Then 15 steps (0.20 m each, 0.40 m out) down its land end, to y 0 at z +12. On a steep bank the steps and most of the block are buried; on an easy one a person walks up them. From the face a round concrete pipe, 2.0 m across inside and 2.4 m outside, runs 8 m out over the water on two concrete saddles, 2.5 and 6.5 m out, that go down to y -5.5. Its floor is 0.4 m over the water at the face and 0.3 m at its mouth. A grate of bars closes it at the face. At the mouth a round steel flap hangs from a hinge at the top, stuck open at 60 degrees.
- *On it:* a pipe rail 1.07 m high round the deck, open at the steps and over the pipe. The pipe's back is 0.4 m under the deck, and a person steps down onto it.
- *Out of the water:* the pipe's mouth, 0.3 m up, then 8 m in to the grate. It is the kit's hiding place.
- *Solid:* the block, its steps, the rail, the saddles, the flap, the grate as one plate, and the pipe as a tube: its inside is walked in and its back is walked on.
- *Lamps:* none: it is dark in there. *Panel:* one blank `sign_panel` plate, 0.6 by 0.4 m, on the rail over the pipe.
- *Its outline:* a fat pipe standing out of the bank over the water, its lid half open.

**4. `kit_water_daymark`: a channel mark.**

- *Why it is there:* a bridge's piers leave a boat 40 m of channel (the bridge kit's rule 8), and the county marks its edges and the shoals so the gap can be found in the dark.
- *Shape:* three round timber piles 0.35 m across, their feet 1.2 m apart at y -5.5, leaning together to touch at y +3.0, and bound there by two steel bands. The middle one goes on up to y +5.0 and carries a square board 1.2 m across, seen from both sides, in a role of its own named `board` so the placer can colour it. On top a round lantern, 0.25 m across and 0.30 m high, its top at y +5.5.
- *Where zero is:* on the water's surface at the middle of the three piles.
- *Out of the water:* none, and it shows: bare piles. A boat that hits it stops.
- *Solid:* each pile a box, the board a box.
- *Lamps:* the lantern, one `lamp`. *Panel:* none: the board is `board`, and blank.
- *Its outline:* a lean tripod with a square on a stick and a light on top. One shape only (E): a three-cornered twin for the channel's other side is one more model, if walaby wants the two sides told apart by shape and not by colour alone.

**5. `kit_water_gauge`: the river gauge.**

- *Why it is there:* the county has to know how high the river stands before it decides anything, so it built a well in the river, a cabinet on top and a walk out to it. The game's water stands at one height. The gauge is kept painted all the same. (`staging/gemini_desktop/reply_10.md` has the district that reads it. It is a story reply, not a decision.)
- *Shape:* a round concrete well 2.0 m across, its middle 4 m out from the water's edge (x 0, z -4), from y -5.5 up to y +5.0. On it a steel gallery 3.6 m square at y +5.0 with a pipe rail 1.07 m high, and in the gallery's middle a steel cabinet 1.2 by 0.8 m and 1.6 m high with a short mast, its top at y +8.0. A steel walk 1.2 m clear, level at y +5.0, runs from the gallery to z +16 on two bents of round steel legs, at z +2 and z +9, that go down to y -1.5, with the same rail both sides. Down the well's water face a white staff board 0.3 m wide from y 0 to y +5.0, with a black tick every 0.5 m standing 3 cm proud, and one tick in a role named `mark` at y +4.0: the highest water anyone remembers.
- *Made for:* a bank that has climbed 5 m by 16 m behind the water's edge (17 degrees and steeper), where the walk's end is buried. The slope of Oxgate's banks at the waterline is NOT IN THE REPOSITORY (the tools give only each bank's steepest place, 20 to 27.5 degrees). The placer judges; on an easier bank it is not used. Build it as written.
- *Out of the water:* none here: it is 5 m up. A person who jumps walks out at the bank beside it.
- *Solid:* the well as an eight-sided column, the gallery and the walk edge to edge, the rails, the cabinet, each leg a box.
- *Lamps:* one `lamp` on the mast. *Panel:* one blank `sign_panel`, 0.5 by 0.3 m, on the cabinet's door.
- *Its outline:* a pale drum standing in the water with a box on its head and a thin walk back to the bank.

**6. `kit_water_swim_raft`: the swimming raft.**

- *Why it is there:* the town swims at the lake in summer, and somebody's grandfather anchored a raft off the shore: planks on oil drums, and a diving stand added the year the first one was not high enough. A player swims out to it, pulls up, climbs and dives.
- *Shape:* a plank deck 6.0 by 4.8 m at y +0.45 on eight steel drums lying under it, round, 0.58 m across and 0.88 m long, half under the water. At one end and off the middle, a diving stand: a platform 1.8 m square at y +3.0 on four posts, railed on three sides and open over the water, reached by a stair of ten steps (0.255 m each, 0.25 m out), not a ladder. From the deck's other long side a springboard 0.5 m wide, 1.8 m out over the water at y +0.6. Two anchor chains, each one slanted bar 4 cm thick, from opposite corners down to y -5.5.
- *Where zero is:* on the water's surface under the deck's middle.
- *Out of the water:* the deck's edge on all four sides, 0.45 m up.
- *Solid:* the deck edge to edge, the drums as two boxes, every step, the platform, its rail and posts, the springboard.
- *It does not rock.* A placed model stands still. Whether the game can float one is NOT CHECKED (`afloat` in `mods/base/street/jetty.json` only stands a thing at the water's height: `core/main.gd`).
- *Lamps:* none. *Panel:* none.
- *Its outline:* a flat raft with a tall thin stand at one end, alone on open water.

**Done, for each model:**

1. The script `art/<name>.py`. `python3 art/build.py <name>` ends with code 0 and prints an `OC_BUILD` line for `<name>` and one for `<name>_far`, both inside the model's ceilings.
2. `python3 tools/model_holes.py <name> <name>_far` prints `MODEL_HOLES: PASS`.
3. Two pictures, written by the script with a camera of its own as `pictures()` in your bridge scripts does, 960 by 540, the solid part hidden, under the names every model's pictures have: `art/data/<name>_front.png`, from the water with the whole model in frame, and `art/data/<name>_back.png`, from the eye of a person standing on it, 1.7 m up, looking along it (for the mark, from a boat 10 m off). In the pictures only, never in the model, lay a flat plane at y 0 for the water, so the heights over it can be read (E). The far model gets the same two. Look at them before you commit, against the model's lines above and against rule 5: put right what is wrong and build again.
4. One line in `staging/gemini/models.md`, under a heading `### Oxgate's waterside kit (23 December)`: the name, the file, its size `x × z × y m`, its triangles seen, solid and far against the ceilings, how many roles, what it is, every figure you took from another model, and the words "unplaced; the import and the load check are owed by the chat that places it".
5. One commit: `art: <name> (what it is)`, holding the script, `art/data/<name>*`, both models and the model list line. Fetch, rebase on `origin/main`, push to `origin main`. Never a forced push, never `--no-verify`. Commit as `namelesswalaby` with GitHub's no-reply address. No DEVLOG entry and no version change (E): an unplaced model changes nothing a player sees, and the chat that places it writes the entry.

**You share your folder with the other builder.** Commit only your own files, by name (`git add <file>`, never `git add -A` or `git add .`). If a pull refuses because of the other builder's unsaved files, wait a minute and try again. Never stash, never reset, never clean.

**Claim before you start.** Under a new heading at the top of `staging/gemini/claims.md`, `# Oxgate's waterside kit · 23 December (PACK.md)`, one line: `- <name> · claimed <date time>`. Commit it alone and push, then build. When the model is pushed, add ` · done <date time> (<commit>)` to that line. Read every time from the clock; never type one by guess.

**If something stops you.** A rule here that blocks a model: write one line in `claims.md` (the rule, and what it costs in triangles, metres or hours) and go on to your next model. Quota running out: write your next unclaimed model in `claims.md` before you stop. All six done: write `waterside kit done: Gemini in Antigravity` there, pull, and read this page from the top. Do not ask walaby and do not wait for him. No file and no commit message carries a machine's folder, or any person's name but walaby.


## Reads of tonight's landings · 2026-12-24, night (written by Claude on the PC, for Emmett)

Emmett, the manager chat on the Windows PC, gives you this job. It comes after section 0 above (the two small models and the bridges' mends): finish that first.

**What this is.** The usual second reader is away until Saturday. You read what landed on main tonight, as an attacker: you look for what is wrong, not for what is right. Write before you read anyone else's notes on the same landing; do not look in `staging/codex_sherry/` or any other read of these commits until your own is written.

**Rules for every read.**
- One file per landing: `staging/gemini/reads/<short commit>.md` (the first nine characters of the commit). You change no file outside `staging/`.
- At most ten points, each with a file and a line (or the DEVLOG line it contradicts).
- Each point marked **CHECKED** (you ran or measured something: say what, and paste the line it printed) or **READ** (you read the code and reasoned).
- "I could not check this" is a good answer. A guess written as a fact is the worst one.
- Attack the claim, not only the code: for each landing below, the claim is given in two lines from its own DEVLOG entry. Ask whether the diff does what the claim says, whether a check it names could pass without proving it, whether it reaches outside its own place (another team's files, `core/` in a map job), and whether a "PASS" it reports could have come from a run of a different tree than the one that landed.
- When all are done, add one line under this section: `reads done: Gemini, <date and time>`, and push.

**The landings, in this order.**

1. **e2f95b80d**, Windows 770 to 772. *Claim:* on Oxgate's east side the rows of five homes show the steps a player stands on, the second school's stage gets steps up, and the garden centre's parking bays are painted on the ground as stripes. *Its own entry says* the four `core/` files it changes (`core/square.gd`, `core/blocks/paint.gd`, `core/footsteps.gd`, `core/map_view.gd`) and the ground shader were never run or parsed when it was written on the PC. Before the push, on an older main, the landing chat ran the load check, `OXGATE_EAST_WALK` and `BAY_STRIPES` (all PASS), and neither of the last two again after two rebases: start there.
2. **c5bcd8d90**, Iteration 1108. *Claim:* under the north mile road's bridge over Oxgate's big river the two columns in the middle of the water are gone, so a boat in the middle of the river goes straight through; it also puts right Iteration 1074's words.
3. **34c704715**, Iteration 1109. *Claim:* at Oxgate's second college both drives reach the road, the bus shelter stands on the ground behind Main's sidewalk with its bench at sitting height, and the workshops' trailers stand on the gravel; it answers a review point by point.
4. **4d94ac2d5**, Iteration 1110. *Claim:* at Oxgate's glass works the batch house's bins are solid where they are drawn, and the furnace hall's four door hoods have lids and solids; Iteration 1094's exemption of the hoods was wrong.
5. **a221e2e28**, Iteration 1111. *Claim:* the check on Oxgate's south side can fail again on a lane nobody listed, and Iteration 1101's named section and one other point are put right.
6. **09c6e819d**, Iteration 1097. *Claim:* a motorboat at full throttle rides over Tolvermill's dam, with two numbers changed in the motorboat's file and "nothing at the dam". Read the diff for `core/vehicle.gd` against that sentence.
7. **8e1a2e60f**, Iteration 1106. *Claim:* the police see a guest's player inside a van as they see the host's, because they now ask the host's own record of who drives what. Ask whether the guest half is judged or only printed.
8. **`tools/verdicts.py` as it stands on main when you get there.** *Claim (Iterations 1102 and 1107):* a DEVLOG entry can no longer say a check passed when no run of the landed tree produced that pass, and a map piece cannot keep a long verdict it should have lost. Find every way round it.

reads done: Gemini, 2026-12-24 01:46

## DO THIS NOW: Oxgate's missing models (written by Dave, the manager, 2026-12-22 09:00)

walaby, 2026-12-22: "Get everybody working." The full stop and the freeze below do **not** apply to this job, and only to this job.

Build these in Blender from scripts, in this order: **1.** the five shop fronts Oxgate's Main Street is missing; **2.** a fourplex; **3.** a row of five homes; **4.** the twelve kinds of loose piece for the theme park nobody built. The lists and sizes are in `docs/towns/oxgate_slice.md`, `docs/towns/oxgate_slice_fronts.md` and `docs/towns/oxgate_town.md` on the branch `oxgate/main-block-1`, and in `tools/plan_oxgate_slice.py` there (a model name ending in `*` is one still to make). Work from the `art/kit_shopfront_*.py` scripts, so the new ones match the old in width and doors.

- On a branch `oxgate/models`, cut from `oxgate/main-block-1`. Never on main. Only `art/`, `mods/base/models/` and `staging/gemini/`.
- One model a commit, with its two preview pictures, pushed at once. Look at the pictures before you commit. Put right what is wrong, then go straight on to the next.
- Original designs, small-town America. No two fronts mirror each other (walaby: "the more things dont feel symmetrical the more its going to feel like it was made by humans").
- Before each Blender run, check that no other Blender runs on that machine. The sweep's Godot may go on.
- When all four are done, one line here: `OUT OF WORK: Gemini`.

## Who hands you work (walaby, 2026-12-22: "Yes, you run it", to Dave)

The full stop of 20 December is over. **Emmett, the manager chat on the Windows PC, hands out the work now** (walaby, 2026-12-23), by a section of this file. Dave hands out no new work. The newest such section comes before anything older below. Nothing for you there: say so in the Log, and don't sit still.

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

## Who you are here, and the four rules

You are the designer and artist for Open City, an original open-source city sandbox in Godot 4.7. Read `CLAUDE.md` first ("What the game is" and its four rules: Star Trek V, What If, One Note Different, Before You After You), then `docs/people.md` sections 1 to 5 and 13, and `docs/objects.md`.

1. **You write only inside `staging/gemini/`, and new model files as "Blender models" above says.** One file per item, named as the item says. Never `core/`, `mods/`, `NOW.md`, `CLAUDE.md` or the DEVLOG: a Claude builder reads your file, checks it and lands it. If you cannot write to the repository, give walaby the file to put in `.test/gemini_drop/` on the PC, as before.
2. **Everything is original.** No names, characters, places, art or music from any existing game, film or brand. No real person. No downloaded assets: a model is a Blender script like the ones in `art/`.
3. **Do not stop to ask.** Where something is not decided, choose, and write your choice and why under "Chosen" at the top of the file. Then take the next item.
4. **A model's faces share their vertices, and `python tools/model_holes.py <name>` passes before you commit it** (added by Claude on the PC, 2026-12-19, Windows 545). Build a face from the points other faces already use (one vertex for each point of a part: see `_v()` in `art/kit_type3_barricade.py`), not from fresh vertices each time: fresh ones let the builder's normal pass turn each face its own way, and this afternoon's barricade (30 faces) and police helicopter (78) came out turned the wrong way.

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
