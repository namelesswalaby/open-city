# Building Sheet: `damhead_outlet`

*By Gemini, 2026-12-14, `staging/gemini/PACK.md` item 7. Saved as given (one stray character in "Why it is here" put right: "east turbine hall"). **Checked by Claude:** `base:reservoir_dam` and `base:reservoir_tower` are real blocks; that the outlet model stands in `reservoir_dam` was not checked.*

## Chosen
- **Honest geometry audit**: Reading `art/damhead_outlet.py` line by line shows a monumental `160 m` concrete dam crest (`y = 34.25 m`, `9 m` tar roadway, graded approach ramps to `x = ±88 m`, west maintenance truck turnpad `x = -88..-114 m`), an upstream gauge house (`x = -34, y = 36.5, z = -12`) with a recessed working platform (`x = -33, y = 32, z = -11`), a `32 m`-wide bell-mouth overflow shaft (`(0, 16..30.65, -70)`) fitted with an iron trash rack at `y = 25.2 m`, a downstream river outfall (`x = 20, z = 83..123`), and an east turbine hall (`x = 45, y = 6, z = 84`, `25 × 14 × 22 m`). **Both doors in the script are solid sealed iron plates** (`(-31, 35.57, -8.43)` on the gauge house and `(44, 4.3, 95.1)` `6 × 6 m` shutter on the turbine hall). Rather than pretending interiors exist inside sealed boxes, all jobs, errands, and usable objects stand on the real open crest roadway, west turnpad, gauge-house deck, and downstream turbine apron.
- **Block & job mapping**: Mapped to `base:reservoir_dam` (which `mods/base/people/jobs.json` already names for `"Water engineer"`, `[8, 16]`), keeping `"Water engineer"` with `only_near: true` and adding `"Dam watchman"` (`[16, 24]`) so the crest is patrolled through dusk and night.

## Why it is here
Built between 1908 and 1913 by six hundred men of the Port Accord Works Board after the nine-day High Water of 1906 drowned the Plat, this `160 m` battered concrete gravity dam holds back Damhead Water, regulates the east river branch, and feeds the east turbine hall at its foot. The city's municipal water board pays for its concrete inspections, trash-rack clearing, and telemetry in 2030 because if its gates or the Meet Pumps ever fail together, Lowside and the Plat go under again. Day-trippers walk and drive across the `34.25 m` crest road for the dizzy drop down the battered face, while engineers check the upstream gauge house and west turnpad.

## Who works here
Rows for `mods/base/people/jobs.json` (`base:reservoir_dam` is always open `[0, 24]` as a public crest road and utility installation, no shop shutter):

```json
{ "name": "Water engineer", "at": ["base:reservoir_dam", "base:reservoir_tower"], "share": 2, "hours": [8, 16], "only_near": true },
{ "name": "Dam watchman", "at": ["base:reservoir_dam"], "share": 1, "hours": [16, 24], "only_near": true }
```

## Who lives here
Nobody (`homes.json`: omitted / `0`). Civil engineering structure (`160 m` dam wall, sealed gauge house, sealed east turbine hall).

## Three things a player can use
1. **Crest Lookout Bench on the West Turnpad** (`street/bench`)
   - Record: `street/bench` (`made_of: "wood"`, `mass: 150.0`, `heft: "anchored"`, `loose_at: 9.0`, `height: "knee"`, `verbs: ["step_on", "sit"]`, `seats: {"height": 0.45, "each": 0.55, "back": "-z"}`) bolted on the west-bank turnaround apron (`x = -102.0, y = 34.04, z = -9.2`, facing `+Z` down the `34 m` valley drop, clear of the `-113.3` end wheel-stops).
   - Where it stands: On the wide asphalt west turnpad (`x: -88..-114, z: -11..+11`) overlooking both the battered downstream face and the bell-mouth overflow (`(0, 30.65, -70)`).
   - When used: `[E] Sit` gives a panoramic high seat `34 m` above the river valley; a car hitting the anchored bench at `>= 9.0 m/s` knocks it loose across the tarmac and hurls the sitter toward the coping.
   - Before You, After You: Walkers crossing the dam crest stop on the west turnpad to sit for `30–90 s` or lean at the upstream gap (`x = -27..-24, z = -5.0`) leading down to the gauge-house platform (`y = 32.0 m`).
2. **Maintenance Cones & Barrier Kit on the Gauge Apron** (`props/cone` & `props/toolbox`)
   - Record: Three `props/cone` (`made_of: "plastic"`, `mass: 3.0`, `box: [0.38, 0.72, 0.38]`, `heft: "light"`, `height: "waist"`, `verbs: ["push", "carry", "throw"]`, `pushed: "kicked"`) flanking one `props/steel_toolbox` (`made_of: "metal"`, `mass: 9.5`, `box: [0.52, 0.26, 0.26]`, `heft: "light"`, `height: "low"`, `verbs: ["step_over", "push", "carry", "throw"]`).
   - Where it stands: Just inside the upstream parapet gap (`x = -25.5, y = 34.25, z = -4.6`, where the `-Z` coping intentionally breaks between `-27` and `-24` above the gauge house) and beside the iron gauge-house door (`-31.0, 34.35, -8.2`).
   - When used: Players can kick cones off the `34 m` dam crest or `[E] Carry` and `throw` the `9.5 kg` steel toolbox down into the bell-mouth overflow funnel (`(0, 30.65, -70)`) or onto the turbine hall roof (`y = 13.8 m` at `x = 45, z = 84`).
   - Before You, After You: The `Water engineer` walks from a parked utility pickup on the west turnpad (`x = -98, z = 0`) to the `-25.5` parapet gap, steps down to inspect the gauge-house glazing (`y = 38.0 m`) and checks the bell-mouth water level before walking the `160 m` crest stripe to the east bank.
