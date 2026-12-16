# Port Accord Terrace Row & Red Tile Diner (`base:terrace`)

## Chosen

- **Block**: `mods/base/blocks/terrace.json` (`base:terrace`, `"Terrace"`). Twelve brick and render row houses in two facing streets of six (`house_n1..n6` on the north edge, `house_s1..s6` on the south edge, each `10 × 12 m`, stepping `7 m` to `9 m` high) enclosing a shared tarmac court. Dead centre on a `22 × 15 m` paved apron sits a single-storey brick-red walk-in **`diner`** (`16 × 4 × 9 m`, `#b24a3a`, cream floor `#d9d2c0`) with a `1.4 × 2.2 m` south front door, a matching `1.4 × 2.2 m` north rear door, and a `7.0 × 1.8 m` south picture window. Inside are two serving `counter`s, a `stove`, a tall `fridge`, a `trash_can`, and three dining `table`s with twelve `chair`s. Outside sit two awake parked sedans (`[-22, 9]` and `[22, -9]`), a rear `dumpster`, a kerb `trash_can`, one traffic `cone`, and two street benches.
- **Name**: **Port Accord Terrace Row** with the central courtyard café trading as **The Red Tile Diner** (matching the `#b24a3a` exterior and `#d9d2c0` cream-tile floor).
- **Jobs**: `base:terrace` currently appears only in `homes.json` (`14` residents) and has no assigned workplace rows in `mods/base/people/jobs.json`. This sheet proposes **Diner cook** (`[6, 15]`) and **Diner counter hand** (`[14, 22]`) to keep the central walk-in diner alive from the early breakfast rush through supper.
- **No currency units**: Breakfast plates, coffees, and table bills use relative phrasing only.

---

## Why it is here (Star Trek V)

Before Port Accord built its concrete tower estates, the city housed its machinists, dockers, and clerks in long rows of two- and three-storey brick terraces around College Hill, Lowside, and the inner edges of Eastfield. Between each north and south terrace ran a wide cobbled drying yard and service lane where coal lorries turned round.

When coal deliveries ended, one enterprising former ship's cook leased the middle apron of the yard and bolted together a flat-roofed red-brick caff (`16 × 9 m`) right between the two rows, with doors on both the south and north walls so residents from either terrace could cross straight through without walking the whole block. Now **The Red Tile Diner** runs on regulars: shift workers grabbing eggs off the `stove` at half six, retired neighbours sharing the three window `table`s at eleven, and late-shift drivers pulling one of the two courtyard sedans up beside the rear `dumpster` for a mug of tea before dark.

---

## Who works here

Exact `mods/base/people/jobs.json` schema (proposed additions so the central walk-in diner has morning and evening staff):

```json
[
  { "name": "Diner cook", "at": ["base:terrace"], "share": 1, "hours": [6, 15] },
  { "name": "Diner counter hand", "at": ["base:terrace"], "share": 1, "hours": [14, 22] }
]
```

- **Diner cook** (`06:00–15:00`): Fires up the rear `stove` at six sharp, hauls eggs and milk out of the tall `fridge`, wipes down both `counter`s between the dawn dock rush and the midday builders' trade, and tosses grease tins into the east `dumpster`.
- **Diner counter hand** (`14:00–22:00`): Runs the afternoon tea-and-toast lull and the evening supper crowd across the three `table`s and twelve `chair`s, props the north back door open when the kitchen gets hot, and locks up after the last plate clears at ten.

---

## Who lives here

Exact `mods/base/people/homes.json` schema (already canonical):

```json
{
  "base:terrace": 14
}
```

Fourteen Port Accord residents live across the twelve north and south terrace houses — clerks walking into the Plat, shop assistants heading for the nearest parade, machinists catching the six o'clock bus, and older couples who complain about frying-onion smells from the middle of the yard while still eating breakfast there every Saturday.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live props inside `mods/base/blocks/terrace.json`:

1. **The twelve diner chairs and three tables (`base:chair` × 12 light, `base:table` × 3 medium — sit/carry/throw)**
   - **What they are**: Three four-seater tables lined up behind the `7.0 × 1.8 m` south plate-glass window of the red-brick `diner`.
   - **Use**: Take a window seat to watch both terrace fronts, carry light chairs straight out the north or south door to line up along the courtyard apron, or scatter all twelve across the cream floor during a hasty cut-through chase.
   - **Before You, After You**: Shift workers and terrace neighbours fill the window seats from 07:00 to 09:00 and again after 17:00. Clear a whole table onto the tarmac and the counter hand drags every chair back indoors before the evening rain.

2. **The dual front-and-back walk-through (`south` and `north` `1.4 × 2.2 m` doors + rear `base:dumpster`, heavy — cut-through/push/hide)**
   - **What it is**: The `diner` sits straight across the courtyard with unlocked doors on opposite faces (`[-5.5, +4.5]` south and `[+5.5, -4.5]` north) and a heavy `dumpster` tucked just outside its east wall (`[12, -2]`).
   - **Use**: Sprint clean through the diner from the south terrace to the north terrace to shake pursuit on foot, slamming a light `chair` or the indoor `trash_can` behind you in the `1.4 m` doorway — or shove the outdoor `dumpster` across the north door to force everyone out onto the south side.
   - **Before You, After You**: Kids and delivery riders already treat the diner as an unofficial dry shortcut in bad weather, earning a bark from behind the `stove`. Block the north door with the dumpster and the cook has to walk all the way round the block just to take out the rubbish.

