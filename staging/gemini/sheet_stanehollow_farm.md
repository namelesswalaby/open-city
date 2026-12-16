# Building Sheet: `stone_farm` (Stanehollow Farm)

## Chosen
- **Block**: `base:stone_farm` (`mods/base/blocks/stone_farm.tscn`, grid `[70, 55]`, title `"Stanehollow Farm"`, paired with its four adjoining `base:walled_field` blocks `[70, 53]`, `[73, 53]`, `[70, 56]`, `[73, 56]`).
- **Models**:
  - `stone_farmhouse.glb` (`art/stone_farm.py`, `12 × 7 m` two-storey grey quarry-stone farmhouse at `(-22.0, 0, -32.0)` facing south behind its dry-stone garden wall `GardenNorth1..4` and `GardenNorthGate`, shut `#3f4a3a` front door recessed inside a gabled open stone porch `1.6 × 1.5 m`, shut back door, four ground and four upstairs sash windows, slate roof with chimneys on both gables, and `PorchBench` at `(-17.0, 0.45, -35.5)`).
  - `stone_barn.glb` (`art/stone_farm.py`, `16 × 9 m` grey quarry-stone barn at `(12.5, 0, -10.0)`, `walk_in = true`, `RoomLightBarn` warm amber light at `(12.5, 4.2, -5.5)`, tall open front cart doorway `4.0 × 4.0 m` with dressed `#a7a49c` jambs and `#6b5038` timber lintel — wide enough to drive a pickup straight inside — high slit vents, flagged floor `#7a776f`, solid stacked `#b89a52` hay bales filling the east end `HAY_X = (5.0, 7.4)`, `HAY_H = 2.4 m`, and a timber hay loft `LOFT = (-7.4, -4.0, 2.6)` on two posts over the west end).
  - **Walled yard & field barns**: dry-stone walls enclosing the farmyard (`YardNorth*`, `YardSouth*`, `YardWest*`, `YardEast*`), `YardNorthGate` at `(12.5, 0, -40.0)` lit by `LampGate`, south dry-stone step stile `YardSouthStile` at `(-2.5, 0, 0.0)`, yard props (`YardBarrel1`/`2`, `YardCrate1`/`2`, `YardTire`, `YardPlank`), and four `8 × 5 m` open-doorway `field_barn.glb` stone barns out in the adjoining `walled_field` blocks.
- **Jobs**: keeps the existing `Hill farmer` row in `mods/base/people/jobs.json` verbatim and adds `Dry-stone waller` (`only_near: true`) for the endless stone-wall upkeep caused by Quarry Road lorries.
- **Currency**: omitted / relative only; no real-world brands or people.

---

## Why it is here (Star Trek V)

Stanehollow Farm sat on the dry limestone shoulder west of the village a generation before Tam Merrock ever cut his first M into a block of stone, and its thick walls outlasted every attempt by the quarry company to buy the pasture for spoil tips. In 2030 a rough-grazing hill farm cannot live on mutton and winter hay alone, so the family makes the place pay by supplying milk, eggs, and cured lamb straight to Stanehollow Co-op and the Plug and Feather, renting winter dry-storage space inside the `16 × 9 m` barn to Old Hole dirt-track crews, and taking a steady side wage from the county road office rebuilding the dry-stone walls whenever heavy quarry lorries shake a stretch loose on the climb. Nobody in Port Accord puts a camera pole up here — the farm is just outside the Collar's reach and proud of it.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/works.json` and `mods/base/people/jobs.json` line 29):

```json
[
  { "name": "Hill farmer", "at": ["base:stone_farm", "base:walled_field"], "share": 6, "hours": [5, 15], "only_near": true },
  { "name": "Dry-stone waller", "at": ["base:stone_farm", "base:walled_field"], "share": 2, "hours": [7, 16], "only_near": true }
]
```

*(The hill farmers start at 05:00 checking ewes out in the `walled_field` paddocks, hauling hay bales between `stone_barn.glb` and the four `field_barn.glb` outbuildings, and dropping crates off at Stanehollow Co-op before midday; the dry-stone waller works 07:00–16:00 pinning fallen capstones along the north yard wall and the Quarry Road lane, moving between `stone_farm` and the surrounding walled fields.)*

---

## Who lives here

Row in the exact form of `mods/base/people/homes.json` (already present in `mods/base/people/homes.json` line 12):

```json
{
  "homes": {
    "base:stone_farm": 4
  }
}
```

