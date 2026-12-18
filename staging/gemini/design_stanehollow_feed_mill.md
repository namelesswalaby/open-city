# Design: Stanehollow Feed & Seed Mill (`stanehollow_feed_mill`)

## Chosen

- **Town**: Stanehollow (the quarry-hill village and surrounding ridge farmsteads referenced across `mods/base/lore/city.md` and the Stanehollow town sheets), sited on the lower edge of Station Street where the quarry road meets the ridge farm track.
- **Building**: **`stanehollow_feed_mill`** — **Stanehollow Valley Feed & Seed**, a `10.00 × 8.50 m` barn-red board-and-batten timber feed store over a Stanehollow quarry-stone base, with a covered step-free front porch, front grain-hoist gable dormer, and an east-side elevated galvanized bulk-feed bin and auger chute.
- **Access**: Step-free grade-level concrete floor (`y = 0.04 m`) across the covered front apron (`+Z`), through the open `1.60 × 2.25 m` sliding front barn doorway (`+Z`), straight down the center floor aisle, and out the open `2.20 × 2.35 m` rear truck-loading doorway (`-Z`). Fits the `0.70 × 1.80 m` player easily with clearance for a loaded hand truck.
- **No currency units**: Sack prices, bulk grain weights, fencing rolls, and soil-probe rentals use relative phrasing only.

---

## Why Stanehollow lacks it

Stanehollow already has its tavern (`stanehollow_pub`), quarry works and station, village hall (`stanehollow_village_hall`), schoolhouse (`stanehollow_schoolhouse`), post office (`stanehollow_post_office`), and repair shop (`stanehollow_garage`). Every sheet for the village points outward to the hill farmsteads along the limestone ridge — pickups bouncing down with hay twine on the tailgate, stockmen trading fence posts, and ridge growers hauling winter feed up the grade before frost.

Yet Stanehollow has **no feed mill, no seed depot, and no farm-supply counter**. Anyone running a small herd, a chicken coop, or a hillside pasture has to drive all the way down off the quarry ridge to Oxgate just for cracked corn, mineral salt blocks, or woven-wire fencing. Building **`stanehollow_feed_mill`** gives the ridge farmsteads their local supply hub and anchors the agricultural edge of the quarry village with an unmistakable rural Midwest silhouette: barn-red timber over local limestone, a front pulley hoist, and a galvanized hopper bin gleaming beside the east wall.

---

## Why it is here (Star Trek V)

Before trucks replaced rail spurs along the quarry bench in the late 1930s, Stanehollow farmers pooled their winter grain orders in an unheated stone root cellar beside the siding. In 1947, three ridge families framed a two-bay board-and-batten timber store right on top of those limestone footings, raised a hoist beam in the front gable for lifting fifty-pound burlap sacks into the loft, and bolted a corrugated galvanized bulk-feed bin onto an east concrete pad in 1974 when bulk hopper deliveries arrived.

The mill stays open in 2030 because quarry-ridge pickups still burn less fuel making a five-minute run to Station Street than hauling a ton of feed up from the valley highway. Inside, the old cast-iron platform scale still weighs out cracked corn and poultry scratch alongside a 2030 county soil-probe charging cradle bolted beside the back counter, where ridge growers drop their wireless moisture-and-nitrate stakes overnight to recharge and pull tomorrow's lime-spread prescription.

---

## Plan and sizes (metres)

Origin at ground center `(0, 0, 0)`. Street front faces `+Z` (Station Street, `-Y` in Blender); rear gravel delivery yard faces `-Z` (`+Y` in Blender); east is `+X`; west is `-X`.

