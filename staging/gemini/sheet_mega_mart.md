# Building Sheet: `mega_mart` (Mega Mart)

## Chosen
- **Block**: `base:mega_mart` (`mods/base/blocks/mega_mart.tscn`, title `"Mega Mart"`, opened by Oswin Merrock in 1977 by the Spine on the ground of Merrock & Co.'s old builders' sheds, `mods/base/lore/city.md` line 151 & `mods/base/brands/megacorp.json`).
- **Models & scene**:
  - `mega_mart_store.glb` at `(0, 0, -22)` (`walk_in = true`, `64 × 36 × 10 m` big-box warehouse store, navy `#163f6e` fascia band with a raised `32 × 5.2 m` gold-capped entrance board carrying the `4.2 m` lit Megacorp M-in-a-ring mark and white `#ffffff` `MEGA MART` neon tubes, `20 m` glass front under a `4 m` canopy with a `4.0 × 3.0 m` open doorway guarded by four steel bollards spaced `1.4 m` apart, shut east goods door with gold header stripe, shut north fire door).
  - **Interior shop floor**: one `63.4 × 35.4 m` bright fluorescent-lit floor (`FloorLight1..4`) holding **ten stocked double-sided gondola aisles** (eight long aisles at `x = ±10, ±16, ±22, ±28` plus two short central aisles at `x = ±4`), **six conveyor checkouts** (`CHECKOUTS = ±12, ±17, ±22` at local `z = +10`, each topped by a lane pole carrying the mini Megacorp M-ring), **two branded Megacorp own-label bulk pallets** (`PALLETS = ±6, z = +8`), and a giant `5 m` Megacorp mark painted over the rear wall (`z = -18`).
  - **Car park, delivery flank & plaza signs**: 78 painted bays (`Bay1..78`), six customer vehicles (`Car1..6`), four loose shopping trolleys (`Trolley1`/`2` by the door, `Trolley3`/`4` abandoned out in the lot), `DoorBinWest`/`DoorBinEast`, two parked `megacorp_van.glb` white-and-navy delivery vans (`Van1`/`Van2` on the east service lane at `x = 37.5, z = -35/-24`), a `9 × 4.2 m` `mega_mart_billboard.glb` at `(-36, 0, 38)`, and the `16.4 m` twin-leg `mega_mart_sign.glb` pylon at `(37, 0, 37)` carrying `MEGA MART` plus four lit plaza tenant panels (`PIPS NAILS`, `SUDSY WASH`, `HOT WOK`, `VIDEO DEN`).
- **Jobs**: uses all four canonical `mega_mart` rows already defined in `mods/base/people/jobs.json` lines 43–46 verbatim (`company: "mega_mart"`).
- **Currency**: omitted / relative only; no real-world chains, brands, or people.

---

## Why it is here (Star Trek V)

Oswin Merrock opened the first Mega Mart in 1977 on the site of his father Halden's old East Ditch builders' sheds, folding hardware, groceries, clothes, and household electronics under one navy-and-gold roof so a Port Accord family would never have to step foot in an independent shop again. In 2030 Mega Mart is the cash engine that funds everything else under the M-in-a-ring: open until 23:00 every night with overnight restocking shifts until 02:00, every till linked straight to Megacorp's credit ledger, every car-park lamp post reading licence plates into the city's camera grid, and two bulk pallets of Megacorp own-brand staples sitting right inside the front doors where nobody can walk past without seeing the mark. Even people who curse Megacorp all week still push a trolley through the `4 m` glass doorway on Sunday evening because everything else inside the Collar is shut.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (already present verbatim in `mods/base/people/jobs.json` lines 43–46):

