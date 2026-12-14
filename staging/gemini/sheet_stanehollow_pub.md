# Building Sheet: `stanehollow_pub` (The Plug and Feather)

## Chosen
- **Block**: `base:stanehollow_pub` (`mods/base/blocks/stanehollow_pub.tscn`, Stanehollow Cross).
- **Model**: `stone_pub.glb` (`art/stanehollow_pub.py`, `15 × 8 m` two-storey grey quarry stone, open walk-in front door into one bar room, three brass pumps on the 7 m back counter, west-gable stone hearth, shut back door to the walled dry-stone yard, plus three `stone_cottage.glb` cottages along the west side of the block).
- **Sign joke explained**: quarrymen split stone with iron plugs and feathers (once called the Feathers and Wedge); in 1974 a sign-painter from Port Accord painted a two-pin black electrical plug crossed over a white feather on the hanging board, and the regulars refused to let the landlord fix it.
- **Currency**: omitted / relative only; no real-world brands or people.

---

## Why it is here (Star Trek V)

Quarrymen built the pub at Stanehollow Cross in 1824 out of dressed stone set aside from the first big Plat contracts, and its two-storey shell has stood unchanged for two centuries because nobody in the village sees any sense in tearing down half-metre walls. Today the freehouse pays its way on three steady streams: Stanehollow Stone Company quarrymen stopping off after the afternoon shift, crews and spectators spilling down from the Old Hole dirt track on weekend race nights, and the occasional Port Accord driver taking Quarry Road out to look at the pit. Evenings in `mods/base/people/evenings.json` already send the town here from 19:00 to 23:00 — it is the one warm lit room at the Cross once the quarry crusher shuts down.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/shops.json` and `mods/base/people/evenings.json`):

```json
[
  { "name": "Publican", "at": ["base:stanehollow_pub"], "share": 1, "hours": [10, 23.5] },
  { "name": "Barmaid", "at": ["base:stanehollow_pub"], "share": 2, "hours": [16.5, 23.5] },
  { "name": "Cellar hand", "at": ["base:stanehollow_pub"], "share": 1, "hours": [8, 14] }
]
```

*(The publican opens the cellar hatch and sweeps the flagstones from 10:00, pours lunch pints from 11:30, and holds the counter until last bell; the cellar hand rolls casks in through the east yard gateposts (`YardGate`) and stacks empty crates before midday; two bar staff split the evening quarry-shift rush from 16:30 to closing.)*

---

## Who lives here

Rows in the exact form of `mods/base/people/homes.json`:

```json
[
  { "name": "Over the Plug and Feather", "at": ["base:stanehollow_pub"], "share": 1 },
  { "name": "Cross Cottages (three stone cottages)", "at": ["base:stanehollow_pub"], "share": 3 }
]
```

- **Upstairs over the bar**: the publican, **Maren Holt**, and her retired-blaster father, who sleeps right through Saturday race-night noise above the ceiling beams (`GROUND = 3.2 m`).
- **Cottages 1–3 (`Cottage1`–`Cottage3`, west of the pub)**: two working quarry-crusher hands and a widow whose husband drove stone wagons on the Stanehollow Branch; all three share the long dry-stone back garden (`GardenNorth*`) and reach the pub's yard over the dry-stone stile (`YardStile`).

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The three brass beer pumps**
   - **Where**: bolted along the 7 m dark-wood bar counter (`BAR = (3.0, -6.6, 7.0, 0.7, 1.1)` in `stone_pub.glb`), with cream ceramic pull handles and a brass foot rail below.
   - **When used**: pulls a pint of Stanehollow dark bitter, quarry-dust pale, or dry cider (or lets the player buy a round for the two bar tables, raising local warmth and restoring a modest sliver of energy while adding a short mild sway if you drink three in a row).
   - **Before You, After You**: before you arrive, the publican wipes glasses behind the pumps and checks the drip tray while a quarryman leans on the brass rail with an elbow in chalk dust; after you pour or pay, the publican sets the empty glass under the tap shelf and rings the brass bell if you bought for the room.

2. **The west-gable stone fireplace & hearth**
   - **Where**: built into the west gable wall (`W + T + 0.3`, hearth stone `0.8 × 1.8 m` below the timber mantel) opposite the bar counter, right beside `BarBench`.
   - **When used**: toss a split log or coal scoop from the hearthside bucket onto the grate to build up the fire (warming and drying a rain-soaked player, brightening the bar's warm amber glow `RoomLightBar`, and sending thicker peat-and-coal smoke up the west chimney pot).
   - **Before You, After You**: before you arrive on cold or wet evenings, an off-duty quarryman sits on `BarBench` drying muddy boots against the dressed hearth stone; after you poke or feed the fire, he shifts his boots back two inches and nods without taking his eyes off his pint.

3. **The rear yard oak table & cask corner**
   - **Where**: out behind the pub inside the dry-stone yard walls (`YardTable` and `YardBench`, reachable around the east gateposts `YardGate` or over the west stile `YardStile`, beside `YardBarrel1`–`3` and `YardCrate1`–`3`).
   - **When used**: sit down with a pint to listen to the muffled Sunday-afternoon exhaust roar drifting down from the Old Hole dirt track, or inspect the chalk tally board wedged behind the casks (showing tonight's heat winners from the Old Hole and which stone lorry is blocking Quarry Road).
   - **Before You, After You**: before you arrive, two track mechanics sit at `YardTable` nursing pints with grease up to their elbows and arguing over gear ratios; after you leave, the cellar hand comes out to roll an empty barrel from `YardBarrel1` toward the east gateposts.

---

## What people say

Four lines for each job, in the form of `mods/base/talk/` (One Note Different):

```json
{
  "jobs": {
    "Publican": [
      "Keep the boots off the brass rail if you've just come off the pit bench — stone dust grinds it flat.",
      "Yes, it's an electric plug on the board. Bloke from Port Accord painted it in seventy-four and nobody's let me touch it since.",
      "If the Old Hole heats run late, I hold the last bell twenty minutes. Doesn't do to pour half a pint dry.",
      "Megacorp boys come out once a year to look at the graves across the Cross, buy one bitter, and leave half of it."
    ],
    "Barmaid": [
      "Table by the hearth is the quarry night shift's until seven; after that it's anyone's.",
      "Mind the front step on your way out — two hundred years of hobnails have dished the middle of it.",
      "You'll hear the crusher stop at five sharp. Four minutes later this room fills from the wall to the bar.",
      "Back door's bolted on account of the wind off the moor. Use the east gateposts if you want the yard."
    ],
    "Cellar hand": [
      "Three casks through the gateposts every Tuesday, and the pickup scrapes the same stone every week.",
      "Don't sit on the top crate by the north wall unless you like splinters in your coat.",
      "Half the dry-stone wall out back is quarry reject from eighteen-thirty. Still stands straighter than the city's concrete.",
      "If you climb the west stile with a full glass, you're buying the replacement yourself."
    ]
  }
}
```

---

## Its sign

- **Name over the door**: **THE PLUG AND FEATHER** (on a double-sided hanging signboard suspended from a black iron wall bracket at `SIGN_AT = (-4.4, 3.9, 1.05)` beside the open front doorway, turned edge-on to read along the street, plus a plain carved date stone `1824` set in the grey wall above the door lintel).
- **Colours (hex)** (matching `art/stanehollow_pub.py`):
  - Board background: `#28503c` (deep bottle green)
  - Trim & white goose feather: `#efece2` (warm painted cream)
  - Electrical plug body & cord: `#151515` (lamp black)
  - Plug pins: `#b8913a` (burnished brass)
  - Bracket & chains: `#262422` (forged wrought iron)
