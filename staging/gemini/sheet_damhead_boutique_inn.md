# Building Sheet: `damhead_boutique_inn`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 2. Saved as Gemini gave it. **Checked by Claude:** it stands in block `base:damhead_promenade` (`mods/base/blocks/damhead_promenade.tscn`), not `base:damhead_terrace`; read every `at` below as `base:damhead_promenade`.*

## Chosen
- **Block & trade keys**: Chosen block id `base:damhead_terrace` (from `damhead_terrace.tscn`) and added trade `"inn"` in `mods/base/hours/shops.json` (`open: [7, 23]`, `sign: "#f6ecd2"`) so the portico lobby and fireside lounge bar welcome morning arrivals and evening drinkers, while shuttering from `23:00` to `07:00` instead of staying open 24/7 like a motorway petrol station.
- **No permanent residents (`homes.json`: `0`)**: Upper dormer rooms (`y = 3.20..5.75 m`) are closed hotel guestrooms for weekenders from Port Accord, not census flats; residents of Damhead work here and walk home uphill or to the duplexes after shift.
- **Unbaked lounge seating**: Used the two exact unbaked reserve coordinates built into `art/damhead_boutique_inn.py` (`FIRESIDE_SEAT_A_POS` at `+3.60, 0.00, +2.60` and `FIRESIDE_SEAT_B_POS` at `+5.20, 0.00, +2.60`) for real usable armchairs under `docs/objects.md`.

## Why it is here
Put up in dressed upland stone when electric cars and motor-tourists outgrew the white-board Promenade boarding houses, the inn was refurbished in 2024 by a syndicate of Statehouse Quarter solicitors who wanted a discreet weekend bolt-hole forty minutes outside the Collar. Senior Megacorp managers, city lawyers, and couples celebrating an anniversary pay three hundred a night for dormer rooms overlooking Damhead Water and a fireside bar with zero public Safe Grid cameras inside. Local Damhead residents keep its reception desk and bar running, taking city tips while listening to guests brag about escaping the AC.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:damhead_terrace": { "damhead_boutique_inn": "inn" }` in `mods/base/hours/shops.json`, open `[7, 23]`):

```json
{ "name": "Inn receptionist", "at": ["base:damhead_terrace"], "share": 1, "hours": [7, 16], "only_near": true },
{ "name": "Inn barman", "at": ["base:damhead_terrace"], "share": 1, "hours": [15, 23], "only_near": true }
```

## Who lives here
Nobody permanently (`homes.json`: omitted / `0`). The upper storey (`y = 3.20..5.75 m`, three slate dormers) is sealed short-stay guest accommodation; staff live in Damhead's uphill stone rows or duplexes.

## Three things a player can use

1. **Fireside Leather Armchairs** (`props/hotel_armchair`, `like: "sofa"`)
   - Record: `made_of: "soft"`, `mass: 28.0`, `box: [0.86, 0.88, 0.82]`, `heft: "armful"`, `height: "waist"`, `verbs: ["vault", "climb", "push", "carry", "sit"]`, `seats: [{"pos": [0.0, 0.42, 0.0], "yaw": 3.1416}]` (1 seat facing `+Z` toward the south lounge bay windows).
   - Where it stands: Two armchairs placed on the honed limestone floor at `FIRESIDE_SEAT_A_POS` (`+3.60, 0.00, +2.60`) and `FIRESIDE_SEAT_B_POS` (`+5.20, 0.00, +2.60`) in the east lounge bar, `1.60 m` apart.
   - When used: Offers `[E] Sit` when upright and empty, freezing the chair while occupied (`core/seats.gd`); when empty, `[E] Carry` (`armful`, `28 kg`) lets a player haul or shove it across the lobby.
   - Before You, After You: In the late afternoon and evening (`17:00–22:30`), off-duty penthouse residents and visitors sit here in pairs (`together` errand) facing the lounge window; when `23:00` closing comes, they stand and walk out under the front portico (`0.00, +5.00`).
2. **Guest Weekend Valise on the Bell-Rack** (`props/weekend_case`)
   - Record: `made_of: "soft"`, `mass: 7.5`, `box: [0.58, 0.38, 0.26]`, `heft: "light"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "throw"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "kicked"`, `burned: "burns"`, `health: 30`.
   - Where it stands: Resting on the west-wall walnut luggage plinth (`x = -6.15, y = 0.49, z = +2.85`) under the brass bell-rail, immediately in front of `LUGGAGE_DROP_POS` (`-4.90, 0.00, +2.85`).
   - When used: `[E] Carry` picks up the `7.5 kg` leather case (`light`: full walk speed, throwable). Walking out `DOOR` (`0.00, +5.00`) or `REAR_DOOR` (`-1.20, -5.00`) with it in sight of the receptionist counts as a witnessed petty theft bark/reaction; throwing it at a window shatters `glass_pane` props at `>= 3 m/s`.
   - Before You, After You: Arriving walkers on the `"Checks in"` errand pause at `RECEPTION_GUEST_POS` (`-2.90, 0.00, +1.05`) for `12 s`, step over to `LUGGAGE_DROP_POS` to set or collect a bag, and head out toward the reservoir path.
