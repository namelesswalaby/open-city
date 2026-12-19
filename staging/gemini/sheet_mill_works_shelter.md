# Building Sheet: `mill_works_shelter`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 14.*

## Chosen
- **Block & trade keys**: `mill_works_shelter` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "works_shelter"` (`pos [85.5, 0.0, -29]`, `yaw: -90`, facing Main Street on the west edge of the Village Green, linked to `mill_cafe` across the street via `CafeToGreen` and `ShelterApron`). Used `base:mill_falls` as the `at` key with `only_near: true`. It is an open-fronted roadside timber shelter (`3.82 m` clear front, no door or shutter), so it does not take a shutter row in `mods/base/hours/shops.json`; its caged overhead bulkhead lamp (`0.0, 2.28, -0.05`) runs on the centre-post timer box dusk-to-dawn and around the `05:40`, `13:40`, and `21:40` departures.
- **Jobs (Star Trek V honesty)**: Nobody is stationed inside a `4 × 2 m` timber bus shelter all day—inventing a ticket clerk here would fail the Star Trek V test. Instead, the shelter is the village pickup point for Tolvermill's **Wendwater Laboratories** workforce (`company: "wendwater"` in `mods/base/brands/megacorp.json`). Provided `jobs.json` rows for the `"Wendwater shift hand"` (early/day/night rotations waiting at `base:mill_falls` before the `05:40`, `13:40`, and `21:40` coaches until the full `wendwater_*` plant blocks are wired into `jobs.json`) and `"Works coach driver"`, so the shelter actually draws badge-wearing shift workers and has real voice lines.
- **Unbaked west bench**: `art/mill_works_shelter.py` deliberately omits a baked bench so Open City's `1.70 × 0.88 × 0.59 m` interactive bench drops straight into `BENCH_POS = (-0.90, 0.00, -0.54)` facing `+Z`, leaving the east bay (`x: +0.06..+1.91`) open for covered standing and the timetable case (`+1.02, 1.44, -0.915`).

## Why it is here
Put up on the edge of Tolvermill Green in 2005 by Wendwater Laboratories' facilities department—cheaply built in treated timber on galvanised rot-proof post shoes with a single replacement corrugated roof sheet bolted on years later—so Tolvermill's three-shift workforce had somewhere dry to wait for the company's `05:40`, `13:40`, and `21:40` staff coaches without crowding into `mill_cafe` or arriving at the clean-room gates soaked through. The parish keeps the grass around `ShelterApron` mown; Wendwater pays the timer-box light bill and updates the three-block timetable behind perspex once a year.

## Who works here
No resident staff sit inside the shelter full-time; these rows for `mods/base/people/jobs.json` supply the Wendwater commuters and coach driver who gather at `base:mill_falls`'s works shelter (and can add `"base:wendwater_e1"` once the works gate block is wired):

```json
{ "name": "Wendwater shift hand", "company": "wendwater", "at": ["base:mill_falls"], "share": 4, "hours": [5, 14], "only_near": true },
{ "name": "Works coach driver", "company": "wendwater", "at": ["base:mill_falls", "base:depot"], "share": 1, "hours": [5, 14], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). It is an open-fronted `4.0 × 2.0 m` bus shelter on a `4.36 × 2.36 m` concrete pad.

## Three things a player can use

1. **West-Bay Shelter Bench** (`street/bench`, `like: "bench"`)
   - Record: `made_of: "wood"`, `mass: 150.0` (anchored street bench; `loose_at: 9.02 m/s`), `box: [1.70, 0.88, 0.59]`, `heft: "anchored"`, `height: "knee"`, `verbs: ["step_on", "sit"]`, `seats: {"height": 0.45, "each": 0.55, "back": "-z"}` (3 seats facing `+Z` straight out onto Main Street and across toward `mill_cafe`).
   - Where it stands: Dropped cleanly into the unbaked reserved west bay `BENCH_POS = (-0.90, 0.00, -0.54)`, backed right against the painted green rub-rail (`-0.985, 0.84, -0.92`) and shielded from crosswinds by the west half-glazed side screen (`x = -1.98`).
   - When used: `[E] Sit` seats up to three players under the backward-sloping corrugated roof (`cover` shielded from rain, so sitters stay dry in storms) with clear sightlines up and down Main Street through both upper side windows (`y: 1.04..2.04 m`). A car jumping `ShelterApron` at `>= 9.02 m/s` knocks the bench loose as a `150 kg` rigid body and throws any sitters (`core/seats.gd` `knock_loose`).
   - Before You, After You: In the twenty minutes before `05:40`, `13:40`, and `21:40`, shift workers take the bench first (`docs/objects.md` bus-stop sitting rule) while latecomers stand in the east bay; in heavy rain at other hours, passing walkers duck under the roof to sit until the shower passes.
2. **Roadside Litter Bin** (`street/bin`, `like: "bin"`)
   - Record: `made_of: "metal"`, `mass: 66.0`, `box: [0.46, 0.92, 0.46]`, `heft: "anchored"`, `loose_at: 5.64`, `height: "waist"`, `verbs: ["vault", "climb"]`, `shot: "shove"`, `car: "comes_loose"`, `burned: "nothing"`.
   - Where it stands: Bolted onto the north-east corner of `ShelterApron` just outside the front-east timber post (`x = +2.35, y = 0.00, z = +0.85` in shelter local space, right beside `ShelterToGreen`), keeping the `3.82 m` open boarding front completely clear.
   - When used: Provides quick waist-high metal cover right beside the shelter opening; clipping it at `>= 5.64 m/s` while cutting the kerb knocks it loose down Main Street as a rolling `66 kg` metal rigid body that resets once players leave `300 m`.
   - Before You, After You: Commuters finishing coffee cups from `mill_cafe` stop by the bin for `3–5 s` on their walk across `CafeToGreen` before stepping into the east standing bay of the shelter.
