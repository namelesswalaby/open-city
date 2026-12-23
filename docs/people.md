# People: what a person is, what they answer, and how the town's people come alive

*The design for queue item 248, written by Ada on the Mac, 2026-12-08. Nothing here is built yet: the
list of jobs at the end builds it. When a job changes the design, it changes this file in the same
commit. Everything under "today" was read in the code and the data at Iteration 454, not run; the
numbers on cost are Iteration 294's measurements.*

walaby, 2026-12-07 21:37: "id rather spend the time building up the npcs". And 14:34 the same day, what
the game is for: "a playhouse for the kids to make up their own stories in. so we dont really need
stories or quests as much as we need everything else that will support them". So the people are not
quest givers. They are the other actors in whatever a player makes up: they must answer what is done
in front of them, to them and to each other, and be seen doing things of their own.

## In one page

- **A person is already somebody** (a number gives the name, home, household, job, workplace, hours,
  evening and manner; the kind gives nerve and temper; the cast remembers what was done to them). What
  is thin is what they **do** (walk a loop, sit, wait for a bus) and what they **answer** (a shot, a
  blow, a death, a bump, a car). Everything they answer is a player: no person can so much as go after
  another person, because a foe is a player's peer id.
- **Two new forms, and no third.** A **reaction** is the answer to something that happens: a table in
  data, event by event, each an ordered list of answers of which the first that fits the person wins
  (the form `bumps.json` already has). An **errand** is something a person has chosen to do: one slot,
  a short list of steps made of the verbs the objects already give players (go, wait, sit, enter,
  queue, ride, carry). Anything alarming outranks any errand. New behaviour is one or the other,
  never a new branch in the person's step.
- **A doer is a body.** Whoever did something is a player (`by`, a peer id) or a person (`by_who`,
  their number), never one number for both: the two ranges overlap. With that, people fight, rob,
  help and chase each other, and a kind with rules of its own needs no change to the core.
- **One shared `pose`** shows what a person is doing on every machine (hands up, on the phone,
  filming, kneeling, talking, carrying), in place of one synchronised property for each look.
- **Nothing is lived out of sight.** An hour is two and a half real minutes and the game is a toybox (Iteration
  266): a person is whole while they have a body, their errand is drawn when the street puts them
  out, and only the cast outlasts them. No needs that tick, no schedule walked while nobody watches.
- **It costs almost nothing at rest**: reactions run only when something happens, errands think twice
  a second each, in turn. The limit on how many are whole stays what Iteration 294 measured: 300.
- **The order** (section 11): a gun pointed at somebody is answered; a person can go after a person;
  people walk out together. Those three are ready to queue.

## 1. What is there today

| What | Where | How it stands |
|---|---|---|
| Who somebody is | `core/people.gd`, `mods/base/people/{names,homes,jobs,evenings,manners}.json` | From their number alone, the same on every machine: name, household (1 to 4 at an address, one surname), job, the block they do it at, its hours, an evening's pastime, a manner (the drunk, 22:00 to 01:30). `People.place(who, hour)`: work, the evening's place, or home. |
| Who is on a street | `mods/base/scripts/people.gd` `who_for`, `ambient.gd`, `mods/base/hours/people.json` | A pavement gets first somebody whose place the block is at this hour. How many follows the hour's curve; where, the blocks' draw; people come out of doors at closing time and in the morning. |
| Character | `mods/base/npcs/pedestrian.json`, `mods/base/npcs/README.md` | `nerve` and `temper`, 0 to 1, each person's own; `fights_back` 0.3 of them, the boldest; `armed` 0.1. A mod's kind sets its own (Iteration 423). |
| Memory | `mods/base/scripts/people.gd` (the cast), `mods/base/people/deeds.json` | Up to 300 people something happened to: their deeds (who did it, which players saw), what they lost, dead or not, a grudge against a player. The wronged come back to their street and know the player again: the bold go for them, the rest run. The dead are replaced by a stranger. The card shows a player only what they were there to see. |
| A shot | `core/npc.gd` `hear_shot` | Runs, from further off the less nerve; an armed one with temper draws; a watcher or runner phones it in only if the shot passed near a person. |
| A fight seen | `see_fight`, the kind's `crowd` | Temper 0.75 and up joins against the player; nerve under 0.3 runs; the rest watch 6 to 12 s; the mild among them call the police 4 s later. |
| A death or a running-down seen | `see_harm` | Frightens within 14 m, by nerve. |
| Walked into | `mods/base/people/bumps.json` (Iteration 412) | Steps aside; run into, goes down and answers by nerve and temper: backs off, a word, a shove, fists. Household and party join; an officer comes over. |
| A car coming | `mods/base/people/road_sense.json` (Iteration 421) | Keeps out of the lanes except where roads meet; a driver slows, honks and asks them aside; they dodge. |
| Rain | the kind's `in_rain` | An umbrella by their own number, or a doorway to stand in. |
| Sitting | `mods/base/people/sitting.json` (Iteration 407) | Sits on a free seat by their own readiness, gets up for what alarms them. |
| Bus and metro | `mods/base/scripts/buses.gd`, `core/trains.gd` | People wait at a stop (the bench first), walk to the door, ride a number of stops, get off. Riders stand and sit aboard the metro. They are put there by the service, not by wanting to go anywhere. |
| Talk | `mods/base/scripts/talk.gd`, `mods/base/talk/talk.json` | A player faces somebody and presses talk: one line of 52, picked by role, job, mood (from nerve and temper), manner, hour, weather and what they lately saw or heard. The afraid, the angry and the armed decline. |
| Shown to a guest | `core/npc.gd` `_net_extras` | Twelve shared properties beside where the body is: `manner`, `lost`, `limp`, `guard`, `strikes`, `parries`, `drawn`, four for riding, `sitting`. Nerve, temper, fear and anger are the host's alone. |

