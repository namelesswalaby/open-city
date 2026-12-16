# Building Sheet: Damhead Homes (`damhead_penthouse_flats`, `damhead_hillside_duplex`, `damhead_terraced_villa`, `damhead_glass_courtyard_home`)

*By Gemini, 2026-12-14, `staging/gemini/PACK.md` item 8. Saved as given (two typos put right). **Checked by Claude:** all four homes stand in one block, `base:damhead_terrace` (`mods/base/blocks/damhead_terrace.tscn`). The four separate keys below (`base:damhead_penthouse`, `_duplex`, `_villa`, `_courtyard`) do not exist: the homes row is `"base:damhead_terrace": 21`, and the concierge's `at` is `base:damhead_terrace`. The household names are invented people of the town, not real ones.*

## Chosen
- **Block & census keys (`homes.json`)**: Grouped under their hillside residential scene blocks (`base:damhead_penthouse`, `base:damhead_duplex`, `base:damhead_villa`, `base:damhead_courtyard`—or, if placed inside one combined residential scene `base:damhead_homes`, summing to `21` residents). Written below per block kind so `core/people.gd` assigns exact household sizes (`household: [1, 4]`): `12` residents across the middle flats and crown penthouse of `damhead_penthouse_flats`, `5` across the two independent party-wall units of `damhead_hillside_duplex`, `2` in `damhead_terraced_villa`, and `2` in `damhead_glass_courtyard_home`.
- **One residential job**: `damhead_penthouse_flats` has a walkable public/resident lobby (`DOOR` `0.00, +5.00` to `REAR_DOOR` `0.00, -5.00`) with a dedicated `CONCIERGE_STAFF_POS` (`-3.40, 0.00, -1.05`) behind a `2.42 m` dark stone desk; gave it `"Lobby concierge"` (`[8, 20]`, `only_near: true`) so the desk isn't an empty shell. The other three buildings are private homes with no staff.
- **Home doors**: Under `docs/objects.md` (`core/home.gd` / `door_box.gd`), private home doors can be locked at night or claimed, while the penthouse lobby stays walkable `[8, 20]` and locks its outer doors overnight (`[20, 8]`).

## Why they are here
When remote work, automated courts, and dense street surveillance made the Circle feel claustrophobic to Port Accord's upper tier, developers bought every dry hillside plot above Damhead's 1908 flood line that wasn't listed on Upper Street. Between 2018 and 2026 they put up four grades of reservoir-view housing on `1.50 m` stone skirts: a lime-rendered twin duplex for local professionals who still work in the town, a terraced stone-and-cedar home, a modernist U-shaped glass courtyard home, and a three-storey zinc-crowned condo block with a concierge to sign for city deliveries. Together they explain who pays twice what it costs in town for a bread basket at `damhead_fine_dining_terrace` and a day pass at `damhead_spa`—and why Damhead's old families complain their kids can no longer afford a house near the water.

## Who works here
```json
{ "name": "Lobby concierge", "at": ["base:damhead_penthouse"], "share": 1, "hours": [8, 20], "only_near": true }
```

## Who lives here
Rows for `mods/base/people/homes.json`:

```json
"base:damhead_penthouse": 12,
"base:damhead_duplex": 5,
"base:damhead_villa": 2,
"base:damhead_courtyard": 2
```

### Who lives in each, what they do all day, and how the four households know each other
1. **`damhead_penthouse_flats`** ("The Crown", 12 residents in 4–5 flats)
   - Who: Coralie & Gareth Greave in the top glazed penthouse (`y = 6.30..9.15 m`)—he is a `"Megacorp manager"` commuting down Lake Road (`[8, 18]`), she is `"Retired"` (`[10, 16]`) from the Statehouse civil service; below them on the cantilevered balcony floor (`y = 3.30..6.30 m`) live a `"Solicitor"` (`[9, 18]`), an `"Accountant"` (`[9, 17]`), and two `"Retired"` couples from The Rise who downsized for the lift.
   - All day: At `07:45` the commuters come out `REAR_DOOR` (`0.00, -5.00`) to their cars while the concierge unlocks `DOOR` (`0.00, +5.00`); mid-morning the retirees check `MAILBOX_POS` (`-4.90, 0.00, +2.30`), walk to `damhead_bakery` before `13:00`, sit on the `damhead_spa` loungers in the afternoon, and eat on the `damhead_fine_dining_terrace` pergola after `18:30`.
