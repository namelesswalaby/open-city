# Port Accord Town Hall (`base:town_hall`)

## Chosen

- **Block**: `mods/base/blocks/town_hall.json` (`base:town_hall`, `"Town Hall"`). Port Accord's civic centrepiece: a `46 × 14 × 22 m` pitched-slate stone main **`hall`** (`#b9b2a0`), crowned by a `25 m` stone **`tower`** (`7 × 25 × 7 m`, verdigris-slate cap `#3f4a45`) and flanked by two `10 × 9 × 14 m` stone wings (`wing_w` and `wing_e`). Out front, four `5.2 m` limestone columns (`column_1..4`) shelter the walk-in **`lobby`** (`18 × 5.2 × 9 m`, `#c2bba8`, `3.2 × 3.0 m` open central doorway, two `2.6 × 2.0 m` front windows; inside: twin opposing registry `counter`s with `chair`s, three central steel filing `cabinet`s, and two facing banks of waiting `seats`). South of the steps opens a `56 × 26 m` paved civic square featuring twin `10 m` flagpoles flying Port Accord's red (`#b5452f`) and harbour-blue (`#2f6f8f`) banners, a `6 × 6 m` stone **`fountain`** topped by a `4.2 m` weathered bronze **`statue`** (`#6f7a70`), four plaza benches, two trash cans, and eight flanking trees. Behind the hall lies a twelve-bay rear car park with four awake vehicles (three sedans and a white council van) and a `base:ticket_machine`.
- **Name**: **Port Accord Town Hall** (the city's municipal seat on the Plat, housing the council chamber above, the public registry and rates counters inside the portico lobby, and the civic square out front).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Clerk** (`[9, 17]`) and **Council officer** (`[9, 17]`) to `base:town_hall`. Both are kept verbatim, with an optional **Civic attendant** (`[8, 17]`) for the flagpoles, portico reception, and fountain square.
- **No currency units**: Rates, permit fees, and fines use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord was chartered as a working port before it became a modern city of glass towers and camera poles, and the Town Hall is the one stone building that refuses to look hurried. Its `25 m` central tower was meant to out-top the masts along the Ditch and still anchors the Plat's skyline across from the Circle.

Inside the four-column portico, the `18 × 9 m` walk-in **lobby** is where ordinary citizens collide with municipal machinery: the west `counter` takes births, marriages, and electoral roll queries; the east `counter` takes planning objections, stall licences, and council-rates arrears; between them stand three battered steel `cabinet`s holding the paper plat maps nobody has finished scanning since 2019, and two banks of waiting `seats` where residents sit staring at the queue screen. Out on the south plaza, protests, lunch-break office workers, and stray skateboarders gather around the `6 m` `fountain` and the `4.2 m` bronze `statue` of Port Accord's nineteenth-century harbour engineer, while official council sedans and the white maintenance van slip quietly in and out of the twelve-bay rear lot.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first two rows are canonical in `jobs.json`; the third is an optional addition for the portico and square:

```json
[
  { "name": "Clerk", "at": ["base:offices", "base:town_hall"], "share": 8, "hours": [9, 17] },
  { "name": "Council officer", "at": ["base:town_hall", "base:offices"], "share": 2, "hours": [9, 17] },
  { "name": "Civic attendant", "at": ["base:town_hall"], "share": 1, "hours": [8, 17] }
]
```

- **Clerk** (`09:00–17:00`): Staffs the twin registry `counter`s inside the walk-in `lobby`, pulling deeds from the three back-wall `cabinet`s, issuing queue tickets, and pointing confused residents toward the overspill office court (`base:offices`).
- **Council officer** (`09:00–17:00`): Reviews highways, docks, and planning files in the stone wings, briefs committee hearings upstairs, and steps out onto the south square when a delegation turns up by the fountain.
- **Civic attendant** (`08:00–17:00`): Hoists the red and harbour-blue flags on `flagpole_w` and `flagpole_e` every morning, clears litter from the `fountain` basin, unlocks the `3.2 m` portico door at half eight, and keeps cars off the stone steps.

---

## Who lives here

Nobody lives in Town Hall. `base:town_hall` is not listed in `mods/base/people/homes.json` (`0` residents). After 17:30 the lobby closes, the flags drop at dusk, and the plaza benches belong to evening dog walkers and quiet skaters.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/town_hall.json`:

1. **The lobby registry counters, chairs, and waiting seats (`base:chair` × 2 light, `base:seats` × 2 heavy, `base:cabinet` × 3 heavy — sit/carry/push)**
   - **What they are**: The full civic reception hall inside the `18 × 5.2 × 9 m` walk-in `lobby`, right behind the four `5.2 m` limestone columns.
   - **Use**: Sit on either bank of waiting `seats` to blend into a queue, carry a clerk's swivel `chair` straight out under the portico columns onto the civic square, or shove the three central filing `cabinet`s across the `3.2 × 3.0 m` open doorway to shut down council business.
   - **Before You, After You**: Clerks sit behind both counters stamping forms while visitors wait along the east and west walls. Drag a clerk's chair out beside the bronze statue and staff suspend counter service until someone hauls it back through the columns.

2. **The four civic plaza benches and two trash cans (`base:bench` × 4 medium, `base:trash_can` × 2 light — sit/push/carry)**
   - **What they are**: Four park-style benches and two bins arranged symmetrically around the `6 × 6 m` `fountain` (`[±8, 18]` and `[±8, 30]`).
   - **Use**: Sit facing the bronze `statue` and twin flagpoles, drag benches right onto the `0.7 m` stone fountain rim as an improvised step up to the `4.2 m` statue plinth, or toss a trash can into the blue fountain basin.
   - **Before You, After You**: Office workers eat sandwiches on the four benches between twelve and two. Rearrange them into a circle round the statue and the civic attendant sighs and drags them back onto the flagstones before the mayor's car pulls up.

3. **The rear municipal fleet (`base:sedan` × 3, `base:van` × 1 — enter/drive)**
   - **What they are**: Four awake vehicles parked in the twelve-bay north rear car park (`z = -31`) — a charcoal mayoral-style saloon, a maroon executive sedan, a cream pool car, and a white council maintenance van — right next to the north `ticket_machine`.
   - **Use**: Slip round the stone wings to hijack an official saloon or the white works van without crossing the busy front square, then sweep round the front portico between the flagpoles.
   - **Before You, After You**: Pool cars rotate out to inspections across Port Accord and Stanehollow during business hours. Pinch the charcoal saloon out of bay one and the civic attendant runs out from behind the wing waving an umbrella.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, reflecting Port Accord civic politics and the One Note Different rule (AI-drafted council minutes, live camera-grid budget fights, Merrocks planning pressure on the Plat, automated parking-ticket appeals):

```json
{
  "about": "Lines for staff at Port Accord Town Hall (base:town_hall).",
  "lines": [
    {
      "id": "townhall_clerk_01",
      "job": "Clerk",
      "text": "West counter for deeds and electoral roll, east counter for planning and rates — and if you're arguing a traffic camera fine, that's online through the AI court."
    },
    {
      "id": "townhall_clerk_02",
      "job": "Clerk",
      "text": "Those three grey cabinets behind me hold every nineteenth-century dock plan in Port Accord; the scanner jammed halfway through 1904 and nobody bought a new drum."
    },
    {
      "id": "townhall_clerk_03",
      "job": "Clerk",
      "text": "Take a seat along the wall and watch the screen — and please don't swap chairs between the two desks, my back's only just settled."
    },
    {
      "id": "townhall_clerk_04",
      "job": "Clerk",
      "text": "Every Monday morning somebody walks in asking why the fountain water looks bluer than the sea; it's dye to stop the algae."
    },
    {
      "id": "townhall_officer_01",
      "job": "Council officer",
      "text": "The council hired a speech-to-text system to draft committee minutes, and last week it renamed Wendbank 'Windbag' fourteen times in one report."
    },
    {
      "id": "townhall_officer_02",
      "job": "Council officer",
      "text": "Megacorp wants two more lanes widened on the Spine; Eastfield wants a pedestrian crossing; my job is sitting between them until five o'clock."
    },
    {
      "id": "townhall_officer_03",
      "job": "Council officer",
      "text": "Yes, the rear staff car park has a ticket machine too — councillors got caught in the local paper parking free while residents paid."
    },
    {
      "id": "townhall_officer_04",
      "job": "Council officer",
      "text": "If the clock tower chimes three minutes slow, don't file a ticket; the bell gear's waiting on a bronze bushing from the Wendbank works."
    },
    {
      "id": "townhall_attendant_01",
      "job": "Civic attendant",
      "text": "Red flag on the west pole is the old Port Charter, blue on the east is the City Council — get them backwards and three retired aldermen phone before nine."
    },
    {
      "id": "townhall_attendant_02",
      "job": "Civic attendant",
      "text": "Stay off the stone fountain rim; the bronze engineer's stood up there a hundred years without anybody climbing his plinth."
    },
    {
      "id": "townhall_attendant_03",
      "job": "Civic attendant",
      "text": "Every time a protest gathers on the square, somebody leaves two traffic cones on the statue's head before the police even walk across the Plat."
    },
    {
      "id": "townhall_attendant_04",
      "job": "Civic attendant",
      "text": "Portico stays clear for foot traffic only — last month a delivery van tried squeezing right between the two middle columns."
    }
  ]
}
```

---

## Its sign

- **Portico entablature (carved directly above `column_1..4`)**: Deeply incised Roman serif capitals cut into pale limestone `#d2ccba` filled in dark bronze `#3b3a34`:
  - **`PORT ACCORD TOWN HALL · MDCCCXCVII`**
- **Lobby entrance plaques (flanking the `3.2 m` doorway)**: Dark bronze plates `#3b3a34` with raised pale brass lettering `#d9c894`: **`MUNICIPAL REGISTRY · COUNCIL CHAMBERS · PUBLIC ENQUIRIES 09:00–17:00`** on the west jamb, and **`CITY OF PORT ACCORD · PLANNING, RATES & LICENSING`** on the east.

---

## What a player will try (the What If rule)

1. **Drive the charcoal official `sedan` off the rear lot, sweep round the wing onto the south plaza, splash straight across the `6 × 6 m` `fountain`, and try to thread between the two middle `5.2 m` columns straight into the `3.2 × 3.0 m` lobby doorway.**
   - *What happens*: The `4.3 m` clear gap between `column_2` (`x = -2.6`) and `column_3` (`x = +2.6`) plus the `3.2 × 3.0 m` doorway is literally wide enough for a saloon to drive clean up the stone steps into Port Accord's civic reception hall — sending both clerks' chairs, the waiting seats, and all three historical filing cabinets skidding across the timber floor!

2. **Climb the `0.7 m` fountain rim and jump onto the `4.2 m` bronze `statue`, or stack the four plaza benches to climb onto the `5.2 m` lobby portico roof.**
   - *What happens*: Standing astride the bronze harbour engineer or perching behind the four classical columns gives a cinematic civic-square view straight down the central promenade between the red and blue flags.

3. **Turn the entire `56 × 26 m` paved civic square into a doughnut drift pad around the central `fountain` using all four rear council vehicles.**
   - *What happens*: Wide flat flagstones, zero bollards on the south kerb, and a central `6 m` stone water feature make Town Hall Square an irresistible public stunt arena right under the `25 m` tower.

Next: staging/gemini/sheet_village_green.md.
