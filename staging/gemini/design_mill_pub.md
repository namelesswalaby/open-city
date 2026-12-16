# Design: Tolvermill Village Pub — The Race & Wheel (`mill_pub`)

## Chosen

- **Town**: Tolvermill / Mill Falls (`staging/gemini/town_mill.md`, `base:mill_falls`), sited along Main Street facing the Village Green opposite `works_shelter` and two doors north of `Green Side Cafe`.
- **Building**: **`mill_pub`** — **The Race & Wheel**, a `12.0 × 9.0 m` clapboard-over-sandstone village tavern, late-shift social room, and porch pub (`6.80 m` ridge). Chosen as the third smallest of the four "next buildings" (`12.0 × 9.0 m` footprint).
- **Access**: Step-free flush entry from Main Street (`+Z`) straight across the covered `1.80 m` timber veranda through a central `1.50 × 2.30 m` double doorway, plus a flush `1.10 × 2.20 m` rear cellar delivery door (`-Z`) — wide, flat, and clear for the `0.70 × 1.80 m` player.
- **No currency units**: Pints, supper baskets, and bus fares use relative phrasing only.

---

## Why Tolvermill lacks it (argued directly from `town_mill.md`)

`staging/gemini/town_mill.md` names this gap outright under "What they complain about" and "Where they go in the evening":

> *"Nowhere to sit after ten: Rendle's General Store shutters at 18:00, Tolvermill Chemist at 20:00, and Green Side Cafe switches off its last urn right after the 21:40 coach pulls away — leaving Tolvermill with **no village pub or late social hall**. After 22:00, the only warm lit room on Main Street is Mill Falls Wash & Dry."* (`town_mill.md`)

> *"Anyone awake after 22:00 either runs a hot wash on the waiting bench inside Mill Falls Wash & Dry (0–24), sits on their front porch watching headlights cross the covered bridge, or drives out of the village to Oxgate or Stanehollow for a pint."* (`town_mill.md`)

Tolvermill runs on three-shift labour for Wendwater Laboratories (`05:40`, `13:40`, `21:40` coaches). Adding **`mill_pub`** gives the village its missing late-night gathering room — warm timber, a real stone hearth, unbranded by Megacorp, open until `01:00` so second-shift hands stepping off the `22:00` returning coach can actually get a pint and hot pie on Main Street without driving out past the Collar.

---

## Why it is here (Star Trek V)

Named for the sandstone mill race and breast wheel down by the covered bridge, **The Race & Wheel** was originally an 1870s grain-carters' alehouse built with local Wend sandstone at the base (high enough to shrug off spring river freshets) and painted timber clapboard above. It closed during Tolvermill's long bust in 1981 and sat used as a hay and boat-timber store for twenty-five years.

