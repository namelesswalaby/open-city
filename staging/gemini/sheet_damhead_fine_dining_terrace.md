# Building Sheet: `damhead_fine_dining_terrace`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 3. Saved as Gemini gave it. **Checked by Claude:** it stands in block `base:damhead_promenade` (`mods/base/blocks/damhead_promenade.tscn`), not `base:damhead_terrace`; read every `at` below as `base:damhead_promenade`.*

## Chosen
- **Hours & trade**: Added trade `"dining"` in `mods/base/hours/shops.json` (`open: [12, 23]`, `sign: "#f7edd2"`) on block `base:damhead_terrace`, matching lunch-through-late-dinner reservoir service while leaving early mornings (`05:00–12:00`) exclusively to `damhead_bakery` uphill.
- **Jobs**: Two staggered roles—`"Terrace chef"` (`[10, 22]`, prepping via `SERVICE_DOOR` at `-4.40, -5.00` two hours before noon opening and working `CHEF_PASS_POS`) and `"Terrace waiter"` (`[12, 23]`, covering `HOST_STAND_POS`, the wine wall, and the pergola tables).
- **Unbaked table zones**: `art/damhead_fine_dining_terrace.py` explicitly leaves `INDOOR_DINING_ZONE` (`x: -5.20..+2.40, z: -1.30..+2.00`) and `TERRACE_DINING_ZONE` (`x: -5.60..+2.80, z: +2.90..+4.65`) unbaked so real physics tables and chairs from `docs/objects.md` populate them.

## Why it is here
Built in 2022 on an old boat-yard terrace by a former Circle restaurateur backed by Lakegate Cross venture money, this glass-and-cedar pavilion exists so Port Accord executives and penthouse owners have somewhere to spend two hundred a head with a view of Damhead Water. Diners drive up Lake Road at sunset to eat char from the show-kitchen pass under the cedar pergola, where table talk can't be lip-read by the AC's street domes. Morning bread comes down from Orme's on Upper Street, dry goods roll in through the rear service door, and local Damhead staff clear the linen before the `23:00` shutter drops.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:damhead_terrace": { "damhead_fine_dining_terrace": "dining" }` in `mods/base/hours/shops.json`, open `[12, 23]`):