- **The Farmhouse (`stone_farmhouse.glb`)**: **Gareth and Ruth Bramwell**, their grown son **Callum** (who helps run the hill grazing by morning and works a spanner at the Old Hole dirt track on weekends), and Ruth's brother **Ivor**, a semi-retired dry-stone waller who still knows every loose stone on the `YardNorth*` and `walled_field` lines by touch. Both gable chimneys smoke from five in the morning in wet weather, and the household walks into the Plug and Feather most Friday evenings (`19:00–23:00`).

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The open cart-bay barn, stacked east hay (`HAY_X`), and west hay loft (`LOFT`) inside `stone_barn.glb`**
   - **Where**: inside the walk-in grey stone barn at `(12.5, 0, -10.0)` in `stone_farm.tscn`, entered through the open `4.0 × 4.0 m` front cart doorway under `RoomLightBarn` (`(12.5, 4.2, -5.5)`).
   - **When used**: walk or drive a car or pickup straight inside out of the rain or out of sight of Port Accord patrol helicopters; climb the `2.4 m` solid east hay stack (`height: head`, `climb` verb) or haul up onto the `2.6 m` timber loft (`LOFT`) above the two posts to stash a loose prop or wait out heat in dry shadow under the tie beams.
   - **Before You, After You**: before you arrive in the morning, a hill farmer stands beside the east bale stack checking twine bindings with a pocket knife while a borrowed Borg pickup cools its bonnet just inside the lintel; after you leave, he pitches a broken bale clear of the flagged floor (`flags`) and sweeps chaff back toward the east wall.

2. **The garden porch bench (`PorchBench`) and honesty egg-and-milk crate**
   - **Where**: inside the dry-stone front garden wall just east of the farmhouse gable porch at `(-17.0, 0.45, -35.5)` (`PorchBench`, kind `bench`: `wood`, `armful`, seats at `0.45 m` every `0.55 m`), reached through `GardenNorthGate` (`(-22.5, 0, -40.0)`).
   - **When used**: sit (`[E] Sit`) in the lee of the `#8e8c86` stone house wall to wait out a moor squall and watch Quarry Road traffic go past, or take a bottle of cold milk or a half-dozen brown eggs from the weathered wooden crate tucked against the bench leg (modest stamina/health restore, leaving a couple of coins in the tin if you bother).
   - **Before You, After You**: before you arrive at dawn, Ruth sets the fresh crate down beside `PorchBench` and unlatches the garden gate before walking back into the shut porch door; after you move on, a neighbour from `stone_row` walks up with a cloth bag, counts coins into the tin, and pauses on the bench to catch their breath before the walk back to the Cross.

3. **The south dry-stone step stile (`YardSouthStile`) and yard repair clutter (`YardPlank`, `YardTire`, `YardBarrel1`–`2`)**
   - **Where**: along the south dry-stone wall of the farmyard at `(-2.5, 0, 0.0)` (`dry_wall_stile.tscn`: `static`, stone, two bottom step seats per `docs/objects.md`) and across the gravel yard (`YardTire` `light` 9 kg, `YardPlank` `light` 8 kg, `YardBarrel1`/`2` `armful` 25 kg, `YardCrate1`/`2` `armful` 20 kg).
   - **When used**: step cleanly over the dry-stone wall out into the south `walled_field` without walking round the north gate, sit on either outer bottom stone step (`0.45 m` seat rule) looking out across the valley, or grab `YardPlank` (`carry`/`throw`) and `YardTire` to wedge under a stuck wheel or prop a makeshift ramp against the barn's `2.4 m` hay stack.
   - **Before You, After You**: before you arrive mid-morning, the dry-stone waller sits on the south stile step tapping loose limestone flakes off a capstone with a brick hammer; after you head down into the field, he hoists the stone back onto `YardSouth3` and shifts `YardCrate2` off `YardCrate1` to check his dry cement sacks.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different; fits alongside `reg_hillfarm_1` in `mods/base/talk/regional_talk.json`):

