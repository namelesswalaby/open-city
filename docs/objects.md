# Objects: what a thing is, what it does, and what a player can do with it

*The design for queue item 172, written by Ada on the Mac, 2026-12-07. Nothing here is built yet:
the list of jobs at the end builds it. When a job changes the design, it changes this file in the
same commit.*

walaby, 2026-12-07 13:30, watching a guest play: "We should be able to sit on benches. In fact we
need to set some automatic rules to how players are able to interact with objects and what are
physics objects".

## In one page

- **Every thing gets a record, worked out by a rule, never written by hand for each thing.** The
  record says how heavy the thing is, whether it is fixed, what it is made of, what happens when it
  is shot, hit by a car, walked into or burned, where a body can sit on it, and which verbs it offers.
  `core/kinds.gd` works it out from the thing's own file; the same file gives the same record on every
  machine, so nothing of it crosses the network.
- **Three layers, the most particular wins, field by field**: the thing's own file; its **kind**
  (`mods/base/kinds/bench.json`: what all benches share); the **rule** (what its size and mass imply).
  A modder's new prop with only a size and a mass gets a full record from the rule and works.
- **One word sums up how a thing exists in the world, its `heft`**: `pocket`, `light`, `armful`,
  `heavy`, `car_only` (loose things, by mass), `anchored`, `static` (fixed things, by estimated mass).
- **Sitting is a rule too**: a flat top between 0.30 and 0.60 m high with room for a person is a
  seat, on anything; a kind can place its seats itself (a chair's seat is not its top).
- **The host decides.** Guests ask, show the result at once on their own screen, and are put right.
  Seats, things knocked loose and things broken are small shared tables, so someone who joins late
  sees the same town.
- **It costs nothing until something happens**: fixed things stay in their block's one batch and one
  body; loose things start asleep; at most 64 are awake at once.

## 1. What is in the game today, and what is wrong with it

Read on 2026-12-07 at Iteration 366.

| What | Where | How it stands |
|---|---|---|
| Loose things (29: chair, crate, barrel, cone, dumpster, ...) | `mods/base/props/*.json`, `core/prop.gd` | A `RigidBody3D` each, the host moves it, guests see a puppet (`core/net_body.gd`). Its file gives a size and a mass. Blocks place them asleep (`core/blocks/spawn.gd`); the 76 block files name one some 800 times (counted by name, so a bench placed as a street thing is in the count). |
| Pavement and roadside things (25: bench, bin, hydrant, post box, sign, fence, rocks, ...) | `mods/base/street/*.json`, `core/square.gd` (`street_things`, `_stand_street_things`) | Drawn as one batch a kind in each block, and solid as boxes hung on **one still body a block**. They have no mass and never move. Only one kind (the fence, with `breaks`) has a body of its own and can be broken (`core/street_piece.gd`, `city.break_thing`, the shared table `broken_things`). |
| Trees, street lamps | `core/square.gd` | Batches with a solid trunk or post; never move. |
| Doors | `core/door_box.gd` | A box that is solid while the door is shut (a home's lock, a shop at night). |
| Glass | `props/glass_pane.json` (a pane that breaks at 3 m/s), `core/windows.gd` (painted windows) | Break; the host decides; shared. |
| Bodies | `core/npc.gd` extends `core/prop.gd` | A person down or dead can be picked up like a prop. |
| A gun on the ground | nowhere | Nothing is dropped yet. |

What is wrong:

1. **The same thing exists twice with nothing joining the two.** `props/bench.json` is a 40 kg loose
   bench; `street/bench.json` is the same model, fixed for ever. A bin is `street/bin.json` on the
   pavement and `props/trash_can.json` in a yard. Nothing says they are one kind of thing.
2. **Whether a thing moves hangs on which folder its file is in**, not on what it is. A 23 kg
   hydrant stops a lorry dead. A 400 kg concrete barrier can be picked up and carried by hand,
   because every prop is `grabbable` unless its file says no.
3. **A body on foot cannot push anything.** `core/player.gd` gives no thing a shove, so a 6 kg chair
   stops a walk like a wall. (Part of what item 171 found.)
4. **Ten scripts each read the use key for themselves** (`core/player.gd` for cars and boards;
   `core/home.gd`, `home_bed.gd`, `home_chest.gd`, `home_berth.gd`, `home_hull.gd`, `wardrobe.gd`,
   `sluice.gd`; and `talk.gd` its own key). Each shows its own prompt. Nothing decides between two
   that are both in reach, and one press can do two things.
5. **Nothing can be sat on** except a car's seat. The person has no seated pose
   (`mods/base/figures/person.json`).
6. **A shot's or a fire's effect is not said anywhere**: a prop takes damage only if its file has
   `health`; nothing burns but a car.

## 2. The record

`Kinds.of(key)` returns this for any thing in `props/` or `street/` (and, later, for a part of a
building or a vehicle). Every field is always filled. *(As built, item 185: the key is `"props/<id>"` or
`"street/<id>"`, because the two folders share ids: `base:bench` is in both.)*

| Field | Values | Meaning |
|---|---|---|
| `kind` | a kind's name, or `""` | Which kind file it took, if any. |
| `made_of` | a material's name; `plain` if nothing says | Picks what a shot and a fire do, the density, and the sounds. |
| `mass` | kg | The file's `mass`; for a fixed thing with none, estimated: the volume of its solid boxes times its material's `density`. |
| `box` | `[wide, high, deep]` m | Its `size`, its shape's bounds, or the bounds of its `solid` boxes. |
| `heft` | `pocket` `light` `armful` `heavy` `car_only` `anchored` `static`; `none` for a street thing with no solid (the reeds; added in item 185); or by a kind's word only: `part` `vehicle` `person` | How it exists and what can move it (section 3). |
| `height` | `low` `knee` `waist` `head` `tall` | Its top against a person (section 3). |
| `verbs` | a list from: `step_over` `step_on` `vault` `climb` `push` `pick_up` `carry` `throw` `sit` `open` `enter` `break` | What a player can do with it. |
| `shot` | `nothing` `shove` `break` `shatter` `burst` | What a bullet or a blow does, beyond the mark and the sound its material makes. |
| `car` | `stops` `shoves` `comes_loose` `goes_through` | What it does to a car that hits it, and the car to it. |
| `pushed` | `no` `kicked` `slides` | What walking into it does. |
| `burned` | `nothing` `scorches` `burns` `explodes` | What fire does. |
| `health` | a number, 0 for "cannot be broken" | Damage before it breaks. |
| `loose_at` | m/s, for `anchored` only | A car this fast knocks it loose. |
| `seats` | a list of `{pos, yaw, any}` in the thing's own space | Where a body can sit (section 5). `yaw` in radians, the sitter looking along -Z turned by it (Godot's way); `any` when nothing says which way. |

### Where each field comes from

Field by field, the first of these that says:

1. **The thing's own file.** Any field above can be written in `props/x.json` or `street/x.json`
   and wins. Keys already in use keep their meaning and feed the record: `mass`, `size`, `solid`,
   `health`, `fixed: true` (heft `static`: said by hand, so never knocked loose), `breakable` (shot:
   `shatter`), `breaks` (car: `goes_through`), `grabbable: false` (no `carry`, no `pick_up`).
2. **Its kind.** The kind is named by `"like": "bench"` in the thing's file; with no `like`, it is
   the kind **whose file has the thing's own name** (`street/bench.json` and `props/bench.json` are
   both kind `bench` with no edit); with neither, it has none. A kind can itself be `like` another
   (`trash_can` is like `bin`). The key is `like` and not `kind` because the loader already writes
   `def["kind"]` for prop, vehicle or npc (`core/mod_loader.gd`).