```json
[
  { "name": "Mega Mart till operator", "company": "mega_mart", "at": ["base:mega_mart"], "share": 4, "hours": [8, 16] },
  { "name": "Mega Mart late tills", "company": "mega_mart", "at": ["base:mega_mart"], "share": 4, "hours": [15, 23] },
  { "name": "Mega Mart shelf stacker", "company": "mega_mart", "at": ["base:mega_mart"], "share": 4, "hours": [18, 2] },
  { "name": "Mega Mart car park attendant", "company": "mega_mart", "at": ["base:mega_mart"], "share": 1, "hours": [10, 22] }
]
```

*(Day and late till operators cover the six checkout belts continuously from 08:00 to 23:00; shelf stackers overlap the evening rush from 18:00 and work past midnight until 02:00 refilling all ten gondola aisles and restacking the two front own-brand pallets; the car park attendant works 10:00–22:00 gathering stray `Trolley3`/`4` from `Bay1..78`, emptying `DoorBinWest`/`East`, and keeping drivers from blocking `Van1`/`Van2` on the east goods apron.)*

---

## Who lives here

Nobody lives in `base:mega_mart` (not listed in `mods/base/people/homes.json`). Unlike the rest of the Circle and Eastfield, however, the block never truly goes dark: the overnight shelf-stacker shift keeps `FloorLight1..4` blazing white behind the `20 m` glass front until `02:00`, and the `16.4 m` pylon (`Sign`) and lit entrance mark glow through the night beside the Spine.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The two Megacorp own-label promotional pallets (`PALLETS = ±6, z = -14` block space)**
   - **Where**: squarely flanking the central entry aisle just inside the `4 m` glass doors (`(-6, 0.76, -14)` and `(+6, 0.76, -14)` in block coordinates, `1.2 m` navy-and-gold Megacorp cubes stacked on cardboard pallets, `height: head`).
   - **When used**: inspect or buy cut-price Megacorp own-brand rations, bottled water, or work gloves (cheaper than anywhere else in Port Accord, though every box carries the M-in-a-ring), or vault up onto the `1.4 m` gold-capped pallet top to look clear across all ten `1.9 m` gondola aisles and spot security or police entering through the glass.
   - **Before You, After You**: before you walk in at 19:00, a late-shift shelf stacker cuts shrink-wrap off the east pallet with a safety knife while two commuters grab own-brand packs without breaking stride; after you move on, a shopper drops an unwanted box onto the corner of the west pallet on their way to checkout lane 4.

2. **The six conveyor checkouts (`CHECKOUTS = ±12, ±17, ±22`, local `z = +10`)**
   - **Where**: arranged in two banks of three right behind the `20 m` glass front (`z = -12` block space), each with a `1.0 m`-high dark rubber belt (`solid=True`) and a metal lane pole topped by the Megacorp mark.
   - **When used**: pay for goods off the aisles (restoring energy/health with Mega Mart packaged food), hop up onto the `1.0 m` checkout counter (`height: waist`, `vault`/`climb`) to leap between lanes during a foot chase, or trigger the under-belt panic button if you threaten a till operator — immediately alerting Port Accord dispatch via the till cameras.
   - **Before You, After You**: before you arrive at 17:30, a late till operator scans baskets steadily at lane 2 (`x = -17`) while a short queue shifts from foot to foot behind a loaded trolley; after you walk out past the bollards, the operator wipes a spilled carton off the black belt and flicks the lane light off for a five-minute break.

3. **The four loose shopping trolleys (`Trolley1..4`) & east delivery flank (`Van1`, `Van2`)**
   - **Where**: `Trolley1`/`2` stacked at `(13.0, 0.5, -2.4 / -1.3)` beside `DoorBinEast`, `Trolley3`/`4` left rolling loose in the 78-bay lot (`(-14, 0.5, 13)` and `(22, 0.5, 30)`, `light` 12 kg: `kicked`, `carry`, `throw`), and two parked `megacorp_van.glb` delivery box vans (`Van1`/`2`, `6.4 m` long, solid) lined up outside the shut east goods door (`x = 37.5`).
   - **When used**: grab or kick a rolling trolley across the wide asphalt car park or straight through the `4 m` glass doors down the central aisle (`x = -4..+4`), or slip down the narrow east flank behind `Van1`/`2` to duck out of sight of front-lot lamp cameras (`Lamp1..6`) and cut behind the store toward the Spine.
   - **Before You, After You**: before you cut across the lot, the car park attendant hooks `Trolley3` onto a nested train of carts while checking the lock on the east goods door beside `Van2`; after you pass, he shakes his head at `Trolley4` stranded down by `Bay72` and trudges south to fetch it.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different; fits alongside `reg_megamart_1` in `mods/base/talk/regional_talk.json`):

