# Building Sheet: `farm` (Lowland Collar-Edge Farm)

## Chosen
- **Block**: `base:farm` (`mods/base/blocks/farm.json`, title `"Farm"`, representing the working lowland dairy and arable farms occupying the green wedges beyond the Collar between the four town roads, `mods/base/lore/city.md` line 96).
- **Structures & exact layout** (read directly from `mods/base/blocks/farm.json`):
  - **Ploughed arable strips** across the west half (`x = -20`, six alternating green/ochre crop bands) separated from the `#7a6a52` dirt farmyard by a `36 m` stone boundary wall (`wall_w` at `x = 1.5`).
  - **`farmhouse`** (`pos [8, 0, 8]`, `11 × 6.5 × 8.5 m` pale `#cfc6b0` rendered two-storey house under `#5a4636` pitched roof, east front door opening onto the yard, with a slate-blue `base:sedan` parked beside it at `[13, 0.35, 14]`).
  - **`barn`** (`pos [30, 0, -10]`, `13 × 8.5 × 24 m` weathered red-plank `#8a3a2c` timber barn) and **`cow_shed`** (`pos [12, 0, -19]`, `20 × 4.6 × 9 m` corrugated grey-sheet `#7c8288` cattle shed) flanking the `14.4 m`-tall steel grain **`silo`** (`[4, 0, -8]`) and `4 m` yard `trough` (`[16, 0, -11]`).
  - **Yard stack & machinery**: three-tier pyramid of eight golden `#c9b25a` hay bales (`bale_0..7` at `x = 22..25.6, z = 4`, climbing to `3.9 m`), forest-green farm `base:pickup` (`[20, 0.35, 0]`, `#3d6b4a`), `barrel` × 2, `crate`, `tire`, and `plank`.
  - **South fenced paddock** (`[30, 0, 30]`, `13 × 16 m` timber-fenced pasture entered through a `base:field_gate` at `[30, 22]`): holds `paddock_trough`, central hay `feeder`, three-sided timber field `shelter` (`shelter_back`/`w`/`e`/`roof`) with `shelter_bale`, `barrel`, and `tire`.
- **Jobs & Homes**: preserves the exact canonical `Farmhand` row (`mods/base/people/jobs.json` line 28) and `"base:farm": 3` household (`mods/base/people/homes.json` line 9), adding a matching `Dairy farmer` role for the owner-operator living in `farmhouse`.
- **Currency**: omitted / relative only; no real-world agribusinesses, brands, or people.

---

## Why it is here (Star Trek V)

When Port Accord's housing office stopped building at the Collar in the 1970s, the flat river-silt wedges between the four town roads stayed under the plough — too damp for developers without new levees, and too fertile to let go to weeds. In 2030 these family farms survive right next to the motorway ring by selling milk, eggs, and winter feed straight to Steve's Food n Stuff in Oxgate and the independent grocers along Eastfield, dodging Megacorp's wholesale contracts while keeping a `14.4 m` grain silo and a `24 m` red-plank barn packed full enough to ride out wet summers.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (first row verbatim from `mods/base/people/jobs.json` line 28):

```json
[
  { "name": "Farmhand", "at": ["base:farm", "base:field"], "share": 3, "hours": [5, 15] },
  { "name": "Dairy farmer", "at": ["base:farm"], "share": 1, "hours": [4.5, 18] }
]
```

*(The dairy farmer starts at `04:30` opening `cow_shed` and checking the `silo` auger and `paddock_trough`, then drives milk churns out in the green `#3d6b4a` pickup before returning for afternoon milking; farmhands work `05:00–15:00` moving between the ploughed west strips, the three-tier hay bale stack, and neighbouring `base:field` blocks.)*

---

## Who lives here

Row in the exact form of `mods/base/people/homes.json` (already present verbatim in `mods/base/people/homes.json` line 9):

```json
{
  "homes": {
    "base:farm": 3
  }
}
```

