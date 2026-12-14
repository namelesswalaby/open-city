# Building Sheet: `mill_cafe`

*By Gemini, 2026-12-14, from `staging/gemini/PACK.md` item 9.*

## Chosen
- **Block & trade keys**: `mill_cafe` stands in `mods/base/blocks/mill_falls.tscn` as building `"id": "cafe"` (`pos [67, 0.0, -20.75]`, `yaw: 90`, facing Main Street and the Village Green). Used `base:mill_falls` as the `at` key with `only_near: true` so Tolvermill residents staff their own shift cafe. Added a trade `"cafe"` in `mods/base/hours/shops.json` (`open: [5, 22]`, `sign: "#ffe09a"`) spanning all three Wendwater Laboratories works bus departures (`05:40`, `13:40`, `21:40`) while shutting overnight after the late bus clears.
- **Jobs**: Split into `"Cafe griddle cook"` (`[4, 14]`, firing the rear flat-top before the `05:40` bus and holding through midday) and `"Shift cafe counter hand"` (`[13, 22]`, running the afternoon turnaround, the `13:40` and `21:40` works rushes, and closing down).
- **No baked loose duplicates**: `art/mill_cafe.py` bakes the service counter (`x: -3.30..+2.05, z: -1.60..-0.96`), twin coffee urns, pie case, rear griddle, two `-x` dining booths, and three `+x` window stools into `mill_cafe.glb`. Usable seats bind directly to the baked booth cushions and window stools via scene seat markers (`core/blocks/seat.gd`), while loose props sit in clear floor bays (`x: +2.05..+3.30` east delivery corridor and the front `CafeApron` outside `DOOR`).

## Why it is here
Converted in the mid-2000s from an old single-storey clapboard village hall when Wendwater Laboratories opened five kilometres east and started running three shift buses a day past Tolvermill Green. Run by an independent village family who own the timber shell outright, it makes its living in the ten-minute surges before the `05:40`, `13:40`, and `21:40` works buses—pouring scalding urn coffee and wrapping hot breakfast baps at half what the Wendwater canteen charges, then keeping retired mill hands and passing lorry drivers fed between shifts.

## Who works here
Rows for `mods/base/people/jobs.json` (paired with `"base:mill_falls": { "cafe": "cafe" }` in `mods/base/hours/shops.json`, trade `"cafe": { "open": [5, 22], "sign": "#ffe09a" }`):

```json
{ "name": "Cafe griddle cook", "at": ["base:mill_falls"], "share": 1, "hours": [4, 14], "only_near": true },
{ "name": "Shift cafe counter hand", "at": ["base:mill_falls"], "share": 1, "hours": [13, 22], "only_near": true }
```

## Who lives here
Nobody. `mill_cafe` is a single-storey `7.0 × 8.0 m` frame building (`GF = 3.00 m`, shallow gable ridge `4.35 m` with louvered attic vents only) with no residential floor (`homes.json`: omitted / `0`).

## Three things a player can use

1. **Red-Brown Dining Booths & Front Window Stools** (`core/blocks/seat.gd` scene markers on baked benches and stools)
   - Record: Scene seat markers (`m:<cx,cz>:booth1_s0..1`, `booth1_n0..1`, `booth2_s0..1`, `booth2_n0..1` at `y = 0.465 m` on the four `-x` booth benches at `z = 3.50, 2.06, 1.50, 0.06`, `x = -2.80, -2.05`, facing across tables at `z = 2.77` and `0.79`; plus `m:<cx,cz>:stool_0..2` at `y = 0.71 m` on the three `+x` window bar stools at `x = 1.48, 2.18, 2.88, z = 3.02` facing `+Z` out the big front window toward Main Street).
   - Where it stands: Along the west wall (`x: -3.30..-1.60`) beside the Bridge Road booth windows, and along the east front window bar (`x: +1.12..+3.24, z = 3.02`), leaving the central `2.72 m` walk-in aisle (`DOOR` at `0.0, +4.0` to `COUNTER_FRONT` at `0.0, -0.30`) wide open.
   - When used: Pressing `[E] Sit` puts the player in `stance: "sit"` looking across the booth table or straight out over Main Street and `works_shelter` through the big front glass; view turns freely, and getting up steps cleanly into the central aisle.
   - Before You, After You: Between `05:10–05:35`, `13:10–13:35`, and `21:10–21:35`, shift workers sit on the window stools watching Main Street so they can sprint across `CafeToGreen` the moment headlights hit the green; mid-morning retirees take Booth 1 for `40–120 s` out of the rain, standing up and clearing out if a fight or shot breaks out.
2. **Kitchen Supply Crate** (`props/crate`, `like: "crate"`)
   - Record: `made_of: "wood"`, `mass: 20.0`, `box: [0.56, 0.36, 0.40]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 90`.
   - Where it stands: Two crates set along the clear east service passage (`x = +2.75, y = 0.00, z = -2.60`) just inside `BACK_DOOR` (`+2.45, -4.00`, pinned open 180° flat against the exterior rear wall under its `0.45 m` rain hood), clear of the `1.25 m` passage between `C_X1` (`+2.05`) and the east wall (`+3.30`).
   - When used: `[E] Carry` hauls the crate at a walk (`armful`) out either the open rear service door or straight past the coffee urns to Main Street; dropping it in the doorway blocks a hurrying worker until they shove it aside, and shooting it splinters it (`health: 90`).
   - Before You, After You: At `04:30` and `13:15` the cook or counter hand walks the `+x` service passage to check the rear delivery crates and carry tins back behind the partition (`z = -2.35`); after the player leaves, the crate resets out of sight past `300 m`.
