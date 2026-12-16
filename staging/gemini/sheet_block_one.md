# Building Sheet: `block_one` (Shop Row — Corner Shop & Back-Street Garage)

## Chosen
- **Block**: `base:block_one` (`mods/base/blocks/block_one.json`, title `"Shop Row"`, one of Port Accord's classic mixed working-street blocks where flats, a corner grocer, a one-bay mechanic's garage, and a small warehouse stand shoulder to shoulder).
- **Structures & exact layout** (read directly from `mods/base/blocks/block_one.json`):
  - **`corner_shop`** (`pos [-16, 0, -8]`, `12 × 4 × 10 m` warm ochre `#b8a27a` corner shop, `enterable: true`, `#7d6f5a` floor, `1.4 × 2.2 m` south door + `5.0 × 2.8 m` breakable `glass_pane` front window): furnished inside with `counter`, two stocked `shelf` units, cold-drinks `fridge`, and two wooden delivery `crate`s on the floor.
  - **`garage`** (`pos [11, 0, -8]`, `12 × 4.5 × 10 m` steel-grey `#7f8a8f` independent repair bay, `enterable: true`, `#55585a` oil-stained concrete floor, wide open `4.0 × 3.0 m` vehicle bay + `1.4 × 2.2 m` personnel door + `3.0 × 1.4 m` east `glass_pane` window): holds two stacked `tire`s, oil `barrel`, workbench `table`, and tool `cabinet`; an awake customer `base:sedan` (`[8, 0.3, 4]`) waits outside beside two `cone`s (`[3 / 5, 0.35, 2]`).
  - **Homes & rear block**: three-storey brick `apartments` (`[-2, 0, -8]`, `10 × 9 × 10 m`) standing right between the shop and garage with `bench` (`[-2, 0.45, -2]`), `trash_can`, and `dumpster` (`[-8.5, 0.7, -7]`), windowless `warehouse` (`[25, 0, -8]`, `12 × 7 × 10 m`), four brick-and-render houses (`back_row_1..4` along `z = -31`), and a tree-lined green verge across the street (`z = 29.5`) split by a paved walkway.
- **Homes**: preserves `"base:block_one": 8` verbatim from `mods/base/people/homes.json` line 10.
- **Currency**: omitted / relative only; no real-world shops, brands, or people.

---

## Why it is here (Star Trek V)

Shop Row is the kind of mixed railway-era Eastfield and Yards frontage that survived the zoning rules because its corner-shop licence and repair-bay permit are older than the city's 1960s plans (`mods/base/lore/city.md`, *"landowners' covenants"*). In 2030 the block stays busy because the eight residents living in `apartments` and `back_row_1..4` buy milk and bread from `corner_shop` before catch-up shifts rather than trekking to Mega Mart, while commuters with older non-smart saloons bring rattling exhausts and bald tyres straight into the `4.0 m` bay of `garage` where the mechanic fixes them for cash without hooking their ECU to Megacorp's diagnostic cloud.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/shops.json` and `mods/base/hours/works.json`):

```json
[
  { "name": "Corner shopkeeper", "at": ["base:block_one"], "share": 2, "hours": [7, 21] },
  { "name": "Back-street mechanic", "at": ["base:block_one"], "share": 2, "hours": [8, 17.5] }
]
```

*(The corner shopkeeper opens `corner_shop` at `07:00`, hauls in morning bread `crate`s, restocks `fridge`, and keeps the `5.0 m` shop window lit until `21:00`; the back-street mechanic rolls up the `4.0 m` shutter of `garage` at `08:00`, sets out `cone` × 2 along the kerb, and works on the waiting `sedan` at `[8, 0.3, 4]` and passing neighbourhood cars until `17:30`.)*

---

## Who lives here

Row in the exact form of `mods/base/people/homes.json` (already present verbatim in `mods/base/people/homes.json` line 10):

```json
{
  "homes": {
    "base:block_one": 8
  }
}
```

- **`apartments` (`[-2, 0, -8]`) & `back_row_1..4` (`z = -31`)**: eight working Port Accord residents — including the corner shopkeeper's family above the adjacent brick stairwell, a dock hand, a bus driver, and retirees who sit on the `bench` at `[-2, 0.45, -2]` watching the mechanic wrestle tyres out of `garage`.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The walk-in `corner_shop` counter & cold-drinks `fridge`**
   - **Where**: west end of the front parade (`[-16, 0, -8]`), entered through the `1.4 × 2.2 m` south door: `counter` (`heavy` 90 kg), `fridge` (`heavy` 70 kg), two stocked `shelf` racks (`60 kg`), and two delivery `crate`s (`armful` 20 kg).
   - **When used**: buy quick canned drinks, snacks, or household basics from `fridge` and `counter` (fast stamina/health pick-up without crossing town), or push the two loose `crate`s out onto the pavement to climb onto the `4 m` flat shop roof.
   - **Before You, After You**: before you step inside at dusk, a resident from `back_row_2` stands at `fridge` picking out a bottle of milk while the shopkeeper unpacks tins from `crate` onto the east `shelf`; after you leave, the shopkeeper sweeps crisp wrappers off the pavement by `trash_can` (`[-9.2, 0.4, -1.5]`).