3. **Turbine Hall Service Yard Oil Drums** (`props/barrel`)
   - Record: `made_of: "metal"`, `mass: 25.0`, `box: [0.58, 0.88, 0.58]`, `heft: "armful"`, `height: "waist"`, `verbs: ["vault", "climb", "push", "carry"]`, `shot: "shove"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 0`.
   - Where it stands: Three steel drums grouped outside the east turbine hall's `6 × 6 m` iron service shutter (`x = +48.5, y = 1.30, z = +96.4`, under the amber safety beam at `y = 7.65 m`), clear of the downstream river outflow channel (`x = 10..30`).
   - When used: `[E] Carry` (`armful`, `25 kg`) lets a player haul drums to the river apron (`x = 27, z = 85`) and roll them into the tailrace current, or `climb` onto them against the `14 m`-high turbine hall clerestory wall.
   - Before You, After You: At `15:30`, the outgoing `Water engineer` checks the turbine shutter seal at `(44, 4.3, 95.1)` before driving back up the valley service track; at `16:15`, the `Dam watchman` begins his crest walk above.

## What people say
*(Rewritten in American Midwest voice per `PACK.md`.)*
```json
{ "id": "damhead_eng_1", "job": ["Water engineer"], "hours": [8, 16], "text": "Hundred-ten feet of nineteen-thirteen concrete and it still leaks less than the new interstate overpasses down by the Collar." },
{ "id": "damhead_eng_2", "job": ["Water engineer"], "text": "See that iron trash rack down inside the glory hole? Put it in after three college kids tried floating an inner tube down the spillway in oh-nine." },
{ "id": "damhead_eng_3", "job": ["Water engineer"], "mood": ["short"], "text": "Keep your truck between the yellow lines across the dam. Thirty feet isn't wide when two lake tourists stop to snap pictures of a heron." },
{ "id": "damhead_eng_4", "job": ["Water engineer"], "weather": ["rain", "storm"], "text": "Half an inch of rain up in the county puts the lake right over the spillway lip. Sounds like a freight train swallowing the sky." },
{ "id": "damhead_watch_1", "job": ["Dam watchman"], "hours": [16, 21], "text": "Sunset brings every bad driver in the metro up here to pull a three-point turn on the west pad without checking their mirrors." },
{ "id": "damhead_watch_2", "job": ["Dam watchman"], "hours": [21, 24], "text": "No Safe Grid domes out on the dam crest, just my flashlight and two pressure gauges in the control shack. Quietest shift in the county." },
{ "id": "damhead_watch_3", "job": ["Dam watchman"], "mood": ["warm"], "text": "Look straight down past the east buttresses—powerhouse is humming away, running half of Upper Street off river drop alone." },
{ "id": "damhead_watch_4", "job": ["Dam watchman"], "weather": ["fog"], "text": "Fog settles right over the spillway some nights. You walk two hundred feet across the asphalt and can't see lake or valley on either side." }
```

## Its sign
- Name: `COUNTY WATER AUTHORITY · DAMHEAD DAM 1913` (cast iron municipal plaque on the gauge house face at `x = -31.0, y = 37.1, z = -8.34`, paired with `POWERHOUSE No. 1 · KEEP CLEAR` above the `6 × 6 m` shutter beam at `x = +44.0, y = 7.65, z = +95.66`).
- Colours: Plaque `#34474b` (painted Works iron matching `iron`), raised lettering `#ece2bf` (pale road-marking cream matching `marking`), hazard header `#e49e32` (`safety` amber); municipal ownership (`landlord: "city_works"`, no commercial brand).
- Lettering: Heavy civic block capitals cast in relief on the 1913 gauge house, paired with black stencilled industrial sans on the `safety` amber shutter beam below.

## What a player will try
1. Swim or jump a jet-ski/boat over the `16 m`-radius bell-mouth overflow lip (`(0, 30.65, -70)`) expecting to fall through the map: The player drops `5.4 m` down the wet concrete funnel onto the recessed `7.2 m`-radius iron trash rack (`y = 25.2 m`, solid `con` disc + `13` iron bars built specifically in `damhead_outlet.py` to keep a swimmer out of the shaft), taking fall/impact bruises while stranded in the roaring bowl until they climb the stepped `12`-ribbed funnel slope or drown/respawn.
2. Drive a truck at top speed across the `160 m` crest (`y = 34.25 m`) and swerve through the single `3.0 m` upstream parapet gap (`x = -27..-24, z = -5.0`): Everywhere else along `z = ±5.0` has a `1.16 m`-high solid concrete coping (`cap`, `heft: "static"`), which stops cars cold; hitting the `3 m` gauge-house service gap launches a narrow car onto the `(-34, 39, -12)` gauge-house roof or straight into Damhead Water.
3. Launch a motorcycle off the west turnpad bank (`x = -114, y = 34.0 m`) down the `34 m` battered concrete dam face (`z = -6..-92`): The `solid=True` battered concrete extrusion (`34.15 m` down to `1.0 m` over `86 m` of `+Z` run, roughly a `21°` slope ribbed every `16 m` by `1.36 m`-wide buttress piers) turns the downstream face into a terrifying high-speed concrete chute straight toward the river outfall apron (`x = 20, z = 83`).

Next: `staging/gemini/sheet_damhead_homes.md`.