- **Overall footprint**: `10.00 m` wide (`x = -5.00 .. +5.00`) × `8.50 m` deep (`z = -4.25 .. +4.25`).
  - **Main timber mill hall**: `8.20 m` wide (`x = -5.00 .. +3.20`, centered on `x = -0.90`) × `6.70 m` deep (`z = -4.25 .. +2.45`).
  - **Covered front porch & concrete apron**: `8.20 m` wide (`x = -5.00 .. +3.20`) × `1.80 m` deep (`z = +2.45 .. +4.25`), flush slab at `y = 0.04 m`, lean-to corrugated metal porch roof (`y = 3.38 m` at main wall sloping down to `y = 2.74 m` at front eaves `z = +4.25`) carried on four `0.18 × 0.18 m` cream-painted timber posts standing on quarry-stone pier bases.
  - **East concrete bin & fencing pad**: `1.80 m` wide (`x = +3.20 .. +5.00`) × `6.70 m` deep (`z = -4.25 .. +2.45`, slab `y = 0.00 .. 0.06 m`), carrying:
    - **Galvanized bulk-feed hopper bin** centered at `(x = +4.10, z = -2.10)`: `1.72 m` diameter corrugated steel drum (`r = 0.86 m`), elevated on 4 steel legs (`y = 0.06 .. 1.55 m`) with conical lower discharge hopper (`y = 0.90 .. 1.65 m`), cylindrical bin body (`y = 1.65 .. 4.30 m`), conical weather cap (`y = 4.30 .. 5.00 m`), and a `0.14 m` galvanized auger pipe angled from the lower hopper boot into the east wall at `(x = +3.20, y = 2.35, z = -2.10)`.
    - **Covered salt-block & fencing rack** (`x = +3.40 .. +4.80, z = +0.20 .. +1.90`): low timber pallet holding mineral salt blocks and upright woven-wire fence rolls under a narrow side eave overhang.
- **Heights & construction**:
  - **Hillside footing skirt**: extends `0.55 m` below grade (`y = -0.55 .. 0.00 m`) under the entire `10.00 × 8.50 m` pad for Stanehollow's sloped verges.
  - **Outer walls**: `0.26 m` thick. Coursed Stanehollow grey quarry-stone plinth (`y = 0.00 .. 0.85 m`) capped with a `0.06 m` projecting dressed-stone water table (cleanly broken at both front and rear doorways). Barn-red vertical board-and-batten timber siding above (`y = 0.85 .. 3.85 m`) with cream corner trim boards and `0.06 × 0.04 m` vertical battens.
  - **Main roof**: weathered galvanized corrugated-steel gable roof, ridge running east-west (`x = -5.30 .. +3.50`) at `z = -0.90, y = 5.85 m`, eaves at `y = 3.85 m` with `0.30 m` overhangs.
  - **Front hoist gable dormer**: centered on `x = -0.90`, `2.80 m` wide (`x = -2.30 .. +0.50`), front face flush with the main wall at `z = +2.45`, ridge `y = 6.20 m`, fitted with a pair of closed loft hay-doors (`1.10 × 1.25 m`, cream-trimmed), a projecting `0.16 × 0.16 m` timber hoist beam sticking `0.75 m` forward to `z = +3.20` at `y = 5.30 m`, and a hung cast-iron pulley wheel (`r = 0.14 m`).
  - **Blank sign panels** (role `sign_panel`, `#f0ece0`):
    - Main fascia sign board (`4.60 × 0.56 × 0.06 m`) mounted cleanly on the front porch fascia beam at `(x = -0.90, y = 2.94, z = +4.31)`.
    - Framed community farm-swap notice board (`0.78 × 0.90 × 0.05 m`) on the front wall east of the doorway at `(x = +0.55, y = 1.50, z = +2.48)`.
- **Doors (all step-free at `y = 0.04 m`)**:
  1. **Front sliding barn doorway (`+Z`, `z = +2.45`)**: centered at `x = -0.90`, clear opening `1.60 m` wide (`x = -1.70 .. -0.10`) × `2.25 m` tall (`y = 0.04 .. 2.29 m`). Twin barn-red X-braced timber door leaves parked cleanly open on an overhead black-steel rail at `x = -2.25` and `x = +0.45` (clear of the doorway and windows).
  2. **Rear truck-loading doorway (`-Z`, `z = -4.25`)**: centered at `x = -0.90`, clear opening `2.20 m` wide (`x = -2.00 .. +0.20`) × `2.35 m` tall (`y = 0.04 .. 2.39 m`), open flush to the back gravel lane.
