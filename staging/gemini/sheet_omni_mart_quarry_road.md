# Building Sheet: `omni_mart_quarry_road` (Omni Mart, Quarry Road)

## Chosen
- **Block**: `base:omni_mart_quarry_road` (`mods/base/blocks/omni_mart_quarry_road.tscn`, title `"Omni Mart, the Quarry Road"`, standing on the south side of Quarry Road just outside its Collar exit toward Stanehollow — the original 1969 Fenwick station, `mods/base/brands/omni_mart.json` & `mods/base/lore/city.md` lines 195–206).
- **Models & scene** (four models sharing the canopy-middle origin, rotated to face Quarry Road):
  - `omni_mart_forecourt.glb`: `32 × 32 m` concrete apron (`z = -26..+6`) with painted entry arrows and seven painted parking bays facing the shop.
  - `omni_mart_canopy.glb`: `22 × 11 m` canopy (`5.2 m` clear) on two columns, `#4a2350` plum fascia with glowing `#9ccf3c` lime stripe, `OMNI MART` lettering, plum-tile/lime-ring/white-road mark, bright `canopy_light` ceiling panels (`Canopy1..4`), sheltering **two kerbed islands (`x = ±5.5`) with four fuel pumps** (each with `#7fd0c0` screens, black nozzles/hoses, and yellow `#d9b23a` end bollards), alongside a customer `Car` at `(5.5, 0.5, 2.6)` and `Bin` at `(-9.4, 0.5, 0.0)`.
  - `omni_mart_sign.glb`: `17.5 m` twin-post motorway pylon at `(-12, 0, +5)` carrying the plum-and-lime mark, `OMNI MART`, and three backlit fuel price rows facing both ways along the ring and Quarry Road (`SignEast`/`SignWest`).
  - `omni_mart_shop.glb`: `16 × 10 × 4.9 m` walk-in mini-mart behind the pumps (`front wall z = -14`, `walk_in = true`), `2.0 × 2.5 m` open doorway flanked by two `5.8 m` plate-glass windows; outside front kerb holds `Bench` (`(-3, 0.5, -12.4)`), white ice chest (`(-6.6, 0.55, -13.1)`), dark bin (`(6.8, 0.5, -13.1)`), and plum tyre-inflation air line (`(8.6, 0.75, -12.8)`). **Inside (`Shop1`/`Shop2` lights)**: three double-sided east shelves (`x = 1.5, 4.0, 6.5`), `14 m` 9-door glass beverage coolers along the rear wall, plum-and-cream sales counter west of the door (`(-4.6, 0.5, -16.8)`) with till screen, sweets rack, and rear tobacco wall, wooden **coffee & tea counter** along the west wall (`(-6.8, 0.5, -21.5)`), and a shut north stockroom door.
- **Jobs**: uses `company: "omni_mart"` (matching `mods/base/brands/omni_mart.json` line 17) across 24-hour shifts, since Omni Mart's founding boast is staying open all night.
- **Currency**: omitted / relative only; no real-world oil companies, brands, or people.

---

## Why it is here (Star Trek V)

Ida Fenwick started this corner in 1969 with a kettle in a tea hut and two hand-wound pumps when the Collar cut across Quarry Road and threatened to starve her of Stanehollow lorry trade, and her son Ray added the `22 m` canopy in 1981 and the `17.5 m` motorway sign so drivers could spot the plum-and-lime ring from half a mile down the ring road. In 2030 Omni Mart still beats Megacorp's filling stations on the simple promise that never needed an app: stay open all night, price every grade a notch below Mega Mart's nearest sign, keep real hot tea, fan belts, windscreen fluid, and fresh sandwiches behind the glass, and sit just outside the Collar so Stanehollow quarry lorries and night-shift drivers can refuel and stretch their legs without waiting in a city queue.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (24-hour coverage matching `mods/base/brands/omni_mart.json` `"open all night"`):

```json
[
  { "name": "Omni Mart day clerk", "company": "omni_mart", "at": ["base:omni_mart_quarry_road"], "share": 2, "hours": [6, 16] },
  { "name": "Omni Mart evening clerk", "company": "omni_mart", "at": ["base:omni_mart_quarry_road"], "share": 2, "hours": [15, 23] },
  { "name": "Omni Mart night clerk", "company": "omni_mart", "at": ["base:omni_mart_quarry_road"], "share": 1, "hours": [22.5, 6.5] }
]
```

*(Three overlapping shifts keep the plum-and-cream till counter (`(-4.6, 0.5, -16.8)`) staffed 24 hours a day: the day clerk brews the first urn on the west coffee counter at 06:00 for Stanehollow quarry wagons heading down to Port Accord; the evening clerk handles commuters coming off the Collar and refills the `14 m` glass rear coolers; the night clerk keeps `Canopy1..4` and the `17.5 m` green-lit pylon blazing through the dark hours for hauliers, cabbies, and late-shift Wendwater drivers.)*