### Against the bar: where today falls short

The bar is the best PS2-era crime sandbox. Its people walked, stood about in twos and threes, fled,
fought back, put their hands up or ran from a gun, were pulled from their cars or drove off, fought
*each other* (rival groups, a man who took offence), were arrested by police who chased people other
than the player, gathered round a body, and threw remarks at the player unasked.

| | The bar | Today | Short by |
|---|---|---|---|
| Identity and memory | none: nobody was anybody | name, home, job, a cast with grudges | **ahead** |
| Hours | fewer people at night | a town that keeps hours | **ahead** |
| Fear of a shot, a blow, a death | yes | yes, by nerve | level |
| A gun pointed at them | hands up, cower or run; a driver gets out or floors it | **nothing until it is fired** | a whole reaction |
| People against people | brawls, rival groups, police after others | **none: a foe can only be a player** | the mechanism itself |
| Out together | pairs and groups standing, talking | everybody walks alone (`party` is read by the bump answers but nothing in the street sets it) | pairs, groups |
| A body in the street | a crowd gathers, somebody comes for it | they run, then walk past it | gawkers, a helper |
| Remarks unasked | at a bump, a car, a gun, each other | only the bump's word | barks |
| Talked to | later games of the era: a kind or a rude answer | one line, no answer back | a reply, and its price |
| Things of their own | smoke, carry shopping, hail a ride, sit | sit, shelter, wait for a bus | going into shops, carrying, standing about |
| Crossing | wait at the kerb, more or less | never look: the cars do the avoiding | looking |
| Queues | none | none | level (a queue is beyond the bar) |
| A guest sees it | not applicable | the body, the guard, a gun, sitting | a look for each new answer (`pose`) |

## 2. The ten rules (where a mistake would multiply)

- **P1. One ladder, written down.** A person's step (`core/npc.gd` `_physics_process`) already
  decides in a fixed order, and that order is the rule: **dead, carried or aboard, down, thrown or
  bumped, a reaction in hand, stepping aside, an errand, the weather, a seat, the path**. A reaction in
  hand is today's `angry`, `scared`, `watching` and the phone call, in that order. Everything new is
  a reaction or an errand and takes its rung; nothing adds a rung, and an errand never outranks a
  reaction.
- **P2. Reactions are a table** (section 4): `mods/base/people/reactions.json`, read by one static
  reader, `core/reactions.gd`. An event has an ordered list of answers; the first whose conditions the
  person meets is theirs. The answers' verbs are few and live in `core/npc.gd`; the table only picks.
  The kind's `crowd` and `bumps.json`'s `answers` are the same idea written twice: they move onto the
  table one event at a time, each move holding its old check unchanged.
- **P3. An errand is one slot** (section 6): `errand` on the person, `{name, steps, i, since}`, host
  only. The steps are the objects' verbs (`docs/objects.md`), so a thing a player can sit on, enter or
  queue at is one a person can. An errand is dropped whole by any reaction and not taken up again:
  the person goes back to the path (`_rejoin`), and may draw another later.
- **P4. A doer is a body, and the two kinds of number never meet.** A player is a peer id; a person
  is their number. Peer ids are random up to 2,147,483,647 and residents count up from 1,000,000,000
  (`People.FIRST`), so one field holding either would sometimes name the wrong one. Everywhere a doer
  is written or passed: **`by`** is a peer (0: none) and **`by_who`** a person (0: none); on the host,
  where a body is wanted, the body itself is passed. `foe` (a peer) gains `foe_body`.
- **P5. One shared `pose`.** A word, set by the host, shared like `guard`: `""` or a pose named in
  `mods/base/people/poses.json` (`hands_up`, `phone`, `film`, `kneel`, `talk`, `carry`, `cower`).
  Each machine shows it. No new synchronised property for a look after this one. How a pose looks is
  the PC's (the lanes); the Mac ships a stand-in for each (arms turned at the shoulder), so the
  behaviour can be built and checked first.
- **P6. Nothing is lived out of sight.** No needs that fall with time, no person walked while no
  player is near, no errand kept for somebody who has been let go. What outlasts a body is the cast,
  and only for those something happened to.
- **P7. Thinking is by event and by turn.** A reaction costs nothing until its event; the host tells
  the people within the event's reach, as `hear_shot` and `see_fight` are told today, and nobody looks
  for events themselves. An errand's step runs every `think_every` seconds (0.5), each person's turn
  set off by their number, so 300 people are ten steps a frame, not 300. Sight between people is one
  ray when an event asks, never a sweep.
