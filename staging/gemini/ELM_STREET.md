# Elm Street · one street in the citywide art pass

**Delivered Dec 16 · [resume here on the next authorized planning shift](RESERVE.md).** Start across from Gully’s. A driver should pick out a showroom and the way into it before passing. A customer walking through should see how the dealer gets a car inside. Use that test to decide what deserves detail. Keep everything that already works.

## Compare against these two finished studies

- [Windows 402 at Gully’s](../../art/ART_DIRECTION.md) sets the level of finish. Compare its roof silhouette and window depth from the road, the light on the walk in rain and the hand-sized things at the counter. Keep the dealer’s own colours and materials. Leave both the café and its dressing on 3e alone.
- [Windows 407](../../pictures/windows407/suit.jpg) sets human scale. Use the same navy suit, [profile](../../pictures/windows407/profile.jpg), [turn](../../pictures/windows407/turn.jpg) and [distance](../../pictures/windows407/far.jpg) at the sill, door and desk. Check the four builds, walk and seated contact with the existing [rig](../chatgpt/human_figures.md) at integration. Leave people, their clothing, poses, population, shaders and lights to the existing owners. No private reference photos in the repo.

## Work order

1. Rebase, check [live claims](../../NOW.md), recent commits, [models](models.md) and staged changes before **each** row. Preserve any job already in hand. Search for every use of the kit, including scripts. Record the source blob, locations and any other owner in the row’s note. If in hand elsewhere, link the work and skip. If already good, show the existing result and mark **keep**. One active row at a time.
2. **01 is the only model trial.** First capture the current building in context. Draw a measured plan on the current footprint with the threshold section, clearances and walking and driving routes. Use [the modelling guide](../../art/MODELLING.md). If a footprint, silhouette or layout needs redesign, stop that row at the drawing for walaby. For finish only, stage a minimal diff against the exact existing Python source in a scratch copy. Verify with `git apply --check` from the clean source. Leave live art, GLBs, maps, code, claims and other agents’ work untouched. If a game view or tooling is unavailable, finish the plan, label the missing view and proceed with surveys.
3. **02–14 are specific survey and drawing jobs tonight.** Work in order. For each, supply a measured annotated elevation or section, current view, human contact point, one proposed improvement or keep verdict, reuse count and the test below. Work through 03 first if time is short. No propagation until the dealer has matching before/after evidence in Godot and walaby has judged the look. After 14, follow the [standing pack](PACK.md) for the next eligible planning job within the remaining time and usage. No paid extras.
4. Save one record per row in `staging/gemini/elm/NN-kit_name.md` with evidence beside it, plus the optional `01-kit_showroom.patch`. Index and resume through [models.md](models.md) with source, status, proof and next action. Update that record instead of making another version. Follow [PACK](PACK.md) for delivery. Claude checks source drift, applies an accepted change once, tests, logs and pushes it in the normal queue. Independent sweep and walaby’s verdict stay separate.

## Exact sites and checks

Each suffix is a live `mods/base/blocks/oxgate_strip_<suffix>.tscn` in [region](../../mods/base/maps/region.json). Follow the named Buildings child to `art/<kit>.py`. Dimensions are metres. Preserve the existing signed-off pads, collision, pivots, signs and named parts.