3. **Reception Desk Brass Service Bell** (`street/desk_bell` / scene marker `use`)
   - Record: `made_of: "metal"`, `mass: 0.9`, `heft: "anchored"` (bolted to the walnut reception top), `height: "waist"` (at `y = 1.06 m`), `verbs: ["ring"]` (offered via `offer_providers` at `1.6 m` reach).
   - Where it stands: On the east corner of the walnut reception desk (`x = -1.95, y = 1.05, z = +0.18`), faced from `RECEPTION_GUEST_POS` (`-2.90, 0.00, +1.05`).
   - When used: Pressing `[E] Ring bell` plays a crisp brass ping on all machines within `22 m` earshot and pulls the `Inn receptionist` (if wandering the lobby) back to `RECEPTION_CLERK_POS` (`-2.90, 0.00, -1.15`) to face the ringer.
   - Before You, After You: Impatient guests waiting at an empty desk tap it once before browsing the brass room-key board behind the counter; after the player walks away, the receptionist straightens the register and stays at the mark.

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
Lines for `mods/base/talk/talk.json`:

```json
{ "id": "damhead_inn_desk_1", "job": ["Inn receptionist"], "hours": [7, 12], "text": "Checkout's at eleven, breakfast loaves come down from Orme's at six, and no, you can't land a chopper on the lawn." },
{ "id": "damhead_inn_desk_2", "job": ["Inn receptionist"], "text": "Half our Friday bookings give fake names at the desk, then swipe a Megacorp corporate card anyway." },
{ "id": "damhead_inn_desk_3", "job": ["Inn receptionist"], "mood": ["warm"], "text": "All three dormer rooms look straight across the lake. Quietest sleep north of the highway, long as the wind stays off the spillway." },
{ "id": "damhead_inn_desk_4", "job": ["Inn receptionist"], "mood": ["short"], "text": "Brass keys stay on the hook unless you've got a room. We tried keycards once and the downtown crowd panicked about access logs." },
{ "id": "damhead_inn_bar_1", "job": ["Inn barman"], "hours": [15, 19], "text": "Slow hour before dinner next door. Mostly attorneys staring at the fireplace pretending their phones don't get signal out here." },
{ "id": "damhead_inn_bar_2", "job": ["Inn barman"], "hours": [19, 23], "text": "Bourbon's twice what it costs at the tavern in Stanehollow, and nobody at this rail has ever asked the price." },
{ "id": "damhead_inn_bar_3", "job": ["Inn barman"], "mood": ["plain"], "text": "You can always spot somebody fresh out of downtown. They flinch when a door slams, then remember there's no Safe Grid dome over the mantle." },
{ "id": "damhead_inn_bar_4", "job": ["Inn barman"], "weather": ["rain", "storm"], "text": "Rain rolling off the reservoir keeps every guest in the lounge. I've been wiping down the same six rocks glasses since four." }
```

## Its sign
- Name over the door: `DAMHEAD LAKE INN` (sub-line in smaller capitals on the portico lintel beam: `LODGING & LOUNGE`).
- Colours: Board `#2f473e` (deep lakeside pine-green matching `COLOURS["trim"]` on the `2.96 × 0.20 m` portico beam at `y = 2.68 m, z = +5.475`), lettering `#c9a14a` (burnished brass-gold matching `tin_yellow`), warm lantern wash `#f6ecd2`; no Megacorp plaque (`landlord: "private"`).
- Lettering: Spaced pin-mounted brass Roman capitals across the walnut portico beam beneath the slate canopy, lit by the portico lantern (`0.00, 2.58, +5.48`) until `23:00`.

## What a player will try
1. Hammer `[E] Ring bell` twenty times in ten seconds right in the receptionist's face: After the third ring within `8 s`, the bell emits an `"insulted"` / nuisance event to the receptionist: a `mild` clerk barks `"It works the first time, thank you"` and refuses talk for `30 s`, while a `hothead` clerk (`temper >= 0.72`) walks round the west end of the desk (`x = -4.35`) and shoves the player back toward the portico.
2. Drag both `28 kg` fireside armchairs out through the `1.64 m` portico door into the road and sit in the middle of lakeside traffic: `core/seats.gd` lets the player sit as long as the armchair lands upright (`< 20°` tilt); oncoming cars brake and honk (`road_sense.json`), and any driver hitting the loose chair punts the chair down the slope and ragdolls the sitter with run-down push and damage.
3. Sprint in the front portico (`0.00, +5.00`) chased by police cruisers and bolt straight out the rear garden door (`-1.20, -5.00`): The `2.60 m+` central limestone corridor gives an unbroken straight sprint through the building while cruisers pile up against the `0.22 m` solid stone portico columns (`x = ±1.25, z = +5.82`), scattering lounge drinkers and sending officers on foot scrambling through the lobby behind you.

Next: `staging/gemini/sheet_damhead_fine_dining_terrace.md`.
