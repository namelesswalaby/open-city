# economy: money, tills, Open City Bank and work

Money is in places, never in the air (`docs/economy.md`): a player's purse, a shop's till, the bank's
vault, drawer and till, an armoured van, an account at the bank, cash on the ground. One mover in
`core/economy.gd` moves it between two of those and writes a line in a ledger; nothing else changes an
amount, so nothing is minted. `core/bank.gd` is the bank (item 325). The rule `base:money`
(`rules/money.json`) is read in one place, `Economy.on()`; it ships off.

| file | what | read by |
|---|---|---|
| `money.json` | the money itself | `core/economy.gd`, `core/bank.gd` |
| `trades.json` | each trade's till by the hour | `core/economy.gd` |
| `bank.json` | the bank's hours, drawer, vault, alarm and vans | `core/bank.gd` |
| `branches.json` | any building a branch: its money, counter, vault, staff and alarm | `core/bank.gd`, `core/bank_branches.gd` |
| `work.json` | work picked up at its place | `core/bank.gd` |

A mod's file of the same name replaces only the keys it names, whole; a mod's `work` adds jobs, or
replaces one of the same name.

## Every key: money.json

| key | unit | default | what it does |
|---|---|---|---|
| `sign` | text | "$" | the money's sign on the screen |
| `start` | money | 50 | what a new player's purse holds |
| `most` | money | 9999999 | the most one store holds |
| `drop` | list of money | [5, 20, 100] | the steps a player drops cash in |
| `death` | record | {} | what dying costs |
| `death.drops` | share | 0.25 | the share of the purse dropped as cash on dying (the bank account is kept) |
| `ledger` | lines | 500 | how many moves the ledger keeps, for checks and the bug report |

## Every key: trades.json

The trade names are those of `hours/shops.json`, which says when each opens and shuts.

| key | unit | default | what it does |
|---|---|---|---|
| `trades` | record | {} | trade name -> its till |
| `float` | money | 0 | in the drawer when it opens |
| `takings` | money an hour | 0 | taken in each open hour (by the town, out of sight) |
| `night` | share | 0.2 | of the day's takings, left in the drawer when the van has been; the rest goes to the bank |

## Every key: bank.json

| key | unit | default | what it does |
|---|---|---|---|
| `title` | text | "Open City Bank" | what signs and prompts call it |
| `hours` | span | [9, 16] | when its doors and counter are open |
| `till` | money | 0 | the bank's own till at opening; the van crews' wages come out of it |
| `drawer` | record | {} | a teller's drawer at the counter |
| `drawer.holds` | money | 0 | a teller's drawer at opening |
| `drawer.rate` | money a second | 15 | what comes out of the drawer while a gun is held on the teller |
| `vault` | record | {} | the vault and its door |
| `vault.starts` | money | 0 | what the vault holds when a world begins |
| `vault.time_lock` | span | [9, 16] | the only hours its door opens by its lock |
| `vault.drill` | seconds | 90 | drilling that opens it out of hours |
| `vault.blow` | harm | 400 | one blast of this much opens it for good |
| `alarm` | record | {} | the silent alarm |
| `alarm.level` | stars | 4 | the wanted level the silent alarm calls the police at (a hold-up, a drill, a blast) |
| `alarm.silent` | yes/no | true | the alarm rings at the police, not in the hall |
| `arrest` | record | {} | what an arrest costs (core/purse_loss.gd; the bank account is kept) |
| Fine | dollars | see police/response.json | the most stars reached set the cap on cash taken |
| `arrest.to` | text | "chest:police" | the store it goes to |
| `dropped` | record | {} | cash lying where a player died, picked up by anybody who walks over it |
| `dropped.reach` | metres | 1.6 | how near a player must come to pick it up |
| `dropped.settle` | seconds | 1.0 | how long it lies before it can be picked up |
| `dropped.size` | metres [x, y, z] | [0.32, 0.08, 0.2] | the bundle's size |
| `dropped.colour` | colour | "#3f8f46" | the bundle's colour |
| `words` | record | {} | the line on the player's screen, one for each of the three below |
| `words.died` | text | "" (nothing said) | on dying with cash: `{lost}` is what was dropped, `{account}` what the bank still holds |
| `words.busted` | text | "" (nothing said) | on an arrest: `{lost}` is what the police took, `{left}` the cash remaining |
| `words.picked` | text | "" (nothing said) | on picking up dropped cash: `{amount}` |
| `vans` | list | [] | the armoured vans, one record each |
| `id` | text | "" | a van's name |
| `stops` | list of trades | [] | the trades whose tills it collects on its round |
| `at` | hour | 20 | when its round is due (after its stops have shut) |
| `doors` | record | {} | a van's back doors |
| `doors.health` | harm | 300 | what forcing the back doors takes, in hits |
| `doors.least` | harm | 20 | a hit smaller than this does nothing to them |
| `crew` | people | 2 | armed crew aboard when no player has signed on |
| `spill` | bundles | 6 | how many bundles of cash it spills when forced |

