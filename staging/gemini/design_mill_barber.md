# Design Sheet: Tolvermill Main-Street Barber Shop & Boot Repair (`mill_barber`)

*By Gemini, 2026-12-18 — Standing List ("The next buildings", Tolvermill).*

## Chosen
- **Why Tolvermill needs it**: `staging/gemini/town_mill.md` describes Tolvermill as a three-shift working-class river village anchored by Wendwater plant workers, DIY homeowners, and mill-era retirees. With the general store, cafe, laundromat, pharmacy, garage, church, tavern, clinic, firehouse, and hardware store already covered, Main Street still lacks the everyday Midwest small-town third place where shift hands get a trim before afternoon shift, retirees trade village gossip on a waiting bench, and workers drop off worn steel-toe boots for resoling instead of buying new pairs in the city.
- **Voice & naming**: Midwest American small-town character, original names only, zero currency units, blank `sign_panel` surfaces for game-painted signage.

## Why it is here (Star Trek V)
Built in 1923 as a narrow brick-front barber parlor right between the grist-mill lane and the Village Green, back when mill hands queued up every Friday evening after pay packet. Today in 2030 its second-generation owner shares the back half of the shop with a retired shoe-repair machinist: Wendwater plant shift workers keep the two barber chairs booked around shift changes and keep the cast-iron stitching bench busy resoling heavy work boots for half what a new pair costs in town.

## Footprint, orientation & doors (metres)
- **Footprint**: `7.50 × 6.50 m` compact red-brick & white-trim single-storey storefront (`x ∈ [-3.75, +3.75]`, `z ∈ [-3.25, +3.25]`), flat parapet roof (`4.20 m` coping crest) with stepped brick center pediment (`4.65 m`) and cantilevered striped storefront awning (`1.20 m` deep along `+Z`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at building footprint center; `+Z` faces Main Street, `-Z` faces the rear service lane.
- **Heights**: Flush black-and-white tiled concrete floor `FLOOR_Y = 0.04 m`, ceiling `3.40 m`, main parapet `4.20 m`, stepped front pediment `4.65 m`.
- **Doors** (all measured for a `0.70 × 1.80 m` player, completely step-free at `0.04 m`):
  - **Front Main Street door (`+Z`)**: `1.25 × 2.25 m` clear opening at `x = -1.65`, dark-green glazed timber door pinned cleanly open inward.
  - **Rear lane door (`-Z`)**: `1.10 × 2.15 m` clear opening at `x = +1.80`, opening onto a flush concrete rear landing.
- **Windows**: Wide east plate-glass barbershop window (`x = +1.35, 3.20 × 1.75 m`) displaying the two barber chairs and waiting bench; rear north window (`x = -1.30, 1.50 × 1.25 m`) lighting the boot-repair bench.

## Interior plan & exterior props
- **Walkable interior (`6.94 × 5.94 m` clear, `>= 2.00 m` open floor)**:
  1. **West twin barber stations (`x = -3.15, z = -0.35` & `z = +1.40`)**: Oak wet-bar counter with two framed mirrors, chrome shampoo basin, and two red-vinyl-and-chrome hydraulic barber chairs grounded in front (`x = -1.95`) with footrests.
  2. **Front-east waiting bench & magazine rack (`x = +1.35, z = +2.45`)**: Grounded oak bench beneath the front window with solid iron backrest stanchions and a slotted wooden newspaper/magazine stand beside it.
  3. **North-east work-boot & cobbler repair bench (`x = +1.65, z = -2.45`)**: Heavy dark-timber shoe-repair bench with a cast-iron patcher sewing machine, brass anvil shoe last, and a wooden shelf of waiting pairs of work boots.
  4. **East wall 2030 tap-to-queue shift ticket display (One Note Different, `x = +3.35, z = +0.55`)**: Slim dark-metal wall screen showing the live two-chair wait count and next Wendwater coach departure so afternoon-shift workers know whether they have time for a trim.
- **Exterior Main Street front (`+Z`)**:
  - Prominent blank fascia `sign_panel` (`5.20 × 0.56 m`) framed in dark green cleanly on the front brick parapet (`y = 3.68 m`, well above the `2.95 m` cantilevered awning).
  - Classic red-white-blue striped cylindrical barber pole mounted cleanly in chrome brackets on the front-east brick pier (`x = +3.36, z = +3.44`) clear of the display window and awning.
  - Sloped red-and-cream striped canvas storefront awning projecting `1.20 m` over the sidewalk (`y = 2.62..3.02 m`, zero posts obstructing the walkway).

## Three things a player can use (`docs/objects.md`)
1. **Hydraulic Barber Chair (`x = -1.95, z = +1.40`)**: Red-vinyl chrome barber chair facing the front mirror station. Using it sits the player down for a quick trim and prints a snippet of Main Street gossip. *Before You / After You*: A Wendwater morning-shift worker shakes hair clippings off his jacket and steps up; after the player uses it, the barber sweeps the tile floor around the footrest.
2. **Cobbler's Boot-Repair Bench (`x = +1.65, z = -2.45`)**: Cast-iron boot stitcher and sole rack along the north-east wall. Using it drops off or checks a pair of work boots for new rubber heels. *Before You / After You*: The boot repairer taps brass nails into a heavy sole on the iron last; after the player inspects the rack, he tags another pair with brown twine.
3. **Tap-to-Queue Wait Display (`x = +3.35, z = +0.55`)**: Wall-mounted 2030 queue screen beside the waiting bench. Using it prints a queue number and shows the minutes until the next Wendwater works coach. *Before You / After You*: A retiree on the waiting bench taps past the screen without taking a ticket; after the player taps it, the amber wait counter ticks up by one.

## Materials, collider & budget
- **Role materials**: `brick_red`, `brick_trim`, `limestone`, `trim_cream`, `green_shop`, `awning_red`, `awning_cream`, `tile_floor`, `plaster_in`, `oak_dark`, `vinyl_red`, `chrome`, `iron_dark`, `glass_dark`, `mirror_glass`, `pole_blue`, `screen_amber`, `boot_brown`, `lamp_glow`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`mill_barber` + `solid-colonly`); minimum part thickness `>= 0.04 m`; triangle budget `<= 3,000` tris.

Next: `staging/gemini/mill_barber.py`.