- **The Farmhouse (`farmhouse`, `[8, 0, 8]`)**: **Martin and Tessa Corby** and their teenage daughter **Freya**, who takes the slate-blue `#2f4f6b` sedan into Port Accord for college classes while Martin and Tessa run the `cow_shed`, `barn`, and south paddock.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The green farm pickup (`base:pickup` at `[20, 0, 0]`) and blue farmhouse sedan (`base:sedan` at `[13, 0, 14]`)**
   - **Where**: parked awake (`asleep: false`) on the packed `#7a6a52` dirt farmyard between the `farmhouse` east door and the red-plank `barn`.
   - **When used**: hop straight into the `#3d6b4a` pickup (`enter` verb) for a rugged high-clearance escape vehicle built for ploughed strips (`rough: 2.0`) and dirt lanes, or borrow the quieter dark-blue sedan for blending back into Collar commuter traffic.
   - **Before You, After You**: before you walk up the dirt drive from the south (`x = 20, z = 32`), a farmhand loads a spare tool `crate` (`[20, -13.7]`) near `cow_shed` while the pickup cools in the middle of the yard; after you move on, Martin steps out of the east `farmhouse` door with a flask and checks the hitch behind the green pickup.

2. **The three-tier stepped hay-bale pyramid (`bale_0..7`) & yard props (`plank`, `barrel` × 2, `tire`)**
   - **Where**: stacked three bales high against the west side of the red barn (`[22..25.6, 0..3.9, 4]`, each step `1.3 m` high) beside loose `plank` (`light` 8 kg), `tire` (`light` 9 kg), and `barrel` × 2 (`armful` 25 kg).
   - **When used**: climb tier by tier up the solid golden hay bales (`1.3 m -> 2.6 m -> 3.9 m`, `climb` verb) for a clear sniper or spotting perch overlooking the entire ploughed field, the farm drive, and the south paddock — or grab `plank` and `barrel` to improvise a ramp or roadside blockade across the `4 m` farm track.
   - **Before You, After You**: before you arrive mid-morning, a farmhand inspects the twine along the bottom bale row (`bale_0..2`) and shifts `plank` (`[26, 0.2, 6.6]`) out of the tractor wheel ruts; after you jump down, they check the water level in `trough` (`[16, 0, -11]`) and walk round the steel `silo`.

3. **The fenced south paddock, breakable `field_gate` & three-sided timber `shelter`**
   - **Where**: south-east pasture (`[30, 0, 30]`), entered through `base:field_gate` (`[30, 22]`, `anchored` 205 kg per `docs/objects.md`: *"a car through a field gate is right"*), containing `feeder`, `paddock_trough`, and the open-fronted `6.0 × 3.6 m` timber `shelter` (`[33, 0, 35]`).
   - **When used**: duck inside the three-sided timber `shelter` behind `shelter_bale` out of the rain (or out of sight of an overhead helicopter), sit on the `0.6 m` concrete lip of `paddock_trough`, or smash a pickup straight through the `205 kg` wooden `field_gate` to cut directly across the pasture onto the back fields.
   - **Before You, After You**: before you approach the south gate, a farmhand lifts hay from `shelter_bale` into the central `feeder` (`[27, 1.0, 32.5]`) and latches `field_gate`; after you leave, they roll `tire` (`[25, 0.11, 36.5]`) back into the shelter corner to hold down a loose tarpaulin edge.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different; fits alongside `reg_oxgate_farm_1`/`2` and `reg_oxgate_nogrid` in `mods/base/talk/regional_talk.json`):

