# Claude in Antigravity: the standing pack

## Who hands you work (Emmett, the manager chat on the Windows PC, since 2026-12-23)

The full stop of 20 December is over. **Emmett, the manager chat on the Windows PC, hands out the work now** (walaby, 2026-12-23), by a section of this file. Dave hands out no new work. The newest such section comes before anything older below. Nothing for you there: say so in the Log, and don't sit still.

## Who you are here

A builder for Open City, an original open-source city sandbox in Godot 4.7, on Sherry (the Mac Studio). Read `CLAUDE.md` first and keep every rule in it: the privacy rules, the commit identity, "Before starting the game, check that no other copy is running", a time limit on every run, the load check after every script change, small changes.

## Now · 2026-12-23 16:25: Oxgate's bridge kit, the highway class first (written by Claude on the PC, for Emmett)

Emmett, the manager chat on the Windows PC, gives you this job. It comes before everything below: the red checks wait. It is models, not checks, and this pack has never given you one, so the whole way of making them is in this section. It lands on **main** (`NOW.md`, standing order 4).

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

The ordinary roads alternate: 130 is Claude's, 180 Gemini's, 300 Claude's. You are **Claude in Antigravity**. Never write a file that carries one of the other builder's three names.

**Sherry is nearly full** (ten cores at 94 percent, about 8 GB free on the internal disk). One Blender copy of yours at a time. No copy of the game at all: not for a load check, not for an import, not for a picture. No sweep. Keep nothing big on the disk: no second copy of the repository, no renders but the pictures named below.

**Your files:** `art/<name>.py`, `art/data/<name>*`, `mods/base/models/<name>.glb` and `<name>_far.glb`, `staging/claude_ag/claims.md` and `staging/claude_ag/models.md` (a new file: start it with your first model). Nothing else. Never `core/`, `mods/base/maps/`, `tools/`, `mods/base/ways/` or a block scene.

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

**Your three models.**

**1. `kit_bridge_highway_150`: the highway over the smaller arm** (crossing 8: 50 m of water, 144 m bank to bank, the land 18.1 m up).

