# Port Accord Municipal Park & Kiosk (`base:park`)

## Chosen

- **Block**: `mods/base/blocks/park.json` (`base:park`, `"Park"`). A full `74 × 74 m` green square (`#4f7a45`) quartered by two `3 m` gravel footpaths (`#b7a98a`), planted with eighteen oaks and pines, lit by five lamps, and furnished with six park benches, two litter bins, two street bins, a kerbside post box (`[-6.6, -6.1]`), two entrance noticeboards (`[±4.2, ±34.5]`), a `3 × 5 × 3 m` grey stone **`monument`** (`[14, 0, 14]`), three loose footballs on the lawns, a stray timber `plank` (`[-22, 0.05, 22]`), and a walk-in teal-blue **`kiosk`** (`[-12, 0, -10]`, `8 × 3.2 × 6 m`, `#3f6f7a`, open `4.0 × 1.2 m` south serving hatch above a `1.0 m` sill, `1.4 × 2.2 m` west staff door, `counter`, `fridge`, `crate`, and `barrel` inside).
- **Name**: **Port Accord Municipal Park** (reusable neighbourhood park block — representative sign **Croft Gardens · Port Accord Parks Department**, with the teal shed trading as **Park Tea Kiosk**).
- **Jobs**: `mods/base/people/jobs.json` already routes **Groundskeeper** (`[7, 15]`), **Retired** (`[10, 16]`), and **Out of work** (`[11, 17]`) onto `base:park`. All three are kept verbatim, alongside one optional **Kiosk attendant** (`[9, 17]`) to staff the open south serving hatch of the teal kiosk.
- **No currency units**: Tea, ice lollies, and council fines use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord is mostly brick, slate, tarmac, and sea wind, so the council carved out full-block squares between the estates, terraces, and office courts as public breathing room. Two straight gravel paths cut the grass into four lawns so commuters can cross corner-to-corner without ruining their shoes, while the south-east lawn holds a `5 m` grey limestone **monument** to Port Accord's dock and municipal workers — weathered enough that nobody reads the inscription anymore, though everybody uses it to give directions ("left at the grey pillar").

In the north-west quadrant sits the teal-painted **`kiosk`**, originally a park keeper's tool shed converted into a tea-and-ice-cream hatch. Its `4 m` south window has no glass at all — just a wide counter and an open ledge where retired locals queue for paper cups of tea, groundskeepers fill water cans from the rear `barrel`, and kids who have been kicking the three loose footballs across the south-west grass lean their elbows on the sill.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first three rows are canonical in `jobs.json`; the fourth is an optional addition for the walk-in tea kiosk:

```json
[
  { "name": "Groundskeeper", "at": ["base:park", "base:sports_ground", "base:village_green"], "share": 1, "hours": [7, 15] },
  { "name": "Retired", "at": ["base:park", "base:village_green", "base:shops"], "share": 10, "hours": [10, 16] },
  { "name": "Out of work", "at": ["base:shops", "base:park", "base:stanehollow_shops"], "share": 5, "hours": [11, 17] },
  { "name": "Kiosk attendant", "at": ["base:park"], "share": 1, "hours": [9, 17] }
]
```

- **Groundskeeper** (`07:00–15:00`): Empties the two path `trash_can`s and two `bin`s, rakes the `3 m` gravel cross-paths, checks the council's autonomous grass-trimmer dock behind the pines, and repairs broken bench slats (hence the spare `plank` left lying at `[-22, 22]`).
- **Retired** (`10:00–16:00`): Occupies the six benches facing the cross-paths, feeding pigeons, arguing over Port Accord council budgets, and watching cars drift round the park perimeter.
- **Out of work** (`11:00–17:00`): Uses the free benches and the shelter of the oaks to make calls, scroll job boards, or kick one of the loose footballs around the empty north-east lawn.
- **Kiosk attendant** (`09:00–17:00`): Unlocks the west door of the teal `kiosk`, switches on the `fridge`, stacks cup sleeves off the `crate`, and serves hot tea and cold cans across the `4 m` open south hatch.

---