2. **`damhead_hillside_duplex`** (West Unit A & East Unit B, 5 residents across 2 households)
   - Who: West Unit A (`DOOR_A_FRONT` `-3.00, +4.50`) houses Edie & Tom Hollin and their adult son: Tom is Damhead's senior `"Water engineer"` (`[8, 16]` at `damhead_outlet`), Edie works `"Spa receptionist"` (`[8, 16]` at `damhead_spa`), and their son works `"Terrace waiter"` (`[12, 23]`). East Unit B (`DOOR_B_FRONT` `+3.00, +4.50`) houses Maren Kettle (`"Estate agent"` at `damhead_realty_office`, `[9, 18]`) and her partner (`"Land surveyor"`, `[8, 17]`).
   - All day: The Hollins leave `DOOR_A_REAR` (`-3.00, -4.50`) at `07:40` on foot; Maren and her partner leave `DOOR_B_REAR` (`+3.00, -4.50`) at `08:30` up to Upper Street. After `16:30`, both households sit out on either side of the `0.14 m` cedar privacy screen (`x = 0.00, z = +4.975`) on their shared `0.95 m` timber view deck (`z = +4.50..+5.45`), close enough to smell each other's tea through the party chimney (`x = 0.00, z = -1.40`).
3. **`damhead_terraced_villa`** (2 residents, 1 household)
   - Who: Dr. Julian Pask (`"Doctor"` at Port Accord hospital, `[8, 18]`, three long days and hill walks the rest) and Claire Pask (`"Keeps house"` / textile restorer, `[10, 13]` errands at Upper Street shops).
   - All day: Julian drives down via `REAR_DOOR` (`+3.20, -4.50`) early and rows a single scull from `damhead_boathouse` at `18:30` before sunset; Claire reads on the built-in hearth window seat (`x = -3.20, z = -0.05`) and takes coffee out through `LOGGIA_DOOR` (`-0.80, +3.00`) onto the covered front loggia (`z = +3.00..+4.50`).