3. **Its material** (`mods/base/materials/<made_of>.json`), for `shot`, `burned`, `health` (per kg)
   and the density.
4. **The rule** (section 3), for `heft`, `height`, `verbs`, `car`, `pushed`, `loose_at`, `seats`.
5. **The fallback**: made of `plain`, shot `nothing`, burned `nothing`. A thing nobody described is
   inert, never wrong in a loud way.

### The files

- `mods/base/kinds/<name>.json`: one file a kind, so a mod adds one or replaces one, as with every
  other folder (`Mods.data("kinds")` needs no loader change). A kind file holds only what its things
  share and the rule cannot see. The first set, all short:

  | Kind | Says | Things that take it by name today |
  |---|---|---|
  | `bench` | wood; seats at 0.45 m, one each 0.55 m, back to -Z | `props/bench`, `street/bench` |
  | `chair` | wood; one seat at 0.45 m | `props/chair` |
  | `sofa` | soft; seats at 0.42 m | `props/sofa` |
  | `seats` | metal; seats at 0.45 m | `props/seats` |
  | `toilet` | stone; one seat at 0.42 m | `props/toilet` |
  | `bed` | soft; seats at 0.50 m along its long side | `props/bed` |
  | `bin` | metal | `street/bin`; `props/trash_can` by `like` |
  | `hydrant` | metal; shot and knocked loose: `burst` (a jet of water, a later job) | `street/hydrant` |
  | `post_box`, `sign` | metal | `street/post_box`, `street/sign` |
  | `lamp_post` | metal; `anchored`; carries a light | the street lamps, when a job gives them a key |
  | `crate` | wood | `props/crate` |
  | `barrel` | metal | `props/barrel` |
  | `cone` | plastic | `props/cone` |
  | `rock` | stone | `street/rock_a`, `rock_b`, `rock_c` by `like` (three one-word edits) |
  | `tree` | wood; `static` | the trees' trunks |
  | `glass` | glass; `static`; shot `shatter`; car `goes_through` | `props/glass_pane` by `like` |
  | `door` | heft `part`; verbs `open`, `enter` | a home's and a shop's door |
  | `bike` | heft `vehicle`; verbs `enter` | the motorcycle and the dirt bike (they stay vehicles) |
  | `body` | flesh; heft `person`; verbs `carry` when down or dead | every person |
  | `gun` | metal; heft `pocket` | a weapon on the ground, when one can be dropped |