## Every key: branches.json

Any building a branch of the bank (item 794; `core/bank.gd` "(e) branches", `core/bank_branches.gd`). An
account is the player's, not a branch's: paid in at one branch, paid out at any. A map or block places a
branch with a Node3D whose metadata `bank_branch` is the branch's id; the places below are in that node's
frame, in metres (x right, y up, -z ahead). Branch `bank` is Open City Bank's own: its money stays
bank.json's, only its places are read here.

| key | unit | default | what it does |
|---|---|---|---|
| `use` | record | {} | what the use key does at a counter |
| `use.withdraw` | money | 100 | drawn out at a press when the purse is empty (with cash, the whole purse is paid in) |
| `use.hold_secs` | seconds | 3.0 | the drawer's 'rate' runs this long for each press with a weapon in hand |
| `words.deposit` | text | "" (nothing said) | paid in: `{title}`, `{amount}`, `{account}` |
| `words.withdraw` | text | "" (nothing said) | paid out: `{title}`, `{amount}`, `{account}` |
| `words.empty` | text | "" (nothing said) | nothing to pay in, nothing in the account to pay out |
| `words.shut` | text | "" (nothing said) | the counter is out of its hours: `{opens}` |
| `words.hold_up` | text | "" (nothing said) | the teller hands over the drawer: `{amount}` |
| `words.drawer_dry` | text | "" (nothing said) | held up with the drawer empty |
| `words.far` | text | "" (nothing said) | asked from away from that counter |
| `words.unarmed` | text | "" (nothing said) | a hold-up asked with empty hands (the host refuses it) |
| `branches` | record | {} | branch id -> the branch; its `title`, `hours`, `drawer`, `vault` and `alarm` as bank.json's, its own money in `drawer:<id>` and `vault:<id>` |
| `counter` | record | {} | the counter: `at` [x, y, z] and `reach` (metres, 2.2) |
| `vault_at` | record | {} | the vault's door: `at` and `reach` |
| `staff` | list | [] | the people behind it, each a record |
| `staff.job` | text | "staff" | what they do there |
| `staff.yaw` | degrees | 0 | which way they face |
| `alarm_at` | [x, y, z] | [0, 2.5, -3] | where its alarm bell hangs |
| `test` | true/false | false | a check's fixture: no map can place it. No branch is paid for (vault, drawer) until a building places it |

## Every key: work.json

| key | unit | default | what it does |
|---|---|---|---|
| `work` | record | {} | job name -> the job |
| `name` | text | none | what the prompt calls it |
| `kind` | text | none | `round`: a van's round, paid when it is banked |
| `place` | text | none | where it is signed on for (the bank's `bank_bay`); nowhere else |
| `pay` | money | 0 | for each round, out of `from`'s till; a till short pays what it has |
| `from` | text | "bank" | whose till pays: `bank`, or a trade |

## In a mod

A town where the vans go late and the vault is harder:

    mods/mytown/economy/bank.json
    { "vault": { "starts": 50000, "time_lock": [10, 15], "drill": 240, "blow": 900 },
      "vans": [ { "id": "night", "stops": ["pub"], "at": 23.5, "doors": { "health": 600, "least": 40 }, "crew": 3, "spill": 10 } ] }

    mods/mytown/economy/work.json
    { "work": { "van_guard": { "name": "Night guard", "kind": "round", "place": "bank_bay", "pay": 150, "from": "bank" } } }