- **Lettering**: hand-painted condensed serif capitals in `#efece2` cream running in a tight strip beneath the crossed black plug and white feather emblem, weathered along the bottom edge where moor rain drips off the upper frame.

---

## What a player will try (the What If rule)

1. **Vaulting behind the 7 m bar counter to pull their own pints or grab bottles off the shelf (`28` green glass bottles on the back beam)**: Jumping the counter makes the publican slap a heavy rag on the wood and snap *"Wrong side of the oak, friend."* Pulling a pump yourself fills a crooked foam-heavy glass (which you can actually carry out) while the publican tallies it on your tab and two regulars at `BarTable1` stand up to block the gap back out; smash a bottle off the back shelf and the whole bar room turns hostile, clearing you out through the open doorway onto the flags.
2. **Driving a pickup or dirt-track car through the east yard gateposts (`YardGate`) and trying to wedge it into the open front door (`1.3 × 2.3 m`)**: The dry-stone gateposts take a standard pickup cleanly into the yard (scattering `YardCrate1`–`3` and making the mechanics leap off `YardBench` shouting), while the front doorway is strictly `1.3 m` wide in solid half-metre quarry stone — a car wedges solidly across the front benches (`FrontBench1`/`2`) with its bumper jammed on the dished stone step, honking straight into the bar room while regulars lean out the sash windows to laugh.
3. **Pouring a pint onto the hearth fire or shooting/swatting the hanging Plug & Feather iron sign outside**: Pouring your drink onto the west-gable grate produces a theatrical hiss of ash-steam that blanks out `RoomLightBar`'s warm flicker for ten seconds and makes the drying quarryman curse you out; whacking or shooting the iron signboard makes it clang and swing violently on its chains (`#262422` iron bracket) without breaking off, drawing the publican to the open front door with a broom handle because *"that sign's been wrong since seventy-four and it's staying up."*

Next: staging/gemini/sheet_stanehollow_coop.md.