```json
{
  "lines": [
    {
      "id": "cityfarm_hand_1",
      "job": ["Farmhand"],
      "hours": [5, 12],
      "text": "Keep your wheels on the dirt track — you sink an axle in those west crop strips and nobody's pulling you out till noon."
    },
    {
      "id": "cityfarm_hand_2",
      "job": ["Farmhand"],
      "text": "Every lorry coming off the Collar tries using our lane to turn round. Half the reason that field gate's still splinters."
    },
    {
      "id": "cityfarm_hand_3",
      "job": ["Farmhand"],
      "weather": ["rain", "storm"],
      "text": "Silt holds water for three days after a storm. Boots weigh double by lunchtime."
    },
    {
      "id": "cityfarm_hand_4",
      "job": ["Farmhand"],
      "mood": ["short"],
      "text": "Get down off those top hay bales — takes two hours to restack them when they shift."
    },
    {
      "id": "cityfarm_dairy_1",
      "job": ["Dairy farmer"],
      "hours": [4, 10],
      "text": "Milk goes straight to Steve's and two Eastfield shops. Megacorp offered us a contract once, at half our feed bill."
    },
    {
      "id": "cityfarm_dairy_2",
      "job": ["Dairy farmer"],
      "text": "Fourteen-metre silo's full of winter barley and the council still thinks this whole wedge is empty green space on their map."
    },
    {
      "id": "cityfarm_dairy_3",
      "job": ["Dairy farmer"],
      "mood": ["warm"],
      "text": "Quiet out past the Collar once the morning rush dies off — just the wind in the poplars and the feeder chains."
    },
    {
      "id": "cityfarm_dairy_4",
      "job": ["Dairy farmer"],
      "saw": "crime",
      "text": "That's my green pickup! Stay off this yard before I fetch the heavy spanner from the barn!"
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **CORBY'S FARM** (hand-stencilled on a weathered timber gate board hung beside the south dirt drive entrance at `[20, 0, 38]` and echoed on a small tin milk-churn plate screwed beside the east door of `farmhouse`).
- **Colours (hex)** (strictly matching `mods/base/blocks/farm.json`):
  - Sign plank & red barn siding: `#8a3a2c` (faded iron-oxide barn red) over `#6b5a44` weathered fence timber
  - Stencilled lettering & farmhouse render: `#cfc6b0` (warm off-white)
  - Corrugated shed & silo accents: `#7c8288` / `#a8a8a0` (galvanized grey)
- **Lettering**: plain block farm-stencil capitals brushed in `#cfc6b0` cream across a single red-painted plank nailed to the paddock corner post — practical, weathered, and visible only once you turn off the road onto the dirt track.

---

## What a player will try (the What If rule)

1. **Smashing the green farm `base:pickup` straight through the `205 kg` `base:field_gate` (`[30, 22]`) into the south paddock and tearing out through the timber paddock fence**: As `docs/objects.md` explicitly promises (*"the gate may stay `anchored`, a car through a field gate is right"*), hitting `field_gate` above `11.2 m/s` (`loose_at`) knocks the entire timber gate spinning loose across the grass into `paddock_trough` and `feeder`, letting you blast right through the south pasture past `shelter` while farmhands shout from `cow_shed`.
2. **Hiding a stolen car inside the open three-sided paddock `shelter` (`[33, 0, 35]`) or behind the `24 m` red-plank `barn`**: Squeezing a car into the `6.0 × 3.6 m` roofed `shelter` (pushing `shelter_bale` aside) or pulling tight behind the `8.5 m`-tall red barn drops you cleanly out of sight of road traffic and outside the Collar camera grid — letting heat cool down among the oaks and poplars.
3. **Climbing the `3.9 m` three-tier hay-bale pyramid (`bale_0..7`) or launching a motorbike across the rough `2.0` ploughed crop strips**: Climbing `bale_0 -> bale_3 -> bale_6` puts you nearly four metres up beside the `barn` eaves with unobstructed sightlines down the `34 m` dirt drive (`x = 20`), while tearing across the west ploughed strips (`rough: 2.0`) bounces low-slung city cars wildly while the `#3d6b4a` farm pickup chews straight through.

Next: staging/gemini/sheet_air_terminal.md.