```json
{
  "lines": [
    {
      "id": "megamart_till_1",
      "job": ["Mega Mart till operator"],
      "hours": [8, 16],
      "text": "Tap your card on the blue ring. Cash still works on lane six, long as the coins aren't bent."
    },
    {
      "id": "megamart_till_2",
      "job": ["Mega Mart till operator"],
      "text": "Till camera counts how many seconds between scans. If I stop to chat, the manager's tablet buzzes upstairs."
    },
    {
      "id": "megamart_till_3",
      "job": ["Mega Mart till operator"],
      "mood": ["warm"],
      "text": "Own-brand tins on the front pallets are half what the corner shops charge — same soup, bluer label."
    },
    {
      "id": "megamart_till_4",
      "job": ["Mega Mart till operator"],
      "mood": ["short"],
      "text": "No, I don't work for the tower, I work till three. Take your complaint to the big M on the Circle."
    },
    {
      "id": "megamart_late_1",
      "job": ["Mega Mart late tills"],
      "hours": [15, 23],
      "text": "After nine it's just night nurses, Wendwater shift drivers, and somebody buying one torch battery and a loaf."
    },
    {
      "id": "megamart_late_2",
      "job": ["Mega Mart late tills"],
      "weather": ["rain", "storm"],
      "text": "Every time it pours, half of Lowside parks under our canopy until the wipers can keep up."
    },
    {
      "id": "megamart_late_3",
      "job": ["Mega Mart late tills"],
      "mood": ["warm"],
      "text": "Hot Wok on the plaza sign still does fried rice till ten if you don't fancy our cold sandwiches."
    },
    {
      "id": "megamart_late_4",
      "job": ["Mega Mart late tills"],
      "saw": "crime",
      "text": "Forget the drawer — the overhead lens already sent your face to the court queue before you reached the belt."
    },
    {
      "id": "megamart_stack_1",
      "job": ["Mega Mart shelf stacker"],
      "hours": [18, 2],
      "text": "Ten aisles, three shelves high, both sides. By the time I finish aisle ten, aisle one looks like a gale went through it."
    },
    {
      "id": "megamart_stack_2",
      "job": ["Mega Mart shelf stacker"],
      "text": "East vans drop four pallets every dusk. Everything from boots to cereal comes off the same MRMC depot line now."
    },
    {
      "id": "megamart_stack_3",
      "job": ["Mega Mart shelf stacker"],
      "mood": ["short"],
      "text": "Watch your feet round the front pallets — I'm not restacking forty tins because you took the corner wide."
    },
    {
      "id": "megamart_stack_4",
      "job": ["Mega Mart shelf stacker"],
      "mood": ["warm"],
      "text": "Best part of the midnight shift is when the doors lock and the only noise left is the ceiling lights humming."
    },
    {
      "id": "megamart_park_1",
      "job": ["Mega Mart car park attendant"],
      "text": "Seventy-eight painted bays, two trolley shelters, and people still leave carts dead centre in the driving lane."
    },
    {
      "id": "megamart_park_2",
      "job": ["Mega Mart car park attendant"],
      "mood": ["short"],
      "text": "Don't park across the east goods door — those two white vans don't move till morning, and neither will your clamp."
    },
    {
      "id": "megamart_park_3",
      "job": ["Mega Mart car park attendant"],
      "hours": [10, 22],
      "text": "Pylon sign's sixteen metres up and still lit brighter than the Spine. You can spot the M from College Hill."
    },
    {
      "id": "megamart_park_4",
      "job": ["Mega Mart car park attendant"],
      "mood": ["warm"],
      "text": "Steel bollards by the canopy saved the front glass twice last winter. Best thing Megacorp ever bolted into concrete."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **MEGA MART** paired with the **Megacorp M-in-a-ring** mark (`4.2 m` diameter on the raised `32 × 5.2 m` navy entrance board above the canopy; repeated at `4.4 m` crown scale on the `16.4 m` twin-leg kerb pylon `Sign` above `PIPS NAILS`, `SUDSY WASH`, `HOT WOK`, and `VIDEO DEN`, and on the `9 × 4.2 m` south-facing roadside `Billboard`).
- **Colours (hex)** (strictly matching `mods/base/brands/megacorp.json` & `art/megacorp.py`):
  - Brand disc & store fascia band: `#163f6e` (Megacorp corporate navy)
  - Ring, cap stripe & gold trim: `#f2b632` (`neon_ring` glow `Color(1, 0.74, 0.25, 1)`)
  - Mark `M` & `MEGA MART` tube letters: `#ffffff` (`neon_mark` / `neon_word` glow `Color(1, 1, 1, 1)`)
  - Plaza tenant sign boards on `mega_mart_sign`: `#b0306a` (`PIPS NAILS`), `#2a74b8` (`SUDSY WASH`), `#b8281e` (`HOT WOK`), `#3b2f6b` (`VIDEO DEN`)
  - Store walls & floor: `#e4e1d8` pale concrete precast over `#dcd9d2` retail terrazzo