- **P8. A kind may have rules of its own, in its file** (section 10): its own `reactions` and
  `errands` (replacing the base's event by event, name by name), `traits` that conditions and talk
  lines can ask for, the hours it is out and how many of it. An answer the core has no verb for is
  handed to script mods as an event. So a new kind of person is a file, and at most a script.
- **P9. Memory is the cast and nothing beside it.** What somebody holds for or against a player is
  one number, `regard`, in their cast record (section 3). No second store in talk, in the police or in
  a later script. It is keyed by a player's lasting id, not the peer id of one visit (the builder
  checks first whether a guest who rejoins keeps theirs; the grudge has the same question today).
- **P10. Every answer is an event and has a check.** Each reaction emits `person_reacted {entity,
  event, do, by, by_who}`; each errand `person_errand {entity, name, step}`. The checks, the soak and
  script mods read those and nothing private. Every check has a made fault that turns it red.

## 3. What a person is

| Part | From | Today | To add |
|---|---|---|---|
| Name, household, home | their number | yes | nothing |
| Job, workplace, hours, evening | their number, `jobs.json`, `evenings.json` | yes | nothing; shopkeepers (item 234) stand where their job is |
| **Who they know** | their number | the household (bumps) | `People.knows(a, b)`: `"household"`, `"neighbour"` (same block), `"workmate"` (same workplace), or `""`. A pure function, the same everywhere, nothing stored. Used by reactions (`knows`), by who is put out together, by greetings. |
| **Who they are with** | the street (`party` in spawn data) | read, never set | the street puts some out in twos and threes (job 3) |
| Nerve, temper, fighter, armed | their kind and number | yes | nothing: every new answer is picked by these |
| **A want** | drawn when put out | none | an errand (section 6), by job, hour, place and their own number |
| What was done to them | the cast | deeds, lost, dead, grudge | `regard`: player's lasting id -> -1 to 1. Harm lowers it by the grudge's weights; a kind word, help given and (later) trade raise it a little. The grudge is its low end and stays as it is until a builder folds it in. `met`: how often that player has spoken to them. |
| **Traits** | their kind | none | `"traits": ["..."]`, words with no meaning to the core, for conditions and talk lines (section 10) |

**Wants, not needs.** A person does not get hungrier. When the street puts them out, they are given
at most one errand that suits who they are and the hour: a baker at 04:00 is going in to work, a
shop assistant at 18:05 is going home, a drinker at 21:00 is making for the pub, somebody with
nothing on is out for a walk and may stop in a shop. That is what can be *seen* in a day that lasts
an hour, and it is what the bar's people did: small acts, not lives.

## 4. How they react

### The form

    mods/base/people/reactions.json
    { "about": "...",
      "reactions": {
        "aimed_at": {
          "within": 14, "sight": true, "after": 0.4, "again_after": 6,
          "answers": [
            { "do": "draw",     "armed": true, "temper_from": 0.6 },
            { "do": "hands_up", "nerve_below": 0.45, "secs": [6, 10], "then": "flee" },
            { "do": "flee",     "nerve_below": 0.75, "calls": 8 },
            { "do": "word",     "temper_from": 0.6, "words": ["Put that away.", "Go on, then."] },
            { "do": "back_off", "secs": [4, 6] } ] } } }

- **An event's own keys**: `within` (metres), `sight` (a clear line is needed), `after` (seconds it
  must last before it counts), `again_after` (the same person does not answer the same doer again
  sooner), `most` (how many answer one event, the nearest first; the rest see nothing).
