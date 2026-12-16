# Building Sheet: `damhead_realty_office`

*By Gemini, 2026-12-14, `staging/gemini/PACK.md` item 6. Saved as given. **Checked by Claude:** the office stands in block `base:damhead_promenade` (`mods/base/blocks/damhead_promenade.tscn`), not `base:damhead_upper`; read every `at` below as `base:damhead_promenade`.*

## Chosen
- **Company & landlord**: Made this an independent high-commission hillside brokerage (`operator`: family/partnership `"Vane & Kettle Lake Estates"`, `landlord: "megacorp_properties"`), rather than a navy-and-gold Megacorp chain branch, because Damhead buyers pay extra for heritage ashlar stone while Megacorp Properties quietly collects the ground rent and feeds it repossessed lakeside plots.
- **Block & trade keys**: Placed on `base:damhead_upper` under `shops.json` trade `"shop"` (existing `"shop"` `[8, 18]`, `sign: "#ffe6a0"`, so zero new `shops.json` trade code is needed here, with staff hours `[9, 18]` and `[8, 17]`).
- **Unbaked chairs**: Filled the two unbaked seat positions defined in `art/damhead_realty_office.py` (`AGENT_DESK_POS` at `-2.45, 0.00, -3.15` and `CLIENT_SEAT_A_POS` at `-2.45, 0.00, -1.20`) with usable walnut chairs.

## Why it is here
Every holiday cabin from the 1908 builders' camp and every stone plot above the 1913 flood mark now sells for ten times what a local water engineer earns, so somebody had to put a skylight and a scale contour model of Damhead Water on Upper Street to broker them. Vane & Kettle takes four percent selling "camera-free lakeside sanctuaries" and off-plan villas to Port Accord lawyers, retired doctors, and shell trusts, while acting as local letting agent for Megacorp Properties' empty hillside lots. Nobody who grew up in Damhead goes inside except to argue over a boundary wall on the east plan chest.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:damhead_upper": { "damhead_realty_office": "shop" }` in `mods/base/hours/shops.json`, open `[8, 18]`):