- `mods/base/materials/<name>.json`: `plain`, `wood`, `metal`, `stone`, `glass`, `plastic`, `soft`,
  `plant`, `flesh`. Each: `density` (kg per cubic metre of its solid boxes; 300 for hollow street
  furniture, 2600 for stone), `shot`, `burned`, `health_per_kg` (wood 4.5, so a 20 kg crate has 90,
  what its file says today), and its **sounds** as files: `hit` (a bullet), `knock` (a body or a car),
  `scrape` (dragged or sliding), `break`. Every one is a file a mod can swap for a recording; a
  material with no file is silent, not an error. `flesh` only points at the gore code, which stays
  where it is.
- `mods/base/kinds/README.md`: every key, a worked example (a modder's vending machine with only a
  model and a `solid`), and the table that `tools/kinds.gd` prints.

## 3. The rule

All numbers below are data. The ones that describe a person live with the person, in
`mods/base/movement/on_foot.json`: `climb.least` 0.55, `climb.vault` 1.25 and `climb.most` 2.4 are
there now; the step height is item 171's to add; this design adds `sit` (section 5) and `hands`
(the force of a push, the speed of a throw). The ones that describe things are the bounds below.
They are in the kind files named after each heft: `kinds/light.json` holds `"when": {"mass_most":
12}` and what a light thing does. So the rule's rows are kinds like any other, a modder reads one
folder, and a mod can move a bound by replacing one file.

### Heft: what can move it

A thing **with a mass** is a rigid body (`core/prop.gd`). Its heft is the first that holds:

| Heft | When | It is | A person | A car |
|---|---|---|---|---|
| `pocket` | mass ≤ 3 kg and longest side ≤ 0.35 m | a rigid body | `pick_up` (into the hand), `throw` | shoves |
| `light` | mass ≤ 12 kg | a rigid body | never stops a walk: it is `kicked` aside; `carry`, `throw` | shoves |
| `armful` | mass ≤ 45 kg | a rigid body | stops a walk, then `slides` (slower the heavier); `carry` at a walk, no throw: let go, it drops | shoves |
| `heavy` | mass ≤ 150 kg | a rigid body | `slides` slowly; not carried | shoves |
| `car_only` | more | a rigid body, asleep | cannot move it | shoves, and loses speed to it |

A thing **with no mass that is placed as fixed** (everything in `street/`) is not a body of its own:

| Heft | When | It is | A person | A car |
|---|---|---|---|---|
| `anchored` | estimated mass ≤ 250 kg | a box on its block's still body, until knocked loose; then a rigid body of that mass, with the heft that mass gives | cannot move it | under `loose_at`: `stops` the car. At or over: `comes_loose` and the car keeps most of its speed |
| `static` | more | a box on its block's still body, for ever | cannot move it | `stops` |

`loose_at` = 3 m/s + 0.04 m/s for each kg: a sign (11 kg) at 3.4, a hydrant (23 kg) at 3.9, a bin
(66 kg) at 5.6, a post box (96 kg) at 6.8, a bench (150 kg) at 9.0. The car loses the share of its
speed that the thing's mass is of the two masses together, at most 0.6.

Three hefts are never worked out, only said by a kind: `part` (of a building: a door), `vehicle`
and `person`. Their own code moves them; the record gives them a material and their verbs.

### Height: what a body does at it

From the top of its box above the ground it stands on, against the person's own numbers:

| Height | Top | Movement verbs |
|---|---|---|
| `low` | ≤ the step height (item 171) | `step_over` if it is under 0.6 m deep, else `step_on`: the walk does not stop |
| `knee` | ≤ `climb.least` (0.55) | `step_on` with a jump; a seat if its top is flat (section 5) |
| `waist` | ≤ `climb.vault` (1.25) | `vault` over it if it is thin (`climb.over`, 1.2), else `climb` onto it; cover for someone crouched |
| `head` | ≤ `climb.most` (2.4) | `climb`; cover for someone standing |
| `tall` | more | none |

**The movement verbs are decided by the shape in front of the body, not by this record.** The climb
that is in the game already tests the wall in front of the player whatever it is, and item 171's step
will too. The record's `height` says what they will find, for the prompt-free verbs to be listed in
the docs and for an NPC to know cover from a kerb. A kind can forbid one (`"verbs": {"climb":
false}`); nothing has to allow one.

### Verbs with a key

`sit`, `pick_up`, `carry`, `throw`, `open`, `enter` need a key and something to be offered on.
`push` is walking into the thing; `break` is damage. From the rule: `pocket` gives `pick_up` and
`throw`; `light` gives `carry` and `throw`; `armful` gives `carry`; seats give `sit`. `open` and
`enter` come from a kind (door, vehicle) only.

### The rule tried on what exists

