# Design: Tolvermill Volunteer Fire & Rescue Barn (`mill_firehouse`)

## Chosen

- **Town**: Tolvermill / Mill Falls (`staging/gemini/town_mill.md`, plus Round 1's `design_mill_pub.md`).
- **Building**: **`mill_firehouse`** — **Tolvermill Township Volunteer Fire Station No. 4**, a `10.0 × 12.0 m` single-bay rural Midwest fire & rescue hall with a tall open red apparatus bay, timber-framed hose-drying / siren tower (`9.20 m` tall), turnout-gear locker wall, radio desk, and community pancake-breakfast bay (`120 m²`). Third smallest of Round 2's four buildings.
- **Access**: Completely step-free flush concrete apron (`y = 0.04 m`) through both the wide `3.80 × 3.40 m` open apparatus bay door (`+Z`) and the `1.20 × 2.25 m` pedestrian crew/meeting door (`+Z`), plus a `1.10 × 2.15 m` flush rear hose-yard door (`-Z`).
- **Voice & money**: American Midwest river-mill town voice; relative price phrasing only (no currency units).

---

## Why Tolvermill lacks it (argued from `town_mill.md` and Round 1)

Round 1's `mill_pub` gave Tolvermill its missing late-night gathering spot after `22:00`. Yet `staging/gemini/town_mill.md` highlights a structural vulnerability baked into the river valley:

> *"River fog sits heavy over the Wend falls until nine in the morning, and speeding delivery vans off the Old Highway rattle the timber trusses while locals try to pull out of MillYard and GarageDrive."* (`town_mill.md`, "What they complain about")

> *"Tolvermill is a working-class river village... Wendwater Laboratories pharmaceutical plant hands five kilometres east... older mill-era retirees... timber roof past the Collar."* (`town_mill.md`, "Who Tolvermill is for")

With an aging timber covered bridge as the main crossing, older clapboard cottages (including Megacorp Properties' neglected boarded house), and a busy three-shift highway corridor, waiting twenty-five minutes for an engine from Port Accord or Oxgate is how a chimney fire burns half of Main Street. In every real Indiana/Midwest mill town, the volunteer township firehouse — staffed by off-shift mechanics, plant hands, and farmers, funded by township levies and Saturday pancake breakfasts — is both emergency insurance and a civic anchor.

---

## Why it is here (Star Trek V)

Built in 1968 out of painted white concrete block and corrugated barn steel after a barn blaze across the Wend nearly jumped onto the covered bridge, Station No. 4 is owned by the township fire district and run by twelve unpaid volunteers who carry pagers on shift at Wendwater Laboratories or down at `mill_garage`. Wendwater quietly donates new air packs every five years so its own highway tankers have first-response foam five minutes up the road, while the township pays the heating bill with monthly firehouse chili suppers and fish fries. A weather-beaten timber siren-and-hose tower rises above the north-west corner to hang wet canvas hose and sound the noon Saturday test wail.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Main Street apron, `-Y` in Blender); rear hose yard faces `-Z`; east is `+X`; west is `-X`.

- **Footprint**: `10.00 m` wide (`x = -5.00 .. +5.00`) × `12.00 m` deep (`z = -6.00 .. +6.00`), with a `2.80 m` concrete front washdown apron (`z = +6.00 .. +8.80`).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` heavy sloped oil-stained concrete apparatus floor.
  - Main hall walls: `0.30 m` thick painted white concrete block (`#e6e4dc`) with a bold red waist stripe (`#b83028`) and brick corner pilasters, eaves at `y = 4.60 m`, pitched dark standing-seam metal gable roof (north-south ridge at `y = 6.70 m`).
  - **North-West Hose-Drying & Siren Tower**: `2.40 × 2.40 m` square red-and-white tower rising cleanly through the NW roof corner (`x = -3.60, z = -4.60`) to `y = 8.40 m`, topped by a louvered wooden bell/siren lantern and steel outdoor civil-defence siren cone reaching **`9.30 m`**.
- **Doors (all measured for the `0.70 × 1.80 m` player and a fire engine)**:
  - **Front apparatus bay door (`+Z`)**: centred at `x = -1.60, z = +6.00`, wide `3.80 × 3.40 m` open bay with a raised red glazed sectional roll-up door tucked cleanly above the lintel inside.
  - **Front crew & meeting door (`+Z`)**: at `x = +2.60, z = +6.00`, open `1.20 × 2.25 m` flush red steel doorway under a short canopy.
  - **Rear hose-yard door (`-Z`)**: at `x = +2.60, z = -6.00`, open `1.10 × 2.15 m` flush doorway.
- **Walkable interior layout (`9.40 × 11.40 m` clear floor)**:
  - **West apparatus bay (`x = -4.70 .. +0.60, z = -5.70 .. +5.70`)**: completely clear `5.30 × 11.40 m` concrete bay with yellow painted wheel-guide stripes on the floor, steel turnout-gear locker rack along the west wall (`x = -4.35`, yellow helmets & heavy bunker coats), and coiled brass-coupled red fire hose on a wall reel.
  - **East radio room & meeting corner (`x = +1.00 .. +4.70, z = -5.70 .. +5.70`)**: separated by a low half-height painted block knee-wall (`y = 1.10 m`, `2.00 m` wide open pass-through), holding a wooden dispatcher/log desk with VHF radio console, coffee counter & urn, white folding breakfast tables stacked against the east wall, and a county road-grid map board.
- **Exterior props**:
  - Blank `sign_panel` station fascia (`5.20 × 0.62 m`) mounted above the apparatus bay (`y = 4.02, z = +6.08`) flanked by twin red flashing beacon globes.
  - Classic red cast-iron **fire hydrant** (`0.36 × 0.84 × 0.36 m`) standing beside the front-west apron edge (`x = -4.35, z = +7.30`).

---

## Three things a player can use

1. **Turnout-Gear Locker & Red Hose Reel** (`props/gear_rack`, west bay wall at `-4.35, 0.04, +0.50`)
   - *When used*: `[E] Inspect gear` rustles heavy bunker coats and clanks yellow helmets; yanking the hose reel valve sprays a brief pressurized water jet across the concrete apron.
   - *Before You, After You*: On Saturday mornings (`09:00–11:30`), two off-duty volunteers from `mill_garage` and Wendwater check the air packs and roll out the hose onto the front apron to wash mud off the wheel-guide stripes.
2. **Station Radio Desk & Noon Siren Switch** (`props/radio_desk`, east room at `+3.60, 0.04, +1.80`)
   - *When used*: `[E] Test siren` triggers a 4-second rising-and-falling township siren wail from the `9.30 m` NW tower that turns heads across Tolvermill (`60 m` earshot) and pulls a nearby volunteer back through the crew door to check who touched the box.
   - *Before You, After You*: Every Saturday at `12:00` sharp, the volunteer chief walks in from `Green Side Cafe`, flips the noon test switch, signs the clipboard, and heads back out.
3. **Front Apron Red Fire Hydrant** (`street/hydrant`, front-west apron at `-4.35, 0.00, +7.30`)
   - *When used*: `loose_at: 10.5` — clipping it with a truck shears the cast-iron barrel cleanly off its flange and sends a tall white water geyser shooting up across Main Street.
   - *Before You, After You*: Between calls, volunteers test-flush the hydrant once a month while kids and passing walkers cut wide around the puddle.

---

## Sign & colours

- **Sign (`sign_panel`)**: `TOLVERMILL VOL. FIRE DEPT. · STA. 4` (firehouse red frame `#b83028`, cream `sign_panel` `#f0ece0`, twin amber/red warning lamps `#e0362a`).
- **Palette**: Painted white concrete block `#e6e4dc`, firehouse red `#b83028`, weathered red brick pilasters `#8f4638`, charcoal metal roof `#3e434a`, bunker-gear yellow `#e3b534`, brass couplings `#c8a03c`, concrete apron `#a39f96`.

Next: `staging/gemini/mill_firehouse.py`.