```json
{
  "lines": [
    {
      "id": "stanehollow_farm_hill_1",
      "job": ["Hill farmer"],
      "hours": [5, 11],
      "text": "Barn doorway's four metres wide for a hay cart, not for city lads hiding a hot hatchback. Mind the timber lintel."
    },
    {
      "id": "stanehollow_farm_hill_2",
      "job": ["Hill farmer"],
      "text": "We sell eggs at the Co-op and keep the honesty box on the porch bench. Takes half the trouble of driving down past the Collar."
    },
    {
      "id": "stanehollow_farm_hill_3",
      "job": ["Hill farmer"],
      "weather": ["rain", "storm"],
      "text": "Quarry dust washes off the roof into the water butt grey as porridge. Still better than whatever Wendwater puts in the river."
    },
    {
      "id": "stanehollow_farm_hill_4",
      "job": ["Hill farmer"],
      "mood": ["warm"],
      "text": "If you're cutting across the south stile to the field barns, leave the sheep alone and don't knock the top stones."
    },
    {
      "id": "stanehollow_farm_waller_1",
      "job": ["Dry-stone waller"],
      "text": "Not a drop of mortar in forty yards of yard wall. You balance every stone on two others and let gravity do the work."
    },
    {
      "id": "stanehollow_farm_waller_2",
      "job": ["Dry-stone waller"],
      "mood": ["short"],
      "text": "Every time a Megacorp stone lorry misses a gear on Quarry Road, that's another Tuesday of my life picking limestone out of the ditch."
    },
    {
      "id": "stanehollow_farm_waller_3",
      "job": ["Dry-stone waller"],
      "hours": [7, 15],
      "text": "City courts got cameras on every lamp post down there, and still nobody can tell me which bumper took out my north gatepost."
    },
    {
      "id": "stanehollow_farm_waller_4",
      "job": ["Dry-stone waller"],
      "mood": ["warm"],
      "text": "Try pushing a dry wall over by hand — over a tonne of stone per panel. You'll bruise your shoulder before a single slate shifts."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **STANEHOLLOW FARM — FRESH EGGS & HAY** (a weathered hand-painted timber board bolted straight onto the inside face of the west `YardNorthGate` stone pier at `(12.5, 0, -40.0)`, plus a small chalk-slated honesty notice leaning beside `PorchBench` inside `GardenNorthGate`; no corporate sign on the stone house or barn walls themselves).
- **Colours (hex)** (matching `art/stone_farm.py`):
  - Board timber base: `#3f4a3a` (faded barn-door moss green over `#6b5038` weathered plank edges)
  - Lettering: `#e6e1d4` (warm sash-frame cream)
  - Mounting iron straps & slate chalk board: `#3d4247` (roof-slate charcoal)
  - Wall stone & gatepost setting: `#8e8c86` grey quarry stone with `#a7a49c` dressed jambs
- **Lettering**: plain hand-brushed sans-serif capitals painted with a flat household brush in `#e6e1d4` cream, slightly faded on the windward left edge, with `EGGS` and `HAY` chalked on or wiped off the small slate hung below depending on what is left that afternoon.

---

## What a player will try (the What If rule)

1. **Driving a stolen car or Borg pickup at full speed through `YardNorthGate` straight into the open `4.0 × 4.0 m` doorway of `stone_barn.glb` to hide from Port Accord police**: A pickup or saloon clears `YardNorthGate` and the barn's `4.0 m` cart doorway cleanly — scattering `YardTire` and `YardPlank` across the gravel and burying its nose in the solid east hay stack (`HAY_X`, `2.4 m` tall) or wedging under the `2.6 m` timber hay loft posts (`LOFT`). Because Stanehollow sits outside the city camera grid, breaking line-of-sight inside the dark slate-roofed barn actually drops a helicopter search if you kill the headlights, though the farmer runs out shouting and calls the Cross if you wrecked his gatepost or spilled his crates.
2. **Shooting or setting fire to the stacked hay bales inside `stone_barn.glb` or the four `field_barn.glb` outbuildings**: Bullets thud quietly into the solid `#b89a52` hay mass with puffs of chaff dust without passing through to the stone wall behind; fire or an explosive sets off a thick rolling plume of yellow-grey hay smoke pouring out through the `4.0 m` doorway and every high stone slit vent (`slit()`), driving everyone out of the yard and bringing the village out to the lane with buckets while the half-metre stone shell (`BT = 0.6 m`) stands blackened but intact once the stack burns down and resets out of sight.
3. **Trying to ram through the dry-stone yard walls (`dry_wall.tscn`) or ramp a dirt bike over `YardSouthStile` into the fields**: Per `docs/objects.md`, each `dry_wall` (`1092 kg`) and `dry_wall_stile` (`1088 kg`) is `static` stone — ramming a car into `YardNorth*` stops the car dead with a crumpled bonnet and sparks off the limestone (earning a blistering lecture from the dry-stone waller), whereas hitting `YardPlank` propped over `YardTire` on a dirt bike launches cleanly over the waist-high wall into the adjoining `walled_field` pasture without breaking a single stone.

Next: staging/gemini/sheet_bank.md.