## Who lives here

Nobody officially lives in the park. `base:park` is not listed in `mods/base/people/homes.json` (`0` residents), though the benches near the central lamp stay warm past dusk on mild evenings.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/park.json`:

1. **The three loose park footballs (`base:ball` × 3, light — pick up/kick/throw)**
   - **What they are**: Two balls resting on the south-west lawn (`[-18, 16]` and `[-16, 19]`) and a third across the park on the north-east grass (`[20, -18]`).
   - **Use**: Kick down the `3 m` gravel cross-paths, bounce off the grey stone `monument`, or lob straight through the open `4.0 × 1.2 m` south serving hatch into the teal `kiosk`.
   - **Before You, After You**: Kids and idle passers-by knock them between the oaks all afternoon. Boot all three out into the surrounding street and the groundskeeper grumbles while tossing a stray one back onto the grass the next morning.

2. **The spare repair plank (`base:plank`, medium — carry/lean/throw)**
   - **What it is**: The loose timber `plank` lying on the south-west grass (`[-22, 0.05, 22]`), left beside a bench-repair spot.
   - **Use**: Haul across the park to bridge the `1.0 m` open serving sill of the `kiosk`, prop against the `monument` plinth as a low ramp for a bicycle or scooter, or jam into the `1.4 × 2.2 m` west kiosk doorway.
   - **Before You, After You**: The groundskeeper dropped it there before heading back to the shed for coach bolts. If the player moves it onto the central gravel crossing or props it on the monument, the groundskeeper retrieves it on the next 07:00 circuit.

3. **The teal kiosk counter, crate, and barrel (`base:counter` heavy, `base:crate` & `base:barrel` medium — vault/carry/push)**
   - **What they are**: The walk-in refreshment hut at `[-12, -10]` with an unglazed `4 m` south hatch (`sill: 1.0 m`), west door, serving `counter`, drinks `fridge`, wooden `crate`, and rear water `barrel`.
   - **Use**: Vault straight over the unglazed south counter sill instead of using the west door, haul the `crate` or `barrel` out onto the gravel path, or shove the heavy `counter` across the west doorway and run the kiosk as an impromptu fort.
   - **Before You, After You**: The attendant restocks the `fridge` from the `crate` every morning and keeps the `barrel` filled for rinsing cloths. Wreck the counter line or carry the crate out under the oaks and the kiosk shuts early with a handwritten card propped on the sill.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, reflecting Port Accord's public lawns and the One Note Different rule (autonomous silent lawnbots, air-quality displays on park boards, tap-only kiosk hatches, drone-free park bylaws):

```json
{
  "about": "Lines for regulars and staff at Port Accord Municipal Park (base:park).",
  "lines": [
    {
      "id": "park_groundskeeper_01",
      "job": "Groundskeeper",
      "text": "The council's little mower robot does the open grass fine, then gets jammed on a pine cone and texts my phone at six in the morning."
    },
    {
      "id": "park_groundskeeper_02",
      "job": "Groundskeeper",
      "text": "Leave that loose plank on the south-west grass where it is — I'm replacing two rotten slats on the east bench after tea."
    },
    {
      "id": "park_groundskeeper_03",
      "job": "Groundskeeper",
      "text": "Found three footballs in the rhododendrons and one wedged behind the monument since Monday; nobody ever comes back for them."
    },
    {
      "id": "park_groundskeeper_04",
      "job": "Groundskeeper",
      "text": "Every tree here's got a soil tag wired into the parks dashboard, and we still only water them when it rains."
    },
    {
      "id": "park_retired_01",
      "job": "Retired",
      "text": "That grey pillar used to have bronze plaques on all four sides until somebody nicked the west one back when the Yards slowed down."
    },
    {
      "id": "park_retired_02",
      "job": "Retired",
      "text": "Noticeboard at the south gate shows the air quality now — green when the sea wind's up, amber when the works over Wendbank fire up."
    },
    {
      "id": "park_retired_03",
      "job": "Retired",
      "text": "Sit on the north bench before eleven and you get the sun; sit there after two and you get every pigeon from the Town Hall roof."
    },
    {
      "id": "park_retired_04",
      "job": "Retired",
      "text": "Tea from the teal hut costs half what the mall cafés charge, even if you have to tap a card like you're boarding a train."
    },
    {
      "id": "park_outofwork_01",
      "job": "Out of work",
      "text": "Public wifi off the park lamp only reaches the two middle benches, so half of us sit here pretending we're admiring the oaks."
    },
    {
      "id": "park_outofwork_02",
      "job": "Out of work",
      "text": "Every job portal asks for a video intro scored by a bot now — easier to just walk down to the depot and ask if a van's empty."
    },
    {
      "id": "park_outofwork_03",
      "job": "Out of work",
      "text": "If you kick that ball over the hedge, fair warning: the corner camera thinks anything fast off the kerb is a traffic incident."
    },
    {
      "id": "park_outofwork_04",
      "job": "Out of work",
      "text": "At least nobody moves you along here as long as you don't climb the monument or bother the kiosk."
    },
    {
      "id": "park_kiosk_01",
      "job": "Kiosk attendant",
      "text": "Hatch is open nine till five, rain or shine — no glass in the front so if the wind swings south you get sea spray in your tea."
    },
    {
      "id": "park_kiosk_02",
      "job": "Kiosk attendant",
      "text": "Please stop kicking footballs through the serving window; last Tuesday one knocked half my cups straight into the water barrel."
    },
    {
      "id": "park_kiosk_03",
      "job": "Kiosk attendant",
      "text": "Tap card on the little grey pad by the counter — council stopped sending a cash float round the parks three summers ago."
    },
    {
      "id": "park_kiosk_04",
      "job": "Kiosk attendant",
      "text": "Cold cans are in the tall fridge behind me; if the door hums loud, give it a nudge with your hip and it settles."
    }
  ]
}
```

---

## Its sign

- **Park entrance boards (`base:sign` at `[4.2, 34.5]` and `[-4.2, -34.5]`)**: Deep municipal park green `#2f5236` enamelled steel boards framed in dark iron `#26282a`, cream lettering `#e6e2d4`:
  - **`PORT ACCORD PARKS DEPARTMENT · PUBLIC GARDENS`**
  - Bylaws beneath in smaller sans-serif: **`NO MOTOR VEHICLES · NO COMMERCIAL DRONES BELOW ROOF HEIGHT · KEEP TO GRAVEL PATHS AFTER RAIN`**, plus a small e-ink air-quality bar clipped into the lower-right corner.
