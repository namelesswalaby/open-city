# Design: Oxgate Neighbourhood Park Shelter House (`oxgate_park_shelter`)

## Chosen

- **Town**: Oxgate (`docs/towns/oxgate.md`, item 25: *"Parks: one in every neighbourhood (a ballfield, a playground, a shelter house), and the big city park on the east side with its pond; none of them across a mile road"*).
- **Building**: **`oxgate_park_shelter`** — a `12.00 × 9.00 m` 1936 WPA-era Indiana-limestone and heavy-timber neighbourhood park shelter house combining an open-sided picnic pavilion anchored by a coursed limestone hearth fireplace, twin pedestal charcoal grills, and an east limestone restroom and ballfield concession core under one continuous hipped shingle roof.
- **Access**: Completely step-free flush concrete slab (`y = 0.05 m`) across the entire open picnic pavilion (`+Z`, `-Z`, `-X`), through the `1.20 × 2.20 m` open east public restroom alcove (`+Z`), and through the `1.10 × 2.15 m` north-east park-crew equipment door (`-Z`). Fits the `0.70 × 1.80 m` player easily from every park path.
- **No currency units**: Pavilion reservation deposits, ballfield concession snacks, and grill charcoal fees use relative phrasing only.

---

## Why Oxgate lacks it (argued from `docs/towns/oxgate.md`)

`docs/towns/oxgate.md` item 25 explicitly calls for a **shelter house** in every Oxgate neighbourhood park alongside its ballfield and playground, plus the big east-side city park by the pond. Oxgate already has its riverside bandshell (`oxgate_bandshell`), library (`oxgate_library`), cemetery lodge (`oxgate_cemetery_lodge`), churches, bowling alley, tech shop, fairgrounds barns, and the Beepis industrial plants — yet Oxgate currently has **no neighbourhood park shelter house** anywhere in the model list.

Because Oxgate's house grid puts a small park and school beside every residential quadrant, **`oxgate_park_shelter`** is a high-reuse civic landmark modeled on Terre Haute and Battle Creek WPA limestone-and-timber pavilions: a single readable structure that serves ballgame crowds, weekend family cookouts, and rain-caught walkers across multiple neighbourhoods.

---

## Why it is here (Star Trek V)

In the spring of 1936, a federal relief masonry crew hauled buff limestone from the southern county quarries and milled heavy oak posts from windthrown bottomland timber to build standardized shelter houses across Oxgate's ward parks. Each shelter put a stone fireplace at the west end to break the prairie wind, four bolted timber picnic tables in the dry center bay, and a thick-walled limestone restroom and softball concession room at the east end that could shrug off sixty winters without rotting.

By 2030, the parks department still keeps every shelter open from dawn to ten at night. Youth-league parents still raise the concession hatch on weeknight softball evenings, families still smoke burgers on the pedestal grills beside the west chimney, and the old cast-iron wall fountain on the pavilion face of the limestone core now carries a 2030 solar-powered bottle-filler and air-quality / heat-index readout — the neighborhood's quick check before sending kids onto the ballfield in August.

---

## Plan and sizes (metres)

Origin at ground center `(0, 0, 0)`. Front faces `+Z` (park walk and ballfield, `-Y` in Blender); rear faces `-Z` (playground and shade trees, `+Y` in Blender); east is `+X`; west is `-X`.

- **Overall footprint**: `12.00 m` wide (`x = -6.00 .. +6.00`) × `9.00 m` deep (`z = -4.50 .. +4.50`).
  - **Hillside footing skirt**: `0.45 m` below grade (`y = -0.45 .. 0.00 m`) in dressed limestone.
  - **Flush concrete pavilion & core slab**: `12.00 × 9.00 m`, top at `y = 0.05 m` (step-free all round).