---

## Who lives here

Nobody lives in `base:omni_mart_quarry_road` (not listed in `mods/base/people/homes.json`). Ray Fenwick lives two miles down Quarry Road and still drops by before seven most mornings to check the price board against Mega Mart's rate before heading out to his second exit station.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The four plum-and-lime fuel pumps & east tyre air line (`omni_mart_canopy.glb`, `omni_mart_shop.glb`)**
   - **Where**: two concrete islands under the lit `22 × 11 m` canopy (`x = ±5.5`, pumps at `x = -7.4, -3.6, +3.6, +7.4`, with `#7fd0c0` displays and hoses), plus the plum air-and-water post standing at the east shop corner (`(8.6, 0.75, -12.8)`).
   - **When used**: pull a vehicle onto either lane to top up fuel or check tyre pressure at the east air line — or treat the four pressurized fuel dispensers as high-stakes hazards during a gunfight (shooting or ramming a pump hard enough triggers a cascading forecourt fireball beneath the `5.2 m` canopy).
   - **Before You, After You**: before you pull off Quarry Road, a Stanehollow driver stands beside the parked `Car` at `(5.5, 0.5, 2.6)` holding the black nozzle while squinting up at the `17.5 m` price rows; after you move on, they hang the nozzle back in its `#151515` holster and stroll across the painted parking bays to pay inside.

2. **The west-wall coffee & tea counter and rear glass coolers inside `omni_mart_shop.glb`**
   - **Where**: inside the walk-in `16 × 10 m` mini-mart — wooden coffee counter (`(-6.8, 0.5, -21.5)`) with black urn and silver kettle against the west wall, `14 m` nine-door `#dfe3e6` glass drink coolers across the entire north wall (`z = -23.3`), and the plum till counter (`(-4.6, 0.5, -16.8)`) west of the open `2.0 m` door.
   - **When used**: pour a hot mug of Fenwick tea or trucker coffee, grab a cold drink or foil-wrapped sandwich from the back coolers, and pay at the till (restoring health/stamina at any hour of the day or night, even at 03:30 when every café in Port Accord is dark).
   - **Before You, After You**: before you push through the `2.0 m` doorway, a quarry lorry driver in a dusty jacket stands by the wooden coffee counter stirring sugar into a paper cup while the clerk counts change at the `#7fd0c0` till screen; after you step back out, the clerk wipes the counter top and straightens the yellow sweets rack (`(-6.2, 1.25, -16.9)`).

