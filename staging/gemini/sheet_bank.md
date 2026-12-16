# Building Sheet: `bank` (Open City Bank)

## Chosen
- **Block**: `base:bank` (`mods/base/blocks/bank.tscn`, title `"Open City Bank"`, standing in **The Towers** beside the Circle, `mods/base/lore/streets.json` `circle_towers`).
- **Models**:
  - `bank_tower.glb` (`art/bank.py`, `60 × 30 m` stone podium on a `4 m` dark `#2c2b2e` granite plinth, 18-floor `#3b4844` glass slab with blank stone ends rising to `76.4 m`, plant room to `82 m` with lit bottle-green lozenge & gold keyhole marks, `walk_in = true`).
  - **Street plinth (`y = 0`)**: four exterior cash machines (`CashMachine1..4` at `x = -22, -19, +19, +22, z = 16.7`) with `#7fd0ff` glowing screens; 20-step, `28 m`-wide stone staircase (`z = 18..24`) up to the `4 m` granite landing; east ground-level roller shutter (`x = 30, z = -3.6`, `3.2 × 3.4 m`) backed up to `VanBay` (`bank_van.glb`, bottle-green & gold armoured cash van at `(34.2, 0, -3.6)`).
  - **Banking hall (`y = 4.0`, `7 m` tall, marble floor)**: central revolving glass door (`x = 0`) flanked by two open side doors (`x = -6, +6`), `36 m` wood-and-marble counter (`x = -20..16, z = 4`) behind glass screens with six numbered teller windows (`Till1..6`), brass-and-red-rope serpentine queue, three customer desks on the west side (`x = -24`), `5 m` leather waiting bench (`x = 22, z = 12`) and slip-writing table (`x = 22, z = 7`) on the east, glowing hall clock over the tellers, and `GuardPost` at `(3, 4, 14)`.
  - **Manager's office & back-of-house (`y = 4.0 -> 0.0`)**: carpeted corner office (`x = -28..-20, z = -10..4`, door at `x = -24`, executive desk, `Manager` marker at `(-24, 4, -6.4)`, steel office safe at `(-27.4, 4.6, 1.5)`); east staff door (`x = 22, z = 4`) into four back-office desks, filing cabinets, and a 20-step concrete stairwell (`x = 26..28.4, z = -6..-12`) down to the ground-level dock room (`x = 18..30, z = -14..-2`) with steel sign-off cage counter (`21.5, 0.55, -3.0`) and the armoured vault (`x = 0..18, z = -14..-4`, `bank_vault_door.glb` `2.9 m` round steel plug door, `bank_vault_gate.glb` bar gate, three walls of brass-locked safe-deposit boxes, `6 m` inspection table, and four loaded `bank_cash_trolley.glb` banknote trolleys).
- **Currency**: omitted / relative only; no real-world banks, brands, or people.

---

## Why it is here (Star Trek V)

Open City Bank raised its 18-floor stone-and-glass slab on the Circle in 1968 — the one home-grown Port Accord clearing bank that refused to fold into Megacorp's retail credit arm when the other Circle houses merged — and kept a grand marble hall above street level so the Flood Rule of 1908 could never reach its ledgers again. In 2030, almost every wage inside the Collar moves by digital ledger and Megacorp tap-card, yet the bank's downstairs vault still runs heavy cash trolleys and armoured vans every weekday because the four country towns, the Trestle Market dealers, the Old Hole track bookies, and half of Eastfield's corner shops still settle in banded paper notes that the city grid cannot freeze overnight. Upstairs, eighteen floors of commercial-mortgage clerks and municipal bond officers pay the electricity bill while the ground-floor cash machines and six teller windows serve anyone who still wants their money in an envelope.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/shops.json` and `mods/base/hours/people.json`):

```json
[
  { "name": "Bank teller", "at": ["base:bank"], "share": 4, "hours": [8.5, 17] },
  { "name": "Bank manager", "at": ["base:bank"], "share": 1, "hours": [8, 18] },
  { "name": "Bank guard", "at": ["base:bank"], "share": 2, "hours": [7.5, 18.5] },
  { "name": "Armoured courier", "at": ["base:bank"], "share": 2, "hours": [6.5, 15.5] }
]
```

*(Tellers staff `Till1..6` and the three west customer desks from 08:30 to 17:00; the branch manager sits behind the carpeted office door at `Manager` `(-24, 4, -6.4)` reviewing quarry and dockyard loans; two uniformed guards rotate between `GuardPost` `(3, 4, 14)` inside the revolving door and the downstairs dock sign-off cage; armoured couriers arrive early at `VanBay` `(34.2, 0, -3.6)` to wheel `CashTrolley1..4` between the vault and the rear shutter before the Circle traffic thickens.)*

---

## Who lives here