When Wendwater Laboratories brought three-shift paypackets back to the village after 2004, two retired mill-valley sisters bought the freehold ahead of Megacorp Properties, stripped out the rotten hayloft boards, re-mortared the east brick chimney, and bolted a real timber porch onto Main Street. They refused every corporate sponsorship banner from the pharmaceutical plant — the only concession to Wendwater inside the whole room is a live **amber LED coach-departure screen** bolted beside the front doorway so shift hands can finish a pint without missing the `21:40` works bus across the green.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Main Street & Village Green, `-Y` in Blender); rear cellar yard faces `-Z` (`+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `12.00 m` wide (`x = -6.00 .. +6.00`) × `9.00 m` deep (`z = -4.50 .. +4.50`), plus a `1.80 m`-deep covered front timber veranda (`z = +4.50 .. +6.30`, clearance `2.60 m`) supported by four square painted timber posts at `x = -5.50, -1.70, +1.70, +5.50` — leaving a wide `3.40 m` clear central approach to the front double doors.
- **Heights**:
  - Floor slab: `y = 0.00 .. 0.04 m` (dark oiled boards over flush stone threshold).
  - Outer walls: `0.30 m` thick — warm Wend sandstone base (`#9c8d74`, `y = 0.00 .. 0.85 m`) topped by pale cream-buff painted clapboard (`#c9bea8`, `y = 0.85 .. 3.80 m`), interior ceiling clear height `3.40 m`.
  - Pitched roof: dark charcoal-slate shingles (`#3e4246`), east-west ridge at `y = 6.80 m`, gable ends east and west (`±X`), `0.35 m` overhangs all round, and a red-brick hearth chimney (`1.00 × 1.00 m`) rising cleanly on the east gable to `y = 7.50 m`.
  - Footing skirt: extends `0.50 m` below grade (`y = -0.50 .. 0.00 m`) for riverside ground grades.
- **Walkable interior layout (`11.40 × 8.40 m` clear floor)**:
  - **Main taproom (`x = -5.70 .. +5.70, z = -1.50 .. +4.20` plus east bar wing to `z = -4.20`)**:
    - Heavy timber & oxblood-panelled **bar counter** (`x = +1.40, z = -1.80`, `4.80 m` wide × `0.72 m` deep × `1.04 m` tall, with brass-toned footrail and tap font tower) backed by a floor-to-ceiling bottle gantry (`z = -3.75`).
    - Four stout timber pub **tables** (`1.50 × 0.84 m`) with paired wooden bench seats (`x = -3.80` and `x = +3.50`, `z = +0.60` and `+2.80`), leaving a generous `>= 2.20 m` central lane from the front double doors straight to the bar!
    - Dressed sandstone **hearth fireplace** (`x = +5.30, z = +0.20`, `0.76 × 2.20 × 1.60 m`) with recessed dark firebox on the east gable wall under the brick chimney.
    - One Note Different (2030): **Wendwater Shift-Coach Live Countdown Board** (`1.10 × 0.44 × 0.08 m`) mounted inside on the front wall just west of the doorway (`x = -1.65, y = 2.05, z = +4.16`) showing amber LED minutes to the next `05:40 / 13:40 / 21:40` bus across the green.
  - **North-west cellar & keg store (`x = -5.70 .. -2.10, z = -4.20 .. -1.50`)**:
    - Partitioned by `0.16 m` painted timber walls with a flush `1.10 × 2.20 m` door into the taproom (`x = -2.10, z = -2.80`) and a flush `1.10 × 2.20 m` exterior delivery door on `-Z` (`x = -3.80, z = -4.50`).
    - Holds racked ale kegs (`3` barrels) and a stock crate ready for cellar changes.
- **Exterior details**:
  - Front (`+Z`): central `1.50 × 2.30 m` open double door framed in deep oxblood `#6e2c26`, flanked by two `2.40 × 1.50 m` warm-mullioned tavern windows (`x = -3.60` and `x = +3.60`, `sill: 0.90 m`) with grounded wooden veranda benches tucked underneath each window.
  - Signboard (`sign_panel`): `5.40 × 0.48 m` oxblood-and-cream timber board mounted cleanly above the veranda roof (`y = 3.22, z = +4.58`), safely clear of both the `2.96 m` veranda roof top and the `3.60 m` main eave soffit!
  - Roadside hanging sign post (`x = +6.15, z = +6.05`, grounded dark timber post `4.20 m` tall with bracketed hanging oxblood signboard) + two outside empty keg barrels beside the `-Z` cellar door.

---

## Doors and access

Checked against `staging/gemini/access.md` (`0.70 × 1.80 m` player):

| Opening | Wall | Centre (x, z) | Clear Width | Clear Height | Threshold | Notes |
|---|---|---|---|---|---|---|
| Main pub entrance | `+Z` (Main St) | `(0.00, +4.50)` | `1.50 m` | `2.30 m` | `0.00 m` (flush) | Step-free entry across the `1.80 m` veranda; 2.1× player width. |
| Cellar internal door | Interior (`x = -2.10`) | `(-2.10, -2.80)` | `1.10 m` | `2.20 m` | `0.00 m` (flush) | Connects bar service area to the keg cellar. |
| Rear cellar delivery door | `-Z` (back lane) | `(-3.80, -4.50)` | `1.10 m` | `2.20 m` | `0.00 m` (flush) | Flush grade-level cellar drop for dray barrels. |

All walls, trim, and roof elements are `>= 0.04 m` thick (above the `3 cm` minimum).

---

## Three things a player can use

Grounded in `docs/objects.md`:

1. **The two covered veranda benches (`base:bench` × 2, medium — sit/push)**
   - **What they are**: Two solid timber benches set under the `1.80 m` front porch beneath the west and east tavern windows, looking straight across Main Street to `works_shelter` and the Village Green.
   - **Use**: Sit dry out of the Wend river rain watching shift coaches arrive, or shove a bench across the `3.40 m` porch mouth during a late-night dust-up.
   - **Before You, After You**: Shift hands sit out here smoking or cooling off between rounds until `01:00`. Drag a bench out onto Main Street and the barman hauls it back under the porch before opening at noon.

2. **The live shift-bus countdown screen & front taproom tables (sit/inspect/cover)**
   - **What they are**: Four stout timber pub tables with paired benches surrounding the central aisle and east sandstone hearth, plus the glowing amber **Wendwater Shift-Coach Display** inside the front door.
   - **Use**: Take a seat by the fireplace or front glass, check when the next works coach rolls off the green, or duck behind the `1.04 m` heavy oxblood bar counter when trouble bursts off Main Street.
   - **Before You, After You**: Returning day-shift workers pack the east hearth tables at `14:00`, while outgoing night-shift workers nurse half-pints near the front door watching the amber display tick down to `21:40`.

3. **The cellar keg barrels (`base:barrel` × 3 inside, × 2 outside, medium — carry/roll)**
   - **What they are**: Three ale barrels inside the north-west cellar room and two empty casks stacked outside the flush `-Z` cellar door.
   - **Use**: Slip round the back lane to roll empty kegs down toward the covered bridge, or run straight through the unlocked rear cellar door, past the bar end, and out the `+Z` front porch onto the Village Green.
   - **Before You, After You**: The drayman swaps empties out of the `-Z` back lane on Wednesday mornings. Roll them onto Main Street and half the taproom cheers from the porch windows.

---

## Who works here

Exact `mods/base/people/jobs.json` schema:

```json
[
  { "name": "Tavern keeper", "at": ["base:mill_falls"], "share": 1, "hours": [12, 24], "only_near": true },
  { "name": "Late tap hand", "at": ["base:mill_falls"], "share": 1, "hours": [17, 1], "only_near": true }
]
```

- **Tavern keeper** (`12:00–24:00`): Opens the timber porch doors at noon, tends the east stone hearth, serves retirees and day-shift finishers, and checks cellar pressure before the evening crowd arrives.
- **Late tap hand** (`17:00–01:00`): Works the rush either side of the `21:40` coach changeover — serving hot pies, calling out "five minutes to the bus" off the amber wall board, and locking up at one in the morning once the second-shift stragglers head home to Glebe Cottages.

---

## Who lives here

One upstairs flat inside the `6.80 m` pitched gable attic (the sisters' rooms above the taproom):

```json
{
  "base:mill_pub": 2
}
```

---

## What people say

Exact `mods/base/talk/` schema (four lines per job, One Note Different):

```json
{
  "about": "Lines for staff at The Race & Wheel in Tolvermill (mill_pub).",
  "lines": [
    {
      "id": "mill_pub_keeper_01",
      "job": "Tavern keeper",
      "text": "Green Side Cafe shuts when the nine-forty coach pulls away, so somebody had to keep a warm room open on Main Street past ten."
    },
    {
      "id": "mill_pub_keeper_02",
      "job": "Tavern keeper",
      "text": "Amber screen by the front door pulls live GPS straight off the Wendwater works bus — saves half our regulars running into the road with half a pint left."
    },
    {
      "id": "mill_pub_keeper_03",
      "job": "Tavern keeper",
      "text": "Megacorp offered to paint our porch free if we'd hang a teal Wendwater crest over the bar; told them the sandstone stood here before they owned a single pill press."
    },
    {
      "id": "mill_pub_keeper_04",
      "job": "Tavern keeper",
      "text": "Porch roof keeps the river fog off your shoulders, and the hearth on the east wall still draws better than any heat pump in Glebe Cottages."
    },
    {
      "id": "mill_pub_taphand_01",
      "job": "Late tap hand",
      "text": "Half ten's our busiest hour — everybody off second shift walks straight off the green looking for a quiet stool and a hot plate."
    },
    {
      "id": "mill_pub_taphand_02",
      "job": "Late tap hand",
      "text": "Used to be after ten you had to sit in the laundromat listening to spin cycles if you wanted company; now half the village ends up here."
    },
    {
      "id": "mill_pub_taphand_03",
      "job": "Late tap hand",
      "text": "Cellar door on the back lane stays unlatched till midnight for crate drops — just don't let anyone roll my empty casks down toward the covered bridge."
    },
    {
      "id": "mill_pub_taphand_04",
      "job": "Late tap hand",
      "text": "If the bus board flashes amber twice, that means the driver's waiting thirty seconds for whoever's still tying their boots on the porch."
    }
  ]
}
```

---

## Its sign

- **Main fascia (`sign_panel`, `5.40 × 0.48 m` above the veranda roof)**: Deep oxblood-red painted board `#6e2c26` edged in warm brass-gold trim `#d4b36a` with crisp cream serif capitals `#eee8d8`:
  - **`THE RACE & WHEEL · TOLVERMILL FREE HOUSE · OPEN TILL 1 AM`**
- **Hanging corner sign (`x = +6.15, z = +6.05`)**: Matching oxblood swinging board on a dark oak bracket post showing a pale cream waterwheel silhouette above **`THE RACE & WHEEL`**.

---

## What a player will try (the What If rule)

1. **Sprint straight through the `1.50 m` front porch doorway, dodge around the four pub tables, dive into the north-west keg cellar, and burst out the flush `-Z` rear delivery door toward the Wend river.**
   - *What happens*: The entire ground floor is an unbroken indoor escape route from Main Street to the river lane, complete with heavy oak tables and a solid `1.04 m` bar counter for cover.

2. **Drive a pickup straight up onto the `1.80 m` front veranda between the two middle porch posts (`3.40 m` clear gap) and clip the swinging corner pub sign.**
   - *What happens*: The `3.40 m` gap between `x = -1.70` and `x = +1.70` lets a pickup nose straight onto the timber porch right up to the double front doors while sending porch benches skidding across Main Street.

3. **Roll all five keg barrels (two outside, three from the cellar) out across Main Street toward the Village Green bus shelter.**
   - *What happens*: Turning the quiet mill-village crossroads into a rolling keg barricade right before the `21:40` Wendwater works coach tries to pull up beside the green.

Next: staging/gemini/mill_pub.py.