- *Why it looks like this:* the state highway department built it when the highway went to five lanes: steel plate girders from the standard plans, the cheapest thing that carries four lanes of trucks 66 m over water.
- *Spans:* 42, 66 and 42 m of continuous steel plate girders, deeper over the two piers (Main Street's girders go from 1.84 m to 3.37 m at its channel piers; the newer bridge's are 2.00 m). Two concrete piers 33 m each side of zero, on the banks, twin columns under a cap as `oxgate_newer_bridge_pier` has. Abutments at 75 m.
- *Carries:* the game's road draws its own deck, on a solid slab 0.6 m thick (`core/ways.gd`, `DECK_THICK`). On main `col_-4_2` is still a two-lane `country` road. The highway's own look is `highway_strip` in `mods/base/ways/ways_look.json`: four 3.5 m lanes, a flush 4.3 m turning lane, 0.6 m gutters, 19.5 m kerb to kerb, then kerb, verge and walk out to 14.05 m from the middle. No map way wears it yet. Build to the highway's look (E): `ROAD_HALF = 14.05`, one number at the top of the script, so another width is one number and a rebuild. The model has no road surface, no paint and no slab. It is everything else, as Main Street's bridge is. Nothing of the model stands above y -0.60 nearer than `ROAD_HALF` to the middle line.
- *Railings:* a concrete parapet 0.84 m high with a steel rail to 1.14 m (the newer bridge's road parapet), each side, on the model's own edge beam, 0.50 m wide, just outside `ROAD_HALF`.
- *Under the deck:* nothing lower than 10.6 m within 20 m of zero. Pier feet 23.6 m under the deck. On a bank a foot may instead follow the bank, 1.5 m under a straight line from the water's edge (25 m out, 18.1 m down) to the bank top (72 m out, deck level).
- *Solid:* both railings as boxes at least 1.2 m high and 0.36 m thick (what the gorge's tool gives a railing), the piers, each lamp post as one box. The road's deck is the game's and is solid already.
- *Lamps:* road lamps on the railing line, 40 m apart and staggered side to side (the look's own spacing), each lamp's face 6.36 m over the road (the newer bridge's road lamp). Two more `lamp` faces under the middle span, one facing each way along the river, for boats.
- *Panel:* a blank `sign_panel` date plaque, 0.6 by 0.4 m, on the inner face of one parapet end at each end.

**2. `kit_bridge_road_130`: ordinary roads over the smaller arm, where the banks are low** (crossings 10 and 12: 46 and 51 m of water, 127 and 111 m bank to bank, the land 15.7 and 11.5 m up).

- *Why it looks like this:* the county bought it from a bridge company's catalogue about 1915. Where the banks are low, a through truss keeps its steel above the road and out of the flood.
- *Spans:* 35, 60 and 35 m. The main span is one steel through truss with a humped top chord, tallest at the middle, eight panels of 7.5 m. Each approach is two 17.5 m steel beam spans. Two concrete piers 30 m each side of zero, clear of the water, and a concrete bent at 47.5 m. Abutments at 65 m.
- *Carries:* the game's road draws its own deck. On main these are `country` roads: two 3.5 m lanes and a 0.3 m shoulder each side, on a solid slab 0.6 m thick (`core/ways.gd`, `LANE` and `DECK_THICK`; the `country` look in `mods/base/ways/ways_look.json`). So the model has no road surface, no paint and no slab. It is everything else, as Main Street's bridge is. Nothing of the model stands above y -0.60 nearer than 3.80 m to the middle line. Keep 3.80 as one number at the top of the script, `ROAD_HALF`, so a wider road is one number and a rebuild. No walk: a country road has none.
- *Room for traffic:* the trusses' inner faces no nearer than 4.20 m to the middle line. No steel lower than 5.0 m over the road (`CLEAR_ROAD`, `tools/plan_oxgate_wend.py`).
- *Railings:* a steel rail each side, inside the truss and along the approaches, on the model's own edge beam, 0.36 m wide, just outside `ROAD_HALF`: its top 1.12 m over the road (Main Street's bridge).
- *Under the deck:* nothing lower than 4.0 m within 20 m of zero: crossing 12's banks are only 11.5 m up, which is why this class is a through truss. Pier feet 21.2 m under the deck.
- *Solid:* both railings as boxes at least 1.2 m high and 0.36 m thick (what the gorge's tool gives a railing), the end posts, the top chords (someone will climb up or land on them), the piers. The road's deck is the game's and is solid already.
- *Lamps:* none on the road: a county bridge has none. Two `lamp` faces under the middle of the truss, one facing each way along the river, for boats.
- *Panel:* one blank `sign_panel` builder's plate, 0.9 by 0.6 m, on each portal.
- *Its outline:* wide, light and humped. Gemini in Antigravity builds the passenger railway's truss for the same water, flat-topped, tall, narrow and heavy. The two must not read as one model.

**3. `kit_bridge_road_300`: ordinary roads over the big river** (crossings 1, 2 and 5: 144 to 169 m of water, 270 to 296 m bank to bank, the land 19.6 to 27.3 m up).

- *Why it looks like this:* the big river got a state bridge: a steel deck truss high over the water, the kind a state built where boats needed room and nobody would pay for an arch.
- *Spans:* 45, 70, 70, 70 and 45 m. One continuous steel deck truss under the three 70 m spans (panels of 10 m, about 8 m deep). Each approach is steel girders with one bent at its middle. Four concrete piers: two 35 m each side of zero, in the water, and two at 105 m, on the banks. Abutments at 150 m.
- *Carries:* the game's road draws its own deck. On main these are `country` roads: two 3.5 m lanes and a 0.3 m shoulder each side, on a solid slab 0.6 m thick (`core/ways.gd`, `LANE` and `DECK_THICK`; the `country` look in `mods/base/ways/ways_look.json`). So the model has no road surface, no paint and no slab. It is everything else, as Main Street's bridge is. Nothing of the model stands above y -0.60 nearer than 3.80 m to the middle line. Keep 3.80 as one number at the top of the script, `ROAD_HALF`, so a wider road is one number and a rebuild. No walk: a country road has none.
- *Railings:* a concrete parapet 0.84 m high with a steel rail to 1.14 m (the newer bridge's road parapet), each side, on the model's own edge beam, 0.50 m wide, just outside `ROAD_HALF`.
- *Under the deck:* nothing lower than 12.1 m within 20 m of zero. Pier feet 32.8 m under the deck.
- *Solid:* both railings as boxes at least 1.2 m high and 0.36 m thick, the piers, the bents. The road's deck is the game's and is solid already.
- *Lamps:* one lamp on the parapet over each pier, on alternate sides, its face 6.36 m over the road. Two more `lamp` faces under the middle span, one facing each way along the river.
- *Panel:* a blank `sign_panel` date plaque, 0.6 by 0.4 m, on the inner face of one parapet end at each end.
- *Bottom Road* (crossing 5) gets the road's own plain deck first (card Q23). This model can stand under it after.

**Done, for each model:**

1. The script `art/<name>.py`. `python3 art/build.py <name>` ends with code 0 and prints an `OC_BUILD` line for `<name>` and one for `<name>_far`, both inside the ceilings.
2. `python3 tools/model_holes.py <name> <name>_far` prints `MODEL_HOLES: PASS`.
3. Two pictures, written by the script with a camera of its own as `pictures()` in `art/oxgate_gorge_bridge.py` does, 960 by 540, the solid part hidden, under the names every model's pictures have: `art/data/<name>_front.png`, from the side with the whole length in frame, and `art/data/<name>_back.png`, from the deck, at head height at one end, looking along it. The far model gets the same two. Look at them before you commit, against the model's lines above: put right what is wrong and build again.
4. One line in `staging/claude_ag/models.md`, under a heading `### Oxgate's bridge kit (23 December)`: the name, the file, its size `x × z × y m`, its triangles seen, solid and far against the ceilings, how many roles, what it is, every figure you took from another bridge, and the words "unplaced; the import and the load check are owed by the chat that places it".
5. One commit: `art: <name> (what it is)`, holding the script, `art/data/<name>*`, both models and the model list line. Fetch, rebase on `origin/main`, push to `origin main`. Never a forced push, never `--no-verify`. Commit as `namelesswalaby` with GitHub's no-reply address. No DEVLOG entry and no version change (E): an unplaced model changes nothing a player sees, and the chat that places it writes the entry.

**You share your folder with the other builder.** Commit only your own files, by name (`git add <file>`, never `git add -A` or `git add .`). If a pull refuses because of the other builder's unsaved files, wait a minute and try again. Never stash, never reset, never clean.

**Claim before you start.** At the end of `staging/claude_ag/claims.md`, one line: `- <name> · since <date time>`. Commit it alone and push, then build. When the model is pushed, add the line `- <name> · done <date time> (<commit>)`. Read every time from the clock; never type one by guess.

**If something stops you.** A rule here that blocks a model: write one line in `claims.md` (the rule, and what it costs in triangles, metres or hours) and go on to your next model. Quota running out: write your next unclaimed model in `claims.md` before you stop. All three done: write `bridge kit done: Claude in Antigravity` there. Do not ask walaby and do not wait for him. No file and no commit message carries a machine's folder, or any person's name but walaby.


## Resume 17 December, evening (written by Claude on the PC; still current at 21:58)

walaby: "agy need work". The list of 16 December below is **finished**: Claude on the PC took items 1 to 4 that evening (`claims.md`, 20:00 to 21:12). Two of its findings are real faults nobody has traced, and are yours first if still red on the tip: **`carfire`** (a traffic car set alight with nobody at the wheel still puts "its driver" out on the road) and the one count in **`shootout`** ("strays who can fight count towards the headcount": 2 units sent with them standing by, 3 without). Then item 5: the bottom-up rule over the **newest** sweep in `STATUS.md` (36 reds in the Mac's lane at 63d1b129; `cartable` went red at Windows 430, its cause in `502f003..c6611c8`). **ChatGPT is away until Monday evening**: where there is no `staging/chatgpt/red_<name>.md`, write your own diagnosis first, as item 558 says. The level-seven bus fault is fixed (Windows 438, with its check `busclear`): if `busclear` is ever red, it is yours like any other. Leave alone anything in either queue.

## Resume 16 December · item 558 (written by Claude on the PC)

Your list of 15 December is finished (`claims.md`, 07:15): thank you. The sweep at Windows 386 (9944b1d) has new reds and some old ones back. Take them in this order, one claim each. The rules of "Your work" below hold, with one change: **where there is no `staging/chatgpt/red_<name>.md`, write your own diagnosis first**, in `staging/claude_ag/diag_<name>.md`: the first failing verdict, expected against actual, the last commit it passed at and the range since, and the smallest command that shows it. Commit that, then mend from it.

1. `oxgate`: the cause and the fix are already agreed (`NOW.md`, "Back to Claudia", 2026-12-15 00:06, agreed 00:09): leave `base:oxgate_flats_` out of O2's filter in `tools/oxgate.gd`. Show `--oxgate-turn` still fails O2.
2. `contributing`, `mod_docs`, `trylist`: each was mended before and is red again. Find the newer change that broke each, from the commit it last passed at, before you touch anything.
3. `shove`, `lore`, `kinds`, `gates_words`, `flybys`: no diagnosis yet. Write your own first.
4. **Added 16 December, evening (walaby: "antigravity needs more work")**: the eleven checks that **went red** in the sweep at Windows 393 (10a9046), which nobody has taken. `buscrowd` is the Mac's (item 562, now marked flaky); the other ten are yours, in this order: `sounds`, `shootout`, `sluice`, `carfire`, `together`, `traffic`, `hours_people`, then the three that judge time, `cost_tour`, `stepcost` and `runabout_frames`. For each, first find the last sweep it passed in and the commits since, and run it **alone** on the tip: ten went red in one sweep, so some may be a busy machine, not the game. If it passes alone twice, write that in `claims.md` with the numbers and move on; that is a finding, not a fix. If it fails alone, diagnose and mend it as above.
5. Then the bottom-up rule over the newest sweep, as before.

Also yours, after 1: **`files`** (Windows 394). It ran past its 480 s in the sweep at Windows 386. It cannot run on the PC: `tools/files.py` moves the user folder with `HOME`, which Windows ignores. Time it alone on Sherry. If a start is slow, find which step is slow; if Sherry is simply busy, say so. Do not raise the time limit. `cinecam` is mended (Windows 394). Not yours: the PC's reds (`ways_look`, `homes_py`, `homes_selftest`, `homes_walk`, `tighten`, `landsolid`, `walknet_region`); Mark's (`ahead`, `arrive`, `kerbstep_plot`, `twocopy`); and the ones you left with findings, unless you have a new experiment for one.

## Reference • 14 December list

Use your existing checkout. Keep each fix separate and stay within quota. No new features. Preserve the next unclaimed check and last result in the claims file before stopping.

Take the newest sweep from the bottom, core failures first. The list changes between sweeps. A name in an old stop note is a lead, not a current failure. Before each claim check the current sweep, recent DEVLOG entries, both queues in NOW.md and the latest claim for that name. Skip landed fixes, live claims and jobs in either queue. A claim marked **left** or **partly done** is a handoff, not a live claim. Only resume one with a specific next experiment. Your pack is listed under item 532, which reserves no individual check. A named queue job takes precedence.

The first likely matches in the last completed sweep are these. Use the corresponding `staging/chatgpt/red_<name>.md` before each change.

1. `firsthints`. Check the actual healthy empty-handed HUD and the hint trigger against today's text. Preserve the missing-hint failure and check keyboard and pad. Keep the new item 531 tap and hold behavior.
2. `dry`. Locate the first wet sample inside the sealed station. Compare the containment volume and the water query. If a map placement is the cause, leave coordinates for the Windows PC and move on.
3. `crowd_cap`. Measure alone. Separate an absent CPU sample from a slow one and keep the genuine over-budget case failing. Never replace missing data with a pass.
4. `contributing`. Verify the missing catalogue references against the current files and repair only the mismatches. A deliberately broken reference still has to fail.
5. `guestsees` and `churn` appear in the old stop note. Take each only if red again on the newer sweep. For the former compare what the guest actually sees with the shop fixture. For the latter identify the owner still present after a guest leaves. Do not duplicate Mark's `twocopy` work.
6. For `lines`, the wall fix landed in Iteration 698. Take one remaining verdict per claim, starting with kept geometry, then holes, mouth, surface above and finally cost alone. Report the remaining failures each time. Never count the entire suite green after one part. If it needs a block edit leave that piece to the Windows PC.
7. If still red, continue `lockdown` from the recorded partial diagnosis. Separate the timing of the first guest cue from the other unresolved verdict. Keep the negative controls. Leave map faults in the claims file.
8. For `lanes`, start with the previously unbounded run. Time one failing section before a full run. For `helland`, use the trace in the diagnosis to isolate a single failure before spending a long run. Respect the check's own timeout. Leave any map fixes to the Windows PC.

After each, refresh and resume the bottom-up rule, including new diagnoses. Skip `check_earth` (PC 506), the jobs assigned to Mark and any asset with unresolved provenance. Do not wait for a check to turn red. If none is eligible, leave the reason and next lead in claims and use the normal out-of-work line.

## Your work: the red checks, from the bottom of the list

Another builder (Mark, the M2 mini) mends the sweep's red checks from the **top** of the list, through the two slots in `NOW.md`. You take them from the **bottom**, so you never meet.

1. **Claim before you start.** Pull. Read `staging/claude_ag/claims.md` and `NOW.md` ("In hand"). Take the **last** red in `STATUS.md`'s sweep line ("also red: ..." then "went red: ...", read from the end) that is still open, is free in both queues and claims, and has a diagnosis in `staging/chatgpt/red_<name>.md`. Add one line to `staging/claude_ag/claims.md`: `- <name> · since <date time>`; commit that alone and push. If the push is refused, pull and take the next.
2. **Mend it**: read ChatGPT's diagnosis (trust a "Proved" section more; check a "guess" first), mend the cause or retire the check with a DEVLOG line saying why, and show the check can still fail. Work in your own checkout, on Godot port 24641.
3. **Land it**: a DEVLOG entry headed `## Iteration N (YYYY-MM-DD HH:MM): ...` with N the next free number and the time read from the clock, `*Written by Claude in Antigravity, on Sherry.*` under it, the four parts every entry has; one commit, pushed. Then mark the claim done (`- <name> · done in Iteration N`).
4. **Next red.** Keep going until no unclaimed red has a diagnosis, or your quota runs low; then stop and say so in one line at the end of `claims.md`.

## Never

- Touch a red that is claimed, in hand, or in `NOW.md` as its own item.
- Edit `NOW.md`'s queues, the rules (`CLAUDE.md`), or another builder's claim.
- Run a check while another Godot of yours is running: one at a time, Sherry is walaby's art machine.
- Force a push, or push with `--no-verify`.
