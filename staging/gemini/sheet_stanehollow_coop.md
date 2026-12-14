# Building Sheet: `stanehollow_coop` (Stanehollow Co-op)

## Chosen
- **Block**: `base:stanehollow_shops` (`mods/base/blocks/stanehollow_shops.tscn`, south-east corner of Stanehollow Cross).
- **Model**: `stone_coop.glb` (`art/stanehollow_works_shops.py`, `14 × 10 m` single-storey-and-loft grey quarry stone, open walk-in front doorway `1.5 × 2.4 m` between two `4.2 m` shop windows under a long navy fascia board, 8 m dark timber back counter with three rows of stocked shelves behind it, five ceiling lamp roses, plus `CoopShelf1`–`3`, `CoopCrate1`, `CoopBarrel`, and `FrontBench` in the block scene).
- **Jobs**: builds directly on the existing `base:stanehollow_shops` entries in `mods/base/people/jobs.json` (`Shop assistant`, `Baker`, `Butcher`) plus a co-op storekeeper who opens early for quarry shift lunches.
- **Currency**: omitted / relative only; no real-world brands or people.

---

## Why it is here (Star Trek V)

Ancel Merrock's Stanehollow Stone Company built the long stone store at the Cross in 1864 as the quarry's company shop, and when the company cut its workforce in half in 1934 it turned the lease over to a village co-operative committee instead of boarding it up. Today the co-op pays its way because the nearest city supermarket is half an hour down Quarry Road past the Collar: quarrymen buy bread, cured bacon, tin lunches, boots, and kerosene here before dawn, hill farmers drop off eggs and root sacks at the back door, and village households collect their annual member dividend in the loft office upstairs. Evenings in `mods/base/people/evenings.json` send locals here between 17:30 and 19:00 before they cross to the Plug and Feather.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (matching the existing `base:stanehollow_shops` hours and roles):

```json
[
  { "name": "Co-op manager", "at": ["base:stanehollow_shops"], "share": 1, "hours": [7, 18.5] },
  { "name": "Shop assistant", "at": ["base:stanehollow_shops"], "share": 2, "hours": [8, 19] },
  { "name": "Baker", "at": ["base:stanehollow_shops"], "share": 1, "hours": [4, 13] },
  { "name": "Butcher", "at": ["base:stanehollow_shops"], "share": 1, "hours": [7, 17] }
]
```

*(The baker fires the rear stone oven at 04:00 so tin loaves are cool on the left shelf (`CoopShelf1`) before the 06:00 quarry shift; the butcher runs the marble-topped end of the 8 m rear counter; two shop assistants overlap through the 17:30–19:00 after-work rush.)*

---

## Who lives here

Rows in the exact form of `mods/base/people/homes.json`:

```json
[
  { "name": "Shops Row Cottages (two stone cottages)", "at": ["base:stanehollow_shops"], "share": 2 }
]
```

*(Nobody sleeps in the co-op's dry-goods loft above the `3.6 m` ceiling — it holds flour sacks, winter salt, and member dividend ledgers. The two attached stone cottages east of the Post Office (`Cottage1` and `Cottage2`) house the co-op manager's family and the village butcher, sharing the dry-stone back garden and `GardenBench`.)*

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The 8 m timber counter & brass scales**
   - **Where**: across the back of the walk-in shop floor (`COUNTER = (0.0, -7.6, 8.0, 0.8, 1.0)` in `stone_coop.glb`), directly beneath the three long wall shelves of tins, flour bags, and jars (`goods_a`/`b`/`c`).
   - **When used**: buy quarry-shift provisions (a crusty tin loaf, waxed paper parcel of cold pie, thermos of hot tea, or work gloves) — restores player health/stamina and drops a brown paper bag on the counter, or lets you read the chalked co-op notice slate propped against the scale.
   - **Before You, After You**: before you arrive, the shop assistant weighs loose oats into paper cones while a quarryman waits with his metal lunch tin open; after you buy, the assistant rings the mechanical till drawer shut and wipes flour dust off the counter top.

2. **The open-top salt-and-apple barrel (`CoopBarrel`)**
   - **Where**: tucked in the west corner of the shop floor (`(-29.5, 0.5, -25.5)` in `stanehollow_shops.tscn`), beside `CoopShelf2`.
   - **When used**: take an orchard apple from the hill-farm crate on top of the barrel (small quick bite, leaves a core you can toss into a bin) or check the chalk tag on the staves naming which farm delivered this week's sacks.
   - **Before You, After You**: before you arrive, an elderly cottage neighbour stands rummaging slowly for the firmest apple; after you grab one without paying at the counter, the shop assistant calls across the room, *"Put it on your tally or put it back, lad."*

