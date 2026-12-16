# Port Accord Athletic Ground (`base:sports_ground`)

## Chosen

- **Block**: `mods/base/blocks/sports_ground.json` (`base:sports_ground`, `"Sports Ground"`). A full-block football ground framed by green `2.2 m` perimeter fencing on three sides (`fence_n/w/e`) and four `20 m` corner floodlight towers (`mast_0..3`). Across the middle lies a stripe-mown `64 × 40 m` pitch (`#5a8a4a` / `#528044`) with white touchlines, penalty areas, and two `7.4 × 2.4 m` white steel goals (`goal0` west, `goal1` east). Along the north touchline rises a `50 m` four-tier concrete grandstand (`stand_1..4`, stepping `1 m` to `4 m`) under a `9.5 m`-high harbour-blue roof (`#3f6a8a`), paired with an elevated charcoal **`scoreboard`** at the north-east corner (`[34, 3, -22]`). Along the open south apron sit two dugout benches, three awake vehicles (two sedans and a burgundy kit van), a trash can, and the walk-in cream **`clubhouse`** (`[-28, 0, 33]`, `14 × 3.6 × 7 m`, `#d9d2c0`, `2.0 × 2.3 m` north door, two `3.0 × 1.4 m` pitch-facing windows; inside: three changing lockers, a bench, a tea-and-bar counter, a rear shelf, and a table with four chairs). On the turf sit one loose football (`[2, 8]`) and three training cones (`x = -10`).
- **Name**: **Port Accord Athletic Ground** (local shorthand: **The Ground**, home pitch of **Port Accord Athletic** in harbour blue `#3f6a8a` and cream `#d9d2c0`).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Groundskeeper** (`[7, 15]`) to `base:sports_ground`. That row is kept verbatim alongside an optional **Clubhouse steward** (`[14, 22]`) for afternoon youth drills, evening floodlight sessions, and the clubhouse bar counter.
- **No currency units**: Gate entry, club subs, and matchday teas use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord's dockers, machinists, and haulage crews needed somewhere to play Saturday football once the old scrub fields on the Plat were built over. The council leased a level block near the Oval to Port Accord Athletic, threw up four concrete terraces with a tin blue roof to keep the sea drizzle off the supporters, and strung four `20 m` floodlight towers round the corners so midweek county fixtures could kick off after shift change.

The cream **`clubhouse`** on the south-west apron does double duty: three steel `locker`s and a wooden `bench` in its west half serve as a cramped boot-and-kit room, while the east half holds the `counter`, trophy `shelf`, and four-chair `table` where match officials sign team sheets, retirees argue over offside calls, and volunteers sell hot bovril through the north windows. Between fixtures the south apron stays open, so local kids sneak onto the grass to boot the loose `ball` between the white posts until the groundskeeper waves them off the penalty box.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first row is canonical in `jobs.json`; the second is an optional addition for evening sessions and matchday clubhouse trade:

```json
[
  { "name": "Groundskeeper", "at": ["base:park", "base:sports_ground", "base:village_green"], "share": 1, "hours": [7, 15] },
  { "name": "Clubhouse steward", "at": ["base:sports_ground"], "share": 1, "hours": [14, 22] }
]
```

- **Groundskeeper** (`07:00–15:00`): Mows the alternating five-metre stripes across the `64 × 40 m` turf, repaints the white touchlines and penalty boxes, checks the goal sockets, and sets out the three orange `cone`s on the west half for training drills.
- **Clubhouse steward** (`14:00–22:00`): Opens the cream `clubhouse` north door, switches on the corner floodlights (`mast_0..3`) and digital `scoreboard` for evening kickoffs, runs the east `counter`, and locks up the kit `locker`s after the last van leaves the south apron.

---

## Who lives here

