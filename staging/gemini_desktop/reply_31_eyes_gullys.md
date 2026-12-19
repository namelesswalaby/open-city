# Reply 31: the art critic, set 1 (Gully's in daylight and rain)

*The Gemini desktop window "Open City Art Critique" (use 1, `USE_1_eyes.md`), on the four pictures in `pictures/windows402/`, as walaby pasted it on 2026-12-18, saved word for word from the paste. Nothing here is decided until walaby says. Checks are in `reply_31_eyes_gullys_checked.md`.*

Gully's nails its primary job as an Open City 2030 roadside asset: the low-poly geometry, stepped pixel-grid textures, and interior-through-glass readability lock together into a cohesive visual language. What fails is environmental integration, functional fast-food details, and the rain weather state, which currently collapses into a bone-dry blackout rather than wet Midwest weather.
Lock & Protect (Do Not Break)

* Geometry-to-texel ratio: The chunky low-poly meshes paired with crisp, low-res procedural pixel materials (multi-tone running-bond brick, square cream wall tile, ribbed red counter face, staggered tan floor tile, and pixel-grid typography) hit a unified scale. Never introduce smooth anti-aliased fonts, photo textures, or high-poly bevels into this pipeline.
* True interior-to-exterior sightlines: Reading the red booths, pendant lamps, checkerboard aisle, registers, and lit menu board straight through the front plate glass from 40 feet out on Elm Street makes the world feel physically continuous.
* 3-panel menu board & counter props: `01 DOUBLE $4.99`, `02 FRIES $1.99`, and `03 THE BAG $39.99` in red-teal-red is punchy, funny, and legible from the street. The minimalist register pixel displays, stacked burger boxes, red-sleeved cups, and table condiment caddies sell scale without polygon bloat.
* Lobby symmetry & floor framing: The red-bordered charcoal-and-cream checkerboard runner pulls the camera cleanly from the entrance straight to the registers.
* Fascia & corner pilaster motif: The yellow-trimmed red signboard with the miniature gull icon and vertical illuminated corner pilasters frame the building footprint cleanly day and night.

What Reads Wrong
1. Architecture, Lot Logic & Props

* Burger joint with no kitchen: Looking past the registers in `gullys_day_lobby.jpg` and `gullys_rain_counter.jpg`, the back zone is an empty room with a bare stainless table, blank brick/tile wall, and a lone black box in the corner. A burger-and-fries counter needs a stainless exhaust hood silhouette, fryer/grill massing, a drink fountain behind the cup stacks, and a back service door.
* Half-built drive-thru on the left wall: The left exterior wall (`gullys_day_hero.jpg`) has a service pass-through shelf and a small red window awning—also visible inside on the far left of `gullys_rain_counter.jpg`—but the adjacent asphalt is striped with a yellow two-way center line leading straight into a parked red truck. There is no drive-thru lane marking, clearance bar, speaker post, exterior menu board, or vehicle pull-up alignment (the concrete apron blocks cars from getting close to the ledge).
* Front door propped wide open in the rain with no sill: The single dark door leaf stands swung 90 degrees inward in both daylight and storm shots, leaving half the frame wide open to the weather and exposing the checkerboard tile running flush into exterior concrete with no aluminum threshold or door header hardware.
* Unmounted rooftop mascot & awkward fry angle: The gull's orange cylinder legs stab straight into the sloped roof behind the sign fascia with no mounting plate, steel brace, or collar. The fry in its beak juts asymmetrically to screen-right like a bent yellow bar rather than reading cleanly as a crinkle or straight-cut fry.
* Double-stacked front eave lights: Three bright white soffit light bars sit directly underneath the continuous horizontal eave LED strip across the front facade, creating a cluttered double white line right under `"GULLY'S"`.
* Unfinished ceiling hardware: In `gullys_day_lobby.jpg`, the two ceiling troffers are pure `#FFFFFF` quads with zero frame bezel or grid recess, and the red pendant lamp rods and menu-board suspension struts stab straight into the ceiling tiles without mounting canopies.
* Window mullion collision on hero angle: From the front-left three-quarter view, the black vertical window mullion slices straight down the center of `02 FRIES` while a pendant lamp overlaps `01 DOUBLE`. Shifting the front mullion spacing or nudging the menu board depth clears the street read.
* Sterile grass slab & mismatched trees: The diner apron and long concrete sidewalk sit directly on an unbroken olive-green polygon with razor-sharp seams—no concrete curbs, parking stops, trash receptacles, or mulch beds. A stretched spindle cone tree sits beside faceted ball-crown trees with zero root flare or ground contact shadow.

2. Daylight Lighting & Sky (`gullys_day_hero`, `gullys_day_lobby`)

* Broken sky cloud polygon & dim overcast value: Upper-left sky in `gullys_day_hero.jpg` has a jagged Z-shaped white polygon artifact, and the slate-gray sky under-lights the exterior. Looking out the lobby windows (`gullys_day_lobby.jpg`), the exterior world is darker than the interior ceiling, killing any sense of daylight pouring through the glass.
* Zero contact grounding: Booth pedestals, counter toe-kicks, parked trucks, tree trunks, and the pylon base have no ambient occlusion or directional drop shadows, making grounded assets float.

3. Rain & Weather State (`gullys_rain_hero`, `gullys_rain_counter`)

* Rain preset collapses into bone-dry midnight: If `rain` is meant to represent daytime/overcast rain rather than midnight, ambient sky energy is dropping far too low (`#2b2d32`). Even as night rain, nothing in the frame is wet: asphalt and concrete stay dead-matte with zero roughness drop, zero puddles, zero specular streaks from the `"GULLY'S"` sign or corner tubes, and the yellow lane stripe vanishes.
* Invisible 2-pixel rain particles: The faint specks in the upper sky of `gullys_rain_hero.jpg` are so short and low-alpha against the flat dark sky that they read as star noise or compression artifacts instead of falling rain, and they vanish completely against the building and lot. Exterior glass in `gullys_rain_counter.jpg` is completely dry.
* Glowing unlit seagull vs. blacked-out strip: In `gullys_rain_hero.jpg`, the white gull stays evenly bright from ambient fill with no upward roof floodlight justifying it, while `"ELM STREET CENTER / OXGATE FURNITURE"` and the gas canopy fascia behind it go completely unlit—making Gully's look stranded in a power outage rather than anchored on an active commercial strip.
* Crushed black lawn & interior AO blotches: The grass drops to a pure black void right beside the lit concrete pad. Inside (`gullys_rain_counter.jpg`), the under-counter LED strip blows out to a harsh white bar, and the ceiling above the menu board develops a murky dark shadow smear around the hanging struts.

Immediate Fix Order Before Locking Benchmark

1. Fix the `rain` shader/environment state: Drop ground roughness on asphalt and concrete for wet specular bounce, lengthen and brighten rain streaks in screen/world space, add wet glass streaks, and lift overcast rain sky/ground fill so grass does not crush to pure black.
2. Finish the fast-food kit pieces: Add back-line kitchen silhouettes (hood, grill/fryer blocks, drink fountain), close the front door mesh with proper glass/frame/threshold geometry, and either complete the left-side drive-thru lane (curb separation, menu post, directional arrow) or remove the side pass-through ledge.
3. Clean up lighting & mounts: Remove the three redundant soffit light bars under the front eave strip, backlight the `"ELM STREET CENTER"` pylon cabinet and gas canopy fascia at night, light the rooftop gull with an actual upward spot on a roof mounting plate (darkening its unlit back), add bezels/canopies to interior ceiling fixtures, and bake/enable contact AO at all floor and ground seams.
