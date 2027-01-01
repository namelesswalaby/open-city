# What is left before Money can ship on

NAM-139 · 7105611ec9be2baf5db26333e700a5281cb9b8c9

**Keep Money off.** The switch starts at 0 (`mods/base/rules/money.json:1`).
The first six jobs in `docs/economy.md:395–471` need a way to earn a first
dollar, spend it and keep playing. The bank already moves money. Its van
rounds run on the clock. A player cannot sign on for them.

## The six jobs

Built means a player can do the whole job. Half built means a piece works
or a check can use it. The last column gives the check and the line in
`tools/sweep.json`. These are readings of the code.

| Job | What the player gets | State | Evidence | Check and sweep line |
|---|---|---|---|---|
| 1. Purse and cash | You can see your money, drop some for a friend and pick it up again. | Half built | `core/economy.gd:79–142` gates charges, moves money, keeps a ledger and starts a purse. `core/main.gd:2913–2932` saves and restores the world balances. `core/purse_loss.gd:45–120` drops cash on death, picks it up by proximity and shares balances. | `tools/bank.gd` bank 115, `tools/purse_loss.gd` purseloss 212, `tools/bank_branches.gd` bankbranch 213. Save checks worldkeeps 522 and savecompat 524. No economy row. |
| 2. Shop | You can buy food or a skateboard from a keeper on duty. | Half built | `core/economy.gd:147–197,238–245` works out tills and clears notes by day. `mods/base/economy/trades.json:3–8` has no stock lists. `mods/base/scripts/meals.gd:160–199` sells dishes by a separate route. | `tools/bank.gd:97` bank 115, `tools/shop_hours.gd` shophours 535, `tools/meals.gd` meals 743. No shop row. |
| 3. Price table | Your first gun costs a reasonable stretch of work and buying and selling back cannot make you rich. | Not built | `docs/economy.md:366–387` gives seven tests. No economy table among the tools. | No economy_table row. weapon_table 400 checks weapons. |
| 4. Weapons | You start with fists, buy a gun and lose it if the police catch you. | Not built | `core/combat.gd:240–262,266–271,2407–2418` loads the full list, heals on arrest and shows the full row. `core/player.gd:500,1902–1916,3054–3069` selects from that list. | No owned row. fight 152, spawnmenu 327 and modweapon 401 cover existing play. |
| 5. Rounds | You buy rounds, count shots and can pick up a fallen officer's gun with its rounds. | Not built | `core/player.gd:3207–3228` and `core/combat.gd:1319–1329,1432–1456` check timing and the player, then fire. There is no round check. | No rounds row. fight 152 and weapon_table 400 cover combat and weapon data. |
| 6. Delivery | You ask for a crate, carry it to the named counter and earn money for the distance. | Half built | `core/bank.gd:125–146,295–305` can sign up and pay a van crew. `mods/base/economy/work.json:3–5` has only those two jobs. The check signs them up directly. | `tools/bank.gd:194–200` bank 115 and bank_live 116 cover the round. No work row. |

For job 6 the half built part is paid work. The crate job itself has no
player route. For job 2 the half built parts are the till and the sale
at a food counter. The keeper has no Buy offer.

### Where I looked

I searched `core/`, `mods/base/` and `tools/` for these names and checked
the file lists and the sweep. The six checks named in section 12 are
missing. The test plan's `economy_sim.py` is missing too.

- **1** — `purse`, `money_moved`, `drop_steps`, `request_drop_cash`,
  `base:cash`, `cash_lying` and the readers of `purses`. The drop list
  has no caller. There is no cash prop or purse display.
- **2** — `request_buy`, `holds`, `charge`, `keeper`, the goods folder
  and `trades.json`. Only the bank check calls the economy's `holds`.
  The hours keeper already knows the building and the person
  (`core/hours_keeper.gd:102–118,217–263`).
- **3** — `economy_table`, `economy_sim`, the Python tools and the sweep.
  `tools/weapon_table.py:1–12` compares weapon performance.
- **4** — `start_weapons`, `gunsmith`, `base:spawn_menu`, `owned-break`,
  the weapon row, keys, host shot and arrest. No ownership list, gun
  seller or Money check on these paths.
- **5** — `ammo`, `uses`, `rounds`, `rounds-break` and the four gun
  files under `mods/base/weapons/` (`pistol`, `shotgun`, `smg`,
  `grenade_launcher`). No ammo fields, goods, count or pickup.