2. **The open `4.0 × 3.0 m` repair bay of `garage` (`table`, `cabinet`, `barrel`, `tire` × 2)**
   - **Where**: east of `apartments` at `[11, 0, -8]`, drive-in south opening (`4.0 × 3.0 m`) behind the waiting `base:sedan` (`[8, 0.3, 4]`) and two `cone`s (`[3 / 5, 0.35, 2]`).
   - **When used**: pull a dented or smoking car right inside the `12 × 10 m` grey bay to pay the mechanic for a fast no-questions repair or bumper hammer-out, or grab the loose `tire`s (`light` 9 kg) and `barrel` (`armful` 25 kg) during a street scrap.
   - **Before You, After You**: before you pull up beside `cone`, the mechanic stands over the workbench `table` sorting wrenches beside `cabinet` (`[1.6, 0.67, -4.4]` local) before walking out to inspect the customer `sedan`; after you roll out, they restack both `tire`s in the north-east bay corner.

3. **The sidewalk `bench` (`[-2, 0.45, -2]`) & green south tree-walk (`z = 29.5`)**
   - **Where**: timber `bench` (`armful` 40 kg, seats at `0.45 m` every `0.55 m`) directly outside `apartments`, facing the `13 m`-wide yellow-striped street and the shaded poplar-and-oak verge (`z = 29.5`) cut by a paved pedestrian shortcut.
   - **When used**: sit (`[E] Sit`) to watch neighbourhood traffic and foot life flow between `corner_shop`, `garage`, and the back-row homes, or sprint straight across the street down the `2.4 m` paved park path to lose patrol cars through the trees.
   - **Before You, After You**: before you sit down mid-afternoon, an older tenant from `apartments` rests a shopping bag on `bench` chatting with the mechanic on a tea break; after you stand up, a walker cuts north up the `2.4 m` south path carrying a takeaway bag from the corner shop.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "blockone_shop_1",
      "job": ["Corner shopkeeper"],
      "hours": [7, 21],
      "text": "Milk's in the back fridge, bread's on the east shelf, and my corner licence is older than Mega Mart by eighty years."
    },
    {
      "id": "blockone_shop_2",
      "job": ["Corner shopkeeper"],
      "mood": ["warm"],
      "text": "Half of back row leaves their spare keys behind my counter so the parcel drivers don't drop boxes in the hedge."
    },
    {
      "id": "blockone_shop_3",
      "job": ["Corner shopkeeper"],
      "mood": ["short"],
      "text": "Don't lean against that five-metre glass pane — takes six weeks to get a glazier out from the Yards."
    },
    {
      "id": "blockone_shop_4",
      "job": ["Corner shopkeeper"],
      "saw": "crime",
      "text": "Not on my block! Somebody ring the station — he's right outside the flats!"
    },
    {
      "id": "blockone_mech_1",
      "job": ["Back-street mechanic"],
      "hours": [8, 17],
      "text": "Four-metre bay, honest spanners, and no Megacorp cloud dongle reporting your engine codes to the insurer."
    },
    {
      "id": "blockone_mech_2",
      "job": ["Back-street mechanic"],
      "text": "Keep clear of those two orange cones — customer saloon's got a leaking brake line till I bleed it."
    },
    {
      "id": "blockone_mech_3",
      "job": ["Back-street mechanic"],
      "mood": ["warm"],
      "text": "If you bent a wing on the Spine, back it into the bay and give me twenty minutes with a mallet."
    },
    {
      "id": "blockone_mech_4",
      "job": ["Back-street mechanic"],
      "mood": ["short"],
      "text": "Hands off my tool cabinet. Last bloke who borrowed a socket set ended up in North Gaol."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **DUNMORE'S CORNER STORES** over `corner_shop` (echoing Eastfield's freehold-keeper spirit in `mods/base/lore/city.md` line 368) and **BRIGGS MOTOR REPAIRS** over the `4.0 m` bay of `garage`.
- **Colours (hex)** (matching `mods/base/blocks/block_one.json`):
  - Corner shop fascia: `#4a6b48` dark shopkeeper green with `#f2eadc` cream hand-painted lettering over `#b8a27a` ochre render
  - Garage lintel board: `#2f353b` charcoal metal with `#d9b23a` stencil yellow capitals over `#7f8a8f` grey workshop walls
- **Lettering**: traditional hand-painted grocery serif over `corner_shop` (weathered along the bottom bead) next to bold oil-stained stencil sans-serif bolted above the `4.0 m` garage roller lintel.

---

## What a player will try (the What If rule)

1. **Driving the waiting customer `base:sedan` (`[8, 0.3, 4]`) straight through the `4.0 × 3.0 m` open `garage` bay — or right through the `5.0 × 2.8 m` breakable `glass_pane` front window of `corner_shop`**: Pulling straight into `garage` scatters `tire` × 2, `barrel`, and the workbench `table`, while turning left across the pavement smashes straight through `corner_shop`'s `5 m` glass window (`glass` kind: `shatter`, `car: goes_through`) into `crate` × 2 and `counter`, sending the shopkeeper diving behind `fridge` and bringing city police down the yellow-lined street.
2. **Hiding a hot car inside `garage` (out of helicopter sight!) or ducking into the narrow alley behind `dumpster` (`[-8.5, 0.7, -7]`)**: Because `garage` has a solid `4.5 m` roof and sits flush off the street, pulling a car straight inside hides it completely from overhead choppers while the `1.4 m` side door and `3.0 m` east breakable `glass_pane` window give a player on foot two quick exits into the back trees (`z = -20`).
3. **Kicking `cone` × 2 into the road and vaulting onto `dumpster` (`[-8.5, -7]`) to climb onto `corner_shop`'s `4 m` flat roof**: Using `dumpster` as a stepping stone puts a player cleanly up onto the low shop roof overlooking the entire street and green verge, turning `block_one` into a compact urban rooftop ambush spot.

Next: staging/gemini/sheet_depot.md.