- **Walkable interior layout (`x = -4.74 .. +2.94, z = -3.99 .. +2.19`, `7.68 × 6.18 m` clear floor)**:
  - **Center haul aisle (`x = -2.00 .. +0.40`)**: unobstructed straight sightline and push-cart lane from the front porch straight through to the rear loading bay.
  - **West feed & grain side (`x = -4.74 .. -2.10`)**:
    - Two low timber pallet decks along the west wall (`x = -4.05`, `z = -3.10 .. -0.90` and `z = -0.40 .. +1.50`) stacked with alternating tan, cream, and sage-green 50-lb feed sacks.
    - Three lidded galvanized bulk-grain scoop bins (`x = -3.10 .. -2.15, z = -3.65`) along the north-west wall.
    - Heavy **cast-iron platform sack scale** (`0.84 × 0.86 m` deck, upright steel weigh-pillar to `y = 1.38 m` with brass balance arm) standing beside the aisle at `(x = -2.55, z = +0.95)`.
  - **East order counter & supply side (`x = +0.90 .. +2.94`)**:
    - Worn-oak **order & weigh-ticket counter** (`x = +1.45, z = +0.20`, `0.72 m` deep × `2.30 m` long × `0.94 m` tall, oriented along `Z`) with a steel cash box and ledger board.
    - Pine **seed-packet & barn-hardware wall shelving** (`x = +2.64, z = -1.60 .. +1.55`, 4 tiers to `y = 2.05 m`).
    - **2030 County Soil-Probe Charging Cradle** (One Note Different) standing against the north-east wall at `(x = +1.85, z = -3.55)`: matte dark-steel bench stand (`0.78 × 1.28 × 0.48 m`) with 4 upright stainless soil-sensor probes seated in charging collars and an amber/teal readout display.
  - **Covered front porch props (`z = +2.45 .. +4.25`)**:
    - West porch (`x = -4.35 .. -2.50, z = +3.05`): timber pallet holding stacked display feed sacks and a red steel two-wheel hand truck resting against the west pier.
    - East porch (`x = +0.95 .. +2.75, z = +3.05`): grounded cedar waiting bench with vertical backrest stanchions, flanking the east front window.

---

## The three usable things (What If)

1. **Cast-Iron Platform Sack Scale (`x = -2.55, z = +0.95`)**
   - *Before you*: Dusty burlap grain sacks sit beside the scale deck; the brass counterweights rest at zero, and ridge farmers step on it half-joking to check how heavy their boots got in spring mud.
   - *What the player can do*: Set a carried sack, scrap load, or toolbox onto the platform (or step onto it directly) to read an exact weight ticket and check whether a load will overload a pickup bed or trailer.
   - *After you*: The brass beam tips and settles at the new balance point, and a stamped paper weight slip pokes out of the mechanical ticket slot until torn off.

2. **East-Side Bulk-Feed Hopper Chute & Auger Switch (`x = +4.10, z = -2.10` outside / interior auger spout at `x = +2.60, z = -2.10`)**
   - *Before you*: The galvanized silo hums faintly in the wind; a lever gate at the bottom discharge boot keeps the grain auger locked off between bulk fills.
   - *What the player can do*: Pull the side discharge lever to run a measured chute pour of cracked corn or pellets into a parked pickup bed or burlap sack (for ridge-farm delivery errands or livestock chores).
   - *After you*: A dusty cone of golden cracked corn spills onto the concrete pad around the boot, and the auger motor clicks off with a metallic cool-down tick.

3. **2030 County Soil-Probe Charging & Readout Cradle (`x = +1.85, z = -3.55`)**
   - *Before you*: Four stainless ridge-field sensor probes sit recharging in their collars, cycling slowly through yesterday's hilltop moisture, frost-depth, and lime alerts.
   - *What the player can do*: Check the screen for county-wide soil and weather conditions (showing which ridge tracks are mud-rutted, where frost heaved a culvert, or which farmstead needs lime or seed delivered today), or borrow a spare charged probe for a hillside survey errand.
   - *After you*: The pulled slot's LED shifts from steady green to empty amber, and the readout logs the player's borrow timestamp on the counter display.

---

## Materials & triangle budget

- **Budget**: `<= 4,500` triangles (well under the `6,000` building cap).
- **Minimum thickness**: `>= 0.036 m` on every visible element (walls, trim, battens, corrugated ridge cap, awning rafters, scale pillar, bench slats, probes).
- **Role materials** (via `art/lib/oc_game.py`): quarry stone plinth (`#858782`), dressed stone water table (`#6a6c67`), barn-red timber siding (`#8b2d22`), barn-red battens (`#79251c`), cream trim (`#ebe4d4`), galvanized corrugated steel (`#8e9499` / dark ridge `#5e6469`), weathered concrete (`#99968e`), worn oak (`#7a5434`), cedar bench (`#9c7148`), sack burlap (`#c7b28a` / `#d9ceb6` / `#6f8564`), iron/steel (`#34383d`), hand-truck red (`#a83226`), soil-probe screen emissive (`#2ec4b6`), porch lamp amber (`#ffcf7a`), blank `sign_panel` (`#f0ece0`).

---

Next: write and test `staging/gemini/stanehollow_feed_mill.py`, visually inspect its renders, then design and build `oxgate_park_shelter`.