Nobody lives at the ground. `base:sports_ground` is not listed in `mods/base/people/homes.json` (`0` residents). Late at night only the hum of the four floodlight transformers (when left on) and the rattle of the blue grandstand sheets break the quiet.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/sports_ground.json`:

1. **The match football and three training cones (`base:ball` × 1, `base:cone` × 3, light — pick up/kick/throw)**
   - **What they are**: The football resting near the centre circle (`[2, 0.3, 8]`) and three orange cones lined up at `x = -10` (`z = 0, 4, 8`).
   - **Use**: Shoot straight into either `7.4 × 2.4 m` white goal frame (`goal0` west or `goal1` east), kick the ball up onto the four-tier north concrete stand (`stand_1..4`), or rearrange the cones as a pitch-wide driving slalom.
   - **Before You, After You**: The groundskeeper sets the cones out before lunch for the evening youth drill and leaves a spare match ball on the turf. Boot the ball over the `2.2 m` perimeter fence into the street and the steward digs a scuffed replacement out of the clubhouse lockers the next afternoon.

2. **The clubhouse changing lockers, bench, and bar furniture (`base:locker` × 3 heavy, `base:bench` medium, `base:chair` × 4 light — sit/carry/push)**
   - **What they are**: The full interior of the `14 × 3.6 × 7 m` walk-in `clubhouse` — three steel kit lockers and a changing bench on the west side, a table with four chairs and a bar counter on the east.
   - **Use**: Sit in the clubhouse watching the pitch through the two `3.0 × 1.4 m` windows, haul the four chairs and changing bench out onto the touchline to build an extra dugout, or barricade the `2.0 × 2.3 m` north door during an impromptu siege.
   - **Before You, After You**: Volunteers stack kit bags in the lockers and tea urns behind the counter before 18:00. Clear the chairs out onto the centre circle and the steward spends half an hour cursing while hauling them back before rain hits.

3. **The burgundy kit van and two parked cars on the south apron (`base:van`, `base:sedan` × 2 — enter/drive)**
   - **What they are**: Three awake vehicles lined nose-to-tail along the open south apron (`z = 34`, facing east and west) with zero fence separating them from the `64 × 40 m` grass pitch.
   - **Use**: Climb straight into the burgundy `van` or either `sedan` and drive directly onto the pitch — playing full-contact car football with the loose `base:ball` against the `7.4 m` white goals.
   - **Before You, After You**: Coaches and stewards park on the south gravel strip so kit bags stay close to the clubhouse. Drive a single wheel onto the mown stripes and the groundskeeper drops his line marker and chases you down the touchline.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, grounded in Port Accord football and the One Note Different rule (automated pitch-moisture sensors, robotic line-marking buggies, live-stream cameras clipped to the floodlight masts, LED scoreboards):

```json
{
  "about": "Lines for staff at Port Accord Athletic Ground (base:sports_ground).",
  "lines": [
    {
      "id": "sports_groundskeeper_01",
      "job": "Groundskeeper",
      "text": "The little GPS line-painter keeps the touchlines dead straight, right up until a seagull lands on the aerial and sends it through the penalty box."
    },
    {
      "id": "sports_groundskeeper_02",
      "job": "Groundskeeper",
      "text": "Keep tyres off the grass — took me three mornings to roll out the ruts from whoever took a van round the east goal last month."
    },
    {
      "id": "sports_groundskeeper_03",
      "job": "Groundskeeper",
      "text": "Soil probes under the turf ping the council app whenever drainage slows down, and the answer is still four blokes with garden forks."
    },
    {
      "id": "sports_groundskeeper_04",
      "job": "Groundskeeper",
      "text": "If you kick that ball onto the blue grandstand roof, it stays up there till the autumn gale blows it back down."
    },
    {
      "id": "sports_steward_01",
      "job": "Clubhouse steward",
      "text": "Four floodlight towers cost more in one rainy Tuesday cup tie than we take across the clubhouse counter all fortnight."
    },
    {
      "id": "sports_steward_02",
      "job": "Clubhouse steward",
      "text": "League stuck an auto-tracking match camera halfway up the north-west mast this season — half the players still wave at it after a tap-in."
    },
    {
      "id": "sports_steward_03",
      "job": "Clubhouse steward",
      "text": "Scoreboard on the east corner runs off my tablet now; drop the tablet once and the visitors suddenly lead ninety-nine to nil."
    },
    {
      "id": "sports_steward_04",
      "job": "Clubhouse steward",
      "text": "Kettle's on behind the east counter and the three lockers are unlocked till nine — just wipe your studs before walking across the timber floor."
    }
  ]
}
```

---

## Its sign

- **Grandstand fascia (along the `52 m` blue `stand_roof` edge)**: Harbour-blue painted steel `#3f6a8a` with bold white block capitals `#e9e4d4` visible across the whole pitch:
  - **`PORT ACCORD ATHLETIC · THE OVAL GROUND`**
- **Clubhouse entrance board**: Cream timber board `#d9d2c0` bordered in harbour blue `#3f6a8a` with charcoal lettering `#26262a` beside the `2.0 m` north doorway: **`CLUBHOUSE · PLAYERS & MEMBERS · NO STUDS IN BAR · KEEP VEHICLES OFF TURF`**.
- **Scoreboard (`[34, 3, -22]`)**: Matte charcoal cabinet `#26262a` with amber LED numerals showing **`HOME 00 · AWAY 00 · 00:00`**.

---

## What a player will try (the What If rule)

1. **Steal the burgundy `van` off the south apron and play car-football on the `64 × 40 m` pitch, trying to ram the `base:ball` straight through both `7.4 × 2.4 m` white goals.**
   - *What happens*: Because the south side is completely unfenced and the pitch is flat (`"level": true`), a player can drift full-lock across the striped turf, punting the football fifty metres through the goalposts, bowling over the three training cones, and climbing the lower concrete tiers of the north grandstand (`stand_1`, `1.0 m` high).

2. **Climb all four stepped concrete tiers (`stand_1` through `stand_4`, `1 m` to `4 m`) of the north grandstand and walk across the back wall, or jump from the clubhouse roof (`3.6 m`) onto parked cars.**
   - *What happens*: The `1 m` concrete steps make the whole `50 m` grandstand naturally climbable from end to end, giving a commanding elevated vantage point over the entire block, the four `20 m` floodlights, and the open south road.

3. **Drive a sedan straight into the `2.0 × 2.3 m` north doorway (or through the twin `3.0 × 1.4 m` glass windows) of the cream `clubhouse` to smash the changing lockers and bar counter.**
   - *What happens*: Crashing through the pitch-facing windows sends the four chairs, table, and tea counter tumbling into the back wall while the groundskeeper and steward scatter out onto the touchline.

Next: staging/gemini/sheet_terrace.md.