3. **Exterior Front Porch Bench** (`props/bench`, `like: "bench"`)
   - Record: `made_of: "wood"`, `mass: 36.0`, `box: [1.45, 0.45, 0.44]`, `heft: "armful"`, `height: "knee"`, `verbs: ["step_on", "push", "carry", "sit"]`, `shot: "break"`, `car: "shoves"`, `pushed: "slides"`, `burned: "burns"`, `health: 162`, `seats: {"height": 0.45, "each": 0.55, "back": "-z"}` (2 seats facing `+Z` toward Main Street).
   - Where it stands: Tucked against the weathered cream clapboards under the left front window (`x = -2.05, y = 0.00, z = +4.38`), dry beneath the front eaves overhang and clear of the `1.56 m` front entrance and porch canopy brackets (`x = ±0.98`).
   - When used: Offers `[E] Sit` for two people watching Main Street and the bridge turnoff, or `[E] Carry` to drag the bench out onto the street or wedge it under a window; a car skidding off Main Street across `CafeApron` sends it spinning and throws any sitter off.
   - Before You, After You: Smokers and late-shift riders sit here in dry weather for `20–90 s` while waiting for a mate to come out with two mugs; if rain starts, they stand and duck under the `0.88 m` metal porch canopy or inside `DOOR`.

## What people say
Lines in the form of `mods/base/talk/talk.json`:

```json
{ "id": "mill_cafe_cook_1", "job": ["Cafe griddle cook"], "hours": [4, 7], "text": "Five-forty bus pulls up in six minutes and the urn's barely stopped hissing. Take it hot or take it running." },
{ "id": "mill_cafe_cook_2", "job": ["Cafe griddle cook"], "text": "Half the night shift from Wendwater smell of clean-room bleach until they get bacon grease on their cuffs in here." },
{ "id": "mill_cafe_cook_3", "job": ["Cafe griddle cook"], "mood": ["short"], "text": "Don't lean through the pass. Griddle's been at full heat since four and my patience ran out at half five." },
{ "id": "mill_cafe_cook_4", "job": ["Cafe griddle cook"], "weather": ["rain", "storm"], "text": "When the creek rises over the mill stones you can hear the rumble right under the fryer. Makes the mugs walk across the steel." },
{ "id": "mill_cafe_hand_1", "job": ["Shift cafe counter hand"], "hours": [13, 15], "text": "One-forty turnaround clears the pastry case in twelve minutes flat. Leave it by the till if you're dashing for the shelter." },
{ "id": "mill_cafe_hand_2", "job": ["Shift cafe counter hand"], "text": "Wendwater's own canteen has a robot pouring lukewarm tea for twice what we charge. Funny how the badges still end up on our stools." },
{ "id": "mill_cafe_hand_3", "job": ["Shift cafe counter hand"], "mood": ["warm"], "text": "Take a window stool if you're waiting on somebody—you can see clear past the green all the way to the bridge." },
{ "id": "mill_cafe_hand_4", "job": ["Shift cafe counter hand"], "hours": [20, 22], "text": "Last urn goes off after the nine-forty coach pulls away. After that it's just the laundromat buzzing up the street." }
```

## Its sign
- Name over the door: `GREEN SIDE CAFE` (painted onto the existing `3.40 × 0.30 m` blank board at `(0.0, 2.95, +4.035)` above the metal porch canopy; optional faint ghost lettering `VILLAGE READING ROOM` high on the cream gable clapboards).
- Colours: Board `#314b3d` (matching `mill_cafe.py` `"sign"` and the `mill_town` family deep green), frame trim `#486b58` (muted green), lettering `#efe2be` (warm cream), thin rule line `#d4b05a` (ochre-gold). Private freehold (`landlord: "private"`, no Megacorp plaque).
- Lettering: Clean hand-painted sans-serif capitals with a slight 2000s signwriter weight, lit warmly in `#ffe09a` from `05:00` to `22:00` and shut behind the grey shutter (`#5a5d60`) overnight.

## What a player will try
1. Ride a motorbike or dirt bike straight in the `1.56 × 2.35 m` front door, thread the `1.25 m` open east corridor beside the counter (`x: +2.05..+3.30`), and shoot straight out the pinned-open `1.05 × 2.25 m` rear service door (`BACK_DOOR` at `+2.45, -4.00`): Both doors are open at flush `y = 0.00 m` with an unbroken lane down the east side, so a narrow bike actually makes the run—clipping any stacked supply crates on the way out, sending seated customers off the stools in panic (`car_close` / `flee`), and leaving the cook yelling behind the pass.
2. Vault over the `0.98 m` service counter (`C_Z = -1.28`) or duck through the `2.20 × 1.03 m` framed kitchen pass (`PASS` at `y = 1.02..2.05`) to barricade behind the rear cooking line during a police chase: The counter top (`1.03 m`) is `waist` height (`<= 1.25 m` `climb.vault`), so a player vaults cleanly into the service bay and can exit out `BACK_DOOR` behind the village before officers round the building, while shattering the glass pie case (`glass` material, `shatter`) if shots follow them inside.
3. Park a stolen works bus or lorry nose-first against `CafeApron` just before `13:40` to block shift workers rushing out `DOOR` toward `works_shelter`: Because the porch canopy projects only `0.86 m` at `2.48 m` clearance, a tall lorry cab scrapes the trim while a saloon wedges tight across the apron; trapped NPCs either route around the bumper onto `CafeToGreen` or give up their errand (`give_up: 60`) and turn short-tempered (`bumped` / `car_close` barks) rather than freezing forever in the doorway.

Next: `staging/gemini/sheet_mill_laundromat.md`.