- **6** — `request_work`, `Ask for work`, `bread_round`, `per_100m`,
  `work-break`, `sign_on`, `van_driver` and `van_guard`. Only
  `tools/bank.gd:194–197` signs anyone up.

## What happens with Money on

**A player with $0 can still play. A player with $0 cannot count on
earning another dollar.** With the usual rules you can fight with your
hands or use the whole weapon list. You can claim a vacant home if the
world knows you, ride in a free seat, spawn things within the object limit
and come back after death. These paths ask for no money. See
`core/home.gd:568–592`, `core/vehicle.gd:3583–3593`,
`core/seats.gd:585–654` and `core/main.gd:2575–2594,2730–2758,3363–3372`.
The staff train has its own pass rule.

A new purse starts at $50. You cannot see a running total, hand over a
chosen amount or buy a loaf, pie, pint, skateboard, gun or rounds at a
keeper. You can play the arcade game at Gully's for $1
(`mods/base/blocks/oxgate_strip_3e.tscn:135`,
`mods/base/scripts/arcade.gd:265–297`). The basket there is free
(`mods/base/scripts/gullys_meal.gd:137–171`). The priced diner, bar and
movie use test places. The fitting room and hairdresser need shop markers
(`core/wardrobe.gd:479–498`). I found no city placement for those offers.

At death $50 leaves $12 on the ground and $38 in hand. Anyone alive can
walk within about five feet after one second and take it all. There is no
Use prompt. The world saves the store balance but the pile's position
lives only in memory. A reload can leave money with no pile to pick up.
See `core/bank.gd:192–195,214–225`, `core/purse_loss.gd:45–109,142–180`
and `core/economy.gd:201–235`.

Arrest takes everything in hand, even on a first offense. There is no
claim on the police chest. The account survives. The guns stay available
(`mods/base/scripts/police.gd:1249–1268`, `core/bank.gd:228–233`).
A guest who comes back with a different peer number can lose access to
both balances. A different player using that number can inherit them.
The bank and purse use `peer N` while homes use the resident key
(`core/bank_branches.gd:146–155`, `core/purse_loss.gd:113–120`,
`core/world_save.gd:156–169,193–217`).

**The bank needs a door into play.** The region lists the bank
(`mods/base/maps/region.json:15`). Its counter is a marker
(`mods/base/blocks/bank.tscn:114`). The offer provider watches for
`bank_branch` metadata (`core/bank_branches.gd:29–73,97–129`).
Only `tools/bank_branches.gd:59,91` supplies it. The city has no such
tag. A player cannot use that counter to deposit, withdraw or rob a
drawer. The vault and van spill also lack player calls
(`core/bank.gd:149–187,258–288`, `tools/bank.gd:104–115,159–168`).

At a tagged counter an empty hand pays in the entire purse, or draws up
to $100 if the purse is empty. Any weapon in hand asks for a hold-up,
even a bat. The host checks distance and hours. The drawer pays the
player directly and raises an alarm (`core/bank_branches.gd:114–185`,
`core/bank.gd:239–246,364–367,398–429`). The counter is no source of
honest income for an empty account.

## Small jobs to cut next

The checks below describe what should fail on this commit. Run each
through the real offer or input, with a guest where a player acts.
Keep Money off by default. Use a separate check scene where possible.

**Bank counter.** Free of the three held files. Add the branch tag in
`tools/make_bank.py:100` and regenerate `mods/base/blocks/bank.tscn`.
Check the existing counter position before placing the tag. The branch
code moves the marker to the data position. In `tools/bank_branches.gd`
and the bankbranch sweep row, use the region's own bank in daylight
without a test branch. Deposit $50, leave, come back and draw $50.
Check the guest and a refusal after closing.

**1. Show the purse.** Free of all three held files. In
`core/purse_loss.gd` and a new `mods/base/hud/purse.json`, use
`main.status_line` (`core/main.gd:6727–6739`) and the local balance.
Add `tools/economy.gd` and a sweep row. Give the guest $50 and the host
$30. Each sees its own amount. Switch off and both lines vanish.
Send the balance only to its owner. The current call broadcasts the
whole list (`core/net.gd:174–179`). Update the guest's counter choice
in `core/bank_branches.gd` and the checks that read the shared list.

