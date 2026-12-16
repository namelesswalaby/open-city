# Building Sheet: `school` (Port Accord Municipal School)

## Chosen
- **Block**: `base:school` (`mods/base/blocks/school.json`, title `"School"`, `road_speed: 8` slow school-zone street, used for Port Accord's municipal neighbourhood schools across the Plat, Eastfield, Northcar, Lowside, and Wendbank, `mods/base/lore/city.md`).
- **Structures & exact layout** (read directly from `mods/base/blocks/school.json`):
  - **`schoolhouse`** (`pos [4, 0, -19]`, `52 × 8.4 × 14 m` two-storey warm `#b08b6a` brick classroom block under `#5a4636` pitched roof, topped on the east wing by the `13 m`-tall square brick **`bell_tower`** at `[22, 0, -19]`).
  - **`hall`** (`pos [-26, 0, -4]`, `16 × 9.5 × 20 m` brick assembly hall & gymnasium along the west side with an east door facing the yard).
  - **`entrance`** (`pos [6, 0, -8.5]`, `12 × 4.2 × 7 m` walk-in rendered `#c9b99a` main foyer, `enterable: true`, `#7a6a55` timber floor, `2.6 × 2.4 m` open south door flanked by two `2.2 × 1.5 m` breakable `glass_pane` windows): furnished inside with **five steel `locker`s** lined along the rear wall (`x = -1.9..+1.9`), **two metal waiting `seats`** (`x = ±4.4`), and the **reception/porter `desk` & `chair`** (`[-4.4, 0.385, 0.8]`).
  - **Yard & basketball court**: fenced (`fence_s`/`fence_e` dark green `#3f5f45`) `40 × 28 m` asphalt court (`[12, 0, 18]`) with painted white court lines and twin basketball hoops (`hoop_w`/`board_w` at `x = -2.6`, `hoop_e`/`board_e` at `x = +26.6`), a `24 × 24 m` west grass lawn (`[-24, 0, 24]`) shaded by three oaks, **three loose `base:ball`s** (`[10, 16]`, `[18, 22]`, `[-22, 22]`), a `9 m` `flagpole` flying a gold `#c9a23a` pennant (`[12, 0, 2]`), three south sideline `bench`es (`z = 31.5`), `trash_can` × 2, `barrier` × 2 and `cone` × 2 screening the west yard, a kerbside `bus_shelter`, and a yellow `#d9a521` school minibus `base:van` parked at the south kerb (`[-2, 0.3, 39.5]`).
- **Jobs**: uses all three canonical `base:school` rows verbatim from `mods/base/people/jobs.json` lines 25–27 (`Teacher`, `Student`, `Caretaker`).
- **Currency**: omitted / relative only; no real-world schools, brands, or people.

---

## Why it is here (Star Trek V)

Port Accord's school board built these solid two-storey brick schoolhouses and bell towers across Eastfield, Northcar, and Lowside between 1879 and 1956 so every working neighbourhood had classrooms within walking distance of the car lines, setting the street speed down to `8 m/s` outside the green iron fence. In 2030, even though Megacorp offers free tablet curricula stamped with the M-in-a-ring, the council still keeps brick classrooms, wooden foyers, and outdoor asphalt courts open from `08:00` to `16:00` — because working parents at the docks, works, and Mega Mart need somewhere safe for teenagers and kids during shift hours, and after `16:00` the fenced asphalt hoops and three loose balls double as the neighbourhood's unofficial evening basketball court.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (already present verbatim in `mods/base/people/jobs.json` lines 25–27):

```json
[
  { "name": "Teacher", "at": ["base:school"], "share": 3, "hours": [8, 16] },
  { "name": "Student", "at": ["base:school"], "share": 3, "hours": [9, 16] },
  { "name": "Caretaker", "at": ["base:school", "base:towers", "base:estate"], "share": 1, "hours": [7, 15] }
]
```

*(Teachers arrive at `08:00` signing in at the foyer `desk`, leading classes inside `schoolhouse` and `hall`, and supervising break time beside the flagpole; students stream off the kerbside `bus_shelter` and the yellow `#d9a521` minibus from `09:00` to `16:00`, stowing bags by the five foyer `locker`s and shooting around the twin hoops; the caretaker opens the gates at `07:00`, sweeps the court, sets out `cone` × 2 and `barrier` × 2 along the drop-off lane, and locks the hall door before leaving at `15:00`.)*

---

## Who lives here

Nobody lives in `base:school` (not listed in `mods/base/people/homes.json`). After `16:00` the yellow minibus pulls out or sits quiet on the kerb, the bell tower falls silent, and locals from the surrounding terraces wander onto the open court under the five yard lamps (`lamps`) to kick and shoot the three loose balls until dark.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The fenced asphalt basketball court & three loose balls (`base:ball` × 3, `hoop_w`, `hoop_e`)**
   - **Where**: south-east `40 × 28 m` paved play court (`[12, 0, 18]`) with twin `3.2 m` hoops and white `#e4e0d4` backboards, plus the west grass lawn (`[-24, 0, 24]`): three `1 kg` `light` balls (`[10, 16]`, `[18, 22]`, `[-22, 22]` — `kicked`, `carry`, `throw` per `docs/objects.md`).
   - **When used**: dribble-kick or pick up and throw (`carry` / `throw`) any of the three `1 kg` balls at `board_w` or `board_e` — bouncing them cleanly off the `1.6 m` backboards and watching nearby students or off-hours locals cheer or chase a wild rebound across the court.
   - **Before You, After You**: before you walk through the fence gap at lunchtime, two students stand near `hoop_e` taking turns tossing `ball` at the backboard while a teacher watches from the middle sideline `bench` (`[12, 0.45, 31.5]`); after you move on, one of them jogs over to retrieve the stray ball from the west grass under the oak trees.

2. **The walk-in school foyer (`entrance`: five `locker`s, reception `desk`, waiting `seats`)**
   - **Where**: centered between `schoolhouse` and `hall` at `[6, 0, -8.5]` (`2.6 × 2.4 m` open south doorway off the paved path), holding five `60 kg` steel `locker`s along the north wall, two visitor `seats` (`metal`, seats at `0.45 m`), and the oak reception `desk` & `chair` (`[-4.4, 0.385, 0.8]`).
   - **When used**: sit (`[E] Sit`) on the waiting `seats` out of the rain, check the clipped notice sheet on the reception `desk` (listing term dates, school-zone speed warnings, and evening community meetings in `hall`), or inspect the five rattling steel `locker`s lined against the rear plaster.
   - **Before You, After You**: before you step inside at `08:45`, the caretaker stands by the reception `desk` jotting a repair note for a loose window latch while a late student grabs a coat from locker 3; after you step back out under the `flagpole`, a teacher pauses at the open doorway checking the weather before lunch break.

3. **The three sideline benches (`[2 / 12 / 22, 0.45, 31.5]`) & kerbside yellow school minibus (`base:van`)**
   - **Where**: three timber `bench`es (`armful` 40 kg, seats at `0.45 m` every `0.55 m`) lined along the south baseline of the basketball court inside `fence_s`, right behind the yellow `#d9a521` school `base:van` parked on the kerb at `[-2, 0.3, 39.5]`.
   - **When used**: sit (`[E] Sit`) along the court edge watching slow `8 m/s` school-zone traffic crawl past the bus shelter, or climb into the yellow school `base:van` (`enter` verb) if you want a loud, unmistakable bright-ochre getaway van sitting right on the kerb (immediately drawing angry shouts from the caretaker and fast police attention because of the school-zone cameras).
   - **Before You, After You**: before you reach the south fence at `15:45`, two parents sit on the west `bench` (`[2, 0.45, 31.5]`) waiting for the bell tower to ring while the yellow van idles by the kerb; after you walk past, students pour out of `entrance` past the `flagpole` and fan out toward `bus_shelter`.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "school_teach_1",
      "job": ["Teacher"],
      "hours": [8, 16],
      "text": "School zone drops to eight metres a second outside that green fence, and the kerb cameras fine you before you finish braking."
    },
    {
      "id": "school_teach_2",
      "job": ["Teacher"],
      "text": "Megacorp donated thirty free tablets last term — every single one opens straight to their own search page, so we keep the chalkboards."
    },
    {
      "id": "school_teach_3",
      "job": ["Teacher"],
      "mood": ["warm"],
      "text": "Court stays open after four if you fancy shooting a ball. Just toss it back over the fence if it rolls into the lane."
    },
    {
      "id": "school_teach_4",
      "job": ["Teacher"],
      "saw": "crime",
      "text": "Get out of the school yard right now! Every child back inside the foyer!"
    },
    {
      "id": "school_stud_1",
      "job": ["Student"],
      "hours": [9, 16],
      "text": "West hoop's bent two inches to the left, so nobody shoots on that end unless they're losing."
    },
    {
      "id": "school_stud_2",
      "job": ["Student"],
      "text": "If you kick the ball hard enough off the concrete barrier, it clears the green fence and bounces all the way to the bus shelter."
    },
    {
      "id": "school_stud_3",
      "job": ["Student"],
      "mood": ["warm"],
      "text": "Yellow minibus driver lets us sit in the back row if we don't bang on the roof when we hit the Cutting."
    },
    {
      "id": "school_stud_4",
      "job": ["Student"],
      "mood": ["short"],
      "text": "You're not on staff, are you? Caretaker hates strangers poking round the foyer lockers."
    },
    {
      "id": "school_care_1",
      "job": ["Caretaker"],
      "hours": [7, 15],
      "text": "Those two concrete barriers weigh four hundred kilos apiece so nobody cuts across the grass pitch in a hatchback."
    },
    {
      "id": "school_care_2",
      "job": ["Caretaker"],
      "text": "Bell tower's purely for show since seventy-eight, though the pigeons still use it every morning."
    },
    {
      "id": "school_care_3",
      "job": ["Caretaker"],
      "mood": ["short"],
      "text": "Keep cars off the asphalt court. I just repainted those white baselines last Tuesday."
    },
    {
      "id": "school_care_4",
      "job": ["Caretaker"],
      "weather": ["rain", "storm"],
      "text": "Three balls left out in the puddles again. Kids run for the bus shelter the second a drop hits."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **PORT ACCORD MUNICIPAL SCHOOL** (carved on a pale dressed limestone lintel tablet over the `2.6 m` south foyer entrance of `entrance`, paired with a dark-green municipal notice board beside the south gate showing term hours and the `8 m/s` school-zone speed warning, and the `9 m` `flagpole` flying the school's gold `#c9a23a` pennant).
- **Colours (hex)** (strictly matching `mods/base/blocks/school.json`):
  - Schoolhouse & bell-tower brick: `#b08b6a` / `#a8805f` (warm buff-red municipal brick)
  - Foyer render & lintel stone: `#c9b99a` / `#e4e0d4`
  - Perimeter fence & notice board backing: `#3f5f45` (civic school green)
  - School pennant & minibus: `#c9a23a` / `#d9a521` (school gold-yellow)
- **Lettering**: neat incised Edwardian/mid-century serif capitals cut into the pale lintel over the open foyer door, echoed in white painted sans-serif on the dark-green gate notice board.

---

## What a player will try (the What If rule)

1. **Driving the yellow school `base:van` (or any car) straight through the open gap between `fence_s` and the west lawn, past `cone` × 2, onto the `40 × 28 m` asphalt basketball court to punt all three `1 kg` balls like giant beach balls**: A car weaves cleanly past the two `3 kg` cones and shoots across the court (avoiding the two `400 kg` `car_only` concrete `barrier`s shielding the west grass pitch), blasting `ball` × 3 sky-high off the bumper and skidding doughnuts across the freshly painted white baselines while the caretaker sprints out of `entrance` waving his keys and school-zone cameras alert police immediately.
2. **Smashing a car or motorbike straight through the `2.6 × 2.4 m` open foyer door (`entrance`) or either flanking `2.2 × 1.5 m` breakable `glass_pane` window**: A motorbike or narrow car fits straight through the foyer doorway onto the `#7a6a55` timber floor, toppling the reception `desk` (`45 kg`) and scattering `chair` (`6 kg`) and waiting `seats` (`25 kg`) against the five steel `locker`s (`60 kg` `heavy`) while shattering both front panes (`glass` kind: `shatter`).
3. **Turning the basketball court (`hoop_w`, `hoop_e`) into an impromptu physics stunt yard**: Using `carry` / `throw` on the three `1 kg` balls or two `3 kg` cones lets players sink genuine physics bank-shots off `board_w` and `board_e` — or try launching a motorbike off the slight west verge while dodging the `1.3 m` solid green perimeter fence (`fence_s`, `fence_e`).

Next: staging/gemini/sheet_farm.md.
