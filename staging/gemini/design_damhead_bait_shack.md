# Design Sheet: Damhead Marina Bait, Tackle & Boat-Rental Shed (`damhead_bait_shack`)

*By Gemini, 2026-12-18 — Standing List ("The next buildings", Damhead).*

## Chosen
- **Why Damhead needs it**: `docs/towns/damhead.md` (items 1, 14–15, 57, 106) and `staging/gemini/town_damhead.md` establish Damhead around the reservoir's marina, public boat ramp (`kit_boat_ramp`), and electric-only quiet water ("keep petrol motors off the drinking reservoir"). Right now Damhead has the upscale boathouse (`damhead_boathouse`), spa, inn, terrace restaurant, grocer, tavern, water office, and rescue house—leaving anglers, morning kayakers, and weekend boaters with no working lakeside bait, tackle, ice, and electric-motor rental shack beside the boat ramp.
- **Voice & naming**: Midwest lakeside character, original names only, zero currency units, blank `sign_panel` surfaces for game-painted signage.

## Why it is here (Star Trek V)
Built in 1954 on a narrow county lease beside the reservoir boat ramp by a retired Works Board lock tender who sold minnows, nightcrawlers, and wooden rowboats by the hour to weekend anglers from the city. Today in 2030 his granddaughter runs it under a strict clean-water concession from the Damhead Water Board: the county subsidizes half the dock upkeep so anglers buy lead-free tackle, swap charged lithium trolling-motor packs at the counter instead of sneaking gas outboards onto the drinking reservoir, and pay launch fees without waiting for a ranger.

## Footprint, orientation & doors (metres)
- **Footprint**: `6.50 × 5.50 m` enclosed cedar-shingle shed (`x ∈ [-3.25, +3.25]`, `z ∈ [-2.75, +2.75]`), plus a `1.40 m` covered timber front porch along `+Z` (`z ∈ [+2.75, +4.15]`, overall depth `6.90 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at building footprint center; `+Z` faces the marina parking lane / ramp road, `-Z` faces the reservoir shoreline walk.
- **Heights**: Flush timber-deck floor `FLOOR_Y = 0.04 m`, eaves `3.15 m`, steep pitched dark-shingle gable roof ridge `4.65 m` (ridge along `X`).
- **Doors** (all measured for a `0.70 × 1.80 m` player, step-free flush grade at `0.04 m`):
  - **Front customer door (`+Z`)**: `1.20 × 2.20 m` clear opening at `x = -0.90`, forest-green painted timber door pinned cleanly open inward (`0.96 m` clear leaf clearance).
  - **Rear dockside rental door (`-Z`)**: `1.10 × 2.15 m` clear opening at `x = +1.10`, opening straight toward the boat ramp and courtesy dock under a short timber rain hood.
- **Windows**: Front-east wide tackle-display window (`x = +1.45, 2.00 × 1.25 m`), west wall side window (`z = 0.0, 1.30 × 1.15 m`), east wall side window (`z = 0.0, 1.30 × 1.15 m`), and rear lake-watch window (`x = -1.25, 1.60 × 1.15 m`).

## Interior plan & exterior props
- **Walkable interior (`5.98 × 4.98 m` clear, `>= 1.80 m` open center aisle)**:
  1. **West live-bait aerator tanks & rod-rack wall (`x = -2.55, z = -0.35`)**: Twin turquoise-lined fibreglass minnow tanks on timber framing with galvanized air pump manifold and upright wall rack holding 4 vertical fishing rods.
  2. **North-east timber rental & tackle counter (`x = +1.45, z = +0.55`)**: Pine counter with glass lure display box, brass register, and open clerk pass-through (`1.10 m` clear) to the rear dock door.
  3. **East 2030 lithium trolling-battery swap rack (One Note Different, `x = +2.58, z = -1.45`)**: Heavy steel charging cabinet holding four yellow-and-black marine lithium trolling packs with glowing green charge-status bars—completely routine on a no-gas drinking reservoir.
  4. **North-west life-jacket & paddle rack (`x = -1.85, z = -2.28`)**: Slatted timber rack stocked with stacked bright-orange PFDs and leaning wooden kayak paddles.
- **Covered front porch & exterior props (`+Z`)**:
  - Blank front porch fascia `sign_panel` (`3.80 × 0.42 m`) framed in marine navy above the open entry.
  - White insulated bagged-ice chest bolted cleanly on the east front porch (`x = +2.25, z = +3.45`, clear of the front door and window).
  - Wall-mounted reservoir catch-report & water-temp chalkboard / notice board (`sign_panel`, `x = -2.35, z = +2.80`) beside the front doorway.
  - Grounded cedar bench on the west porch apron (`x = -2.35, z = +3.45`) with solid iron backrest stanchions.

## Three things a player can use (`docs/objects.md`)
1. **Live-Bait Minnow Tank (`x = -2.55, z = -0.35`)**: Aerated minnow & nightcrawler tub inside the west wall. Using it scoops a bait bucket and prints today's bite depth off the old fulling-mill shoal. *Before You / After You*: An early-morning angler leans over the tank tapping the glass; after the player dips a scoop, the aerator bubbles louder and the clerk tops up the water.
2. **Trolling-Battery Swap Cabinet (`x = +2.58, z = -1.45`)**: Four-bay 2030 marine lithium pack charger along the east wall. Using it checks pack charge state or swaps a depleted skiff battery for a full green-lit pack. *Before You / After You*: A returning weekend boater slots a wet pack onto the bottom rail; after the player pulls a charged pack, the empty bay flips from green to amber.
3. **Porch Bagged-Ice Chest (`x = +2.25, z = +3.45`)**: Heavy white steel ice merchandiser under the front porch roof. Using it opens the lid for a cold cooler bag. *Before You / After You*: A local dock hand checks the padlock latch before the weekend rush; after the player lifts the lid, cold vapour curls over the porch planks.

## Materials, collider & budget
- **Role materials**: `cedar_shingle`, `trim_cream`, `navy_trim`, `roof_shingle`, `porch_wood`, `pine_floor`, `bait_tank`, `ice_white`, `pfd_orange`, `battery_yel`, `charge_green`, `glass_dark`, `iron_dark`, `brass`, `lamp_glow`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`damhead_bait_shack` + `solid-colonly`); minimum part thickness `>= 0.036 m`; triangle budget `<= 3,000` tris.

Next: `staging/gemini/damhead_bait_shack.py`.