Then add the $5 drop in `core/purse_loss.gd` through the provider in
`core/offers.gd:169–170`. Use the same piles as death. Reject $0, negative
amounts, $6 and a step above the purse. A guest must collect the $5 once
with Use. Check the sum before and after. Add the other steps, a cash prop
and cleanup to town. Save the positions or settle the stores on reload.
Keeping the piles in the world file needs `core/main.gd:2913–2914,2929–2932`
unless the purse node owns a separate save hook.

Fix the cap in `core/economy.gd:98–116` before trusting that sum. A
transfer of $5 into a store one dollar below its limit now debits $5,
credits $1 and records $5. Limit the move before either write. A charge
must refuse a full destination without taking part of the price.
Test an old save, a visitor and a returning guest with a new peer number.
Use `core/world_save.gd`, `core/purse_loss.gd`, `core/bank_branches.gd`,
`core/wardrobe.gd`, `core/staff_line.gd` and the three paying scripts
under `mods/base/scripts/` for the same resident key. Keep a visitor's
money in memory. Old peer numbers alone cannot prove ownership.

**2. Sell one loaf.** Free of the three files. Add
`mods/base/economy/goods/loaf.json`, a baker list in `trades.json`,
a keeper provider in `mods/base/scripts/shop.gd` and a price reader in
`core/economy.gd`. Its loader at lines 51–66 only takes known subjects.
Use the host's building key and keeper.
Call the existing heal method at `core/combat.gd:428–433`. In `tools/shop.gd` and the sweep,
buy at an open baker with 20 health missing. Expect $50 to $48, $2 in
that till and 20 health back. A fleeing or dead keeper, closed door,
short purse or distance of 16 feet must leave all three alone.
Then add pie, pint and skateboard. In `core/hours_keeper.gd:139–169`
reset each note at its next opening. Test a sale before midnight at a
pub that opens at 11 AM. Midnight alone must leave the note intact.

**3. Check the prices.** Free of the three files. Start
`tools/economy_table.py`, its sweep row and a line in `CONTRIBUTING.md`.
Read the actual prices, including the nested fitting prices. Reject a
fractional ticket and a resale above the purchase price. Report missing
data for the first gun and work bands. Finish all seven tests in
`docs/economy.md:377–387` as the goods and work arrive. Show minutes,
shots, pockets and tills. A broken band must fail. A missing wage or
route cannot count as a passing band.

**4. Refuse an unowned pistol.** Needs `core/combat.gd:1432–1443`
before a shot, `core/player.gd:1902–1916,3054–3069` for cycling and
selection, and `core/combat.gd:2407–2418` for the row. Use
`core/economy.gd`, `core/world_save.gd`, `money.json` and the arrest
event at `mods/base/scripts/police.gd:1268`. In `tools/owned.gd` and
the sweep, ask for a pistol by key and by guest request. Expect fists
only and no shot. Then sell the pistol via the shop provider, goods,
`trades.json` and `mods/base/hours/shops.json`. Test purchase, arrest
and the full list with Money off. The separate spawn switch needs
`mods/base/rules/spawn_menu.json` and `core/main.gd:2730–2737,3363–3372`
for both requests and the menu.

**5. Count one pistol shot.** Needs `core/combat.gd:1432–1455` after
the timing check, `1228–1248,1335` for guest prediction and
`2407–2428` for the count. The trigger already reaches this code
from `core/player.gd:3207–3227`. Use `core/economy.gd`,
`core/world_save.gd`, `mods/base/weapons/pistol.json`, a round good
and a dry click sound. In `tools/rounds.gd` and the sweep, buy 24.
The 25th shot must click and do no harm. A refused early shot costs
nothing. Check the guest after a burst. Add the other three guns and
an offer for a fallen officer's gun and rounds. Keep NPCs, weapons
without ammo and Money off endless.

**6. Pay for one bread run.** Free of the three files. Add a carry
entry to `mods/base/economy/work.json`, a marked crate in
`mods/base/props/` and `mods/base/scripts/work.gd` using the keeper
and offer provider. Use `core/economy.gd` to bring the receiving
till's available money into the move. A float in `holds` alone cannot
pay a wage. In `tools/work.gd` and the sweep, start a guest at $0.
Ask at the baker, carry the crate about 984 feet to an open shop and
put it down. The design's $10 plus three times $6 pays $28 once.
The till must fall $28. Test a short till, wrong counter, broken crate,
closure and replacement. Add the second route and mark the destination
on screen and map. Use `core/map_view.gd:713–718` to set and clear
the mark. The first paid run needs no map change.