```json
{ "name": "Estate agent", "at": ["base:damhead_upper"], "share": 1, "hours": [9, 18], "only_near": true },
{ "name": "Land surveyor", "at": ["base:damhead_upper"], "share": 1, "hours": [8, 17], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). Single-storey `8.0 × 8.0 m` ashlar showroom (`GF = 3.25 m`, parapet `3.85 m`, central skylight `4.45 m`).

## Three things a player can use
1. **Consultation & Agent Chairs** (`props/office_chair`, `like: "chair"`)
   - Record: `made_of: "wood"`, `mass: 7.0`, `box: [0.54, 0.86, 0.54]`, `heft: "light"`, `height: "waist"`, `verbs: ["push", "carry", "throw", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 31`, `seats: [{"pos": [0.0, 0.45, 0.0], "yaw": 0.0}]`.
   - Where it stands: One chair at `AGENT_DESK_POS` (`-2.45, 0.00, -3.15`, facing `+Z`) behind the walnut desk (`z = -2.28`), and one opposite at `CLIENT_SEAT_A_POS` (`-2.45, 0.00, -1.20`, facing `-Z`).
   - When used: `[E] Sit` lets the player sit in either the buyer's chair or the agent's own chair behind the desk; `[E] Carry` / `throw` (`light`, `7 kg`) lets the player hurl it across the showroom.
   - Before You, After You: The `Estate agent` sits at `AGENT_DESK_POS` between walk-ins, standing up to meet visitors who stop at `MODEL_TABLE_POS` (`-0.35, 0.00, +2.35`); prospective buyers on the `"Looks in a shop"` errand sit at `CLIENT_SEAT_A_POS` for `20–45 s`.
2. **Rolled Survey Tube on the Plan Chest** (`props/plan_tube`)
   - Record: `made_of: "plastic"`, `mass: 1.1`, `box: [0.12, 0.12, 0.85]` (or `0.34 m` compact survey folio so `pocket` rule `longest side <= 0.35 m` holds cleanly: `props/survey_folio`, `box: [0.34, 0.06, 0.26]`, `mass: 1.2`, `heft: "pocket"`), `height: "low"`, `verbs: ["pick_up", "throw"]`, `shot: "break"`, `pushed: "kicked"`, `burned: "burns"`, `health: 4`.
   - Where it stands: Lying atop the east-wall walnut flat-file plan chest (`x = +3.26, y = 0.94, z = +0.15`), faced from `PLAN_CHEST_POS` (`+2.20, 0.00, 0.00`).
   - When used: `[E] Pick up` puts the bound plot folio in the player's hand; stealing it in view of the `Land surveyor` draws an angry bark (`"Those are flood-line deeds!"`), and throwing it smacks props or glass.
   - Before You, After You: The `Land surveyor` stands at `PLAN_CHEST_POS` (`+2.20, 0.00, 0.00`) checking the `1908 Flood Rule` contour lines against the central reservoir table (`MODEL_TABLE_POS`), then walks out `DOOR` (`+2.10, +4.00`) toward the dam road.
3. **Architectural Reservoir Contour-Model Table** (`core/blocks/use` + `climb` surface)
   - Record: Baked `1.50 × 0.92 × 1.10 m` table (`x = -0.35, y = 0.00..0.96, z = +1.10`), `height: "waist"` (`0.96 m <= climb.vault 1.25 m`), offering `climb` onto its miniature blue reservoir / green hillside top plus `[E] Inspect model` from `MODEL_TABLE_POS` (`-0.35, 0.00, +2.35`).
   - Where it stands: Dead-centre under the `3.10 × 3.10 m` glass skylight lantern (`> 1.65 m` clear loop all round).
   - When used: `[E] Inspect model` frames a clean close-up look at Damhead Water's contour steps (showing Upper Street, the Promenade, the bell-mouth shaft, and drowned Lower Street's line) and prompts the `Estate agent` within `4 m` to pitch a listing bark.
   - Before You, After You: Coupled walkers (`together`) on Upper Street step inside `DOOR` (`+2.10, +4.00`), stand at `MODEL_TABLE_POS` (`-0.35, 0.00, +2.35`) pointing at the miniature lake for `15–30 s`, and head back out toward the bakery or terrace.

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
```json
{ "id": "damhead_agent_1", "job": ["Estate agent"], "hours": [9, 18], "text": "Everything above the nineteen-oh-eight flood mark is deeded private land. Below it belongs to the bass and the Water Authority." },
{ "id": "damhead_agent_2", "job": ["Estate agent"], "mood": ["warm"], "text": "Shopping for a lake house? Forty minutes north of downtown, zero street cameras on the private cul-de-sacs, gigabit fiber to the porch." },
{ "id": "damhead_agent_3", "job": ["Estate agent"], "text": "The old dam-crew shacks went for scrap lumber in nineteen-thirteen. Last month I closed on Cabin Seven for ten times what a house costs in town." },
{ "id": "damhead_agent_4", "job": ["Estate agent"], "mood": ["short"], "text": "If you have to ask why the window listings don't show prices, you might try the ranch houses down in Lowside." },
{ "id": "damhead_surveyor_1", "job": ["Land surveyor"], "hours": [8, 17], "text": "Every out-of-town buyer wants a boat deck six feet closer to the water, and every Tuesday I pull out the Flood Rule of nineteen-oh-eight." },
{ "id": "damhead_surveyor_2", "job": ["Land surveyor"], "text": "Half the old plat maps on Upper Street still measure from the drowned mill smokestack. Gets tricky when your survey marker's forty feet underwater." },
{ "id": "damhead_surveyor_3", "job": ["Land surveyor"], "mood": ["plain"], "text": "Megacorp Properties is sitting on three wooded lots behind the church. Won't build, won't sell—just waiting for the county to widen the road." },
{ "id": "damhead_surveyor_4", "job": ["Land surveyor"], "weather": ["rain", "storm"], "text": "Best kind of weather to walk a hillside lot, honestly. You see right away whose downspout drains straight across whose driveway." }
```

## Its sign
- Name over the door: `VANE & KETTLE REALTY` (smaller bronze sub-line: `LAKEFRONT HOMES & LAND SURVEY`).
- Colours: Fascia `#2c3436` (dark architectural bronze matching `COLOURS["trim"]` along the `3.34 × 0.12 m` showcase bay header at `x = -1.40, y = 2.48, z = +4.24` and repeated on the `1.96 m` front door hood at `x = +2.10`), lettering `#c8a14c` (satin brass matching `tin_yellow`), backlit card glow `#f7edd4`; `Megacorp Properties` plaque on the east stone pier (`landlord: "megacorp_properties"`).
- Lettering: Crisp engraved brass Roman capitals flush-set into the dark bronze showcase cornice, lit alongside the three window frames from `08:00` to `18:00`.

## What a player will try
1. Climb up onto the `0.96 m` central reservoir contour-model table (`-0.35, +1.10`) and stomp across the miniature town: Because `0.96 m` is `waist` height (`<= 1.25 m`) and `1.10 m` deep, `climb` steps the player right onto the miniature lake under the skylight; standing on the model triggers an immediate `insulted` / trespass bark from the `Estate agent` (`"Get off the contour model!"`), who shoves or calls the police if the player refuses to step down.
2. Sit in the agent's own chair (`AGENT_DESK_POS` at `-2.45, 0.00, -3.15`) while the agent is standing at the model table: When the agent walks back to sit, `core/seats.gd` finds the seat taken by a player (unlike players unseating NPCs, NPCs never unseat a player), so the agent stops `1.2 m` away and delivers a dry `short` bark (`"Make yourself at home, then. Four percent commission if you answer the phone."`).
3. Jump onto the `3.85 m` flat roof from an uphill wall or helicopter and shoot down through the `3.10 × 3.10 m` central glass skylight (`y = 3.83..4.25 m`): Bullets shatter/punch through the lantern glass (`y = GF + 0.58`) straight into the showroom below, sending the agent and surveyor bolting out `DOOR` (`+2.10, +4.00`) and `REAR_DOOR` (`+2.10, -4.00`) down the straight `2.40 m` east corridor.

Next: `staging/gemini/sheet_damhead_outlet.md`.