3. **The front-apron bench (`Bench`) & white roadside ice chest**
   - **Where**: along the low `0.1 m` kerb walkway right outside the shop front (`Bench` at `(-3.0, 0.5, -12.4)`, kind `bench`: seats at `0.45 m` every `0.55 m`, beside the white-and-blue `1.5 × 1.0 m` ice chest at `(-6.6, 0.55, -13.1)`).
   - **When used**: sit (`[E] Sit`) under the warm spillover of `Shop1`/`Canopy1..4` with a mug of tea watching headlights climb out of Port Accord toward Stanehollow, or climb the `1.0 m` ice chest (`height: waist`, `climb` verb) as cover or a step up toward the `4.2 m` plum parapet during a roadside ambush.
   - **Before You, After You**: before you arrive at dusk, a tired commuter sits on `Bench` eating a wrapped sandwich while checking a paper road map on their knee; after you leave, the evening clerk steps out to empty `Bin` (`(-9.4, 0.5, 0.0)`) and checks the padlock on the ice chest lid.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "omnimart_day_1",
      "job": ["Omni Mart day clerk"],
      "hours": [6, 16],
      "text": "Fresh pot on the west wall, fan belts on aisle two, and still a penny under Mega Mart on every pump."
    },
    {
      "id": "omnimart_day_2",
      "job": ["Omni Mart day clerk"],
      "text": "Ida Fenwick started this lot with a kettle and two hand pumps in sixty-nine. Half the Stanehollow lads still call it the Tea Hut."
    },
    {
      "id": "omnimart_day_3",
      "job": ["Omni Mart day clerk"],
      "mood": ["warm"],
      "text": "Air line's round the east corner by the wall if the Quarry Road potholes took a bite out of your front tyre."
    },
    {
      "id": "omnimart_day_4",
      "job": ["Omni Mart day clerk"],
      "mood": ["short"],
      "text": "Pay before you drive off — we're outside the Collar, not off the planet, and Ray remembers every bumper."
    },
    {
      "id": "omnimart_eve_1",
      "job": ["Omni Mart evening clerk"],
      "hours": [15, 23],
      "text": "Five o'clock rush coming off the ring fills all four pumps and the whole sandwich cooler in twenty minutes flat."
    },
    {
      "id": "omnimart_eve_2",
      "job": ["Omni Mart evening clerk"],
      "weather": ["rain", "storm"],
      "text": "Pull right under the canopy if you're topping up oil — twenty-two metres of steel roof and four bright panels."
    },
    {
      "id": "omnimart_eve_3",
      "job": ["Omni Mart evening clerk"],
      "mood": ["warm"],
      "text": "Ray says a station goes where drivers actually stop, not where a spreadsheet draws a square. Seems to work."
    },
    {
      "id": "omnimart_eve_4",
      "job": ["Omni Mart evening clerk"],
      "saw": "crime",
      "text": "Don't you dare shoot near those pump islands! There's ten thousand litres of petrol under that concrete!"
    },
    {
      "id": "omnimart_night_1",
      "job": ["Omni Mart night clerk"],
      "hours": [22, 7],
      "text": "Open all night since nineteen-sixty-nine. Coffee's strong enough to wake up the quarry crusher."
    },
    {
      "id": "omnimart_night_2",
      "job": ["Omni Mart night clerk"],
      "text": "Mega Mart shuts their tills at eleven and turns the lights down. Out here the lime ring stays lit till sunrise."
    },
    {
      "id": "omnimart_night_3",
      "job": ["Omni Mart night clerk"],
      "mood": ["short"],
      "text": "No loitering by the air line after midnight. Buy your flask and keep rolling down Quarry Road."
    },
    {
      "id": "omnimart_night_4",
      "job": ["Omni Mart night clerk"],
      "mood": ["warm"],
      "text": "You can see our seventeen-metre sign all the way from the Collar slip. Best lighthouse on the south side of town."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **OMNI MART** paired with the **Fenwick road-through-a-ring mark** (a `#4a2350` rounded plum tile carrying a glowing `#9ccf3c` lime ring with a perspective `#f3f1ea` white road and plum centre dashes running away through it), repeated on the `17.5 m` double-sided motorway pylon (`omni_mart_sign.glb`, above the three backlit price rows), across the `22 m` canopy fascia (`omni_mart_canopy.glb`), on both canopy end caps, and over the `16 m` shopfront (`omni_mart_shop.glb`).
- **Colours (hex)** (strictly matching `mods/base/brands/omni_mart.json` & `art/omni_mart.py`):
  - Brand tile, fascia, pump casings & air line: `#4a2350` (deep Fenwick plum)
  - Glow ring & fascia stripe: `#9ccf3c` (vivid road-sign lime; `ring` glow `Color(0.61, 0.81, 0.24, 1)`)
  - Road wedge & `OMNI MART` letters: `#f3f1ea` (bright cream-white; `road` glow `Color(0.95, 0.94, 0.9, 1)`)
  - Trim & posts: `#2c1530` (dark aubergine trim)
  - Canopy ceiling panels (`canopy_light`): `#f7f4e8`
- **Lettering**: crisp painted highway-sign geometric capitals (`OMNI MART`) in high-contrast `#f3f1ea` white on plum, intentionally distinct from Megacorp's navy-and-gold corporate uniformity so drivers on the Collar recognize an independent Fenwick forecourt at a glance.

---

## What a player will try (the What If rule)

1. **Ploughing a car at full speed straight into one of the four fuel pumps (`x = ±7.4, ±3.6`) or tossing a live grenade/shotgun blast under the `22 × 11 m` canopy**: Each pump island has `0.24 m` kerbs and `0.5 m` yellow end bollards (`solid=True`), so a glancing clip scrapes sparks off the kerb while a dead-on high-speed ram or gunfire into the `#4a2350` pump housings detonates the island in a massive chain fireball that blows all four pumps in sequence, sends the parked `Car` tumbling across the `32 × 32 m` concrete forecourt, shatters the shop's two `5.8 m` front glass windows, and scorches the white canopy underside while leaving the two steel columns and shop shell standing.
2. **Driving a compact car or motorbike straight through the open `2.0 × 2.5 m` shop doorway (`omni_mart_shop.glb`, no bollards!) right into the three stocked aisles and `14 m` glass beverage coolers**: A motorcycle or narrow car bumps easily over the `0.10 m` front kerb walk, clears the `2.0 m` door frame, and smashes straight down the narrow aisle past the plum till counter (`(-4.6, 0.5, -16.8)`) and wooden coffee counter into the `14 m` glass drink coolers — spraying shattered glass while the clerk dives behind the cigarette wall and grabs the counter phone.
3. **Pulling a stolen car off Quarry Road onto the far side of the shop (`z = -25`) or beside the east air line to evade a ring-road patrol**: Because the station sits outside the Collar camera grid and is angled cleanly off Quarry Road behind the `4.9 m`-tall shop block, tucking behind the north rear wall (`z = -24`) breaks road sightlines completely while keeping an instant sprint-escape straight out onto either Quarry Road toward Stanehollow or back down the Collar ramp.

Next: staging/gemini/sheet_station_under.md.
