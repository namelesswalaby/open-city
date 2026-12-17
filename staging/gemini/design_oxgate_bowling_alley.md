# Design: Oxgate Mid-Century Bowling Alley (`oxgate_bowling_alley`)

## Chosen

- **Town**: Oxgate (`docs/towns/oxgate.md`, plus Round 1's `design_oxgate_flats_corner.md` and all existing `art/oxgate_*.py` models).
- **Building**: **`oxgate_bowling_alley`** — **Oxgate Lanes (1958 Mid-Century Bowling Alley & Snack Bar)**, a `14.0 × 16.0 m` single-storey tan-brick and Googie-canopy bowling alley (`224 m²`, `5.80 m` barrel-arch / flat-parapet roof with tall angled neon-trimmed marquee pylon reaching `7.60 m`). Largest of Round 2's four buildings, filling a genuine gap verified against every existing `art/oxgate_*.py` model.
- **Access**: Completely step-free flush entry (`y = 0.04 m` floor) from the front parking apron (`+Z`) through wide open double glass-and-aluminium lobby doors (`1.80 × 2.30 m`) under a canted mid-century steel canopy, plus a `1.10 × 2.15 m` flush rear pinsetter service door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: American Midwest industrial county-seat voice; relative price phrasing only (no currency units).

---

## Why Oxgate lacks it (argued from `docs/towns/oxgate.md` and existing Oxgate models)

Checking every existing `art/oxgate_*.py` asset shows Oxgate already has its courthouse, county building, library, movie palace, post office, union station, four churches, hospital, fairgrounds, brewery, co-op store, glass works, Beepis bakery, senior tower, and corner apartments. What an industrial Midwest county seat anchored by two multi-shift factories (`oxgate_glass_*` and `oxgate_beepis_*`) still noticeably lacks is its **after-shift social recreation hall** — a classic 1958 mid-century **bowling alley**. Between shifts on Thursday nights and rainy winter Saturdays, the brewery is a bar and the movie palace is silent; a four-lane bowling alley with shoe rental, plastic score tables, a hot-dog snack counter, and factory league trophies is where glass-works furnace crews, Beepis packers, and Oxgate college students actually mix in the same room.

---

## Why it is here (Star Trek V)

Built in 1958 along the south edge of downtown when the glass works ran three full furnace shifts and every union shop fielded a Tuesday and Thursday bowling league, Oxgate Lanes has survived two recessions by keeping its mechanical pinsetters running with parts milled in town and renting lanes to high-school gym classes and birthday parties on weekends. In 2030, the angled steel marquee still buzzes amber and turquoise over the parking lot, the vinyl ball-return hoods are scuffed from seventy years of hook shots, and the snack counter still turns out baskets of crinkle fries for half what the mall food court used to charge.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Street / parking lot, `-Y` in Blender); rear service alley faces `-Z`; east is `+X`; west is `-X`.

- **Footprint**: `14.00 m` wide (`x = -7.00 .. +7.00`) × `16.00 m` deep (`z = -8.00 .. +8.00`), plus a `2.20 m` canted Googie entry canopy projecting to `z = +10.20` and a signature angled **mid-century marquee sign pylon** rising cleanly on the front-west corner (`x = -5.40, z = +9.40`) to `y = 7.60 m`.
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free terrazzo concourse + raised `0.12 m` varnished maple bowling lane approaches).
  - Outer walls: `0.32 m` thick warm tan stacked-bond brick (`#c9ad85`) with turquoise porcelain-enamel accent panels (`#348288`) across the front lobby facade, parapet height `y = 4.95 m`, shallow bowed/stepped central roof crown reaching `y = 5.75 m`.
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front lobby double doors (`+Z`)**: centred at `x = -1.20, z = +8.00`, open `1.80 × 2.30 m` flush anodized-aluminium double doorway with leaves pinned open inward.
  - **Rear pinsetter service door (`-Z`)**: at `x = +4.80, z = -8.00`, open `1.10 × 2.15 m` flush steel door.