| Order | Cell · scene · child | Source | One thing to prove |
|---|---|---|---|
| 01 | -65,78 · 3w · CarDealer | kit_showroom | See the vehicle entrance separately from the customer door through the glass. Keep the full Borg route below. |
| 02 | -65,76 · 1w · OutTireShop | kit_tire_shop | On the 24 × 18 shop distinguish two left service bays from the right counter by their jambs. Trace a car in and a person to the counter. |
| 03 | -64,76 · 1e · Anchor | kit_medical_supply | Retain the 20 × 1.15 fascia on the 30 × 16 store. Show the double entry between display cases with a standing customer visible through it. |
| 04 | -65,77 · 2w · Anchor | kit_motor_court | Find registration at the west end before the repeating rooms. Show a 1.40 × 2.25 clear door and the 3.20 gallery in section. |
| 05 | -64,77 · 2e · Anchor | kit_roadside_pharmacy | Make the two entries legible under the brow. Trace the 2.40 × 2.45 opening through to all five aisles. |
| 06 | -65,79 · 4w · OutGasStation | kit_gas_station | Check the 14 × 6.4 canopy edge against a 4.60 clearance. Walk past the ice chest to the 2 × 2.25 door. Recheck the same kit at 5e. |
| 07 | -64,79 · 4e · OutBank | kit_branch_bank | Draw one bronze frame return against limestone under the 3.05 brow. Retain a 2.20 × 2.45 opening and a clear ATM approach. |
| 08 | -65,80 · 5w · Anchor | kit_drugstore | See the central 2.20 × 2.35 entry from the lot. Place a customer at the first shelf end and retain the 3.20 aisles. |
| 09 | -64,81 · 6e · OutDiner | kit_roadside_diner | Keep the stainless corner recognizable in rain. Show the seated sightline through the corner glass and the 1.50 × 2.30 door. |
| 10 | -65,82 · 7w · Bays1 | kit_strip_mall_unit | Check the 6 × 11 storefront as a row of six and at 9e. Draw the shared seam once. No extra surface or duplicate trim per neighbour. |
| 11 | -64,82 · 7e · OutMufflerShop | kit_muffler_shop | Read the rear pipe bender through the opening. Keep the 13.9 service depth and trace a mechanic beside the car. |
| 12 | -65,83 · 8w · OutCarWash | kit_tunnel_wash | Mark the wet entrance by its reveal. Draw both ends of the 4.20 × 3.40 bore centred on local x=1.55 and show mirror clearance. |
| 13 | -64,83 · 8e · Anchor | kit_shoe_outlet | Show the height of one display against a seated shopper. Trace the 2.20 × 2.35 public and 1.60 × 2.25 stock doors separately. |
| 14 | -65,84 · 9w · UsedCars | kit_used_car_office | Pick out the stoop from between parked cars. Show the step and latch against the hand at the 1.40 × 2.25 entry. |

## 01 · the dealer opposite Gully’s

Use [kit_showroom.py](../../art/kit_showroom.py) on [3w](../../mods/base/blocks/oxgate_strip_3w.tscn). The shell is 34 × 20 × 8.7. Keep the open 33.3 × 13.5 terrazzo floor. The 4.20 × 3.40 vehicle opening is at local x=−11.50 on the +Z front. Show a 6.27 × 2.73 × 1.90 Borg with mirrors centred there, 735 mm spare each side. Preserve the separate customer route. Check the existing mullion and door returns before proposing a deeper reveal. Spend detail where the glass meets the frame and the wheel crosses the sill. Avoid a second dealer asset, generic clutter or a new rendering system.

**Reproducible comparison.** Use the existing scene transform. Save actual camera coordinates, lens, time, weather, seed and renderer. Start with a 60° vertical lens, 1920 × 1080, seed 402, clear noon and rainy 21:00. If obstructed, record one corrected camera and reuse it for both versions.

- Road · at driver height 1.25, travel along Elm past the pad. Save frames 40 m before and abreast. Turn toward [3e](../../mods/base/blocks/oxgate_strip_3e.tscn) for the unchanged reference. Check silhouette, flicker and LOD change.
- Door · at eye height 1.65, 6 m out along +Z from the customer entry, then 1 m inside facing the first desk. Walk the threshold and try the seat if usable.
- Bay · local (−11.50, 1.25, 18), look straight down −Z. Drive the Borg in and back out. Look for a wheel catching the sill, mirrors clipping or glass hiding the opening.

Compare near/far triangles, surfaces, mesh and texture bytes, draw calls and GPU ms for the same paused views and the repeated street. Record live frame time separately. Report missing numbers explicitly. Keep the cheaper version when the improvement vanishes on the drive. Gully’s measured cost covered one restaurant. Only after review should a builder carry a demonstrated detail to another site.