Nobody lives in `base:bank` (not listed in `mods/base/people/homes.json`). After 18:00 the banking hall lights drop to low security glow, one bay in four of the 18-floor slab stays lit for late-working auditors and cleaners (`neon_window`), and the four street-level cash machines hum alone under the dark granite plinth until morning.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The four street-level cash machines (`CashMachine1..4`)**
   - **Where**: recessed into the dark `#2c2b2e` granite plinth flanking the front steps (`x = -22, -19, +19, +22, z = 16.7`), each with a glowing `#7fd0ff` screen and keypad shelf (`y = 1.05..1.55 m`).
   - **When used**: check account balance, withdraw or deposit banded cash outside banking hours without climbing the 20 steps, or trigger a noisy card-jamb/receipt rattle if struck or tampered with (immediately flagged by the Circle camera grid).
   - **Before You, After You**: before you arrive at lunchtime, an office worker from the Circle stands tapping the keypad at `CashMachine2` while shielding the screen with a briefcase; after you step away, a Trestle Market trader pockets a thick wad of notes from `CashMachine3` and glances once up at the nearest lamp-post camera before crossing the pavement.

2. **The east-side leather waiting bench & deposit-slip table**
   - **Where**: along the east end of the `4 m`-elevated marble banking hall (`(22.0, 4.22, 12.0)`, `5.0 m` wide leather bench between two granite planters — seats every `0.55 m` at `0.44 m` height per `docs/objects.md` — facing the wood slip-writing table at `(22.0, 4.6, 7.0)`).
   - **When used**: sit (`[E] Sit`) in full view of the six teller windows (`Till1..6`), the revolving door, `GuardPost`, and the east staff door (`x = 22, z = 4`) to watch shift changes and courier deliveries, or inspect the clipped rate sheet and deposit slips on the writing table (listing vault hours and branch notices).
   - **Before You, After You**: before you arrive mid-morning, an elderly retired clerk from Clerks' Rows sits near the south planter waiting for a loan officer at the west desks; after you stand up, a shopkeeper from Bar Lanes leans over the writing table filling out a coin-bag slip with the chained brass pen.