- **West Limestone Fireplace Hearth & Twin Pedestal Grills (`x = -6.00 .. -4.55`)**:
  - **Coursed Indiana-limestone pavilion hearth & chimney** centered at `(x = -5.15, z = 0.00)`: base breast `1.20 × 2.30 m` (`y = 0.05 .. 2.95 m`), open east-facing firebox (`0.96 m` wide × `0.86 m` tall) with firebrick back, cast-iron grate, and projecting dressed limestone mantel shelf (`y = 1.68 m`); battered upper stone chimney stack rising cleanly through the west hip roof slope to a cap at `y = 6.20 m`.
  - **Twin cast-iron charcoal pedestal grills** grounded at `(x = -5.45, z = +2.90)` and `(x = -5.45, z = -2.90)`: `0.52 × 0.36 m` steel fireboxes on `0.10 m` square posts (`y = 0.05 .. 0.96 m`) with iron cooking grates.
- **Center-West Open-Sided Heavy-Timber Picnic Pavilion (`x = -4.55 .. +1.60`, `6.15 × 9.00 m`)**:
  - Open on south (`+Z`), north (`-Z`), and flanking the hearth on the west (`-X`).
  - **Six square oak posts** (`0.22 × 0.22 m`, `y = 0.95 .. 2.86 m`) standing on coursed limestone pier bases (`0.46 × 0.46 × 0.90 m` with `0.52 m` limestone caps) along `z = +3.90` and `z = -3.90` at `x = -4.35, -1.40, +1.55`.
  - Perimeter dark-oak eaves beams (`0.22 × 0.26 m` at `y = 2.88 m`), classic 45° timber knee braces at every post, and three exposed north-south cross tie beams overhead (`y = 2.88 m`).
  - **Four grounded heavy-timber picnic tables** in a 2 × 2 layout at `x = -2.85` and `x = +0.05`, `z = -1.75` and `z = +1.75`, leaving `>= 1.40 m` clear walkways between tables and along the central axis. Each table has grounded timber A-frame legs joining both benches and the tabletop solidly to the slab.
- **East Coursed Indiana-Limestone Restroom & Ballfield Concession Core (`x = +1.60 .. +5.80`, `4.20 m` wide × `7.80 m` deep `z = -3.90 .. +3.90`)**:
  - `0.30 m` thick buff Indiana-limestone walls (`y = 0.05 .. 3.00 m`) over a darker dressed stone plinth (`y = 0.05 .. 0.65 m`, broken cleanly at both doorways), flat interior ceiling at `y = 2.82 m`, and interior dividing partition wall (`x = +3.90`) separating the **west concession room** (`x = +1.90 .. +3.75`) from the **east public restroom vestibule** (`x = +4.05 .. +5.50`).
  - **Concession room (`x = +1.90 .. +3.75, z = -3.60 .. +3.60`)**:
    - Open front serving hatch (`+Z`, `z = +3.90`, centered at `x = +2.85`, `1.70 m` wide × `1.04 m` tall, `y = 0.98 .. 2.02 m`) with a projecting `0.38 m` oak serving counter ledge (`y = 0.94 m`), rolled steel shutter box above (`y = 2.12 m`), and interior stainless prep bench, hot-dog roller shelf, and cold drink cooler against the back wall.
    - Flush rear service/equipment door (`-Z`, `z = -3.90`, centered at `x = +2.85`, `1.10 × 2.15 m` open) for rolling out chalkers, bases, and league coolers.
  - **Public restroom vestibule (`x = +4.05 .. +5.50, z = -3.60 .. +3.60`)**:
    - Flush open front doorway (`+Z`, `z = +3.90`, centered at `x = +4.80`, `1.20 × 2.20 m`) leading past an interior limestone privacy baffle to a wall-mounted stainless hand-wash basin, mirror, and warm ceiling light.
    - High frosted clerestory vent windows on the east wall (`x = +5.80`, `z = -1.60` and `z = +1.60`, `y = 2.10 .. 2.65 m`) for daylight and privacy.
  - **Sheltered Pavilion-Side Drinking Fountain & 2030 Bottle-Filler / AQI Kiosk** mounted on the west limestone face of the core (`x = +1.56, z = +1.90`, facing into the pavilion): dual-height stainless basins on a grounded steel pedestal with a vertical bottle-fill alcove and a glowing teal-green 2030 air-quality / heat-index / bottle-count readout panel.