4. **`damhead_glass_courtyard_home`** (2 residents, 1 household)
   - Who: Anselm Vane (semi-`"Retired"` commercial architect who drew both his own U-shaped zinc pavilion and `damhead_fine_dining_terrace`'s slatted pergola) and Sora Vane (`"Accountant"`, remote/city `[9, 17]`).
   - All day: Anselm potters between the east kitchen studio (`KITCHEN_BAR_POS` `+4.10, 0.00, +0.40`) and the open-sky central courtyard (`COURT_BENCH_POS` `-1.45, 0.00, +3.10`) pruning the mossy stone planter (`+1.10, +3.85`), walks up to `damhead_realty_office` at noon to stare critically at the contour model, and meets Julian Pask at the `damhead_boutique_inn` lounge bar at `19:00`.
5. **How the four households know each other** (`People.knows` & local friction)
   - Maren Kettle (Duplex B) sold Coralie & Gareth Greave their penthouse, sold the Pasks the terraced villa, and partnered with Anselm Vane's nephew at `Vane & Kettle` realty—so she greets every one of them by first name (`greeting` bark) while Tom Hollin (Duplex A) quietly resents her through their `0.28 m` stone party wall for pricing his son out of Upper Street.
   - Edie Hollin (Duplex A) checks Coralie Greave and Anselm Vane in at `damhead_spa` four mornings a week and knows everything the penthouse committee argues about before Gareth Greave gets home from Megacorp Tower.
   - Gareth Greave (Penthouse) keeps lodging complaints about evening wood-smoke from the Pasks' (`damhead_terraced_villa`) west stone chimney (`x = -4.95, y = 6.50`) drifting across his setback penthouse terrace, while Anselm Vane (`damhead_glass_courtyard_home`) refuses to speak to Gareth after Gareth installed frosted wind-film on the penthouse balcony glass Anselm's old firm detailed.

## Three things a player can use
1. **Penthouse Lobby Leather Sofa** (`props/sofa`)
   - Record: `made_of: "soft"`, `mass: 50.0`, `box: [1.85, 0.82, 0.84]`, `heft: "heavy"`, `height: "waist"`, `verbs: ["vault", "climb", "push", "sit"]`, `pushed: "slides"`, `burned: "burns"`, `seats: {"height": 0.42, "each": 0.58, "back": "+x"}` (3 seats facing `-X` across the polished limestone lobby toward the concierge desk).
   - Where it stands: At the unbaked reserve `LOBBY_LOUNGE_POS` (`+3.90, 0.00, +3.10`) in `damhead_penthouse_flats`, clear of the `3.40 m` central corridor (`DOOR` `0.00, +5.00` to `REAR_DOOR` `0.00, -5.00`) and twin steel lift doors (`x = +3.83, z = -1.05` and `+0.85`).
   - When used: `[E] Sit` seats up to three players in the warm glazed lobby; `heavy` (`50 kg`) means a player cannot carry it off by hand (without `"Strong hands"` on), only slide it slowly across the limestone.
   - Before You, After You: Residents waiting for a companion (`together`) sit here for `20–60 s` while the `Lobby concierge` watches from `CONCIERGE_STAFF_POS` (`-3.40, 0.00, -1.05`).
2. **Glass Courtyard Bench** (`props/courtyard_bench`, `like: "bench"`)
   - Record: `made_of: "wood"`, `mass: 38.0`, `box: [1.65, 0.45, 0.48]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "sit"]`, `shot: "break"`, `burned: "burns"`, `health: 171`, `seats: {"height": 0.45, "each": 0.55, "back": "-x"}` (3 seats facing `+X` across the open-sky courtyard toward the mossy planter and `EAST_COURT_DOOR`).
   - Where it stands: At `COURT_BENCH_POS` (`-1.45, 0.00, +3.10`) inside the U-shaped open-sky courtyard (`x: -2.40..+2.40, z: +0.60..+5.00`) of `damhead_glass_courtyard_home`.
   - When used: `[E] Sit` lets a player sit under the open sky framed by three walls of floor-to-ceiling glass and the front cedar pergola slats (`z = +4.65..+5.15`); in rain (`cover` open to sky), seated NPCs stand up immediately and step inside `COURT_DOOR` (`0.00, +0.60`, `2.40 × 2.40 m`).
   - Before You, After You: Anselm or Sora Vane sits here in clear afternoons before walking straight out the `4.80 m` open courtyard front (`z = +5.00`) toward the terrace.
3. **Villa Built-In Hearth Window Seat & Duplex View-Deck Chairs** (`core/blocks/seat.gd` + `props/chair`)
   - Record: Three fixed scene seats (`m:<cx,cz>:window_seat_0..2`, `y = 0.50 m`, facing `+Z`) on the baked fabric cushions (`x = -3.98, -3.20, -2.42, z = +0.04`) of `damhead_terraced_villa`, paired with two loose `6 kg` cedar deck chairs (`props/chair`, `heft: "light"`, `[E] Sit` / `Carry` / `Throw`) on `damhead_hillside_duplex`'s `0.95 m` front timber deck (`x = -1.40, z = +4.95` and `x = +1.40, z = +4.95`, separated by the `x = 0.00` privacy screen).
   - Where it stands: Inside `damhead_terraced_villa` beside the west hearth (`-4.82, -1.65`), and outdoors on `damhead_hillside_duplex`'s reservoir-facing deck (`z = +4.50..+5.45`).
   - When used: Players can sit on either side of the duplex's `0.14 m` timber privacy screen (within `2.8 m` earshot of each other, unable to see through the screen) or lounge inside the villa's living room after walking in `TERRACE_EXIT` (`+3.40, +4.50`) and `LOGGIA_DOOR` (`-0.80, +3.00`).
   - Before You, After You: Evening neighbours (`17:30–20:30`) sit on opposite sides of the duplex deck screen while the villa owner reads on the window seat next door.

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
```json
{ "id": "damhead_concierge_1", "job": ["Lobby concierge"], "hours": [8, 13], "text": "Packages go on the stone desk, guests sign the log, and no, the elevator doesn't go up to the penthouse without a key fob." },
{ "id": "damhead_concierge_2", "job": ["Lobby concierge"], "hours": [13, 20], "text": "Six delivery vans out from downtown already today. Folks move up to the reservoir for the quiet life and still order wine by courier twice a day." },
{ "id": "damhead_concierge_3", "job": ["Lobby concierge"], "mood": ["short"], "text": "Wipe your boots if you've been down by the boat club. Limestone shows every muddy print and Unit Three emails the HOA." },
{ "id": "damhead_concierge_4", "job": ["Lobby concierge"], "mood": ["warm"], "text": "Peaceful shift once the commuters head down the highway. Just me, the brass mailboxes, and forty feet of lake view." }
```

## Their signs
- `damhead_penthouse_flats`: `WATERMARK CONDOS` on the `3.40 × 0.14 m` dark-zinc entrance marquee (`0.00, 2.74, +5.475`); zinc `#30353a`, pinned brushed-steel sans capitals `#aeb6ba`, warm downlight `#f7eed6`.
- `damhead_hillside_duplex`: Carved limestone address tablets `101` (west pier, `x = -3.95, y = 1.65, z = -4.52`) and `103` (east pier, `x = +3.95, y = 1.65, z = -4.52`); stone `#bab3a5`, incised slate-green numerals `#2f393b`.
- `damhead_terraced_villa`: Small oiled-cedar address plaque `105 LAKEVIEW` beside `REAR_DOOR` (`x = +2.25, y = 1.60, z = -4.52`); slate `#3a4148`, cream serif letters `#f6ecd2`.
- `damhead_glass_courtyard_home`: Minimal bronze house-number plate `107` beside `REAR_DOOR` (`x = -0.95, y = 1.55, z = -5.02`); matte black-bronze `#2a2e31`, warm backlit slot `#f7edd6`.

## What a player will try
1. Walk straight in `REAR_DOOR` (`0.00, -5.00`) of `damhead_glass_courtyard_home`, sprint through the `2.40 × 2.40 m` open `COURT_DOOR` (`0.00, +0.60`), and drive a dirt bike through the house into the open-sky courtyard: Because `REAR_DOOR` (`1.50 m`), `COURT_DOOR` (`2.40 m`), and `COURT_FRONT` (`4.80 m` open at `z = +5.00`) align on `x = 0.00` with zero glass or step lips (`y = 0.000 m` flush), a dirt bike rides clean through the gallery and bursts out through the courtyard into the view—triggering `trespass` if an owner or neighbour has sight.
2. Hammer the closed twin lift call spot (`LIFT_CALL_POS` at `+2.65, 0.00, -0.10`) in `damhead_penthouse_flats` trying to ride up to the penthouse: The brushed-steel doors (`x = +3.83, z = -1.05` and `+0.85`) stay shut (`closed lift core`, no fake teleport), playing a polite chime and flashing a `"KEY FOB REQUIRED"` prompt while the `Lobby concierge` barks `"Residents only on the upper floors."`
3. Sneak into `damhead_hillside_duplex` Unit A via `DOOR_A_REAR` (`-3.00, -4.50`), walk out `DOOR_A_FRONT` (`-3.00, +4.50`) onto the `0.95 m` deck, hop round the `0.14 m` central privacy screen (`x = 0.00`), and walk straight back in through Unit B's `DOOR_B_FRONT` (`+3.00, +4.50`): The `0.92 m`-deep privacy screen runs nearly to the `0.95 m` deck edge (`3 cm` lip), forcing the player either to vault/edge past the `1.50 m` skirt drop at `z = +5.45` or cut round the rear street—rewarding careful footing while letting a burglar chain both halves of the duplex without touching the road.

Next: `staging/gemini/sheet_mill_cafe.md`.
