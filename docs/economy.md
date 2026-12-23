# The economy: where money comes from and where it goes

*The design for queue item 251, written by Ada on the Mac, 2026-12-08. Nothing here is built: the
list of jobs in section 12 builds it. When a job changes the design, it changes this file in the same
commit. Everything under "today" was read in the code and the data at Iteration 457, not run. Every
price, wage and fine below is a first guess that nobody has played: section 11 says how they are
judged and changed.*

walaby, 2026-12-07 22:19, asked whether the game should have money and ammunition: "we do need to
make money, but I was hoping it would be with an economy". And 14:34 the same day, what the game is
for: "a playhouse for the kids to make up their own stories in". So money is not a score and not a
reward for a mission. It is one more thing in the town that can be earned, carried, handed over,
hidden at home, stolen and lost, and it comes from somewhere a player can point at.

## In one page

- **Money is in places, not in the air.** A player has a **purse**. Every shop, pub and yard has a
  **till**. Every person has a **pocket**. Money on the ground is a **thing** with an amount. A player
  gets money only out of one of those and spends it only into one. Nothing pays from nowhere: no
  reward for a deed, no money floating over a body, no buyer with endless money.
- **The town's side is by the hour; the player's side is exact.** What a till holds and what a person
  carries are read from the clock by a rule (a till fills through its opening hours and is banked at
  closing; a person carries most just after work and less after the pub), plus an exact note of what
  players put in or took out today. Nothing ticks while nobody looks, and nobody's wages are paid coin
  by coin (the people's rule P6, `docs/people.md`: nothing is lived out of sight).
- **One mover.** One function on the host moves money between two named stores and writes a line in
  a ledger. Nothing else changes a purse or a till. So "money never appears" is a sum a check can do.
- **A sale needs a person.** The keeper behind the counter is the shop. Frighten them off or kill them
  and nobody serves you until that shop next opens. Hold a gun on them and the till comes out instead,
  a little each second, while the police are on their way.
- **Things are sold where they are.** To sell a fridge, carry the fridge to the pawnbroker. To sell a
  car, drive it onto the breaker's yard. A buyer pays out of its till, so a till run dry buys no more
  today. That one limit stands in for every hidden one.
- **Weapons are owned and rounds are counted** when the rule "Money" is on. A new player has fists and
  a little money. Off, the game is exactly today's: every weapon, endless, no number on the screen.
- **A guest's money is the host's to keep**: in the player's record in the world file, beside their
  home. A request never carries an amount or a price.
- **It stays a toybox**: no debt, no rent, no hunger, no prices that move, no income while away.
  Fists, a home, the bus and coming back from the dead cost nothing, so a player with nothing can
  always play.
- **The order** (section 12): the purse and the mover; a shop that sells; the table that judges the
  prices; weapons owned; rounds counted; a delivery for pay. Those six close the loop, and the rule
  ships off until they do.

## 1. What is there today

- **No money.** Nothing in `core/` or the script mods holds an amount (Iteration 455 looked).
- **Every weapon, endless.** All eight are in hand from the start, on keys 1 to 8, with no
  ammunition and no reload (Iteration 323). The spawn menu gives any prop or vehicle for nothing.
- **Shops keep hours** (`mods/base/hours/shops.json`, `core/hours_keeper.gd`): four trades (`shop`,
  `baker`, `pub`, `filling`), each with an opening span; a shut door is a solid shutter; a town person
  stands behind the counter of each open shop near a player (the keeper, marked `keeper` on the body);
  a shutter breaks under hits of 20 harm or more adding up to 50 (two blows of the bat, which does
  28), the bell rings, and that is the crime `break_in` when heard. There is nothing inside to take.
- **People have jobs and evenings** (`mods/base/people/jobs.json`, `evenings.json`): a job has
  hours and a kind of place, no wage; the pub's evening marks who `drinks`.
- **Caught costs a trip.** An arrest sends the player back (a hook, their home or the map's start),
  healed and wanted no more (`mods/base/scripts/police.gd`, `player_busted`). Death the same.
- **A home is free**: one each, taken by holding the use key at its door; a chest of 12 kinds of
  thing, 20 of each; a berth that keeps a vehicle (`mods/base/homes/`).
- **The world file already keeps each player** (`core/world_save.gd`): a record under the SHA-256 of
  the player's mark, with `seen`, `home`, `door`, `chest`, `berths`; written by the host only, part by
  part, with rules for adding a part. Every act at a home is a request the host answers from its own
  view (Iteration 216). That is the pattern the purse follows.
- **The bus, the metro and the ferry are free**: none of their files has a fare.

### Against the bar: what its games did, and where they fell short

What they got right, and this design keeps:

- Money always on the screen, and prices that do not move.
- Guns and rounds scarce at the start, so the first pistol matters.
- A shop held up pays more the longer you stay, and the police come while you wait.
- Being caught takes your guns. A respray loses the police.
- Work in a vehicle (fares, deliveries) that pays by how well it is done.

Where they fell short, and what this design does about each:

| The bar's games | Here |
|---|---|
| Money appeared: pay for a finished mission, a wad over every body whatever that person was, a shop that paid from nothing and was whole again round the corner | every coin comes out of a till or a pocket that has hours and remembers today (rule E1, E4) |
| By the middle there was more money than things to buy; property was the only sink | the same danger here, said plainly (section 13); the sinks are rounds, fines and bail that grow with the stars, dearer weapons, homes at a price |
| A death or an arrest cost a small fixed fee | a fine by the wanted level reached, guns in hand taken, a cell or bail (section 7) |
| A shop was a menu in a marker, always open; the keeper did not matter | the shop keeps hours and the keeper is the shop (E7) |
| You could buy but not sell, except cars on a list | anything with a worth is sold, by carrying it there (E8) |
| What a person carried had nothing to do with who they were | a pocket comes from their job's wage and the hour (section 4) |
| Property paid out while you were away | no income out of sight, on purpose (section 10) |
| One player | the host keeps every purse; money can be handed over by dropping it (section 9) |

Where **today** falls short of the bar is all of block F and half of C (`DEVLOG.md`, "The bar"): no
money, no shops that sell, no weapons found or bought, no cost to being caught.

## 2. The twelve rules (where a mistake would multiply)

- **E1. One mover.** `core/economy.gd`, on the host: `move(from, to, amount, why) -> int` takes up to
  `amount` from one store and puts exactly that into another, and returns what moved. Nothing else
  writes a purse, a till's note, a pocket's note or a cash thing's amount: no `purse += ` anywhere.
  It cannot make money: both ends are stores, and the only store that is not counted is `town`
  (section 3). Each move is a line in a ledger (a ring of the last 500, for checks and the bug report)
  and the event `money_moved {from, to, amount, why}`.
- **E2. Whole numbers.** An amount is an integer of the one unit. No halves, no floats, never below
  nought. A share of a price is rounded down for what a player receives and up for what they pay.
- **E3. One gate.** The rule `base:money` is read in one place, `Economy.on()`. Off, `Economy.charge()`
  answers yes and moves nothing, every weapon is owned and endless, and the purse is not drawn. No
  other script tests the rule, so "off" is today's game by construction, not by a hundred branches.
- **E4. The town by the hour, the player exactly.** What a till holds is `base(place, hour)`, a pure
  function of the trade, the district and the clock, plus `note`, an exact integer of what players put
  in and took out since it last opened. What a person carries is the same shape: a pure function of
  who they are and the hour, plus a note in the cast. Nothing is stepped by time. The notes are the
  only state, and they are dropped when the day turns over for that store.
- **E5. Every amount is data, in one unit, read through one reader.** `Economy.price(good, place)`,
  `Economy.worth(thing)`, `Economy.wage(job)`. Never a number in a script. A number that describes one
  good, prop, vehicle, crime or job lives in that thing's own file.
- **E6. The host decides, and a request names things, never sums.** `request_buy(place, good)`,
  `request_sell(place, thing)`, `request_work(place)`. The host looks up the price itself. The one
  request with a number, dropping cash, takes a step from a list in data and is refused over the purse.
- **E7. A sale needs a person.** Buying, selling and asking for work are offers (`core/offers.gd`)
  made by a keeper: alive, at their counter, the shop open, not fleeing, hands not up. No keeper, no
  trade, and no list opened from across the street.
- **E8. Things are sold where they are.** A thing sold must lie within reach of the counter, or a
  vehicle stand on the yard's pad, on the host's view. A thing bought that is a prop is put down at
  the counter. Nothing is sold out of a pocket dimension, so carrying is part of earning.
- **E9. No worth from nothing.** A thing from the spawn menu is marked `free` by the host and is
  worth nought to any buyer. A buyer pays out of its till and no further. A wage is paid out of the
  till of the place that owes it.
- **E10. Nobody is stranded.** No debt and no purse below nought. Fists, coming back from death, a
  first home, the bus, the metro and the ferry cost nothing. Work is on offer wherever a shop is open.
  A fine takes what is there and forgives the rest.
- **E11. Every move has a check, and every check a made fault.** The checks read the ledger and the
  events, nothing private. The sum of every counted store never changes except through `town`.
- **E12. What is kept is small.** In the world file: each player's `purse`, `weapons` and `rounds`; the
  tills' notes for today; a chest's `cash`. In the cast: a person's pocket note for today. No history,
  no accounts for the town's people, no prices remembered.

## 3. Where money is

| Store | Written as | Counted | What it is |
|---|---|---|---|
| A player's purse | `purse:<record key>` | yes | what they carry; in their record in the world file; a visitor's is in memory only |
| A till's note | `till:<building key>` | yes | what players have put in (+) or taken out (-) since it last opened |
| A pocket's note | `pocket:<who>` | yes | what was taken from (-) or given to (+) a person today; in the cast |
| Cash on the ground | `cash:<entity>` | yes | a thing (`base:cash`) with an amount; picked up with the use key |
| A chest's cash | `chest:<record key>` | yes | money left at home (job 10) |
| The town | `town` | no | everything out of sight: where wages come from, where the day's takings are banked, where fines go |

`town` is the honest name for the part that is not followed. When a till's note is dropped at the next
opening, or cash on the ground is cleared away, the mover closes it against `town`, so the ledger
still adds up. A check sums the counted stores and the net sent to `town`: that total is fixed from
the moment a world begins.

**Cash is a thing.** `base:cash` is a prop of the kind `pocket`, its amount in its spawn data, one
model for any amount at first. A player drops cash from the purse in steps (`drop` in `money.json`:
5, 20, 100); anybody picks it up with the use key ("Pick up $20"). That is how players pay each
other: no trade window. Cash lying with no player within 60 m for five minutes is cleared to `town`.

## 4. The town's side: tills and pockets by the hour

An hour is two and a half real minutes (Windows 721), so nobody can be watched earning a wage. What can be seen
is that the hour matters: the pub's till is fat at last orders and thin at eleven in the morning; a
clerk at five past five has the day's pay on them; the baker's is the till worth breaking into at
dawn.

**A till.** `mods/base/economy/trades.json`, a record for each trade of `hours/shops.json`:

    base(place, hour) = float
                      + sum of takings over the hours it has been open today
                      + night x the whole day's takings, once it is shut
    holds(place)      = max(0, base * the district's wealth + note)

- `float`: what is in the drawer when it opens.
- `takings`: for each open hour, a number or a curve in the form `core/hours.gd` already reads (the
  pub takes most from 19:00, when `evenings.json` sends its drinkers).
- At closing the day's takings are banked: `night` (0.2) of them stay in the drawer till morning. So a
  shop broken into at night is worth its float and a fifth of a day, and held up at five to closing it
  is worth the whole day.
- `note` is dropped when the trade next opens: the same moment a broken lock is mended.
- `wealth`: a district's file may say `"wealth": 1.5` (default 1): its tills and pockets are that
  much fuller. Prices do not change with it.

A till is not sent to guests and not stepped. It is worked out when somebody buys, sells, is paid or
holds the place up.

**A pocket.** Each job in `people/jobs.json` may say `"wage"` (for a game hour; `money.json`'s
`wage`, 15, where it does not). What a person carries:

    pocket(who, hour) = wage * the job's hours * pocket.share * phase * (1 +/- pocket.spread by their number)
    phase: before_work 0.4, after_work 1.0, after_evening 0.6 (an evening that drinks: 0.3)
    no job: wage * 8 * pocket.share * no_job (0.1)

So the same person carries the same sum at the same hour every day, a docker more than somebody with
no job, everybody least on the way home from the pub. The cast holds `pocket_note` and the day it was
written: somebody robbed this morning has nothing this afternoon. A person killed drops what their
pocket holds as cash where they fall, and nothing more.

**What people are seen to spend** is the people's errands (`docs/people.md`, job 6: "Looks in a
shop", "Carries shopping home") and the pub's evening. No money is moved for it: that is the curve.

## 5. What a player earns

Four ways, each out of a named store, and each by the town's hours.

**Work** (`mods/base/economy/work.json`). Asked for at a keeper ("Ask for work"), one piece of work
in hand a player. The form has a `kind`, so the first is not a dead end:

- `carry` (**the first built**): the keeper puts a marked crate on the counter and names an open place
  of another trade at least `least` metres off. Put the crate down at that counter and that place's
  till pays `base + per_100m x the distance`. On foot, with a trolley or in a van: the player's
  choice. The crate broken or lost, the place shut, or other work taken: the work is over, and
  nothing is owed either way. No timer and no failure screen.
- `fare` (later): somebody hails; drive them where they say; paid by the distance from their pocket,
  with a tip for a smooth ride.
- `route` (later): **a job taken**. Drive the bus's line by its timetable, or a lorry's round; paid
  for each stop reached, out of the depot's till.
- `piece` (later): the quarry in its working hours pays for each load through the crusher.

**Crime, and its risk.**

- **Holding up a till.** A gun held on a keeper puts their hands up (`aimed_at`, the people's job 1).
  After `till.after` seconds the till starts to come out: one cash thing on the counter whose amount
  grows by `till.rate` a second while the gun stays on them, until the till holds nothing. The crime
  `robbery` (heat 2) is reported at once. Leave early with a little, or stay for all of it.
- **Robbing a person.** Somebody with their hands up is offered "Hand it over" (the people's event
  `robbed`): they drop their pocket and run. `robbery` again, when seen.
- **Breaking in.** As today, through the shutter; now the till is there to empty, by the use key,
  at the night's worth. The bell and `break_in` as today.
- **Taking from the dead.** A body's pocket is on the ground beside it. An armed officer's weapon
  lies there too, with the rounds in it (job 5): the cheapest gun in town, at the price of
  `kill_officer`.

The risk is the police as they are, plus section 7: a fine by the level reached and the guns in hand
gone. A crime nobody sees or hears costs nothing, as today.

**Selling what is taken.**

- **The pawnbroker** (a trade) buys props. A prop's file may say `"worth"`; the pawnbroker pays
  `buys.share` (0.3) of it, out of its till, for a thing lying within reach of the counter.
- **The breaker's yard** (a trade) buys vehicles: `"worth"` in the vehicle's file, times its health,
  times `buys.share` (0.25), for a vehicle stood on its pad with nobody wanted in it. A vehicle kept
  in a player's berth belongs to them and is theirs to sell.
- **A weapon** is sold back to the gunsmith for `buys.share` of its price.
- A thing marked `free` (the spawn menu's) is worth nought. A till that is empty buys nothing.

The climb this gives, from data alone: fists and a little money; a bat; work, or a shutter at night;
a pistol; a till by day; whatever comes next.

## 6. What a player spends

A good is a file, `mods/base/economy/goods/<id>.json`: its name, its price and what it `gives`. A
trade lists the goods it `sells`. The offer at the keeper is "Buy": a short list, each line a
request.

| Good | `gives` | Where | First price |
|---|---|---|---|
| A weapon | `{"weapon": "base:pistol"}`: owned from then on | gunsmith | pistol 300, shotgun 700, SMG 1200, launcher 4000, power fist 2500; bat 30 and knife 40 at the shop |
| Rounds | `{"rounds": "base:pistol_rounds", "count": 24}` | gunsmith | 24 pistol rounds 24; 8 shells 24; a grenade 120 |
| Food and drink | `{"heal": 20}` | baker, pub, shop | loaf 2, pie 5, pint 4 |
| A thing | `{"prop": "base:skateboard"}`: put down at the counter | shop | by its worth |
| A respray | `{"respray": true}`: the car mended and recoloured; the wanted level gone if no officer saw it go in | garage | 200 |
| Armour, clothes | later goods; the form holds them | | |

- **Weapons owned.** A player's record holds `weapons` (the ids owned) and `rounds` (ammunition id ->
  count). The row on the screen shows what is owned. A weapon's file says `"ammo": "<id>"` and
  `"uses": 1`; one with no `ammo` is endless (fists, the bat, the knife, and any mod's weapon written
  before this). With none left the weapon clicks (`sounds/dry_click.wav`, a file to swap) and does not
  fire. The host counts; a guest counts its own and is put right. Reloading and magazines are not part
  of this: they are gunplay (the bar's block C) and can come later without changing a price.
- **A home has a price, and no upkeep.** A home's file may say `"price"` (default 0: the cottage and
  the houseboat stay free, so everybody has one). A dearer home is something to save for. Rent would
  punish a child for a week away, so there is none.
- **Fares**: each line's file may say `"fare"` (default 0). The base game's are free (E10).
- **Fines and bail**: section 7.

## 7. Caught and killed

Both ride on the police's ladder (`mods/base/police/response.json`), a line a level, so they follow
it to seven stars (item 252) without a change here. Each ladder line gains `fine`, `cell` and `bail`.

- **Caught.** The fine for the highest level reached since the player was last clean is taken from
  the purse: what is there, up to the fine, and the rest forgiven (E10). First guesses, one to seven:
  50, 150, 400, 900, 2000, 4000, 8000. Guns in hand are taken (`caught.takes_guns`); what is in the
  chest at home is safe, which is the reason to keep some there.
- **The cell.** The player comes back in the police station's cell, its door shut for the level's
  `cell` seconds (15, 20, 30, 40, 50, 60, 60). **Bail** (half the fine) opens it at once, paid by the
  player if they have it left, or by **any other player at the station's desk**. A friend can also
  come and break them out, which is a crime of its own and nobody's to forbid. Where a map has no
  station with a cell, being caught sends the player back as today.
- **Killed.** The player drops `death.drops` (0.25) of the purse as cash where they fell, and comes
  back as today, weapons kept. No hospital fee: the money is on the ground, for them or for somebody
  else to pick up.

## 8. The data: every price and wage

A new folder, `mods/base/economy/`, with a README that lists every key (`tools/mod_docs.py` holds it
to that). A mod's file replaces only the keys it names; a mod's goods and work are added, and one of
the same name replaces the base's.

    economy/money.json
    { "sign": "$", "format": "{sign}{n}", "start": 50, "most": 9999999, "wage": 15,
      "start_weapons": ["base:fists"], "drop": [5, 20, 100],
      "ground": { "lasts": 300, "clear_of": 60 },
      "death": { "drops": 0.25 }, "caught": { "takes_guns": true },
      "pocket": { "share": 0.25, "spread": 0.5, "before_work": 0.4, "after_work": 1.0,
                  "after_evening": 0.6, "after_drinks": 0.3, "no_job": 0.1 },
      "till": { "after": 2.0, "rate": 20, "reach": 2.5 },
      "bands": { "first_gun_work_minutes": [8, 25], "till_work_minutes": [20, 90] } }

    economy/trades.json          (the trade names are those of hours/shops.json)
    { "trades": {
        "baker":      { "float": 40,  "takings": 25, "night": 0.2, "sells": ["base:loaf", "base:pie"], "work": ["base:bread_round"] },
        "shop":       { "float": 100, "takings": 60, "sells": ["base:loaf", "base:bat", "base:knife", "base:skateboard"], "work": ["base:parcel"] },
        "pub":        { "float": 80,  "takings": [[11, 20], [19, 100], [23, 100]], "sells": ["base:pint", "base:pie"] },
        "gunsmith":   { "float": 300, "takings": 80, "sells": ["base:pistol", "base:pistol_rounds"], "buys": { "weapons": true, "share": 0.3 } },
        "pawnbroker": { "float": 400, "takings": 30, "buys": { "props": true, "share": 0.3 } },
        "breakers":   { "float": 600, "takings": 100, "buys": { "vehicles": true, "share": 0.25 } },
        "garage":     { "float": 150, "takings": 40, "sells": ["base:respray"] } } }

    economy/goods/pistol_rounds.json
    { "name": "Pistol rounds (24)", "price": 24, "gives": { "rounds": "base:pistol_rounds", "count": 24 } }

    economy/work.json
    { "work": { "bread_round": { "name": "Bread round", "kind": "carry", "thing": "base:crate",
                                 "to": ["pub", "shop"], "least": 150, "base": 10, "per_100m": 6 } } }

And one key each in files that exist: `"wage"` on a job (`people/jobs.json`), `"worth"` on a prop or
a vehicle, `"ammo"` and `"uses"` on a weapon, `"fine"`, `"cell"` and `"bail"` on a ladder line,
`"wealth"` on a district, `"price"` on a home, `"fare"` on a line, and a new crime file
`crimes/robbery.json`. A trade's place on the map is a line in `hours/shops.json`'s `places`, as it
is today.

## 9. How a guest's money is kept by the host

- **Where.** In the player's record in the host's world file (`core/world_save.gd`), under the same
  key as their home: `purse` (an integer), `weapons`, `rounds`. The world's own part gains `tills`
  (building key -> `[note, day]`). All four are parts added (the file's version rule 1): an older
  world begins them as a new world would (`start`, `start_weapons`, no rounds, no notes), and
  `tools/save_compat.gd` must still pass.
- **Who.** The mark proven at joining, never anything in a request (the homes' rule 1). A visitor
  (a second copy with a mark already in the game) has a purse in memory, begun at `start`, gone when
  they leave.
- **What a guest sends.** Names only (E6): a place, a good, a thing. The host checks who asks, where
  the host itself has them standing, that the place is open and its keeper serving, the price in its
  own data, and how often (a few a second; the rest dropped). It answers the way the chest does: done,
  or why not ("you cannot afford it", "nobody is serving", "too far").
- **What a guest is sent.** Its own purse and rounds, to it alone, when they change. Nobody else's.
  No till. Cash on the ground is a thing like any other, its amount in its spawn data.
- **What a guest shows before the answer.** Nothing changes on the guest's screen until the host
  answers, except its own count of rounds as it fires, which the host puts right.
- **Leaving and coming back.** The purse is in the record, so it is there next time, on the same
  host's world. Each world keeps its own: money made in one host's town is not carried to another's.
- **A guest who cheats** can ask for what it cannot afford and be refused. It cannot name a sum.

## 10. What keeps it a toybox

- **The rule "Money"** (`mods/base/rules/money.json`, a switch in the options). Off is today's game.
- **Nobody is stranded** (E10), and **nothing is owed**: no debt, no rent, no hunger, no upkeep.
- **Nothing happens out of sight**: no interest, no income from property, no shop that prospers or
  fails, no prices that move with what is bought. The town's people have a pocket, not an account.
- **No goals made of money**: nothing is unlocked by a sum, nobody says "earn 1,000".
- **The spawn menu stays.** It gives props and vehicles for nothing, as now; what it gives is worth
  nothing to a buyer, and it does not give weapons while the rule is on. A host who wants things
  scarce turns the menu off (a rule of its own, with job 4).
- **The depth stops here.** CLAUDE.md, "What the game is": a sandbox, not a simulation. This is
  that line: stores, hours and a ledger. Anything that would need the town's people to keep
  accounts is out (section 13).

## 11. The scale: one script that judges every price

A price is wrong in relation to another price, so they are judged together.
`python3 tools/economy_table.py` reads `mods/base/economy/` and the files it points into, prints one
table, and ends `ECONOMY_TABLE: PASS` or `FAIL`. The table is in real minutes (an hour of the
game is two and a half of them).

It prints: what each kind of work pays a minute (a carry of 300 m on foot at the run); what each till
holds at 09:00, at closing and at night; what a pocket holds by job and phase; minutes of work to
afford each good; shots a good buys.

It fails when:

1. a trade here is not a trade of `hours/shops.json`, or sells a good that is not a file;
2. a price, wage, worth or fine is not a whole number above nought;
3. **anything can be bought and sold back for more**, at any pair of places (a good's price against
   its worth times any buyer's share): the one mistake a mod would make first;
4. `start` buys a weapon that has `ammo`, or buys nothing at all;
5. the first weapon with `ammo` is outside `bands.first_gun_work_minutes` of work;
6. the fullest till at closing is worth fewer or more minutes of the best work than
   `bands.till_work_minutes` (crime must pay better than work, and not a hundred times better);
7. a fine at any level is less than the level below it.

The first guesses, by that table's sums: work pays about 15 to 20 a minute, so a pistol (300) is
about a quarter of an hour of honest work or one good till; a full set of guns an evening's play;
the launcher something to save for. A shop's till holds 100 when it opens, about 700 at closing, 220
at night; the pub's 960 at last orders, some 50 minutes of work. A pocket runs from 3 (no job)
to about 50 (a ten-hour job, just paid).

## 12. The order: builder jobs

Each is small, has a check that fails without it, and a guest's half. **The rule `base:money` ships
off** (default 0) until jobs 1 to 6 are in: before that, on would take the guns away and give no way
to buy one. Claudia turns the default on in a commit of its own when 6 lands; walaby can switch it on
in the options to try it at any step.

**Job 1. [bea] The purse, the mover and cash on the ground.** `core/economy.gd` (a node of main,
made as `world_save` is): `on()`, `purse(peer)`, `move(from, to, amount, why)`, `charge(peer, amount,
to, why)`, the ledger, `money_moved`; the store names of section 3 for purses, cash and `town`.
`mods/base/rules/money.json` (bool, default 0). `mods/base/economy/money.json` and the folder's
README. `purse` in the player's record (`FIELDS`, begun at `start`). The purse sent to its owner
alone and drawn on the screen (a file in `mods/base/hud/`), with the sign from data. The prop
`base:cash` (a plain box as a stand-in; its model is asked of the PC) with an amount; dropping cash
by request in the steps of `drop`; picking it up as an offer (verb `cash`); cleared to `town` by
`ground`. `death.drops`. **Check** `tools/economy.gd` (`-- --host --economy`, both halves): a new
player and a visitor each have `start`; a drop takes the purse down and stands a cash thing of that
amount; the guest picks it up and has it; a drop over the purse, of nought or below, or of a step not
in the list is refused and nothing moves; a death drops the share; the sum of counted stores and the
net to `town` is the same at the end as at the start; a world saved and read back in a fresh copy
keeps the purse (the way `tools/world_keeps.py` does); with the rule off nothing is drawn and
`charge` answers yes. Made faults: `--economy-break=mint` (a pick-up pays and leaves the thing): the
sum fails; `--economy-break=trust` (the host takes the amount the guest names): the refusals fail.
`tools/save_compat.gd` must pass untouched. Files: `core/economy.gd`, `core/world_save.gd` (one word
in `FIELDS`), `core/main.gd` (the node and the check's flag), `core/offers.gd` (one provider),
`mods/base/economy/`, `mods/base/rules/money.json`, `mods/base/props/cash.json`, a hud file,
`tools/economy.gd`, a line in `tools/sweep.json`.

**Job 2. [bea] A shop sells: goods, trades, the till, the keeper's offer.**
`mods/base/economy/trades.json` (baker, shop, pub as in section 8) and `goods/` with `loaf`, `pie`,
`pint` (`heal`) and `skateboard` (`prop`). `Economy.price`, `Economy.holds(place)` and the till's
note (section 4), kept in the world file's `tills` and dropped at the next opening. The offer "Buy"
from a keeper (E7), a short list in the menu's own style, `request_buy(place, good)` answered by the
host. **Check** `tools/shop.gd` (`-- --host --shop`, both halves): at an open baker a loaf takes 2
from the purse, puts 2 in the till and heals 20; a skateboard stands at the counter; with the shop
shut, the keeper dead, the keeper fleeing, the player 5 m off or the purse short, the answer is the
right refusal and nothing moved; the till at 09:00, at closing and at night is what the form says; the
note is gone after the next opening; the guest buys and sees its own purse fall, and never the
host's. Made faults: `--shop-break=far` (no reach test), `--shop-break=nobody` (no keeper needed):
each `SHOP: FAIL`. Files: `core/economy.gd`, `core/hours_keeper.gd` (a hook where a shop opens),
`mods/base/economy/`, a talk-style provider in `mods/base/scripts/`, `tools/shop.gd`.

**Job 3. [bea] The table that judges the prices.** `tools/economy_table.py` as in section 11, in the
sweep, with `--break=arbitrage` (a good worth more than its price) and `--break=band` shown to end
`FAIL`. From here every job that adds a price runs it. Files: `tools/economy_table.py`,
`tools/sweep.json`, a line in `CONTRIBUTING.md`.

**Job 4. [bea] Weapons owned.** With the rule on: `weapons` in the record, begun as
`start_weapons`; the row and the number keys show only what is owned; a weapon good (`gives.weapon`);
the trade `gunsmith` in `trades.json` and one existing shop building named as one in
`hours/shops.json`'s `places` (a proper gunsmith's shop is asked of the PC); guns in hand taken when
caught. The rule `base:spawn_menu` (bool, default 1). Off, the row is all eight as today, and the old
checks (`tools/weapon_table.py`, `--modweapon`, the fight checks) pass untouched. **Check**
`tools/owned.gd` (`-- --host --owned`, both halves): a new player has fists alone and cannot fire a
pistol by any key or request; having bought one, has two; caught, has fists again; the guest the
same, and the host refuses a guest's shot with a weapon it does not own; rule off: eight. Made fault
`--owned-break=all`: `OWNED: FAIL`. Files: `core/combat.gd`, `core/economy.gd`,
`mods/base/scripts/police.gd` (one call when caught), `mods/base/economy/`, `tools/owned.gd`.

**Job 5. [bea] Rounds counted.** `"ammo"` and `"uses"` on the three guns and the launcher; `rounds`
in the record; the host counts each shot and refuses one with none; the click; the count on the
screen beside the weapon; round goods; a weapon dropped by the dead (an armed officer, an armed
person) is a thing with rounds in it, picked up by an offer: owned from then on, its rounds added.
The police and the town's people stay endless. **Check** `tools/rounds.gd`: 24 bought, 24 shots,
then a click and no harm done; the guest's count and the host's agree after a burst; a dead
officer's pistol picked up gives the weapon and its rounds; a mod weapon with no `ammo` is endless;
rule off: endless. Made fault `--rounds-break=endless`. Files: `core/combat.gd`, `core/economy.gd`,
`mods/base/weapons/*.json`, `mods/base/economy/goods/`, a sound, `tools/rounds.gd`.

**Job 6. [bea] Work: a delivery.** `mods/base/economy/work.json` with the `carry` kind and two
pieces of work; "Ask for work" at a keeper; the marked crate; the place named on the screen and
marked on the map; paid from the receiving till on putting it down there, by the distance; over when
the crate breaks, the place shuts or other work is taken. **Check** `tools/work.gd`: asked at an open
baker, a crate and a place at least `least` off; carried there, the purse rises by `base + per_100m`
and that till falls by the same; a till with too little pays what it has; a second ask replaces the
first; a shut place ends it; the guest does one. Made fault `--work-break=anywhere` (paid wherever
the crate is put down). Then Claudia turns the rule's default on.

The rest, in order; Claudia writes each out when the one before lands:

7. **Caught: the fine, the cell and bail** (section 7), after reading what the police station's scene
   has for a cell. Needs item 252's ladder only for the numbers of levels six and seven.
8. **A till held up, a person robbed, a shut shop emptied** (section 5). Needs the people's job 1
   (`aimed_at`, `hands_up`). `crimes/robbery.json`; `pocket()` in `core/people.gd`; `wage` on jobs;
   the cast's pocket note.
9. **Selling**: `worth` on props and vehicles, the `free` mark, the pawnbroker and the breaker's
   yard (their places asked of the PC; until then, a trade given to an existing building).
10. **Cash in the chest; a home with a price.**
11. **The respray** (a garage's pad; its place asked of the PC).
12. **Work in a vehicle**: `fare`, then `route` on the bus's line, then `piece` at the quarry.
13. **Later goods**: armour, clothes at a shop (the wardrobe's looks), a drink too many.
14. **A district's `wealth`**, and a keeper who remembers being robbed (the people's `regard`).

**Asked of the PC** (its lane; none holds up jobs 1 to 6): a model for cash and for a till on a
counter; a gunsmith's, a pawnbroker's, a breaker's yard with a pad and a spray shop on the map, each
a trade in `places`; a cell in the police station whose door the host can shut. **Sounds**, made as
stand-ins and each a file to swap for a recording: a till's bell and drawer, coins and notes picked
up and put down, the dry click.

## 13. What this leaves out, and where it will fall short

Left out on purpose:

- **Supply and demand, stock that runs out, prices that move.** A till that runs dry is the only limit.
- **Accounts for the town's people, wages paid coin by coin, shops that fail.** The town is a curve.
- **Banks, interest, loans, debt, rent, tax, property that earns.**
- **Missions that pay.** Work is the town's own jobs done by hand; nothing has a story or a failure.
- **A trade window between players.** Money changes hands by being put down.
- **Reloading and magazines**: gunplay, not economy.

Where it will fall short of the bar, or of what walaby said, and should be said in the DEVLOG as each
job lands:

- **The town's money is not followed.** A watcher cannot trace a coin from a wage to a pint. Money
  "moves through the town" only on the player's side of every deal; the rest is the hour's odds. That
  is the price of nothing being lived out of sight.
- **Too much money, late.** Once a player has every gun, only rounds, fines and dearer homes take
  money back. The bar's games had the same hole. It matters less in a playhouse (a child with a full
  purse gives it away or makes up a ransom), but it is a hole.
- **Every number is unplayed.** The table checks that prices agree with each other, not that they
  are fun.
- **A street of shops held up one after another** may pay too well for the police as they are. The
  table's sixth test watches one till, not a spree.
- **Shops are few kinds.** Four trades stand today; a gunsmith, a pawnbroker, a yard and a garage are
  the PC's to place.

## 14. For walaby, with the default taken if he says nothing

1. **The sign.** The lore names no money. Default: `$`, one key in `money.json`.
2. **On by default** once jobs 1 to 6 are in. Default: yes, and the options turn it off.
3. **The spawn menu with money on.** Default: it stays, gives no weapons, and what it gives sells
   for nothing.
4. **A quarter of the purse dropped on dying, guns taken when caught.** Default: both, each a number
   in data.
5. **A friend can pay bail, or break you out.** Default: both.