- **Continuous Hipped Shingle Roof & Louvered Cupola**:
  - One continuous hipped dark-charcoal shingle roof covering `x = -5.60 .. +6.15, z = -4.60 .. +4.60`, eaves at `y = 3.00 m`, east-west ridge (`x = -2.20 .. +2.90`) at `y = 5.35 m`, crowned by a centered `1.20 × 1.20 m` louvered timber-and-copper-cap roof cupola (`x = +0.35, y = 5.20 .. 6.10 m`).
- **Blank Sign Panels** (role `sign_panel`, `#f0ece0`):
  - Park-name fascia plaque (`3.40 × 0.44 × 0.05 m`) centered on the front (`+Z`) pavilion eaves beam at `(x = -1.40, y = 2.94, z = +4.12)`.
  - Concession menu board (`1.30 × 0.44 × 0.05 m`) mounted on the front limestone wall above the snack hatch at `(x = +2.85, y = 2.48, z = +3.93)`.

---

## The three usable things (What If)

1. **West Limestone Hearth Fireplace & Pedestal Grills (`x = -5.15, z = 0.00` and `x = -5.45, z = ±2.90`)**
   - *Before you*: Cold grey ash rests under the iron firebox grate; the pedestal grills stand shut with weathered grates waiting for weekend briquettes.
   - *What the player can do*: Light kindling or charcoal in the hearth or either grill to warm up during rain/evening chills, cook packaged park rations, or kick off a neighborhood cookout gathering.
   - *After you*: A warm bed of glowing orange embers settles across the grate, a thin plume of woodsmoke curls up the limestone chimney, and nearby walkers drift toward the picnic tables.

2. **Ballfield Concession Serving Hatch & Cooler (`x = +2.85, z = +3.90`)**
   - *Before you*: The steel shutter is locked up in its hood during league evenings or latched half-way on quiet afternoons; the oak serving ledge holds a stack of paper trays and an empty condiment rack.
   - *What the player can do*: Buy a cold drink or ballpark snack when the boosters are running the stand, or step inside through the rear equipment door to drop off league ice bags and scorebooks for a park errand.
   - *After you*: A fresh paper cup or snack wrap sits on the ledge, and the interior cooler hums louder as its compressor cycles back on.

3. **2030 Solar Bottle-Filler & Park Air-Quality / Heat-Index Kiosk (`x = +1.56, z = +1.90`)**
   - *Before you*: The stainless bottle bay shows a rolling count of saved plastic bottles alongside today's neighborhood heat index, river-valley breeze, and ballfield rain-out status.
   - *What the player can do*: Take a quick drink or refill a water bottle to top off stamina, and check the readout for today's park weather advisory or evening league game schedule.
   - *After you*: The bottle counter ticks up by one with a soft chime, and a brief splash darkens the stainless drain grate beneath the spout.

---

## Materials & triangle budget

- **Budget**: `<= 4,000` triangles (well under the `6,000` building cap).
- **Minimum thickness**: `>= 0.036 m` on every visible element.
- **Role materials** (via `art/lib/oc_game.py`): buff Indiana limestone (`#cec5b0`), dressed limestone plinth & caps (`#a89f8c`), firebrick/soot interior (`#3c3633`), weathered concrete slab (`#9e9b93`), dark-oak heavy timber (`#5e432d`), warm picnic-table cedar (`#996d44`), dark charcoal hipped shingle roof (`#44474a`), roof ridge/trim (`#323538`), oxidized cupola copper (`#5c8a78`), cast iron (`#2f3338`), brushed stainless steel (`#b8c0c7`), frosted clerestory glass (`#7d96a1`), warm ceiling light (`#f5e2a4`), 2030 AQI/bottle readout teal (`#2ec4b6`), blank `sign_panel` (`#f0ece0`).

---

Next: write and test `staging/gemini/oxgate_park_shelter.py`, visually inspect its renders, then finish Standing List Round 5 and check `PACK.md`.