## What the data says

Paths in this table start at `mods/base/`. Dollar amounts are per item
unless shown otherwise. The fitting prices follow the order in the file.
A test price can be charged in a check even when the city has no such counter.

| File and lines | What changes hands | Amount |
|---|---|---|
| `economy/money.json:3–8` | First purse, drop steps, death, balance limit | $50, steps of $5, $20 or $100, a quarter dropped rounded down, $9,999,999 limit |
| `economy/bank.json:4–10` | Arrest | All cash carried goes to `chest:police`. No fine by star, bail or hospital bill. |
| `economy/bank.json:4–7` | Bank open 9 AM to 4 PM | $2,000 till, $600 drawer, $15 per second, $20,000 starting vault |
| `economy/branches.json:3,15–27` | Counter and test branch | Pay in the whole purse or draw up to $100. A 3-second hold-up pays up to $45. Test drawer $400 at $15 per second, test vault $6,000. |
| `economy/work.json:3–5` | Van crew per round from the bank till | Driver $120, guard $90. No other wage in the data. |
| `economy/trades.json:4–7` | Opening float and takings per game hour | Baker $40 and $25, shop $100 and $60, pub $80 and $80, gas station $120 and $50. Each keeps 20% of takings on collection. |
| `economy/bank.json:16–18`, `hours/shops.json:4–7` | North van at 7 PM, south at 11:30 PM | North $160 from baker and $480 from shop. South $768 from pub and $940 from gas station. Six bundles per spill. |
| `diners/test_diner.json:8,13,19` | Blue Plate, coffee | $9, $2 |
| `diners/test_bar.json:8,13,18` | Pint of lager, whisky | $6, $8 |
| `diners/gullys.json:3–27` | Gully Basket | Free. Its own order script skips payment. |
| `arcades/test_arcade.json:7–8` | One game, also at Gully's | $1 |
| `cinemas/test_cinema.json:7–8` | Test movie ticket | $8 |
| `lines/megacorp.json:54–64` | Staff pass sold by a crooked employee | $150. A downed employee's pass can be taken free. |
| `fittings/fitting_room.json:5` | Hat | $30 |
| `fittings/fitting_room.json:8–11` | Shirt, pants, hat and shoe colors | Shirts $25, $25, $25, $20, $30, $35, $20, $20. Pants $40, $35, $40, $45, $35. Hats $15, $15, $15, $20. Shoes $50, $45, $60. |
| `fittings/hairdresser.json:5–6` | Short, long, bun, top, bare head, remove beard | $15, $20, $20, $25, $10, $8 |
| `fittings/hairdresser.json:9` | Hair colors | $20, $20, $20, $25, $25, $30, $30 |

The van sums assume one stop per trade. The host calls `tick` without a
list of buildings. Each round puts 80% of takings so far into the van,
then into the vault. The gas station runs all day, so the south van takes
80% of 23½ hours at $50. The bank pays a signed crew from its separate
till. See `core/main.gd:2822–2824`, `core/bank.gd:86–146` and
`core/economy.gd:152–197`.
Before a trade opens, line 158 adds 24 hours. At 4 AM the baker's
drawer reads $240 before any collection, the same as at closing.
At midnight the old collection stops counting (`core/economy.gd:170–182,238–245`).
Test this boundary before using the drawer for wages.

A $30 hat with the cheapest $15 color leaves $5. The $20 color uses the
whole starting purse. The $60 shoe color costs more than a new player has.
The $150 pass costs three starting purses and more than either van wage.
At a tagged counter two $45 hold-ups pay exactly a guard's whole round.
The test diner charges $9 for a plate while Gully's serves a basket free.
The fitting check is at sweep line 536. The arcade and movie checks
are at 744–745, and the free basket check is at 719.
Each change adds to the bill (`core/wardrobe.gd:524–543,645–657`).
The meals, arcade and movie take money out to town. See
`mods/base/scripts/meals.gd:197–199`, `mods/base/scripts/arcade.gd:295–297` and
`mods/base/scripts/cinema.gd:286–288`. The pass also pays town (`core/staff_line.gd:224–241,262–269`).

## Which lines in the design are out of date

These references are to `docs/economy.md`. The old snapshots still say
what was true when they were written. The prices in sections 6–8 are
guesses. Here is where the description of the game diverges.