- **Lettering**: heavy squared corporate tubular capitals (`0.42 m` unit scale on the store front, `0.16 m` stroke) in stark white against deep Megacorp navy, anchored on the left by the white-and-gold circular `M` mark — unmistakable corporate uniformity across every Mega Mart, tower, billboard, and delivery van in the city.

---

## What a player will try (the What If rule)

1. **Threading a motorbike or dirt bike between the four `1.4 m`-spaced entrance bollards straight through the `4.0 × 3.0 m` open glass doorway into the ten-aisle shop floor**: While a full-size car slams dead into the solid `1.0 m` steel bollards (`bollards()`), a motorcycle zips straight between them under `CanopyLight`, weaves between the two own-brand pallets (`PALLETS = ±6`), and blasts full-throttle up and down the `19 m`-long gondola aisles (`x = ±10..±28`) while shoppers dive behind the `1.9 m`-tall shelves (`solid=True`) and till operators hit the silent alarm straight to the AI dispatch grid.
2. **Smashing a car sideways through the outer spans of the `20 m` glass front (outside the `4.2 m` central bollard row!)**: Because the four steel bollards only shield `x = -2.1..+2.1` directly in front of the `4 m` doorway while the glass front stretches from `x = -10` to `+10`, a determined driver can jump the low `0.06 m` canopy apron at `x = ±6` and smash right through the `#2a3e4c` glass panes (`glass` kind: `shatter`), skidding straight into `PALLETS` or `CHECKOUTS` and turning the entire `64 × 36 m` floor into a demolition arena while every camera in the store tags the car instantly.
3. **Climbing onto the `1.9 m` gondola shelves or running a shopping-trolley gauntlet across the `78`-bay car park into the east `Van1`/`Van2` alley**: Every `1.9 m` gondola (`height: head`, `climb` verb) and `1.4 m` bulk pallet can be climbed to traverse the whole store overhead from checkout to back wall during a police shootout without touching the floor, while outside, booting `Trolley1..4` down the lot or ducking between the two solid `6.4 m` `megacorp_van` boxes lets a player on foot slip past patrol cars pulling in from the Spine.

Next: staging/gemini/sheet_megacorp_tower.md.