3. **The two courtyard sedans and lone traffic cone (`base:sedan` × 2, `base:cone` × 1 — enter/drive/carry)**
   - **What they are**: Two awake resident/customer sedans parked west and east of the diner (`[-22, 9]` and `[22, -9]`), plus a single orange `cone` guarding the north-west corner of the diner apron (`[-12, -8]`).
   - **Use**: Grab either sedan for an instant getaway down the open east-west courtyard street, or pick up the `cone` and carry it indoors to plant on the serving `counter`.
   - **Before You, After You**: Terrace householders park on whichever side of the diner still has room; the cone marks a cracked drain cover the council promised to patch last spring.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, grounded in Port Accord back-street life and the One Note Different rule (automated order-screen kiosks nobody uses, neighbourhood delivery bots getting stuck on terrace kerbs, smart-meter power tariffs on the fryer):

```json
{
  "about": "Lines for staff at The Red Tile Diner in Port Accord Terrace Row (base:terrace).",
  "lines": [
    {
      "id": "terrace_cook_01",
      "job": "Diner cook",
      "text": "North door and south door are for customers, not a dry footpath between the terraces — wipe your boots or buy a mug of tea."
    },
    {
      "id": "terrace_cook_02",
      "job": "Diner cook",
      "text": "The supplier bolted a little order tablet to the counter last winter, and every single regular still just shouts 'two eggs and toast' over the glass."
    },
    {
      "id": "terrace_cook_03",
      "job": "Diner cook",
      "text": "Electricity meter doubles its rate right at five o'clock, so the big stove comes down to a simmer until the evening crowd walks in."
    },
    {
      "id": "terrace_cook_04",
      "job": "Diner cook",
      "text": "If you spot a wheeled delivery bot wedged against the west bench, give it a nudge — it's been trying to climb that kerb since eight."
    },
    {
      "id": "terrace_counter_01",
      "job": "Diner counter hand",
      "text": "Twelve houses looking straight down into our yard, so if a car parks sideways by the dumpster, half the street knows before the engine cools."
    },
    {
      "id": "terrace_counter_02",
      "job": "Diner counter hand",
      "text": "Leave that orange cone outside the north-west corner alone — the council drain plate drops two inches whenever a van rolls over it."
    },
    {
      "id": "terrace_counter_03",
      "job": "Diner counter hand",
      "text": "Window table's the warmest seat in the block once the afternoon sun hits the south glass; retires from number four claim it at two sharp."
    },
    {
      "id": "terrace_counter_04",
      "job": "Diner counter hand",
      "text": "Plates cost half what the town-centre chains charge, and we still give you a real porcelain mug instead of wet cardboard."
    }
  ]
}
```

---

## Its sign

- **South & north roof fascias**: Painted cream enamel signboard `#e9e4d4` bordered in chrome-grey trim `#8f9296` bolted cleanly over the brick-red `#b24a3a` front above the `7.0 m` south window, with bold deep-red retro sans-serif capitals `#8f2d22`:
  - **`THE RED TILE DINER · BREAKFAST FROM 6 · HOT MEALS ALL DAY`**
- **Window lettering**: Simple white painted strip across the lower corner of the south `glass_pane`: **`TEA · COFFEE · FRIED BREAD · TAKEAWAY`**.

---

## What a player will try (the What If rule)

1. **Drive one of the two courtyard sedans straight through the `7.0 × 1.8 m` south window of `The Red Tile Diner`, bulldoze all three tables and twelve chairs, and try to burst back out the north wall.**
   - *What happens*: The massive south window shatters in one sweep, sending twelve chairs and three tables piling up against the twin `counter`s and `stove` while the solid north brick wall stops the bonnet cold — wedging a smoking saloon squarely inside a neighbourhood breakfast caff between twelve staring brick houses.

2. **Use the `dumpster` (`[12, -2]`) and the two street `bench`es to climb onto the `4.0 m` flat roof of the central `diner`.**
   - *What happens*: Standing on the diner roof puts the player right at first-floor window height facing all twelve terrace houses (`house_n1..n6` and `house_s1..s6`), turning the courtyard into a dramatic rooftop hideout with `360°` sightlines down both alleys.

3. **Run a high-speed loop right around the central `diner` inside the enclosed yard with both awake sedans, drifting past the `cone`, `trash_can`, and `dumpster`.**
   - *What happens*: The `16 × 9 m` diner sits as a perfect rectangular island in the middle of the courtyard, creating a natural mini-circuit where a player can whip endless doughnuts between the two facing rows of brick houses while scattering the courtyard bins.

Next: staging/gemini/sheet_town_hall.md.