```json
{ "name": "Terrace chef", "at": ["base:damhead_terrace"], "share": 1, "hours": [10, 22], "only_near": true },
{ "name": "Terrace waiter", "at": ["base:damhead_terrace"], "share": 2, "hours": [12, 23], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). `damhead_fine_dining_terrace` is a single-storey `13.0 × 10.0 m` dining pavilion (`GF = 3.50 m` with a `4.92 m` clerestory roof monitor) with no residential quarters.

## Three things a player can use

1. **Pergola Terrace Dining Chairs** (`props/terrace_chair`, `like: "chair"`)
   - Record: `made_of: "wood"`, `mass: 6.0`, `box: [0.48, 0.84, 0.50]`, `heft: "light"`, `height: "waist"`, `verbs: ["push", "carry", "throw", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 27`, `seats: [{"pos": [0.0, 0.45, 0.0], "yaw": 0.0}]`.
   - Where it stands: Paired around two `30 kg` bistro tables (`props/table`, `heft: "armful"`) in `TERRACE_DINING_ZONE` (`x = -3.80, z = +3.75` and `x = +0.60, z = +3.75`), leaving a clear `2.40 m` path from `TERRACE_ENTRY` (`+4.40, +5.00`) through `TERRACE_DOOR` (`-0.40, +2.60`).
   - When used: `[E] Sit` seats the player under the slatted cedar pergola overlooking the reservoir; `[E] Carry` (`light`, `6 kg`) lets the player pick up and hurl a chair over the `1.02 m` glass balustrade (`z = +4.86`) or across the dining room. Walking briskly into an empty chair kicks it aside without stopping the player.
   - Before You, After You: From `12:30–14:30` and `18:30–22:30`, pairs of residents and visitors sit opposite each other (`pose: "sit"`), getting up together if rain blows through the open pergola (`cover` check in `core/seats.gd`) to move to the indoor tables (`INDOOR_DINING_ZONE`).
2. **Plated Show-Kitchen Cloche Tray** (`props/silver_tray`)
   - Record: `made_of: "metal"`, `mass: 2.4`, `box: [0.34, 0.18, 0.26]`, `heft: "pocket"`, `height: "low"`, `verbs: ["pick_up", "throw"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "nothing"`, `health: 0`.
   - Where it stands: Set on the concrete top of the open show-kitchen pass (`x = -2.40, y = 0.97, z = -2.05`), directly between `CHEF_PASS_POS` (`-2.40, 0.00, -3.05`) and `KITCHEN_PASS_POS` (`-2.40, 0.00, -1.25`).
   - When used: `[E] Pick up` (`pocket` heft, `<= 3 kg` and `<= 0.35 m`) puts the steel dome in the player's hand to carry out to a table or throw (`throw` verb) with a loud metallic clatter (`materials/metal.json` `knock` sound) that turns heads across the dining hall.
   - Before You, After You: The `Terrace chef` places a fresh tray on the pass from the rear stainless line (`z = -4.34`), and a `Terrace waiter` picks it up (`pose: "carry"`) on a short interior loop out to the pergola tables.
3. **Reserve Wine Crate by the Walnut Rack** (`props/wine_crate`, `like: "crate"`)
   - Record: `made_of: "wood"`, `mass: 16.0`, `box: [0.46, 0.32, 0.34]`, `heft: "armful"`, `height: "low"`, `verbs: ["step_on", "push", "carry"]`, `shot: "shatter"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 36`.
   - Where it stands: On the limestone floor beside the east walnut wine-rack cabinet (`x = +5.15, y = 0.00, z = -2.60`), faced from `WINE_BAR_POS` (`+3.60, 0.00, -2.60`) and out of the main dining aisle.
   - When used: `[E] Carry` lets the player haul the `16 kg` case (`armful`) out the `HOST_DOOR` or `SERVICE_DOOR`; shooting it or dropping it off a ledge shatters the bottles inside (`shot: "shatter"`, glass break audio).
   - Before You, After You: Before evening service (`16:30–18:00`), a waiter stands at `WINE_BAR_POS` restocking the walnut bays from the crate; empty crates are stacked outside `SERVICE_DOOR` (`-4.40, -5.00`) under the `0.60 m` rear hood for morning collection.

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
Lines for `mods/base/talk/talk.json`:

```json
{ "id": "damhead_chef_1", "job": ["Terrace chef"], "hours": [10, 12], "text": "Prep only till noon. Unless you're hauling walleye or Orme's sourdough, keep this side of the pass clear." },
{ "id": "damhead_chef_2", "job": ["Terrace chef"], "hours": [18, 22], "mood": ["short"], "text": "Table four wants the plank trout 'less smoky'. It's wood-fired. Says so right on the menu, next to a price twice what it costs in town." },
{ "id": "damhead_chef_3", "job": ["Terrace chef"], "text": "Worked seven years downtown off the Circle before coming up to the lake. Cleaner air, exact same attorneys ordering steak medium-well." },
{ "id": "damhead_chef_4", "job": ["Terrace chef"], "hours": [21, 23], "text": "Hood fans shut off at ten-thirty sharp. Run a minute late and the condo board up the hill calls the county about kitchen smoke." },
{ "id": "damhead_waiter_1", "job": ["Terrace waiter"], "hours": [12, 17], "text": "Patio tables are open if you don't mind the breeze off the dam. Everybody from downtown asks for the rail, then asks for a fleece." },
{ "id": "damhead_waiter_2", "job": ["Terrace waiter"], "hours": [18, 23], "text": "Megacorp executives on the left, subdivision developers on the right. Keep them out of earshot and everybody tips twenty percent." },
{ "id": "damhead_waiter_3", "job": ["Terrace waiter"], "mood": ["warm"], "text": "Best view on the reservoir is right there by the glass rail. Free if you're strolling past, steep the second you pull out a chair." },
{ "id": "damhead_waiter_4", "job": ["Terrace waiter"], "weather": ["drizzle", "rain", "storm"], "text": "Pergola's open-slat, not a real roof. Told the architect back in twenty-two it rains sideways off this lake and he just drew skinnier beams." }
```

## Its sign
- Name over the door: `THE SPILLWAY` (smaller sub-line aligned right: `LAKEHOUSE GRILL & PATIO`).
- Colours: Fascia `#32373d` (dark standing-seam zinc matching `COLOURS["roof"]` along the `z = +5.00` pergola header beam at `y = 3.26 m`), lettering `#f7edd2` (warm backlit champagne matching `lamp`), trim `#292d30` (matte black steel); small discreet `Megacorp Properties` brass plaque by `HOST_DOOR` (`landlord: "megacorp_properties"`, private family/partnership operator).
- Lettering: Clean modern sans-serif cut-out letters with wide tracking mounted on the black-steel pergola fascia above `TERRACE_ENTRY` (`x = +4.40`), halo-lit from `12:00` to `23:00`.

## What a player will try
1. Drive a sports car straight through the `1.80 m` open balustrade entry (`TERRACE_ENTRY` at `x = +4.40, z = +5.00`) across the pergola deck: A narrow compact or motorcycle squeezes through the `1.80 m` gap (a wide Borg 220 clips the `0.18 m` solid stone parapet cheeks at `x = +3.50` and `+5.30`), ploughing through the `TERRACE_DINING_ZONE` tables and chairs—waking ~12 rigid bodies for three seconds within the 64-awake budget (`docs/objects.md` section 7) and sending diners vaulting or fleeing out onto the promenade.
2. Vault over the `0.94 m` show-kitchen pass (`z = -2.20`) into the chef's line during dinner service: The pass height (`0.94 m <= climb.vault 1.25 m`, depth `0.74 m <= 1.20 m`) offers a clean `vault` verb right into `CHEF_PASS_POS`; invading the line triggers `trespass` / aggressive space barks from the chef, who goes after the player if `temper >= 0.6` while waiters back off toward `HOST_DOOR`.
3. Pick up the `6 kg` terrace chairs and throw every single one over the `1.02 m` front glass balustrade down toward the reservoir road: Each thrown chair arcs cleanly over the `1.02 m` rail (`trim` cap at `z = +4.86`), clatters down the `1.50 m` stone skirt slope, and puts nearby walkers into `back_off` or `flee`; once the player leaves beyond `300 m`, the block's displaced props sleep/mend cleanly so the terrace isn't bare forever.

Next: `staging/gemini/sheet_damhead_boathouse.md`.