3. **Shift Timetable Case & Bulkhead Timer Box** (scene interaction marker on the east rear windbreak `(+1.02, 1.44, -0.915)` and centre-post timer box `(0.0, 1.72, -0.885)`)
   - Record: Fixed shelter fixtures (`heft: "static"`, perspex cover `made_of: "glass"` / `shot: "shatter"`, timer switch box `made_of: "metal"` / `shot: "shove"`).
   - Where it stands: Mounted on the inside of the rear timber windbreak in the clear east standing bay (`+1.02, 1.44, -0.915`) beside the weatherproof timer switch box (`0.0, 1.72, -0.885`).
   - When used: Pressing `[E] Read timetable` at the case displays a crisp one-line HUD note of the current game clock against the next Wendwater shift bus (`05:40 · 13:40 · 21:40`); flicking `[E] Toggle timer` on the centre post overrides the caged overhead bulkhead light (`0.0, 2.28, -0.05`) on or off for `60 s` (useful for plunging the stop into darkness at night or flashing it in fog).
   - Before You, After You: Standing workers in the east bay glance at the perspex timetable (`wait: [10, 25]`) and look south through the side sightline window (`+1.98, 1.54`) toward `BridgeRoad` for the coach's headlights; after the bus clears, the timer returns the lamp to its automatic dusk schedule.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_wend_1", "job": ["Wendwater shift hand"], "hours": [5, 7], "text": "Five-forty coach waits ninety seconds and not a second more. Miss it and you're explaining yourself to a turnstile scanner." },
{ "id": "mill_wend_2", "job": ["Wendwater shift hand"], "text": "The miller's family never sold out to Megacorp, and Wendwater still only gave us one galvanised roof sheet for the bus shelter. Sounds about right." },
{ "id": "mill_wend_3", "job": ["Wendwater shift hand"], "mood": ["short"], "text": "Whole lab smells of sterile soap and recycled air. Best part of the shift is smelling damp timber when the bus door opens on the Green." },
{ "id": "mill_wend_4", "job": ["Wendwater shift hand"], "weather": ["rain", "storm"], "text": "At least they sloped the roof backwards. Better than the old council stop where the gutter emptied straight down your collar." },
{ "id": "mill_coach_1", "job": ["Works coach driver"], "hours": [5, 10], "text": "Tolvermill Green, Old Highway turn, Wendwater Gate One. Three loops a day, and somebody's always running out of the cafe with an open mug." },
{ "id": "mill_coach_2", "job": ["Works coach driver"], "text": "MRMC's already testing driverless shuttles on the motorway loop. Enjoy a real driver who actually waits when he sees you sprinting." },
{ "id": "mill_coach_3", "job": ["Works coach driver"], "mood": ["short"], "text": "Badge up before you step on the stairs. Gate One logs the coach manifest before the barrier even lifts." },
{ "id": "mill_coach_4", "job": ["Works coach driver"], "weather": ["fog"], "text": "River fog sits thick over the covered bridge until nine. Half the shift only know I'm here by the horn." }
```

## Its sign
- Name over the door: Small narrow aluminium works stop plate bolted centrally to the `4.40 m` green front roof fascia (`0.0, 2.56, +1.20`): `WENDWATER WORKS BUS · STOP 1 (TOLVERMILL GREEN)`, paired with the Megacorp `M`-in-a-ring mark (`#163f6e` disc, `#f2b632` ring, `#ffffff` letter) and Wendwater's teal stripe (`#1f8a7a`, matching `mods/base/brands/megacorp.json`) printed at the top header of the paper schedule inside the perspex timetable case (`+1.02, 1.44, -0.915`).
- Colours: Timber frame `#6a5138`, green fascia `#476253`, Wendwater header stripe `#1f8a7a`, plate text `#ffffff` on `#163f6e` navy band, timetable sheet `#e8e3d5` (`paper`) with dark charcoal shift rows.
- Lettering: Clean corporate sans-serif capitals matching Wendwater Laboratories' industrial signage, unlit on the fascia and lit indirectly inside by the caged overhead bulkhead lamp (`#f0ead8`).

## What a player will try
1. Plough a car straight across `ShelterApron` into the open `3.82 m` front of the shelter: The concrete pad and anchored `150 kg` street bench (`loose_at: 9.02 m/s`) take the first hit—at high speed the bench tears loose, throwing any waiting shift workers, while the `7` solid timber post-and-wall colliders (`PZ_BACK` at `-0.96`, front corner posts at `±1.98, +0.96`) stop the vehicle dead from smashing onto the Village Green grass and shatter both framed side sightline windows (`glass`, `shatter`).
2. Climb onto the backward-sloping corrugated shed roof (`Y_BACK_U = 2.18 m`, `<= 2.40 m` `climb.most`) from behind on the Village Green side: Because the low rear eave sits at `2.18 m` (`head` height), a player on foot can vault/climb cleanly up onto the corrugated roof from the grass behind the windbreak, turning the shelter into a surprise rooftop perch covering both Main Street and `mill_cafe`'s doorway.
3. Flip the centre-post timer switch off at `21:30`, shatter the caged bulkhead light (`lamp`), and park a stolen van sideways across `ShelterApron` right before the `21:40` shift pickup: Waiting workers step out around the van to check Main Street (`car_close` / `bumped` barks if the engine revs), while the darkened shelter stops giving away a hiding player's silhouette from `BridgeRoad`.

Next: `staging/gemini/sheet_mill_church.md`.
