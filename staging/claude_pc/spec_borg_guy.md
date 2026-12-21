# Draft specification: the Borg Guy (the smaller pickup, after the 1999 Ford Ranger regular cab)

*Written by Claude, on the PC, 2026-12-20 22:06. Read-only groundwork: nothing in the game is changed. No Blender and no Godot were run. The project is in the repair hold, so this is intake material for when walaby queues the item (NOW.md, "## Waiting": "The smaller pickup becomes Borg's 'Borg Guy'"; his words, 2026-12-20 21:18 and the same evening: "1999 Ranger"). For Gemini to set the specification and its order, and for a second reader to check every figure below against its source.*

**What this item would be, in one line:** the generic Pickup (`mods/base/vehicles/pickup.json`, `art/pickup.py`) is renamed "Borg Guy", added to Borg's models in `mods/base/brands/borg.json`, and its body is reshaped to the proportions of a late-1990s compact regular-cab pickup (the 1999 Ford Ranger's published sizes), with Borg's own front, badges and lamps and nothing of Ford's.

---

## 1. The 1999 Ford Ranger regular cab: published figures

How these were read: each page was fetched on 2026-12-20 through a web-fetch tool that returns the page's text through a summarising reader. The quoted labels and values are as that tool returned them; **nobody has yet compared them with the page by eye**. That is the first job of the second reader. Edmunds and Autoblog pages refused the fetch (HTTP 403) and are **not checked**.

Sources:

- **[M] Ford's 1999 Ranger owner's manual**, "Capacities and specifications", as hosted on manualsdir: dimensions on p. 205 <https://www.manualsdir.com/manuals/103057/ford-1999-ranger.html?page=205>, engine data on p. 204 <https://www.manualsdir.com/manuals/103057/ford-1999-ranger.html?page=204>. The maker's own figures; the best source found. Row labels on the page: "Overall length", "Overall width", "Overall height 4x2/4x4", "Wheelbase", "Track - Front", "Track - Rear". The table has numbered callouts (1) to (5) but no footnote saying what length or height includes.
- **[C1] cars.com, "Reg Cab 112" WB XL"** (2WD) <https://www.cars.com/research/ford-ranger-1999/specs/106743/>
- **[C2] cars.com, "Reg Cab 112" WB XLT"** (2WD) <https://www.cars.com/research/ford-ranger-1999/specs/106749/>
- **[C3] cars.com, "Reg Cab 118" WB XLT"** (2WD) <https://www.cars.com/research/ford-ranger-1999/specs/106750>
- **[C4] cars.com, "Reg Cab 112" WB XL 4WD"** <https://www.cars.com/research/ford-ranger-1999/specs/106746/>
- **[C5] cars.com, "Reg Cab 118" WB XL 4WD"** <https://www.cars.com/research/ford-ranger-1999/specs/106747>
- **[K] Kelley Blue Book, 1999 Ford Ranger Regular Cab** <https://www.kbb.com/ford/ranger-regular-cab/1999/specs>. One set of figures for the whole Regular Cab page, which matches the long bed (117.5 in wheelbase, 2WD, manual, 2.5 L).

The regular cab came in two lengths: the short bed ("SWB", about a 6 ft box) and the long bed ("LWB", about a 7 ft box). Metric values in brackets are converted here (1 in = 25.4 mm, 1 lb = 0.4536 kg) where the source gave inches only.

### 1.1 Body

