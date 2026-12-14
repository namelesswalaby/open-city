# Oxgate | How grain gets through town

Oxgate is modelled on Terre Haute and Battle Creek. Decatur, Illinois, adds a specific lesson for the [north end](oxgate_street_evidence.md). **A load of grain can make its first stop before the driver even knows which plant gate to use.** That gives a small roadside building as much reason to exist as the tallest silo.

## Follow one load

Decatur's [Brush College Road design report, §2.2.1, printed page 8](https://www.decaturil.gov/DocumentCenter/View/1012/Combined-Design-Report-3-4-2015-PDF#page=15) records the following pattern at the time of the study.

1. Grain trucks went first to a sampling station on 27th Street. They then took Hubbard Avenue east and Brush College Road south.
2. East Plant deliveries entered at Mueller Avenue, unloaded inside the works and left by Faries Parkway. West Plant drivers turned onto Faries and entered from Samuels Street.
3. The company estimated about 600 grain trucks a day at one plant and 400–500 at the other. Harvest brought the most trucks. Later in the season more distant suppliers increasingly sent grain by rail. Those are historical estimates for Decatur, not traffic targets for the game.

**For the drawing**, compress the first stop into a pull-off inside the elevator property. Give it a small booth and a sampling arm reaching over the open top of a trailer. Keep the weighing deck distinct. Let a driver waiting for instructions see the receiving shed through a gap between the booth and the bins. Give the departing empty truck its own way back to the road. No need to send it through the neighbourhood a second time.

## Two kinds of crossing

At Brush College and Faries, trains used to close the junction for more than 18 hours a week. The [city's project record](https://decaturil.gov/252/Brush-College-Project) dates completion of the overpass to September 2026. The older footage below shows a different crossing at the West Plant. The clips illustrate two street functions, not before and after at the same location.

| Selected video passage | Direct observation | Implication for Oxgate |
|---|---|---|
| [Norfolk Southern Switches ADM-West Plant, 0:02–0:17](https://www.youtube.com/watch?v=4d4GMav2DC8&t=2s) · 2016 | A locomotive occupies the roadway at an angle. Immediately behind it the cars disappear through a gap in a dark fence. A pale round tank, a strip of gravel and utility poles sit close to the curb. | Give a working spur a visible destination. The fence turns into the gate, the rails continue inside, and a close tank hides the rest of the train. |
| [William Charles Construction, Decatur overpass, 0:02](https://www.youtube.com/watch?v=Gvcny0GLMXE&t=2s) and [3:39–3:40](https://www.youtube.com/watch?v=Gvcny0GLMXE&t=219s) · aerial | Track runs beside the lower street. A semi crosses above both. A curved connector occupies one corner. Rows of parked cars fill the irregular space beside the works. | Keep an uninterrupted route for through traffic. A bridge would also need approaches and a way back to local doors. Preserve that space before suggesting a bridge. |

An occasional train blocking a plant street can tell the player where they are. If it also traps the only route between the houses and the rest of town, the street layout has failed. Draw the alternative first.

## Four more drives

I watched selected passages directly. These samples show street character. They do not establish where plant employees live or show the grain sampling operation.

| Drive | What appears through the windshield | Detail to carry over |
|---|---|---|
| [Driving Through Decatur, opening preview](https://www.youtube.com/watch?v=zOMZx2nEpYk&t=2s) and [20:20](https://www.youtube.com/watch?v=zOMZx2nEpYk&t=1220s) | A company sign fits high on a downtown façade between a marquee and a tall office block, opposite open parking decks. In a separate shot a distant tower sits in the gap between a domed church and plainer commercial buildings. | Give the employer a restrained civic address. Keep one long view down a side street to a second landmark. |
| [Road Tour of Decatur, 0:02](https://www.youtube.com/watch?v=NtiFn171Frg&t=2s) and [3:42](https://www.youtube.com/watch?v=NtiFn171Frg&t=222s) | A broad grass shoulder and exit sign give way later to a queue at a signal. A shared retail sign stands on grass with buildings set far back. | Make the sign visible before the shop. Give the retail entrance a different silhouette from the narrow sampling booth. |
| [Driving Around Decatur, 0:02](https://www.youtube.com/watch?v=CC2m5__p54I&t=2s) and [21:06](https://www.youtube.com/watch?v=CC2m5__p54I&t=1266s) | At 27th a school bus passes a raised island. Poles recede in a straight line. Later a sidewalk and grass verge run beside a large parking lot opposite shaded buildings and curb parking. | Carry the walk past the lot. The 27th Street sign alone does not locate the grain probe. |
| [Follow the Brick Streets Through Decatur, 15:48–15:52](https://www.youtube.com/watch?v=ihhL0RErVOM&t=948s) | A low porch, a turreted brick house on a raised lawn and a pale corner building with a broad ground-floor window share one short approach. Tall poles and overhead lines follow one side. | Mix ages at a junction. A fine old house can face a modest shop across the same stop sign. |

## One drawing test for the north end

Use the same inclusive squares **[−7, 66, 3, 69]** as the [street study](oxgate_street_evidence.md). This refines that drawing job. No second district or construction is proposed.

At `da58afa6` the [region](../../mods/base/maps/region.json) has no named cells in that box. The country road runs at X −50 and the motorway near X 329. The [draft elevator](../../tools/make_town_plan.py) straddles both. Try the receiving loop **east of the country road and west of the motorway**, leaving the west side for the walk from the houses. This gives roughly 379 m between road centrelines before road widths, setbacks and turning space. The proposed diagonal rail runs through the housing outline farther west. The map does not give the elevator a rail connection.

Draw a loaded truck entering from the country road, stopping for sampling and weighing, unloading under cover and rejoining that road empty. Trace a worker's walk to the staff door on the same sheet. **Pass** if a waiting truck fits clear of the road, the outbound truck can pass it without reversing, the walk avoids the truck loop and any uncontrolled rail crossing, and a train stopped on the proposed diagonal leaves a public way out. Show the staff door's actual connection to the works if the country road lies between them. A line ending at the wrong curb fails.

Usage allowance was unavailable.