- **Walkable interior layout (`13.36 × 15.36 m` clear floor)**:
  - **Front concourse, shoe counter & snack bar (`z = +2.80 .. +7.68`)**:
    - West shoe-rental & ball-rack counter (`x = -5.40, z = +5.20`): turquoise-and-chrome L-counter with cubby shelves of two-tone bowling shoes and a steel rack loaded with colourful bowling balls.
    - East snack bar (`x = +4.60, z = +5.60`): diner-style counter with 4 red-vinyl chrome stools and a glass hot-dog/pretzel warmer.
  - **Four walkable maple bowling lanes (`z = -7.20 .. +2.60`, `x = -5.60 .. +5.60`)**:
    - Four gleaming maple-and-pine lanes separated by dark recessed gutters and **two twin ball-return tracks & hoods** (`x = -2.80` and `x = +2.80`) topped with racks of heavy bowling balls!
    - Four grounded **mid-century scoring tables & curved plastic settees** behind the foul line (`z = +2.20`).
    - North pin deck (`z = -7.20 .. -5.60`): painted red-and-cream masking wall across the back of the lanes (`y = 1.65 .. 4.60 m`) with **four clusters of upright white-and-red bowling pins** standing cleanly on the pin decks below!
- **Exterior marquee & fascia (`sign_panel`)**:
  - Tall angled mid-century roadside **marquee pylon** at front-west (`x = -5.40, z = +9.40, y = 0.00..7.60 m`) carrying a large blank `sign_panel` (`2.80 × 1.15 m` facing `+Z`) topped by a chunky turquoise-and-gold decorative bowling-pin finial!
  - Horizontal blank `sign_panel` fascia (`5.40 × 0.56 m`) spanning the front Googie canopy edge (`y = 3.65, z = +10.24`).

---

## Three things a player can use

1. **Bowling Ball Rack & Lanes** (`props/bowling_ball`, ball returns at `-2.80, 0.72, +2.00` and `+2.80, 0.72, +2.00`)
   - *When used*: `[E] Pick up` (`mass: 6.5 kg`, `heft: "light"`, `throw` verb) lets the player roll or hurl a heavy marble-swirl bowling ball down the maple lane straight into the upright pins at `z = -6.20` (scattering pins with loud wood clatter) — or chuck it out into the parking lot.
   - *Before You, After You*: From `18:00` to `22:30`, pairs and foursomes in factory jackets stand at the scoring tables, step to the foul line, and sit in the curved settees between frames.
2. **Snack Bar Vinyl Stools** (`props/bar_stool` × 4, east concourse at `+4.10, 0.04, +5.60`)
   - *When used*: `[E] Sit` faces the chrome snack counter and hot-dog roller; bumping or shoving a stool slides it across the terrazzo floor.
   - *Before You, After You*: Off-duty glass-works and bakery hands grab baskets of fries here while waiting for a lane to open on Thursday league night.
3. **Front Canopy Bench & Trophy Case** (`street/bench`, under Googie canopy at `+3.20, 0.04, +8.45`)
   - *When used*: `[E] Sit` looks out across the parking lot beneath the buzzing marquee pylon; inside the lobby window sits the illuminated league trophy cabinet.
   - *Before You, After You*: Smokers step out under the slanted canopy between games to sit on the bench for `30–60 s` before heading back inside.

---

## Sign & colours

- **Sign (`sign_panel`)**: `OXGATE LANES · BOWLING & SNACK BAR` (turquoise enamel frame `#348288`, warm cream `sign_panel` `#f0ece0`, golden-amber accent trim `#e2b03a`).
- **Palette**: Tan mid-century brick `#c9ad85`, turquoise enamel `#348288`, coral-red accent `#c94438`, cream trim `#eee8d8`, maple bowling lanes `#c79d63`, dark gutter `#2b2e33`, bowling-pin white `#f2f0e8`, chrome `#b0b8bf`, warm terrazzo `#cfc9bc`.

Next: `staging/gemini/oxgate_bowling_alley.py`.