| Figure | Short bed (SWB) | Long bed (LWB) | Where sources disagree |
|---|---|---|---|
| Overall length | [M] 4,763 mm (187.5 in) | [M] 5,093 mm (200.5 in) | [C1][C2]: "Length, Overall w/o rear bumper: 188 in" (and [C1] key specs "188.7" length"); [C3] "201 in", [C5] "200 in" (both "w/o rear bumper"); [K]: "Overall Length \| 200.7 inches" |
| Wheelbase | [M] 2,831 mm (111.4 in) | [M] 2,983 mm (117.4 in) | cars.com rounds to "112 in" / "118 in"; [K]: "Wheel Base \| 117.5 inches" |
| Width | [M] 1,785 mm (70.3 in) | [M] 1,785 mm (70.3 in) | [C1][C2][C3]: "Width, Max w/o mirrors: 69 in"; [C4][C5]: "70 in"; [K]: "Width with mirrors \| 69.4 inches" (smaller than Ford's width without, so [K]'s label is doubtful) |
| Height, 2WD | [M] 1,575 mm (62.0 in) | [M] 1,586 mm (62.4 in) | [C1][C2][C3]: "Height, Overall: 65 in"; cars.com key specs "64.9" height" |
| Height, 4WD | [M] 1,655 mm (65.2 in) | [M] 1,655 mm (65.2 in) | [C4][C5]: "Height, Overall 68 in" ([C5]'s key specs say "64.9" height") |
| Track, front | [M] 1,486 mm (58.5 in) | [M] 1,486 mm (58.5 in) | not given by cars.com or KBB |
| Track, rear | [M] 1,455 mm (57.3 in) | [M] 1,455 mm (57.3 in) | not given by cars.com or KBB |
| Ground clearance | [C1][C2][C4]: "Ground Clearance, Rear: 7 in" [178 mm]; front "Not Available" | [C3][C5]: "Ground Clearance, Rear: 7 in"; [K]: "Minimum Ground Clearance \| 6.7 inches" [170 mm] | Ford's figure: **not found** |
| Turning circle | not found | [K]: "Turning Diameter \| 37.8 feet" [11.5 m] | |

### 1.2 Bed

| Figure | Short bed | Long bed | Disagreement |
|---|---|---|---|
| Length at the floor | [C1][C2][C4]: "Cargo Box Length @ Floor: 72 in" [1,829 mm] | [C3][C5]: "84 in" [2,134 mm] | [K] (117.5 in wheelbase): "Bed Length \| 8.00 feet", which disagrees with cars.com's 84 in for the same wheelbase; Autoblog's page titles (seen only in search results, not fetched) name a "5.75 ft. box" on 111.6 in and a "6.75 ft. box" on 117.5 in |
| Width at the top, rear | "Cargo Box Width @ Top, Rear: 52 in" [1,321 mm], all five cars.com pages | same | |
| Width between the wheel housings | "Cargo Box Width @ Wheelhousings: 40 in" [1,016 mm], all five | same | |
| Width at the floor | "Cargo Box Width @ Floor: N/A" | same | **not found** |
| Bed depth, floor height, tailgate size | **not found** | | |
| Volume | not found | [K]: "Truck Bed Volume \| 43 cu.ft." | |

### 1.3 Weight, wheels, engines

| Figure | Published | Source |
|---|---|---|
| Curb weight, SWB 2WD | "Curb Weight: 3,009 lbs" [1,365 kg] | [C1], [C2] |
| Curb weight, LWB 2WD | "Curb Weight: 3,065 lbs" [1,390 kg]; "Curb Weight \| 3121 lbs." [1,416 kg] | [C3]; [K] |
| Curb weight, SWB 4WD | "Curb Weight 3,396 lbs" [1,540 kg] | [C4] |
| Curb weight, LWB 4WD | "Curb Weight: 3,457 lbs" [1,568 kg] | [C5] |
| GVWR, payload (LWB 2WD) | "Gross Vehicle Weight Rating (GVWR) \| 5020 lbs."; "Payload Capacity \| 1660 lbs." | [K] |
| Tyres and wheels, XL 2WD | "P205/75R14SL" on "14 x 5.5 in" | [C1] |
| Tyres and wheels, XLT 2WD | "P225/70R15" on "15 x 7.0 in" (spare "P205/75R14" on "14 x 5.5 in") | [C2], [C3] |
| Tyres and wheels, 4WD | "P215/75R15SL" on "15 x 6.0 in" | [C4], [C5] |
| Tyre outside diameter | **not published** in these sources. Worked out here from the tyre codes, not published: 205/75R14 about 663 mm (radius 0.33 m); 225/70R15 about 696 mm (0.35 m); 215/75R15 about 704 mm (0.35 m) | arithmetic |
| Engines | 2.5 L I4 "119 @ 5000 rpm", "146 lb.-ft. @ 3000 rpm"; 3.0 L V6 "150 @ 5000 rpm", "185 lb.-ft. @ 3750 rpm"; 3.0 L FFV V6 "150 @ 5000 rpm (on E85)", "190 lb.-ft. @ 3750 rpm (on E85)"; 4.0 L V6 "160 @ 4200 rpm", "225 lb.-ft. @ 2750 rpm" | [M] p. 204 |
| Engines, cars.com | 2.5 L "119 @ 5000", "146 @ 3000"; 3.0 L V6 "SAE Net Horsepower @ RPM: 152 @ 4750", "SAE Net Torque @ RPM: 192 @ 3750" (disagrees with Ford's 150 and 185). Three cars.com pages contradict themselves: the key specs say "3.0-liter, V6" while the table says "Gas I4", "2.5L/153" | [C1] to [C5] |
| Firing order | I4 "1-3-4-2"; V6s "1-4-2-5-3-6" | [M] p. 204 |
| Gearboxes | cars.com lists "5-Speed M/T", "4-Speed A/T", "5-Speed A/T" without saying which goes with which engine; [M] p. 204's fluid table names the automatics "4R44E" and "5R55E" | [C1] to [C3], [M] |

---

## 2. Today's Pickup, in the same terms

Model coordinates in `art/pickup.py`: the front is at -Y (the game's +Z), Z is up, and the model's zero stands **6 cm above the road** because the wheels are 0.40 m radius and the game hangs every body 0.34 m below its axles (`art/pickup.py:9-11`). Heights "above the road" below add those 6 cm.

| Figure | Today's Pickup | Where |
|---|---|---|
| Body length, nose to tail | 4.90 m (`NOSE` -2.45, `TAIL` 2.45) | `art/pickup.py:75` |
| Overall length, over the bumpers and plates | 5.28 m (front bumper to -2.64, its plate to -2.651; rear bumper to 2.62, its plate to 2.631); the export records `size_m` [2.43, 5.282, 1.8] | `art/pickup.py:289-294`; `art/data/pickup.json` (generated) |
| Wheelbase | 3.10 m (`AXLE_F` -1.55, `AXLE_R` 1.55) | `art/pickup.py:80`; `"wheel_base": 3.1` at `mods/base/vehicles/pickup.json:27` |
| Overhangs | 0.90 m front and 0.90 m rear to the body; about 1.09 m and 1.08 m to the bumpers | `art/pickup.py:75, 80, 289-294` |
| Width | 1.84 m frame (`HALF` 0.92), 1.93 m over the body sides (`SKIN` 0.965), 1.98 m over the bumpers, 2.43 m over the mirrors | `art/pickup.py:77-78, 290, 262` |
| Height | roof top 1.76 above zero, so 1.82 m above the road | `art/pickup.py:72` |
| Track | 1.68 m (wheels at x ±0.84), front and rear the same | `art/pickup.py:286`; `"track": 1.68` at `pickup.json:28` |
| Ground clearance | the frame's underside at 0.30, so 0.36 m above the road | `art/pickup.py:72, 85` |
| Cab | windscreen foot to cab back 1.30 m (`SCREEN` -1.05 to `CAB` 0.25); roof 0.77 m long (`ROOF_F` -0.58 to `ROOF_R` 0.19); waist 1.10 | `art/pickup.py:72, 75-76` |
| Bonnet | 1.40 m long (nose to windscreen foot), nose top 1.01 rising to the waist 1.10: "a blunt nose" | `art/pickup.py:73, 75` |
| Bed | about 2.14 m inside (cab wall to tailgate), 1.64 m wide inside (`BED_HALF` 0.82), floor 0.78 (0.84 above the road), rail 1.14, so 0.36 m deep; the rear wheel wells sit wholly **under** the bed floor (top 0.77), so the bed has no wheel housings in it | `art/pickup.py:72, 79, 99, 105, 249-250`; docstring `art/pickup.py:12-13` |
| Wheels | radius 0.40 m (0.80 m across), 0.26 m wide, ten-sided | `art/pickup.py:80, 287`; `"wheel_radius": 0.4` at `pickup.json:26` |
| Mass | 1,500 kg, centre of mass 0.15 m up | `pickup.json:8-9` |
| Engine and its sound | `"engine_force": 3900`; `"sounds": "base:car"` (the sedan's recording, `mods/base/car_sounds/car.json`, `sounds/engine.wav`) at `"sound_pitch": 0.92`, `"horn_pitch": 0.94`; outside `"pitch": 0.86`, `"gain_db": 3.0` | `pickup.json:11, 29-30` |
| Collision | `"body": [1.9, 0.52, 4.9]`; `"cabin": [1.8, 0.95, 1.3]`, `"cabin_at": 0.4`; four `"solid"` boxes: the bonnet [1.9, 0.3, 1.4] at z 1.75, two bed sides [0.14, 0.36, 2.2] at x ±0.89, z -1.35, the tailgate [1.64, 0.36, 0.08] at z -2.41 | `pickup.json:17-25` |
| Driver | `driver_truck.glb`, seat point [0.4, 1.14, 0.2] (1.20 m above the road); the driver model's eyes are 0.42 above the seat point (`art/driver.py:54`), so about 1.62 m above the road | `pickup.json:37`; `art/pickup.py:94` |
| Name, colour, traffic | `"name": "Pickup"`, `"color": "#3d6b8f"`, `"traffic_share": 0.5` | `pickup.json:2, 6-7` |

---

## 3. Comparison, and what would change

Against the Ranger's **short-bed 2WD** (the plainest regular cab, and the one nearest today's two-door Pickup), Ford's figures from [M] unless marked:

| | Today's Pickup | 1999 Ranger SWB 2WD | Today ÷ Ranger |
|---|---|---|---|
| Overall length | 5.28 m (4.90 body) | 4.763 m | 1.11 |
| Wheelbase | 3.10 m | 2.831 m | 1.10 |
| Wheelbase ÷ length | 0.587 | 0.594 | about the same |
| Width (no mirrors) | 1.93 m body, 1.98 m bumpers | 1.785 m | 1.08 to 1.11 |
| Height | 1.82 m | 1.575 m | **1.16** |
| Length ÷ height | 2.9 | 3.0 | |
| Track | 1.68 m both | 1.486 m front, 1.455 m rear | 1.13 to 1.15 |
| Wheel outside diameter | 0.80 m | about 0.66 m (14 in) to 0.70 m (15 in), worked out from the tyre codes | 1.14 to 1.21 |
| Ground clearance | 0.36 m | 7 in [0.18 m] (cars.com, rear) | **2.0** |
| Bed inside length | about 2.14 m | 72 in [1.83 m] at the floor (cars.com); the long bed's 84 in [2.13 m] matches today's | 1.17 (SWB) / 1.00 (LWB) |
| Bed width | 1.64 m, no wheel housings in it | 52 in [1.32 m] at the top rear, 40 in [1.02 m] between the housings (cars.com) | 1.24 |
| Curb mass | 1,500 kg | 3,009 lb [1,365 kg] (cars.com) | 1.10 |
| Engine | the sedan's recording, lowered | 2.5 L I4, or 3.0 L or 4.0 L V6 | |

Read plainly: **today's Pickup is a generic truck about 10% bigger than a 1999 Ranger in length and width, and 16% taller, on much bigger wheels with twice the ground clearance.** Its overall proportion (wheelbase to length) is already the Ranger's; what is off is height, wheel size, ride height, track, and a bed that is wider and floats above its wheels.

For scale: the game's Sedan has `"wheel_base": 2.6` and `"wheel_radius": 0.34` (`mods/base/vehicles/sedan.json:24-25`), about a real compact car's, and the Borg 220 is 5.9 m long on a 3.7 m wheelbase (`art/borg220.py:2`, `borg_220.json:104`). A 1:1 Ranger would sit between the Sedan and the 220 without overlapping either. **Whether to build at 1:1 or keep the game's slight oversize is walaby's call** (a taste question): recommendation 1:1 to the short bed's Ford figures, default 1:1, because the Sedan is already near real size and the Borg 220 is the big truck.

What would change:

- **Proportions.** Length 5.28 to about 4.76 m over the bumpers; wheelbase 3.10 to 2.83 m; width 1.93 to about 1.79 m; height 1.82 to about 1.58 m; the rear overhang longer than the front (today they are equal; a Ranger's bed hangs past the rear axle; the exact split is **not found** in any source and has to be measured from a published side drawing or left as a builder's choice).
- **Cab.** Shorter and lower: a regular cab is the doors and an upright back wall just behind the seats. The roof drops about 0.25 m, so **the cab's inside and the driver must come down with it**: today the driver's eyes are about 1.62 m above the road, above a 1.58 m roof. The seat point (`pickup.json:37`, `art/pickup.py:94`), footwell, dash and headliner all move. This is the item's biggest risk.
- **Bed.** About 1.83 m long at the floor and 1.32 m wide at the top, with the rear wheel housings coming up into it (1.02 m between them): the floor drops below the tops of the wheels, as on a real pickup. The bed becomes a separate box with a visible gap behind the cab.
- **Wheels.** Radius 0.40 to about 0.33 m (14 in) or 0.35 m (15 in). The model's zero then sits on the road differently (the comment at `art/pickup.py:9-11`: the axle is 0.34 above zero, so a 0.33 m wheel puts zero 1 cm below the road), and every height in the script follows. Track 1.68 to about 1.49 m front and 1.46 m rear (the game's data has one `"track"`; a front/rear split needs the Mac to say whether `core/vehicle.gd` can take one: **not checked**).
- **Collision boxes.** `"body"`, `"cabin"`, `"cabin_at"` and the four `"solid"` boxes are all rebuilt from the new sizes (`pickup.json:17-25`). The bed sides drop, the tailgate narrows from 1.64 m, and two wheel-housing boxes are needed inside the bed if things carried in it are to sit between them.
- **Mass.** 1,500 to about 1,365 kg (SWB 2WD, cars.com); centre of mass lower with the body.
- **Engine.** Today the sedan's recording pitched down. A four or a V6 is a sound choice for walaby (an audio engineer: the sound stays a swappable file). Options: keep `base:car` re-pitched (no new file), or a new swappable `car_sounds/` entry for a small V6. `tools/carsound.gd:97-112` checks that the pickup's pitch is lower than the sedan's and higher than the van's: either option must keep that or change the check with a DEVLOG line. `"engine_force"` is a feel number, not a horsepower; whether it should fall with the smaller engine is a play-feel question, **not checked**.
- **Name and brand.** `"name": "Pickup"` to `"Borg Guy"` (`pickup.json:2`), and a line in `borg.json`'s `"models"` beside the Borg 220 (`mods/base/brands/borg.json:24-26`), with a `"since"` year and a `"what"` (both for walaby or Gemini to give). **Keep the id `base:pickup`**: it is named 120 times on 118 lines in 67 files under `core/`, `mods/` and `tools/` (counted with grep; traffic shares in every district, blocks, `core/main.gd:5138`, `tools/alive.gd`, `tools/bodies.gd`, `tools/cardamage.gd`, `tools/carsound.gd`, `tools/car_dealer.gd`), and renaming it is a sweeping pass the rules forbid.

**A trap for the builder:** `art/borg220.py:172-182` builds the Borg 220's cab inside by reading `art/pickup.py`'s own text between `WHEEL_HUB = ` and `# The cab, inside (item 281` and running it with the 220's numbers. Editing that span of `art/pickup.py`, or the two marker lines, changes or breaks the Borg 220. So the first piece is either a new script for the Borg Guy (for example `art/borg_guy.py`, writing the same `pickup.glb` the vehicle file names, or a new model the file is pointed at), or first moving the cab-inside code to a shared module that both trucks import. Recommendation: the shared module first, as its own small commit, with the Borg 220's model shown unchanged.

---

## 4. The silhouette, as Borg's designers would make it

Described in plain words, from the published sizes above and the general shape of late-1990s compact pickups, not from any one maker's design. The builder works from these words and Ford's numbers, never from tracing a photograph.

- **Low, long and narrow.** About three times as long as it is tall. The roof is barely above a standing adult's head. It looks like a car with a bed, not a truck with a cab.
- **The wheels sit near the corners at the front and well forward at the back.** A short front overhang; the bed runs on past the rear axle by noticeably more. Small wheels on tall-sidewall tyres, filling their arches with a modest gap.
- **A long, low bonnet** that falls gently to a rounded-off nose; corners softened in plan, the late-90s "aero" softening rather than a box. The windscreen raked more than the Borg 220's upright one.
- **A short, upright cab.** Two doors and almost nothing behind them: the back wall stands straight up just behind the seat, with a small, nearly flat rear window. A clean cab-to-bed break: the bed is its own box with a visible seam between them.
- **One straight waist line** from the top of the headlamps along the doors and on to the top of the tailgate; the bed rails sit on that line. Flat bed sides with one shallow crease along them.
- **Wheel arches** cut cleanly into the wings and bed sides with a shallow lip, slightly squared rather than round; no add-on flares (those belong to the 220, which has the "pocket flares" of an off-road truck).
- **Separate bumpers**: plain steel at the front, a step bumper at the back.

**Borg's own front, on it.** The Borg 220 is the big brother, with a tall portcullis grille, heavy bars and the gatehouse shield (`art/borg220.py:13-15, 201-216`). The Borg Guy is the working-man's cousin from the same works:

- A **low, wide grille opening**, wider than tall, filled with Borg's **dark gate** colour (`"gate": "#15161a"`), crossed by **two plain steel bars** (`"steel": "#c9cdd2"`), the portcullis cut down to a farm gate.
- The **gatehouse mark on its red field** (`"field": "#8e1f1c"`) in its heavy steel plate, centred on the upper bar, drawn by `art/lib/borg_badge.py`'s `badge()` (as the 220 does), smaller than the 220's.
- **Plain rectangular headlamps** set square into the corners of the front, beside the grille, not wrapping round the wings; small amber corner lamps below them. Upright rectangular tail lamps in the bed's back corners.
- "GUY" in Borg's steel lettering (`borg_badge.letters()`) on the tailgate, and the mark small on each wing.

**What must not come from the Ranger:** its grille pattern, its badge and badge shape, the shape of its head and tail lamps, its wing and bumper pressings, and its name anywhere in the game. Those are Ford's trade dress. The builder confirms the finished front shares none of them, with a second reader, against published photos. Only sizes and the general type are taken.

---

## 5. Lanes, and what was not checked

**Who owns which part:**

- **The PC:** the model and its look (`art/pickup.py` or a new `art/borg_guy.py`, the shared cab module, `mods/base/models/pickup.glb`, the pictures), and the brand (`mods/base/brands/borg.json` was made on the PC, Windows 215). NOW.md's Waiting line gives the PC the vehicle's data too ("PC lane (the model and its data)").
- **Where the rules differ:** CLAUDE.md puts "data and rules in `mods/base/`" in the Mac's lane. The vehicle file (`mods/base/vehicles/pickup.json`) is therefore a cross-lane edit unless walaby's NOW.md line settles it. Recommendation: take NOW.md's line as settling it for this one file, and say so in the DEVLOG entry.
- **The Mac:** the engine sound if a new one is made (`mods/base/car_sounds/`), its check (`tools/carsound.gd`), whether `core/vehicle.gd` can take a separate front and rear track, and any traffic share changes in `mods/base/districts/`. Said, not done.
- **walaby:** 1:1 or the game's oversize; short bed or long bed; the engine's sound; the Borg Guy's `"since"` year and story line in `borg.json`; and taste on the front. Each needs a recommendation and a default before it reaches him (recommended defaults above: 1:1, short bed, `base:car` re-pitched).

**Not checked:**

- Every quoted figure was read through a summarising fetch tool; none has been compared with its page by eye. Edmunds and Autoblog refused the fetch (403) and were not read.
- Ford's own figures for bed length, bed width, bed depth, ground clearance, curb weight and tyre size: **not found** (the owner's manual pages read give dimensions and engines only; other pages of the manual were not read).
- The front and rear overhang split, the bonnet and cab lengths, the windscreen angle, the waist and bed-rail heights of the real truck: **not found** in any source. They are the builder's to set from the general description, or from a published side drawing if one is found and cited.
- Whether the game's figures (the player and the driver model) fit a 1.58 m roof: not checked in the game. The arithmetic in section 3 says the driver's eyes sit above that roof today, so the cab inside must come down.
- Whether `core/vehicle.gd` reads one track or can take two; how `"engine_force"`, `"grip"` and the suspension should change for a lighter truck on smaller wheels: not checked.
- Whether a smaller wheel radius changes how the game hangs the body (`art/pickup.py:9-11` says the axle is 0.34 above the model's zero "whatever the wheel size"): read from the comment, not from `core/`.

**One thing noticed in passing, for the PC (not changed here):** `art/borg220.py:215` has a comment naming a real maker's model ("Raptor-style grille marker LEDs"), and the three amber lamps across the top of the 220's grille are a cue that model is known for. CLAUDE.md says no maker's names. The comment wants rewording and the lamps a second look, as a separate small item.

**Done, when the item is built (a proposal for Gemini):** the Borg Guy's model and data match the chosen Ford figures within 2% (length, wheelbase, width, height, track, wheel radius), printed by a check that reads the exported `size_m` and the vehicle file and ends `BORG_GUY: PASS` or `FAIL`, and shown to fail on today's Pickup; the Borg 220's model is unchanged (its exported size and triangle count the same before and after); the load check passes; a matched pair of pictures (today's Pickup and the Borg Guy, the same camera, daylight, on the Windows PC) is judged by a second reader against three criteria written before the shots: reads as a low compact pickup beside the Sedan and the Borg 220; the front is Borg's and nothing of Ford's; the driver sits below the roof in the seat view.