3. **The street-front bench (`FrontBench`)**
   - **Where**: outside on the stone flags between the Co-op's east window and the Post Office (`(-14.5, 0.45, -35.5)` in `stanehollow_shops.tscn`), looking across the Cross toward the Plug and Feather and the Chapel.
   - **When used**: sit down to pass time while watching pickups roll down Quarry Road from the pit, overhearing Stanehollow Cross chatter, or waiting for the 18:00 co-op rush to thin out.
   - **Before You, After You**: before you arrive in the morning, two pensioners sit here with string shopping bags waiting for the butcher's van from Oxgate; after you sit and stand back up, one slides across into the patch of sun you warmed.

---

## What people say

Four lines for each job, in the form of `mods/base/talk/` (One Note Different):

```json
{
  "jobs": {
    "Co-op manager": [
      "Used to be the Merrocks' company shop. Still got their iron hooks in the loft beams, only now we keep the profit in the village.",
      "Dividend book's behind the counter if you've a share number. Outsiders pay the shelf tag.",
      "Oxgate cattle van was ten minutes late again; Quarry Road's down to one lane past the crusher.",
      "Don't track pit lime onto the boards — sweep your boots on the step outside."
    ],
    "Shop assistant": [
      "Loaves came out at six, so the crusts are still warm if you reach to the back of the left shelf.",
      "Yes, we carry paraffin and fuse wire right next to the tea. Saves walking twice.",
      "Race weekend at the Old Hole cleans us out of pies by noon. Best come early on Saturday.",
      "No self-checkout here — put it on the wood and I'll add it up quicker than a screen anyway."
    ],
    "Baker": [
      "Four o'clock start, same as the pit's first pump. At least my oven stays warm.",
      "Quarrymen want a loaf that won't squash in a canvas bag under a lump hammer.",
      "If the wind swings east off the moor, the chimney draws twice as fast and I pull the tins five minutes early.",
      "Smells better in here than down the road at the crusher, doesn't it?"
    ],
    "Butcher": [
      "Whole side came in from Oxgate Sale Yard yesterday morning. Not a bit of city cold-store in it.",
      "Mind the saw block if you lean over the end of the counter.",
      "Half the town asks for dripping on Fridays — keeps the chips right for the race crowd.",
      "If you want bones for a hound, wait till half four when I clear the slab."
    ]
  }
}
```

---

## Its sign

- **Name over the door**: **STANEHOLLOW CO-OP SOCIETY — EST. 1934** (painted across the full `13.4 m` wooden fascia board at `y = 3.2 m` spanning both `4.2 m` shop windows and the central open doorway).
- **Colours (hex)** (matching `art/stanehollow_works_shops.py`):
  - Fascia background: `#2c4a6a` (weathered slate navy)
  - Lettering & upper rule stripe: `#efece2` (warm painted cream)
  - Window frames: `#e6e1d4` (aged putty off-white)
  - Masonry surrounds & low step: `#a7a49c` (dressed quarry stone) over `#8e8c86` grey rubble wall
- **Lettering**: wide, upright painted sans-serif block capitals in `#efece2` cream centred along the fascia strip beneath a crisp cream pin-stripe border, slightly chalked by quarry dust along the lower moulding.

---

## What a player will try (the What If rule)

1. **Clearing out `CoopShelf1`–`3` or climbing onto the 8 m counter to raid the rear tins (`goods_a`/`b`/`c`)**: Grabbing an item off a shelf and walking straight out through the open `1.5 m` doorway without touching the counter makes the co-op manager shout *"Oi — pay the board!"* and sends the butcher stepping out from behind the counter in his striped apron to block the step; knocking a crate (`CoopCrate1`) across the boards spills vegetables across the planks and gets you barred from the till until the next morning.
2. **Trying to drive a quad, dirt bike, or pickup through the open front doorway (`1.5 × 2.4 m`)**: A motorbike or moped actually fits right over the low `0.08 m` stone step into the timber-floored shop, scattering `CoopBarrel` and making the shop assistant vault behind the solid timber counter yelling about oil on the boards — while a pickup's bonnet stops dead against the dressed stone jambs (`stone_light`) and cracks the front display glass if rammed hard.
3. **Leaving a stolen quarry haul-truck or tractor parked tight across the door at 17:30**: Evening shoppers arriving from Station Street and the Works bunch up on the flags outside `FrontBench`, lean on the horn or slap the fender, and complain loudly that *"somebody's blocked the bread door again"* until the player moves it or a local walks over to fetch the publican and two quarrymen to push the fender clear.

Next: staging/gemini/sheet_stanehollow_post_office.md.