Run on paper over all 54 files (a script in the scratchpad that does the sums above; job 1 makes it
the game's own check). Loose things:

| Heft | Things |
|---|---|
| `light` | ball 1 kg, cone 3, skateboard 3.5, chair 6, plank 8, trash can 8, tyre 9, shopping trolley 12 |
| `armful` | crate 20, barrel 25, seats 25, table 30, toilet 30, trolley 30, bunk 35, bed 40, bench 40, cabinet 40, desk 45 |
| `heavy` | sofa 50, stove 55, locker 60, shelf 60, fridge 70, counter 90 |
| `car_only` | dumpster 250, barrier 400 |
| `static` (their files say `fixed` or the kind does) | grind rail, glass pane |

Fixed things, with the estimate:

| Heft | Things |
|---|---|
| `anchored` | marker post 4 kg, sign 11, hydrant 23, bin 66, post box 96, ticket machine 126, bench 150, telegraph pole 154, field gate 205; the fence (198) keeps its own `breaks` and is driven through, not knocked loose |
| `static` | crash barrier 270, trolley bay 290, rock C 382 (stone), gateposts 405, bus shelter 410, median barrier 492, parapet 518, boat 663, farm wire fence 720 (Windows 385), stile 1088, dry wall 1092, jetty 1530, bike rack 306 (two of them), college fence 792, rock B 2184, hedge 2250, rock A 9152 |
| none | reeds (no solid: walked through) |

What the trial showed:

- It matches what a person would say for every thing but the ones a hair from a bound: the **crash
  barrier** (270 against 250), the **trolley bay** (290) and the **field gate** (205). A crash
  barrier that came loose would be a bad joke. So: the check prints every thing within a fifth of a
  bound (`KINDS: near`), and those three get one word in their own file (`"heft": "static"` for the
  two barriers and the bay; the gate may stay `anchored`, a car through a field gate is right).
- Without the kind `rock`, rock C is 44 kg of hollow furniture and a car kicks it down the road. A
  material's density is what the estimate hangs on; a fixed thing of stone or concrete must say so.
- Seats found from tops alone (section 5): the street bench, the bus shelter's bench, the bunk, rock
  C, the bottom step of the stile, and the beached boat (six along its 3.4 m). The boat is odd but
  harmless; a thing's file can say `"seats": false`.

### As built in job 1 (item 185, Iteration 375)

Where building it showed the paragraphs above wrong or short, it was built this way, and
`tools/kinds.gd` holds it:

- **The reeds**: a street thing with no `solid` has heft `none` (nothing to move, walked through),
  and no verbs. Every field is still filled.
- **Verbs in a kind or a file**: a list *adds* verbs (`door`'s `open`, `enter`); an object sets
  each on or off (`{"climb": false}`). A list replacing the rule's verbs would have taken `push`
  and `sit` from every door-like thing by accident.
- **"Nothing of the same thing over it"** is judged at each seat's point, not over the whole top:
  the stile's bottom step lies partly under the next step up (a person sits on its outer half), and
  the street bench's back overlaps its seat by 2 cm. The stile has **two** bottom steps, one each
  side, so it gets two seats; the bus shelter's 2.3 m bench gets four.
- **Seat layouts** take `"count"` (a chair, a toilet: one) and `"edge"` (a bed: sat on the front
  edge, this far in) besides `height`, `each` and `back`.
- **Densities**: the trial's estimates (a bench 150 kg, a bin 66, a hedge 2250) need wood, metal,
  plastic and plant at 300 kg a cubic metre like plain, as hollow furniture; stone 2600, glass
  2500, soft 150, flesh 1000. Health per kg: wood 4.5, plastic 3, glass 2, the rest 0.
- **Height's verbs** read "thin" and "deep" as the shorter of the box's two sides on the ground.
- **The heft rows' order** is each file's `"rank"`, and `"when": {"loose": true}` (things in
  `props/`) or `false` (`street/`) says which table a row is in.

## 4. Who decides, and what a guest sees

Kept from `core/prop.gd`, which is right: **the host moves every loose thing**; a guest sees a
puppet that glides to the host's place for it; the one exception is the thing a guest is carrying,
which the guest moves itself and the host follows. Added:

- **Walking into things.** The host gives the shove: each physics step, for every player's body it
  has (its own and its picture of each guest's), a body touching a `light` or `pocket` thing kicks it
  away (an impulse along the walk, at the height of the touch, so a tall thin thing topples by
  itself), and one touching an `armful` or `heavy` thing pushes with a fixed force from
  `on_foot.json` (`hands.push`), so a heavier thing slides slower and a `car_only` one not at all.
  **A guest's own body is never stopped by a `light` or `pocket` thing** (its collision with their
  puppets is off on its own machine): waiting for the host to move a chair would stop the guest for
  the network's delay at every chair. The host's own player gets the same exception, so both feel the
  same. Heavier things stop a guest until the host slides them, which is slow anyway.
- **Knocking a fixed thing loose** (built for the sign post, 2026-12-23: `core/knock.gd`; which kinds is
  `mods/base/knocked/loose.json`). The host decides, in the car's touch, heard shape by shape. A car
  is told of so many touches at once and no more (`"touches"`: 48 in `mods/base/rules/vehicle_damage.json`, or a number in
  the vehicle's own file), and the ground under its belly takes its share first: too short a list, and it is not told of the post. The thing leaves its block on every machine by
  the table that breaks fences (`broken_things`, key `"cx,cz,n"`: the batch's copy is shrunk to
  nothing and its box taken off), and the host spawns its loose twin where it stood with the car's
  speed: an ordinary entity, so guests get it from the spawner and see a puppet. **The twin is not a
  second file**: `core/prop.gd` is set up from the street thing's own file (its model, the bounds of
  its `solid`, its estimated mass). A kind whose model is not there gets no twin: it stays standing, one
  error line names it, and no stand-in box is ever made. To find which thing a car or a bullet touched without a body
  each, the box each thing already has on its block's body (`_stand_street_things` makes one
  `CollisionShape3D` a box) is matched by its place with the square's own list, which gives the key: nothing
  is written on the box, so no kept square goes stale. No new bodies.
  **A guest at the wheel** does not wait for the host's word against the post: its own machine hears the
  touch, opens that one box and drives on, and shuts it again if the host has not agreed in 1.5 s.
- **A knocked thing stays down** for the game, as a broken fence does: its key stays in `broken_things`, and
  its block built again, live or from its kept file, leaves it out. (The town mending itself out of sight
  was the first plan and is not built.)
- **Seats** are a shared table (section 5). **Someone who joins late** is sent the tables
  (`Net.share`), the entities and their places, so they see who sits where and what is gone.
- **A guest's requests are checked as every other is** (`main.guest_may`): within reach of the
  host's picture of them, and not more often than a few a second.

## 5. Sitting: the first verb, and the pattern for the rest

### Where the seats are

In this order:

1. **Said by the thing or its kind**: `"seats": [{"pos": [x, y, z], "yaw": 0}]` (exact places), or
   `"seats": {"height": 0.45, "each": 0.55, "back": "-z"}` (laid along its longer side at that
   height, one every `each` metres, at least one; the sitter looks away from `back`). `false`: none.
2. **A marker in a scene**: a node with `core/blocks/seat.gd` (new, a `@tool` script like
   `core/blocks/spawn.gd`) in a block scene or a model's scene: a pew, a bar stool, a hall's bench
   that is part of a building. Its place is the seat, its -Z the way the sitter looks.
3. **Found from the shape**: any solid box whose top is flat, between `sit.top` (0.30 to 0.60 m)
   above the thing's foot, at least `sit.wide` (0.40) by `sit.deep` (0.28), with nothing of the same
   thing over it. Seats one every `sit.each` (0.55) along it. The sitter looks away from a higher box
   of the same thing behind the top (a back, a shelter's wall); with none, towards the side they
   came from.

A loose thing offers its seats only while it stands upright (its up within 20 degrees of the
world's) and is still. The numbers and the pose are the person's: `"sit": {"top": [0.30, 0.60],
"wide": 0.40, "deep": 0.28, "each": 0.55, "reach": 1.6, "time": 0.35, "pose": "sit"}` in
`on_foot.json`, beside `crouch` and `swim`; the pose `sit` is new in `figures/person.json`.

### A seat's name

One string, the same on every machine, that each can turn into a place by itself:

| Seat on | Name | Its place is |
|---|---|---|
| a street thing | `s:<cx,cz,n>:<i>` | `city.street_things(cell)[n]`'s place (known from the map alone, even for a block not built) times seat `i` |
| a loose thing | `p:<the entity's name>:<i>` | the thing's place now times seat `i` |
| a scene's marker | `m:<cx,cz>:<the marker's path in the block>` | the block's place times the marker's |
| a seat in something walked in (a train's car, a bus) | `a:<its name>:<i>` | the car's place now times seat `i` |

Because a sitter is always drawn at *the seat's place worked out here*, never at a place sent over
the network, someone seated on a moving train is exactly on the seat on every machine, as
`core/aboard.gd` already does for someone standing in it.

### Sitting down, for a player

- **The offer.** On foot, hands free of a carried thing, alive: the nearest free seat within
  `sit.reach` that the body faces (within 55 degrees, as talking uses) shows `[E] Sit` at the foot of
  the screen, the key read from the bindings. A car's door or a board in reach and faced wins if it
  is nearer; `core/player.gd`'s `_use` already picks the nearest of cars and boards, and seats join
  that one list. (Job 5 puts every use of the key through one list.)
- **The press.** The player's own machine sits them at once: stance `sit` (the stance is already
  shared and poses the figure), their body put on the seat over `sit.time`, their collision with the
  seat's thing off. It asks the host (`request_sit(name)`).
- **The host** checks: reach, the seat free, its thing still there and upright, the asker on foot
  and alive. It writes `seats[name] = who` in the table `core/seats.gd` keeps (new; a keeper like the
  bed's) and shares it. Refused (someone was first): the asker is told and stands up where they were.
- **Seated.** The body does not move by itself; the view turns freely; free hands. Each step every
  machine puts each sitter at their seat's place. A sitter keeps their own body's shape for bullets
  and cars.
- **Getting up**: the use key, jump, or holding a direction for 0.15 s. They stand 0.5 m in front of
  the seat; if there is no room there, to a side, then behind (the test a car's `exit_spot` makes).
  Drawing a weapon stands them up first. The host frees the seat when told, and by itself when the
  sitter dies, leaves the game, or is more than 1 m from the seat in its own picture (a seat is never
  left taken by nobody).

### While seated

- **Shot**: harm as on foot. A player stays seated unless killed or knocked down; then the seat is
  freed and the ragdoll starts from the seated pose.
- **Run over.** The car meets the seat's thing first. Under its `loose_at`, the bench stops the car
  and the sitter is unhurt. At or over it, the bench comes loose, and the host throws every sitter
  off (`thrown`, `core/npc.gd`; a player by the same push the run-down rule gives) with the run-down
  harm for that speed.
- **The seat goes**: its thing broken, knocked loose, burned, or its block's thing gone: everyone on
  it is stood up. **A loose seat that is sat on is frozen** by the host (a chair does not skid out
  from under someone) and cannot be picked up; any blow that would move it (a car, a blast) frees it
  and unseats the sitter first.

### People sit too

On the host, in `mods/base/scripts/ambient.gd` (walkers) and `people.gd` (people with a day):

- **Who and when**, from personality in data (`mods/base/people/`): each person has `sits`, 0 to 1
  (how readily: high for the old, the tired, the drunk, someone waiting; low for someone hurrying or
  on a job). A walker passing within 6 m of a free seat sits with that chance, drawn from their own
  number so a test can repeat it. Someone at a bus stop takes the shelter's bench before standing. In
  rain only a seat under a roof is taken.
- **How long**: 20 to 120 s, by the same draw; a person with a day keeps to it.
- **What gets them up**: everything that alarms them now (`hear_shot`, `see_fight`, `see_harm`,
  `back_off`, `hurt`) unseats first and then does what it did; rain starting; their bus; being
  spoken to does not (they answer seated).
- **Guests** see it through the same table (the value is the person's name instead of a player's
  number) and the same pose.

### As built in job 2 (item 186, Iteration 382)

`core/seats.gd` holds the table and the names (`s:` and `p:` only; `m:` and `a:` wait for job 12). Two
numbers were added to `sit` in `on_foot.json`: `drop` (0.82 m, the feet under the seat's top, so the
hips rest on it) and `hold` (0.15 s, a direction held to get up). "More than 1 m from the seat in its
own picture" became "not in the stance `sit` a second after the seat was given": every machine draws a
sitter at the seat's place, so the host's picture of a sitter is always on the seat. A sitter's body
faces the way the seat looks while the view turns freely; a seat with no way (`any`) faces the thing's
own -Z. `tools/sit.gd` (`--sit`) is the check; the host starts the late joiner itself.

### As built in job 3 (item 187)

Seated, and something happens, all decided on the host in `core/seats.gd`:

- **Shot**: harm as on foot (nothing changed: `core/combat.gd` already hurt a sitter as anyone). A
  blow that floors throws a player by `shove`, and `shove` now stands a sitter up first (from where
  there is room by the seat). Killed seated: every machine lets the body off the seat before the limbs
  go limp, at the place getting up would stand them (`core/player.gd`, `_off_seat_dead`): a seated
  body's feet are 0.82 m under the seat's top, so a ragdoll started there began 0.4 m in the ground.
  The design says "the ragdoll starts from the seated pose"; `core/limp.gd` straightens every figure
  before it goes limp, so the smaller change was the place, not the pose.
- **Run over**: the run-over in `core/combat.gd` asks the seats first (`car_meets_sitter`). Under the
  seat's thing's `loose_at` the sitter is not run over at all (the thing stops the car); at or over it
  `knock_loose` throws every sitter on that thing off with the run-down push and harm for the car's
  speed (`combat.run_over_player`, the same as for someone standing) and lets a loose thing go with
  the car's way. A car that touches a held loose thing at or over its `loose_at` knocks it loose too
  (`core/vehicle.gd`, `_on_touched`), and keeps the speed the two share by mass. A loose thing has no
  `loose_at` of its own (0), so any car moves a sat-on chair and throws its sitter; a street bench's is
  the anchored rule's (9.02 m/s for the bench). **A street bench itself stays put until job 8**: its
  sitters are thrown all the same.
- **Held still**: a sat-on loose thing is frozen while anyone sits on it, and let go as it was (a thing
  a player froze stays frozen) 0.5 s after the last sitter leaves, so no body is still inside it then.
  It cannot be picked up (`core/prop.gd`, `grab_begin`). Carried off or moved by anything else more
  than 0.25 m (a mod, a blast), its sitters are stood up (`put_off`) and it is let go.
- Getting up's room test no longer leaves out the seat's own thing: a body left 5 cm inside a loose
  bench threw it across the street the moment it was let go.
- Not done here: a blast moving a sat-on thing frees it only by the 0.25 m test above, not "first";
  people sitting (job 4).

### As built in job 4 (item 188, Iteration 407)

People sit, on the host, in `core/npc.gd` (the walker's side: choosing, walking to the seat, sitting,
getting up) and `core/seats.gd` (the rule: `choose_for`, `person_leaves`, `person_sit`,
`person_stood`), not in `ambient.gd`: every person on foot is a `core/npc.gd`, so one place covers
walkers, people with a day and those waiting for a bus. The numbers are `sitting` in
`mods/base/people/sitting.json`; a kind's file can say `sits` (officers and soldiers 0), spawn data
for one person. Differences from section 5:

- **Ships off for walkers**: `sits` is 0 and `waiting` 0 in the file, so nobody sits until a mod (or
  a later item) sets them; `tools/sit_people.gd` sets both to 1. With walkers sitting
  (`[0.0, 0.6]`), the `walkabout` check counted the seated as stuck (8 of 60) and the `bus` check
  saw a bus touch a person at 0.1 m/s; those checks have to learn about sitters first.
- The draw is per person *and seat* (`Figure.number_for(person, "sit " + seat)` against `sits`),
  so the same person passing the same seat decides the same; it is not one draw per pass.
- A seated person is frozen (kinematic) on the seat's place each step; the alarms' guards let a
  sitter through, and a sitter alarmed stands (by the seat, where there is room) and then does what
  alarmed them. What they got up for is kept (`stood_for`): `shot`, `car` (dodge), `fight`, `fire`
  (back_off), `harm`, `hurt`, `thrown`, `taken`, `time` (stay over or hours over), `rain`,
  `stranger`, `bus`, `moved`, `gone`.
- A player may sit on a person's seat: the host gives it to the player and stands the person up.
- The shy (nerve under `shy_below`) never sit beside someone, and get up if someone sits beside them.
- In the rain a seat more than `cover` open to the sky is passed by, and its sitter gets up.
- Not done: a person with a day keeping their stay to it (the hours and the stay are all there is).

### What every later verb copies from this

1. The rule finds where the verb applies, from data; a kind or a thing can say otherwise.
2. The thing gets a name every machine can resolve by itself.
3. The player's machine does it at once; the host decides; a small shared table holds the truth.
4. Everything that can end it is the host's, and nothing is left held by nobody.
5. People use the same table by the same rule.
6. A check that plays it on two copies, and fails with the rule taken out.

## 6. One offer at a time

`core/offers.gd` (new), on each machine for its own player, ten times a second: every provider
(cars, boards, seats, doors, beds, chests, wardrobes, the lever, people to talk to, things to pick up)
gives its candidates within reach as `{verb, label, action, at, hold, do}`. **One wins**: what the
crosshair is on; else what the body faces, the nearest; else the nearest. One prompt is shown; one
press does that one thing. A held use (taking a home) is the offer's `hold`. Talk keeps its key on
the keyboard and can share the use button on a pad (a person faced before a car), which Iteration
366 planned and had no way to do. In a car or an aircraft the only offer is getting out, so it costs
nothing there. The ten readers of the key move over one at a time, each with its own check kept
green; it is a job of its own (job 5) because a slip in it breaks things that work today.

### As built in job 5, first part (item 189)

`core/offers.gd`, a child of main on every machine. Cars, boards and seats are its own providers
(the old `use_pick` list in `core/player.gd` is gone; `use_pick()` now asks the offers). Talking
joins through the group `offer_providers`: any node there with `offers_for(player)` adds its offers,
so a mod's verb joins the same choice. The facing angle, how often it looks and a car's reach are
`offer` in `mods/base/movement/on_foot.json`. The one prompt is the offers' (the seats' and the talk
mod's own prompts are gone). The use key does the winner; the talk key does it only when talking
wins; with somebody faced and nothing nearer faced, the use key talks too (the pad's way, which has no
talk button). An open talk box is offered as "Stop talking", so the use key shuts it before anything
else. Not moved yet: the homes' readers (door, bed, berth, chest, hull, wardrobe) and the sluice's
lever, which still read the held key and draw their own prompts. The crosshair's pick is left for job
7: nothing offered today is aimed at. Check `--offers` (tools/offers.gd).

## 7. The cost

What is known (not measured in this design; nothing was run for it):

- Fixed things cost what they cost today: no body is added for an anchored thing, only a name on a
  box that exists.
- Loose things placed by blocks start asleep and send nothing until they move
  (`core/net_body.gd` sends only on change). The object limit rule (`base:prop_limit`, 400) bounds
  what players spawn.
- Jolt's own count of awake bodies reads 0 in this Godot (DEVLOG, the frames work), so the game
  counts for itself: `core/prop.gd` joins a group `props`, and the host counts `not sleeping`.

The budget, to be held by a check (job 11) and changed there if a measurement says so:

- **At most 64 loose things awake at once on the host.** Over that, the ones furthest from any
  player are put to sleep where they are (frozen if in the air and beyond 150 m, to settle when
  someone comes near). A car through a café's tables wakes about 25 for three seconds.
- **Knocked-loose twins** have no cap of their own: they are loose things like any other, under card B01's.
- **Frame time**: with nothing awake, the object code adds no more than 0.3 ms to a physics step;
  with 64 awake, no more than 2.0 ms (the Mac; `tools/frames.gd` reads the physics time). **The
  helicopter's standard flight (`tools/heli_frames.gd`) gets no worse**: the same count of frames
  over 16.7, 25 and 33 ms before and after, three flights each. It should be untouched by design:
  in the air nothing is offered, nothing is kicked, and the seats of a block are worked out only
  when a player on foot is within two blocks.
- **Records are worked out once a thing's file**, kept, and looked up after.
- **The network**: 64 awake things at the puppets' rate is the worst case; the check reads the
  `LINK` lines with a guest and says the bytes a second.

## 8. Against the bar

The best PS2-era sandbox: a car's seats to sit in and little else to sit on; lamp posts, hydrants
(with a jet), bins, post boxes and fences knocked down by a car and back when you looked away; no
carrying, no pushing, pickups as floating icons; doors by a cut or a loading screen.

Where this falls short of it until its jobs are done: the hydrant's jet (job 10); lamp posts (job
14); a thing to pick up off the ground (job 13). Where it will still fall short after them: sitting
down is a blend into one pose over 0.35 s, not an animation of sitting down; someone seated does
nothing (no paper, no smoke); nothing burns but a car until fire has a design of its own.

Beyond it: anything with a flat top at the right height is a seat without anyone marking it, on
every machine, for players and for people; a modder's thing works from its size and mass; light
things are carried and thrown, heavy ones pushed; a material gives every thing its own sounds, each a
file to swap; seats on a moving train; a guest sees all of it.

## 9. The jobs, in order

Each is one builder's item, small, with a check that fails without it.

1. **The kind table and the rule, read by nothing yet.** `core/kinds.gd` (pure: `Kinds.of(id)`,
   memoised), `mods/base/kinds/` (the hefts' files and the first kinds of section 2),
   `mods/base/materials/`, the three `like: rock` and the three `heft: static` words, `sit` in
   `on_foot.json` (numbers only), `mods/base/kinds/README.md`. Check `tools/kinds.gd` (`--kinds`,
   `KINDS: PASS`): every thing in every mod resolves with every field filled; the tables of section 3
   hold row for row; a made-up thing with only a size and a mass, and one with only a `solid`, get
   the records the rule promises; things near a bound are printed; the seats found are the ones
   listed in section 3. Shown to fail: a bound moved, a kind file taken away, the rule returning
   nothing. The load check. It changes no behaviour.
2. **Sit, for a player.** `core/seats.gd`, the pose, the offer in `_use`, the prompt, sitting,
   getting up, the table, a guest's view, street benches, loose seats, tops found by the rule. Check
   `--sit` on two copies: host sits, guest sits, both ask for one seat (one wins), the guest sees the
   host on the seat within 5 cm, getting up finds room, a seat is never left taken. Fails without the
   table.
3. **Seated and something happens**: shot, killed, run over under and over `loose_at` (until job 8,
   by a bench set loose by the test), the seat carried off, the loose seat frozen. `--sit` grows.
4. **People sit**: `sits` in the people's data, the walker's choice, the times, what gets them up,
   the shelter's bench, a guest's view. A check with a fixed draw.
5. **One offer at a time**: `core/offers.gd`; cars, boards and seats first; then talk (and the pad's
   shared button); then the homes' readers and the lever, one a commit.
6. **Walking into things** (after item 171 has landed): light things kicked aside and never stopping
   a walk, armful and heavy ones sliding, on host and guest. A course check.
7. **A prop's verbs come from its record**: `carry`, `throw`, `pick_up` by heft in place of
   `grabbable`; carrying an armful slows the walk; a rule "Strong hands" keeps today's toybox (any
   prop carried at any distance). See the question below.
8. **Anchored things come loose**: the key on each box, `rammed` for them, the twin set up from the
   street file, the cap, the mending. A check at speeds either side of `loose_at`, on two copies.
9. **What a shot does, by material**: the mark and the sound from the material; wood's health;
   `shove`. With item 169's finding on which hits count as crimes. Stand-in sounds synthesised, each
   a file.
10. **The hydrant's jet** when shot or knocked loose (the look asked of the PC).
11. **The budget's check**: the awake count and cap, the sleepers, the frame times, the helicopter's
    flight before and after, the bytes to a guest.
12. **Seats in scenes and in things walked in**: `core/blocks/seat.gd`; a train's and a bus's seats
    from their files. Placing markers in block scenes is asked of the PC.
13. **Things on the ground to pick up** (`pocket`): a dropped gun.
14. **Lamp posts** as anchored things (the light goes with the post).
15. **Fire on things** needs a design of its own before a job (what spreads, what it costs); the
    record's `burned` word is ready for it.

## Open for walaby

- **Should a person still be able to carry a dumpster?** Today any prop can be picked up and held
  at up to 10 m, whatever it weighs: that is the toybox. The rule would let a person carry up to 45
  kg and throw up to 12. Default taken: both, by the rule "Strong hands" (job 7), **on** as shipped,
  so nothing he has now is taken away; off, the weights count.