3. **The downstairs vault wheel, inspection table & cash trolleys (`VaultDoor`, `VaultGate`, `CashTrolley1..4`)**
   - **Where**: ground floor (`y = 0`) beneath the banking hall, reached down the 20-step staff stair (`x = 26..28.4, z = -6..-12`) or straight through the east loading shutter (`x = 30, z = -3.6`) into the dock room and through the `2.9 m` round steel doorway (`z = -9.0`) into the vault (`x = 0..18, z = -14..-4`).
   - **When used**: operate the brass-spoked vault door / inner bar gate (already wired for `core/bank.gd`), inspect the brass-locked safe-deposit rows or the `6.0 × 1.2 m` steel table, or shove/raid the four steel banknote trolleys (`CashTrolley1..4`) stacked with paper-banded cash bricks.
   - **Before You, After You**: before you slip downstairs during the morning run, an armoured courier stands at the dock cage counter (`21.5, 0.55, -3.0`) signing a clipboard with a guard while `CashTrolley3` sits angled toward the open vault doorway; after you leave (unnoticed), the courier pushes the trolley back inside the vault bar gate and checks the shutter lock on `VanBay`.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "bank_teller_1",
      "job": ["Bank teller"],
      "text": "Queue snakes from the west rope, not under it. I've been watching people duck the velvet since before the cameras went up."
    },
    {
      "id": "bank_teller_2",
      "job": ["Bank teller"],
      "hours": [8, 13],
      "text": "Half the morning's Trestle Market cash in paper bags. Smells like diesel and wet cardboard, still counts the same."
    },
    {
      "id": "bank_teller_3",
      "job": ["Bank teller"],
      "mood": ["short"],
      "text": "If you want instant credit, Megacorp's tower is two corners round the Circle. Here we still stamp the book."
    },
    {
      "id": "bank_teller_4",
      "job": ["Bank teller"],
      "mood": ["warm"],
      "text": "Yes, the hall's four metres off the pavement. After the High Water nobody ever put a ledger on a ground floor again."
    },
    {
      "id": "bank_manager_1",
      "job": ["Bank manager"],
      "text": "Eighteen floors of glass upstairs and the one thing clients ask about is whether the brass keyhole still lights up at dusk."
    },
    {
      "id": "bank_manager_2",
      "job": ["Bank manager"],
      "mood": ["short"],
      "text": "Door's open for account holders, not sightseers. And keep your hands off the corner safe."
    },
    {
      "id": "bank_manager_3",
      "job": ["Bank manager"],
      "hours": [14, 18],
      "text": "AI courts settle a bounced cheque before the ink dries, which saves my clerks three hours a week and costs us half our conversation."
    },
    {
      "id": "bank_manager_4",
      "job": ["Bank manager"],
      "mood": ["warm"],
      "text": "Stanehollow's quarry still banks with us, and Oxgate's feed stores too. Old stone trusts old marble."
    },
    {
      "id": "bank_guard_1",
      "job": ["Bank guard"],
      "text": "Revolving door sticks a touch in wet weather. Side doors are open either flank if you've got your hands full."
    },
    {
      "id": "bank_guard_2",
      "job": ["Bank guard"],
      "mood": ["short"],
      "text": "East door says STAFF in plain black letters. That means you stay on the marble side of the counter."
    },
    {
      "id": "bank_guard_3",
      "job": ["Bank guard"],
      "saw": "crime",
      "text": "Hall cameras already sent your frame to Police Headquarters. Walk back down the steps before the shutter drops."
    },
    {
      "id": "bank_guard_4",
      "job": ["Bank guard"],
      "hours": [15, 19],
      "text": "Quiet hour after four, till the last courier checks the dock cage and we bolt the revolving wings."
    },
    {
      "id": "bank_courier_1",
      "job": ["Armoured courier"],
      "hours": [6, 12],
      "text": "Stand clear of the east shutter. Seven tonnes of green steel backing up doesn't stop on a coin."
    },
    {
      "id": "bank_courier_2",
      "job": ["Armoured courier"],
      "text": "Two stops in Oxgate, one at Mega Mart's clearing room, then straight back into the bay before the Spine backs up."
    },
    {
      "id": "bank_courier_3",
      "job": ["Armoured courier"],
      "mood": ["short"],
      "text": "Don't lean on the trolley. Those bricks weigh more than your car's battery and the castors jam on the drain."
    },
    {
      "id": "bank_courier_4",
      "job": ["Armoured courier"],
      "mood": ["warm"],
      "text": "Every town thinks cash is dead until the tap-grid hiccups for ten minutes and everybody sprints for the green keyhole."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **OPEN CITY BANK** (built directly across the stone podium facade at `y = 9.4 m, z = +16.22 m` in big glowing bronze-gold channel letters `neon_word`, flanked at `x = ±26 m` by two illuminated bottle-green lozenge marks carrying gold keyholes `neon_mark`, and repeated at `2.6 m` scale on both faces of the `82 m` rooftop plant room).
- **Colours (hex)** (matching `art/bank.py` & `bank.tscn` `glow.gd`):
  - Channel lettering & keyhole glow: `#f2c16a` (warm lit bronze-gold; `neon_word` / `neon_mark` glow `Color(1, 0.76, 0.4, 1)`)
  - Bank mark lozenge & armoured van body: `#1d4a37` (deep bottle green)
  - Unlit trim & keyhole border: `#cfa24a` (burnished gold) and `#8a6a3c` (architectural bronze)
  - Podium stone & plinth backdrop: `#d9d3c4` pale limestone over `#2c2b2e` dark granite
- **Lettering**: stark 1960s geometric sans-serif block capitals formed in thick squared bronze channel tubes (`0.30 m` stroke), back-lit warm amber at dusk so the words read cleanly all the way across the Circle against the pale stone fascia.

---

## What a player will try (the What If rule)

1. **Driving a car or motorcycle straight up the `28 m`-wide front stone staircase (`z = 18..24`, 20 steps) and through the revolving door (`x = 0`) or open `2.0 m` side doors (`x = ±6`) into the marble banking hall**: A dirt bike or narrow compact car clears the `0.20 m` step risers cleanly onto the `4 m` granite landing, smashing straight through the non-solid revolving door glass wings (or squeezing through the `2.0 m` side doors) and skidding across the marble floor through the brass-and-red-rope serpentine queue (`POSTS`). Tellers drop behind the solid `1.1 m` wood-and-marble counter (`COUNTER_Z = 4.0`), `GuardPost` draws immediately, and the Circle camera grid escalates a live police response while the vehicle stays trapped on the marble until reversed back down the steps.
2. **Sneaking past the east staff door (`x = 22, z = 4`) — or backing a vehicle right up to the east loading bay beside `VanBay` — to raid the downstairs vault (`CashTrolley1..4`)**: Slipping down the 20-step concrete stair (`x = 26..28.4`) lands you straight in the dock room beside the open `2.9 m` round `VaultDoor` and `VaultGate`; pushing past the couriers or firing inside the armoured `0.7 m`-walled vault triggers an instant silent alarm straight to Police Headquarters (and lets `core/bank.gd` swing `VaultDoor`/`VaultGate` or lock down the dock), while trying to ram or hotwire the parked `bank_van.glb` at `VanBay` meets `7 m` of solid stationary armoured steel (`solid=True`) so escape still requires your own getaway car waiting on the east kerb.
3. **Vaulting the teller counter glass or shooting out the `14 m` front plate-glass windows (`x = ±18`) and four exterior cash machines (`CashMachine1..4`)**: The teller counter glass (`y = 4.0 + 1.9`, solid hit box to `y = 6.7`) blocks a standing vault, forcing a player who wants behind the tills to either smash the glass or flank through the east staff door; shooting out the huge front podium panes showers glass onto the `4 m` granite landing and lets a desperate player leap straight out from the banking hall onto the street pavement beside `Bench1`/`2` instead of running the gauntlet back down the main staircase.

Next: staging/gemini/sheet_car_dealer.md.