- **Conditions** (all given must hold): `nerve_below`, `nerve_from`, `temper_below`, `temper_from`,
  `fighter`, `armed`, `knows` (the victim is one of theirs: `"household"`, `"party"`, `"any"`),
  `regard_below`, `regard_from`, `manner`, `trait`, `job`, `hours`, `share` (their own fixed number
  is under it: the same people every time, Iteration 266's R4), `sitting`, `aboard`.
- **Answers** (`do`), the core's verbs. Those marked * exist today under another name:
  `flee`* (`scared`), `back_off`*, `watch`*, `call`* (the phone, `calls` seconds later), `fight`*
  (`go_after`, with `fists` or what they carry), `draw`*, `shove`*, `word`*, `dodge`*, `nothing`;
  new: `hands_up` (stands, pose `hands_up`, while the cause lasts and `secs` after), `cower` (down on
  their heels where they are), `film` (stands off at `from` metres, pose `film`: a filmed crime is a
  seen crime even if the filmer then runs), `gather` (walks to a ring round the place and watches),
  `help` (goes to the one who is down, pose `kneel`; a person down and not dead gets up sooner),
  `give` (drops what they hold), `ask` (emits `person_asks {entity, event, do}` for a script mod: the
  way a verb the core does not have is added). `then` names what follows when the answer ends.
- **Who may answer**: only somebody on the rungs below a reaction (P1): not the dead, the down, the
  carried. One already fighting or fleeing is not asked again, except by an event marked
  `"interrupts": true` (a shot interrupts watching).
- **A kind's own**: `"reactions": { "aimed_at": {...} }` in a kind's file replaces that event for
  that kind.

### The events

| Event | Told when | Today | The design |
|---|---|---|---|
| `shot_heard`, `shot_at` | a weapon fires; a shot passes within 2.5 m | `hear_shot`: flee by nerve, the armed draw, the call | as today, moved onto the table late (job 9): it works |
| `fight_seen` | a blow lands in sight | the kind's `crowd` | as today, moved onto the table (job 9); gains `film` for a share |
| `harm_seen` | somebody killed or run down within 14 m | flee by nerve | as today for the first seconds; then `body_found` |
| **`aimed_at`** | a player holds a ranged weapon on them, within 14 m, in sight, for 0.4 s | nothing | the table above: the bold and armed draw, the timid put their hands up and run when the gun moves off, most run, the hot say something. **Job 1.** In a car: job 10 |
| **`gun_seen`** | a gun is in a player's hand within 8 m, not pointed at them | nothing | most: `nothing`; nerve under 0.25: `back_off`; a word from the hot. Keeps a street from emptying because a player is armed |
| **`friend_hurt`** | one they know (`knows`) is hurt, knocked down or killed within 12 m, in sight | only for a bump (`_friends_join`) | temper or fighter: `fight` the doer, player or person (needs job 2 for a person); nerve under 0.3: `flee` and `call`; the rest: `help`. **Job 4** |
| **`body_found`** | a body lies still, the danger 10 s gone, within 12 m | they walk past | a `share` `gather` at 4 m and watch; one calls; a share `film`; somebody who knows them `help`s (kneels). At most 6 a body. **Job 5** |
| `bumped` | Iteration 412 | `bumps.json` | as today; moved onto the table (job 9) |
| `car_close` | Iteration 421 | dodge, step aside | as today; gains a `word` after a near miss |
| **`car_taken`** | a player opens the door of a car somebody is driving, or aims at its driver | the driver is put out and is a walker | by nerve and temper: gets out with `hands_up`; drives off; gets out and `fight`s. **Job 10** (the builder reads `core/vehicle.gd` first: some of this may be there) |
| **`robbed`** | a player holds `aimed_at` on somebody with their hands up, and asks | nothing; **the game has no money** | `give`: they drop what they carry. The pocket they drop, and the till a keeper gives up, are `docs/economy.md` (its job 8) |
| `knew_again` | somebody with a grudge sees that player | go for them, or run | as today; with `regard` (job 11) the other end too: a greeting by name |
| `spoken_to` | talk | a line or a refusal | section 5 |
| **`person_fights`** | a person goes after a person in sight | cannot happen | as `fight_seen`, with `by_who`: watch, a share film, friends of either join. Comes with job 2 |

**Who is told the police.** A call about a player raises that player's heat, as today. A call about
a person (`by_who`) brings an officer to stand by, as the bump's officer does (`_officers_see`);
arrests of people are the police's design, not this one.

## 5. How they talk and are talked to

Today a player gets one fitting line for one press, and that part meets the bar. Three things are
missing.

1. **Barks: lines said unasked.** `mods/base/talk/barks.json`: for an event, lines with the same
   conditions as `talk.json`'s (`mood`, `job`, `manner`, `hours`, `weather`) plus `regard_*`, `knows`
   and `trait`. A reaction's `word` takes its line from there. Shown as words over the head on every
   machine in earshot (the first thing its builder checks is whether a guest sees today's bump words;
   only `npc_word` on the host was found). Kept rare: one bark a person every 8 s, one in a player's
   earshot every 3 s, the nearest first. Events worth a bark: `aimed_at`, `gun_seen`, `car_close`,
   `bumped`, `body_found`, rain starting, a greeting to one they know walking by (`knows`, by name:
   "Morning, Edie."). Each line may name a `sound` (a swappable file); none ships until walaby says
   what the voices are (the DEVLOG's questions).
2. **A reply.** After their line, two offers on the offers' key: a kind word and a rude one, both in
   data. A kind word raises `regard` a little and gets a warm line from most; a rude one lowers it and
   is a `bumped`-like event (`insulted`) answered from the table: the timid back off, the hot shove or
   fight. A player can start a fight, or a friendship of sorts, with words. That is a story.
3. **Lines that know more**: `talk.json` conditions `errand` ("Waiting on the bus. Again."), `met`
   (the first time, and "You again."), `regard_below` and `regard_from`, `trait`, and `knows_of`: a
   deed done to one of their household that the *player was seen doing* ("You're the one who hit
   Edie."). Household only, and only deeds with a witness: word does not travel further than that
   (walaby's own interest in news that reaches people late was left out of this game on purpose).

They also talk **to each other**: people out together stop and face one another with pose `talk`
(job 3), and a greeting bark passes between two who know each other. No conversation is modelled.

## 6. How they move

**Errands.** `mods/base/people/errands.json`:

    { "name": "Looks in a shop", "who": { "share": 0.25 }, "hours": [8, 18], "near": "shop_open",
      "steps": [ {"go": "doorway"}, {"go": "inside", "spot": "browse"}, {"wait": [10, 40], "pose": ""},
                 {"go": "doorway"}, {"go": "path"} ],
      "give_up": 60 }

A step is one of: `go` (to a named place: `doorway`, `inside`, `seat`, `stop`, `queue`, `path`, `home`,
`work`), `wait` (seconds, or `until` an event), `sit`, `queue` (stand in the line at a thing and move
up), `ride` (board what stops there and get off after so many stops), `carry` (hold a prop, pose
`carry`), `with` (another person: face them, pose `talk`). Places are found from the map and the
objects' records, never written per block. `give_up` seconds on one step drops the errand: nobody
stands at a door for ever. Sitting, sheltering and waiting for a bus work today and are *not*
rewritten as errands until one of them needs changing.

| | The bar | Today | The design | Job |
|---|---|---|---|---|
| Crowds | 10 to 20 in sight | 60 by rule, 300 at most, a far crowd beyond | no more bodies; more variety in what each does | |
| Out together | pairs, groups standing | alone | `"together"` in `hours/people.json`: a curve, the share put out as a party of two or three (household first, then `knows`); they walk abreast, fall into file where it is narrow, stop to talk; a fright scatters them | 3 |
| Standing about | smoking, leaning | the drunk stops and sways | errands with a `wait` and a pose: at a wall, a corner, outside the pub in its hours | 6 |
| Into shops | few went in | nobody goes in | "Looks in a shop": interiors are seamless, a shop's opening is a doorway, so this is a walk. Nobody enters a shut shop (`hours/shops.json`). Frightened inside, they make for the doorway first (`make_for`) | 6 |
| Carrying | shopping, a case | an umbrella | `carry` on the way out of a shop, by share | 6 |
| Crossing | wait at the kerb | walk across; the cars slow | `road_sense.json` `"cross"`: at lights, wait for the cross street's red; elsewhere look `look_secs` for a gap; a share by nerve never waits | 8 |
| Queues | none | none | a thing's record gives a line (`queue: {from, along, gap, most}`), a rule for kinds that have one (a counter, a bus's door). People take the last place and move up; a player standing in it is waited behind. Beyond the bar: after the rest | 12 |
| At a stop, onto a bus or train | boarded taxis and buses in the later ones | put at the stop by the service, board, ride, get off | the service's people become people with the errand "Takes the bus" (a resident going to or from work), so the one who gets off walks on to somewhere. Only when buses are next touched | 12 |

## 7. How a guest sees it

The host decides everything here; a guest's machine draws.

- **The body** goes as it does (a `MultiplayerSynchronizer` each, no distance filter).
- **`pose`** (P5) is the one new shared property. `hands_up`, `kneel`, `film`, `talk`, `carry`,
  `cower`, `phone` all ride on it. It changes a few times a minute at most.
- **Words** go once, when said, to the machines in earshot.
- **Never sent**: nerve, temper, regard, the errand, the reaction's reasons. A guest sees what a
  person does, not why; the card still shows only what that player saw.
- **Every job's check has a guest's half**: what the guest's copy shows within a second of the
  host's (the `--guestsees` form, Iteration 437): the pose, the place within a metre, the words.

## 8. What it costs, and how many can be whole

Iteration 294 measured the crowd on this Mac, a host and a guest, headless:

| people | processor a frame, mean | physics a step | the host sends one guest |
|---|---|---|---|
| 60 | 5.3 ms | 4.8 ms | 157 kB/s |
| 300 | 9.0 ms | 8.2 ms | 398 kB/s |

So **a person costs about 15 microseconds a frame and 14 a physics step on the host, and about
1 kB/s to each guest**; most of the frame cost is the body, not the thinking. 350 just held 60 frames
a second, the rule's top is 300 and its default 60. Four guests at 300 people is some 1.6 MB/s of the
host's upload: **the network, not the processor, is what limits how many**, and the lever is a
distance filter on what each guest is sent (the backlog's "per-player interest"; job 13).

**Whole** means a body with all of this: reactions, an errand, memory. **Every body is whole**: there
is no cheaper middle kind, because a person who cannot answer is the thing being mended. The far
crowd (`core/far_crowd.gd`) stays what it is, shapes with no body, and nobody in it thinks.

The budget for everything in this document, held by checks:

- **At rest, at 300 people: no more than 0.3 ms a frame added on the host** (1 microsecond a person a
  frame). Errands: 300 people at 2 steps a second is 10 steps a frame at 60; a step is a distance
  and a comparison. Reactions: nothing until told.
- **An event tells at most 24 people** (the nearest), and at most `most` answer. A gunshot in a
  crowd of 80 does not run 80 answers in one frame.
- **`pose`: no more than 2% on a guest's kB/s at 300 people.** If the synchroniser sends it on every
  tick and not on change, the builder says so and it goes by a call when it changes instead.
- **`CROWD_CAP` (`--walkabout=crowd --crowd-steps=top` with a guest) stays PASS** after every job
  that touches the person's step. It is the sweep's already.

## 9. How a long soak shows it working (item 247, held)

`tools/soak.py --town` already runs a day in the town in an hour with a guest. From P10's events the
host adds, each minute:

    SOAK folk <min> out <n> errands <started>/<done>/<dropped>/<gave_up> reacted <n> by <event:do n ...>
              together <parties> idle <n> stuck <n> cast <n> regard <entries> barks <n>
    SOAK folkmatch <min> pose_differ <n> of <near> words <host>/<guest>

and the runner judges, over the whole soak:

- **Every errand in the data was started and done at least once**, and none gave up more often than it
  was done (a step no person can finish shows here).
- **Every event the soak's guest provokes was answered, by at least two different answers** (it
  already fires at people every 1.5 s; it also aims without firing, walks into people and stands by a
  body): a table whose first row always wins shows here.
- **Nobody is in one errand step past its `give_up`, and nobody is `idle`** (a body with no path, no
  errand and no reaction) for more than a minute.
- **By the hour**: errands follow the clock (no "Looks in a shop" at 03:00; "the pub" only in its
  hours); parties follow `together`.
- **Nothing grows**: the cast at or under `cast_most`, `regard` entries bounded by it, the lists'
  census flat (the soak's own judge).
- **The guest agrees**: `pose_differ` 0 for people within 40 m in nine samples of ten.
- **The frame holds**: worst frame and the guest's kB/s no worse than the soak before this design.

## 10. Kinds of people with rules of their own

A playtester's idea, for later: a handful of vampires, by night. The base game ships none, and
nothing above needs changing to make them, which is the test of P8. A kind's file may say:

    { "name": "...", "street_share": 0, "street_most": 5, "street_hours": [21, 5],
      "traits": ["nocturnal"],
      "reactions": { "aimed_at": { "answers": [ {"do": "fight"} ] },
                     "dawn":     { "answers": [ {"do": "flee", "then": "home"} ] } },
      "errands":   [ { "name": "Follows somebody alone", "steps": [ ... {"do": "ask", "what": "bite"} ] } ] }

- **`street_hours`, `street_most`**: when the street may put the kind out, and the most of it at
  once (beside `street_share`, Iteration 423). The hour's own events (`dawn`, `dusk`) are told to the
  kinds that list them.
- **`traits`**: words the core gives no meaning; conditions (`trait`) in reactions, errands, talk and
  barks ask for them. Other people can be given answers to a trait seen (`"fight_seen"` with
  `"doer_trait"`).
- **`ask`**: the one door for a verb the core lacks. The kind's script mod hears `person_asks` and
  does it with what the core gives every script: `go_after_body`, `hurt`, `pose`, the cast.
- Their target can be a person (P4): without job 2 a kind like this could only ever hunt players.

## 11. The order: builder jobs

Each is small, has a check that fails without it, and a guest's half. The first three are ready to
queue as they stand.

**Job 1. [bea] A gun pointed at somebody is answered: the reactions table and the shared pose.**
`core/reactions.gd` (static: `answer(event, facts) -> Dictionary`, the first answer whose conditions
`facts` meets; `conditions_met`; the kind's own table over the base's), `mods/base/people/
reactions.json` with `aimed_at` as in section 4, and a README line in `mods/base/npcs/README.md`.
On the host, twice a second for each player on foot with a ranged weapon in hand and the sights up
or the weapon raised: the nearest people within `within`, inside 12 degrees of the aim, in clear
sight, are told `aimed_at` once it has lasted `after`. The answers `draw`, `flee`, `word` and
`back_off` call what exists; `hands_up` is new: the person stops, faces the player, pose `hands_up`,
while the aim stays and `secs` after, then `flee`. New shared property `pose` (P5) with
`mods/base/people/poses.json` and a stand-in look for `hands_up` (both arms up); the PC betters the
look later. Event `person_reacted`. **Check** `tools/aimed.gd` (`-- --host --aimed`, both halves):
five people of set nerve, temper and arms on the test floor each give their row's answer; nobody
answers a gun in hand that is not pointed at them; nobody answers through a wall; the aim taken off,
the hands come down and they run; the guest sees `hands_up` within a second; `CROWD_CAP` unchanged.
Made faults: `--aimed-break=blind` (nobody is told), `--aimed-break=first` (the first row always
wins): each must end `AIMED: FAIL`. Files: `core/reactions.gd`, `core/npc.gd`, `core/figure.gd` (the
stand-in pose only), `mods/base/people/reactions.json`, `mods/base/people/poses.json`,
`tools/aimed.gd`, a line in `tools/sweep.sh`'s list.

**Job 2. [bea high] A person can go after a person.** P4 in the code. **Built in Iteration 605** (the bad day's brawl keeps its own path). `go_after_body(body, seconds)`
beside `go_after(peer)`; `_fight` and `_gunfight` take their quarry from `foe_body` when it is set
(a person: no car, no `in_car`); `hurt`'s `info` carries `by_who` when a person struck, `by` then 0;
the cast writes such a deed with `by_who` and the card reads "Killed by Edie Marsh."
(`deeds.json` gains `{who}`); no player gets heat for it. The struck person answers as they answer a
player's blow (fights back or runs, by their own numbers). `person_fights` is told to those in sight
and answered from the table with `watch` only (calls about a person wait for the police). One use in
the game, in data, so it is seen: `manners.json`'s drunk gains `"picks_fights": {"share": 0.15,
"within": 6, "every": [40, 90], "fists": true}`: now and then a hot-tempered drunk goes for another
person near, bare hands, and people stop to watch. **Check** `tools/brawl.gd` (`-- --host --brawl`,
both halves): one person sent after another reaches and strikes them; the struck one fights back or
runs by their fighter's number; a death is in the cast with `by_who` and no `by`; no player's heat
moved; a bystander watched; neither is stuck after it ends; the guest sees the guard and the blows.
Made fault `--brawl-break=peer` (the quarry looked up among the players only): `BRAWL: FAIL`. The
old checks that must not move: `tools/bumps.gd`, the crowd's (P68), `--folk`. Files: `core/npc.gd`,
`mods/base/scripts/people.gd`, `mods/base/people/{manners,deeds}.json`, `tools/brawl.gd`.

**Job 3. [bea] People walk out together.** **Built in Iteration 606.** `mods/base/hours/people.json` gains `"together"` (a curve,
the share of walkers put out as a party; 0.25 by day, 0.5 in the evening, 0.1 at night) and
`"party_size": [2, 3]`. `core/people.gd` gains `knows(a, b)` (section 3). The street
(`ambient.gd`, where it puts a walker out) puts the rest of a party beside the first: of the same
household if one is free, else one they know, else nobody (the party is not made). They share a
`party` word (the bump answers already read it). The first leads; the others keep a place 0.8 m to
the side, or behind where a look to the side finds a wall or the kerb. Every 30 to 90 s they stop
8 to 20 s, face each other, pose `talk` (the plain stand if job 1's `pose` is not in). A fright
scatters them, each by their own nerve, and the party is over. **Check** `tools/together.gd`
(`-- --host --together`, both halves): at 13:00 with the share at 1, parties are put out and every
member knows another; over 60 s of walking no member is more than 2.5 m from the party or in the
lanes; they stop and face one another; a shot scatters them and nobody is stuck 10 s later; at
share 0 nobody is in a party; the guest has each within a metre. Made fault
`--together-break=alone`: `TOGETHER: FAIL`. Looser or stricter: the load check's count of `DUMP`
lines must not change (parties count within the Pedestrians rule, not on top of it). Files:
`core/people.gd`, `mods/base/scripts/{ambient,people}.gd`, `core/npc.gd`,
`mods/base/hours/people.json`, `tools/together.gd`.

The rest, in order; Claudia writes each out when the one before lands:

4. **A friend hurt is answered** (`friend_hurt`; needs 2 for a person who did it). **Built in Iteration 614**
   (`tools/friend_hurt.gd`): fight, flee and
   call, or `help` (kneel). Check: a party of three, one struck, each of the three answers.
5. **A body in the street** (`body_found`). **Built in Iteration 615** (`tools/body_found.gd`): gather, call, film, kneel; at most six a body.
6. **The errand slot, and its first three**: "Looks in a shop", "Stands about", "Carries shopping
   home". **Built in Iteration 616** (`core/street_errand.gd`, `people/street_errands.json`, `tools/people_errands.gd`),
   with "Stands outside the pub" as a fourth. Check: by the hour, in and out, frightened out through the doorway, `give_up` works.
7. **Barks** (`talk/barks.json`), on every machine in earshot, rate held. **Built in Iteration 647**
   (`core/barks.gd`, `tools/barks.gd`); `gun_seen`'s lines wait in the data for its job.
8. **Crossing**: waiting for the lights or a gap, by nerve.
9. **The old answers onto the table**, one event an item: `bumped`, `fight_seen`, `shot_heard`. No
   behaviour changes; each old check passes untouched and the kind's `crowd` keeps working for mods.
10. **A driver at gunpoint, a car taken** (`car_taken`), after reading what `core/vehicle.gd` does.
11. **Regard and a reply**: the lasting id, `regard` and `met` in the cast, the kind and the rude
    word, talk lines that know more.
12. **Queues; the bus's people as people with an errand.**
13. **A distance filter on what a guest is sent** (the backlog's per-player interest): the one thing
    that raises how many can be whole with four guests.
14. **A kind's own rules** (`street_hours`, `street_most`, `traits`, its own `reactions` and
    `errands`, `ask`), with an example beside `mods/example_people/`. Whether vampires are in the
    base game is walaby's.
15. **The soak's lines** (section 9), with item 247.

## 12. What this design leaves out, on purpose

- **Needs, schedules lived out, people tracked off the street**: P6.
- **News that travels**: only a household knows, only of deeds that were seen.
- **Money**: its own design, `docs/economy.md` (walaby, 2026-12-07: an economy); this one only gives it
  somebody with their hands up.
- **Conversation trees, quests, people who give jobs**: the playhouse direction.
- **Police who arrest people**: the police's own design; this one only gives them somebody to come to.
- **How any pose looks**: the PC's.

## 13. Addendum: residents with a flavour of their own (walaby, 2026-12-10 15:49)

*Written in by Claudia, on the Mac. walaby's own text, headed as resident flavour in the manner of the colony sim
(the one items 318 and 319 learned from: ideas only, nothing of theirs). To be queued after Jobs 1, 2, 3 and 13 of
section 11. Not built.*

His words:

> **Goal:** Give residents distinct personalities, inspectable mood tags, and persistent NPC-to-NPC grudges without
> breaking Rule P6 (no off-screen ticking) or Rule P9 (bounded by the 300-person `cast`). Queue after `people.md`
> Jobs 1, 2, 3, and 13.
>
> 1. **Deterministic Traits (`mods/base/people/traits.json`):**
>    - `People.traits(who) -> Array[String]` returns 1-2 traits hashed from `who`, respecting mutually exclusive
>      pairs (`brave`/`skittish`, `hothead`/`mild`, `nosy`/`keeps_to_self`, `loyal`, `gossip`).
>    - Pure function: identical on all machines, zero save/network cost.
>    - Exposed to `reactions.json`, `barks.json`, `talk.json` via existing `trait` condition, and shown on the
>      inspect card.
> 2. **Event-Driven Thoughts (`mods/base/people/thoughts.json`):**
>    - Stored in the `cast` record as `thoughts` (max 4 per resident: `{id, delta, until_hour}`).
>    - Written only on events (`shot_heard`, `bumped`, `insulted`, `kind_word`, `friend_hurt`, `body_found`).
>    - Lazy-pruned on read (never ticked). Summed mood (-50..+50) applies a bounded offset to effective
>      `nerve`/`temper` during reaction lookup and displays on the inspect card.
> 3. **NPC-to-NPC `regard` (in the `cast`):**
>    - `regard` accepts `who:<id>` keys alongside player lasting IDs, capped at 8 entries per cast member.
>    - Updated by Job 2 (`by_who`) harm/help events.
>    - Two spawned residents within 8 m with `regard <= -0.5` trigger `knew_again` (bark, back_off, or fight by
>      temper/nerve).

### What it meets in what is built (Claudia; for whoever writes its jobs)

Nothing here changes his design; these are the joins a builder would otherwise find the hard way.

- **A mood with thoughts is already in the game** (item 318: `core/mood.gd`, `mods/base/people/moods.json`): a
  person's mood is the sum of the thoughts they are having (`heard_shot`, `saw_fight`, `saw_harm`, `knocked_down`,
  `shoved`, `hurt`, `friend_hurt`, rain, the small hours), each with a value, the seconds it lasts and a stack, weighed
  by nerve and temper, and at the low end a bad day (sulk, cry, fight, smash). It is worked out only while a player is
  within 60 m and is forgotten when the body goes. The addendum's part 2 is the half that is missing: a few thoughts
  that outlast the body, kept in the cast by the hour and read when the person is put out again. So it should be one
  system, not two: the kept thoughts are the same thoughts, by the same names, with a mark in `moods.json` for which
  are kept and for how many hours, rather than a second file with a second scale. (The built mood runs past -50; the
  -50 to +50 is then the kept part's limit and the size of its offset.) **Settled** (walaby, 2026-12-10 15:52, asked whether
  kept thoughts fold into the mood system in place of a second thoughts file: "Yes, one system"): no
  `thoughts.json`; the kept thoughts live in `moods.json`.
- **Nerve and temper are already each person's own numbers**, from their kind and their number. `brave`/`skittish`
  and `hothead`/`mild` would say the same thing twice, and could contradict it (a "brave" person with nerve 0.1). So
  those two pairs are read off the numbers (the top and bottom of nerve and of temper are the words), and the hash
  picks only among the traits that have no number yet (`nosy`, `keeps_to_self`, `loyal`, `gossip`). The function stays
  pure either way.
- **`traits` today belong to a kind** (section 10: words the core gives no meaning). A person's own traits are added
  to their kind's for the `trait` condition; the kind's stay.
- **`regard` is kept today on the body, by peer id** (`n.regard[peer]`, on a scale where a hurt is -15 and an
  officer turns at -30), not yet in the cast by lasting id on -1 to 1: that move is Job 11. Part 3 needs it first, and
  needs a lasting id for a resident (their number in the cast). So part 3 follows Job 11 as well as Job 2.
- **Events not yet made**: `insulted` and `kind_word` come with Job 11; `friend_hurt` as a reaction is Job 4,
  `body_found` Job 5. Parts 1 and 2 can start on the events that exist (`shot_heard`, `bumped`, the mood's
  `friend_hurt`) and gain the others as those jobs land.
- **The card is there already** (`core/person_card.gd`, the "who" control: a name, a job, what this player has seen;
  the host's answer, so a guest gets the same words). Claudia wrote here on 2026-12-10 that there was none: wrong,
  corrected the same day. What the addendum adds is lines on it (traits and the mood in words), and the card's own
  rule today is "nothing of their character: that is for the player to make out", so showing traits changes that rule
  on walaby's word. Section 7 says nerve, temper and regard are never sent: the lines are worked out on the host and
  sent as words. Item 434 (a medical history on the card) is its first new lines.
- **Cost**: part 1 is free as he says. Part 2 adds at most 4 short records to each of up to 300 cast members in the
  world file; part 3 at most 8 numbers each. Both are inside P9's bound; the soak's "nothing grows" line (section 9)
  gains `thoughts` and the `who:` entries.

### Its jobs, in order (each one small; queued one at a time after Jobs 1, 2, 3 and 13)

- **A. Traits**: the function, `traits.json`, the `trait` condition reading them, a check that two machines agree
  and that an exclusive pair never comes out together. **Built** (Iteration 648, item 455): `People.traits(who, nerve,
  temper)` takes the body's own nerve and temper (a manner moves them), so the drunk can be brave for an evening;
  the kind's `traits` (section 10) are not yet joined to a person's.
- **B. Traits and mood on the person card** (the card exists): their lines, in words.
- **C. Kept thoughts**: the mood's own thoughts, marked in `moods.json`, in the cast, pruned on read, the offset on nerve and temper at the reaction's lookup.
  **Built** (Iteration 649, item 456): `keep_hours` on `heard_shot` 2, `knocked_down` 6, `hurt` 8, `saw_harm` 12,
  `friend_hurt` 24 (the game's own hours); `"kept"`: at most 4, their sum held to +/-50, moving nerve down and temper
  up by at most 0.15 each, only where a reaction is looked up (`felt_nerve`, `felt_temper`); barks and the mood's own
  weighing still read the plain numbers. The kept thoughts do not yet join the mood a person comes back with.
- **D. Regard between residents and `knew_again`** (after Job 11).