- **Kiosk fascia**: Painted timber board over the `4 m` south hatch matching the teal walls `#3f6f7a` with warm cream capitals `#ebe5d3`: **`PARK TEA KIOSK · HOT DRINKS & ICES`**.

---

## What a player will try (the What If rule)

1. **Drive a car off the street straight down the `3 m` gravel cross-path, clip the `monument`, and try to order from the teal `kiosk` hatch drive-through style.**
   - *What happens*: The `3 m` path is wide enough for a saloon to tear straight through the heart of the block; benches and trash cans go flying off the crossing, retirees sprint behind the oaks, and pulling up sideways under the `4 m` open south hatch lets the player hop straight from the car roof through the window onto the kiosk `counter`.

2. **Collect all six park benches and build a ramp or barricade around the `3 × 5 × 3 m` stone `monument`.**
   - *What happens*: Because all six `base:bench` props and the stray `base:plank` are physical objects, dragging them across the lawn lets a determined player ring the monument or stack enough height to climb onto the `3.2 m` flat roof of the teal `kiosk` and kick all three footballs down on passers-by.

3. **Kick all three footballs through the unglazed south hatch into the `kiosk`, then push the `counter` or `fridge` against the west door from outside.**
   - *What happens*: Everything bounces wildly around the `8 × 6 m` interior, rattling the `crate` and `barrel`, while wedging a bench or trash can across the `1.4 × 2.2 m` west door forces anyone inside to vault back out across the `1.0 m` serving sill onto the path.

Next: staging/gemini/sheet_retail.md.