| Lines | What to read differently |
|---|---|
| 3–7, 47, 90–91 | “Nothing here is built” and “No money” are stale. The host keeps money. There are paid offers and a cost to arrest. The old claim that nobody has played any price cannot be checked from the files. |
| 17–20, 26–27, 81, 95–100, 129–130, 146–149 | The store list leaves out accounts, drawers, vans and vaults. A new purse and a bank float can draw from town. The mover can lose money at the cap. The ledger is in memory. |
| 21–25, 106–110, 140–141, 163–180, 183–196 | There are no personal pockets or wage curves. Tills use a flat hourly rate. Notes clear at the day change. The van takes the day's share on its round, not at closing. The district multiplier and pub curve are absent. |
| 28–30, 84, 117–119, 218–225, 246–249 | A sale need not have a keeper. A counter can take payment from a player directly. The bank offer checks the weapon in hand, not aim or a living teller. The drawer pays in one transfer. No shop till comes out on the counter. |
| 34–35, 48–49, 103–105, 264–269, 398–400, 442–461 | Turning Money on does not take away guns or count rounds. Hands are on key 1. The eight files include fists, leaving seven other choices. The host can heal on arrest without taking a gun. |
| 36–37, 61–64, 88, 114–116, 131–133, 139, 333–350, 406–407 | The purse is in the world's money part by peer number. It is shared with all players. Visitors use the same path. There is no separate purse, weapons, rounds or till note in the resident record. |
| 38–40, 65, 126–128, 273, 350 | Free play survives. A shop does not offer paid work. A staff pass has a price and can also be taken. The police take the purse without a fine schedule. |
| 50–54, 518–519 | There are eight trade names in `mods/base/hours/shops.json:3–11` and four in the money data. The shutter still gives no access to a till. |
| 57–58, 83, 230–231, 278–292, 474–476, 527–529 | Arrest costs all carried cash. No cell or bail. The test plan at line 12 also records the decision against cells. Death drops a quarter and the account survives. |
| 111–113, 124–125, 144, 180–181, 200–209, 294–330 | There is no common reader for prices, worth and wages. The loader merges known subjects. Work is van duty in the files. The bank till pays the crew. The bread run and its rates are still proposals. |
| 142, 151–154, 408–410, 502 | Cash is a drawn box picked up by walking over it. No `base:cash`, chosen drop, Use prompt or five-minute cleanup. |
| 248–263, 359–361, 485, 511–513 | The goods list is a plan. Clothes, hair, games, food, tickets and the pass already have prices. The spawn menu has no Money gate. |
| 366–375, 389–393, 437–440, 514–517 | The table is still a specification. At closing before collection the shop holds $700, the pub $1,040 including its float. The pub's $960 is takings alone. No measured minutes to the first gun. |
| 402–421, 423–435, 464–471 | The six checks are proposed. The economy is a host object, with separate nodes for losses and bank offers. The order still gives a useful list of missing work. |
| 500, 508–510 | Banks are no longer outside the design. The vault, drawer, accounts and van rounds have balances. The town still stands for money outside those stores. |

The log records the design at `DEVLOG.md:54114` and the bank books at
58951 (Iteration 508). The loss and pickup work is at 68259 (682).
The arrest save fix is at 75706 (732). Gully's is at 77945 (772) and
92037 (1203). Fittings are at 79694 (800), arcade at 80382 (822) and
92387 (1213). Branches are at 81112–81131 (859), with the hold-up
amount check at 83532 (953). The log calls out the missing placement.
The check places its own branches.

The default clock starts at 4:30 PM, half an hour after the bank closes
(`mods/base/rules/time_of_day.json:1`, `economy/bank.json:4` under
`mods/base/`). Even with a branch tag, a new player would have to wait
until 9 AM. At the default day length that is about 41 minutes
(`mods/base/rules/day_length.json:1`).

## Questions for walaby

1. Should arrest take the whole purse or a fine up to what is in hand?
   I pick the fine once a player can earn money. It gives a small offense
   a smaller cost.
2. Should the next paid job be the bread run or a shift at the van bay?
   I pick bread. A player can start on foot with $0 and see the money
   come from the receiving counter.
3. Should a player pick up cash by walking over it or pressing Use?
   I pick Use. Two friends can stand beside a pile and decide who takes it.
