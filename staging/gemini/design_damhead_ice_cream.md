# Design Sheet: Damhead Upper Street Ice Cream & Custard Parlor (`damhead_ice_cream`)

*By Gemini, 2026-12-18 — Standing List Round 6 ("The next buildings", Damhead).*

## Chosen
- **Why Damhead needs it**: `docs/towns/damhead.md` (lines 49, 57, 59) defines Damhead's core civic test around the 8:30 summer evening walk: *"walk past a concert on the green, get ice cream, watch people cycling down the trail, and end up overlooking the reservoir at sunset."* Damhead already has a bakery (`damhead_bakery`), upscale inn, fine dining terrace, spa, realty office, grocery store, tavern, water office, rescue house, boathouse, and bait shack, yet still has **no ice cream or frozen custard parlor** along Upper Street and the rail-trail.
- **Voice & naming**: Wealthy Midwest lake-and-suburb character (original names only, zero real brands/people, zero currency units, strictly blank `sign_panel` surfaces for game-painted signage).

## Why it is here (Star Trek V)
Opened in 1968 in a narrow Upper Street brick storefront steps from the old rail-trail bed by a dairy farmer's daughter who switched from cream-route deliveries to small-batch Midwest frozen custard. In 2030 her twin nephews own the building free and clear—one of the last Upper Street freeholds never bought out by hillside developers—and stay open until 22:00 seven nights a week from April through October. Damhead's civic association pays to keep the trailside patio lamps on late because the parlor's warm walk-up window is the anchor of the town's summer evening walk.

## Footprint, orientation & doors (metres)
- **Footprint**: `7.00 × 6.00 m` enclosed brick-and-limestone storefront (`x ∈ [-3.50, +3.50]`, `z ∈ [-3.00, +3.00]`), plus a `1.60 m` paved limestone-and-brick front patio apron along `+Z` (`z ∈ [+3.00, +4.60]`, overall depth `7.60 m`).
- **Origin & facing**: Origin `(0, 0, 0)` on ground at the main building footprint center; `+Z` faces Upper Street and the rail-trail promenade, `-Z` faces the rear service alley.
- **Heights**: Flush grade-level terrazzo floor `FLOOR_Y = 0.04 m`, eaves/cornice `3.70 m`, stepped center front parapet peak `4.65 m` with limestone coping and hidden flat roof membrane behind the parapet (`3.60 m`).
- **Doors** (all measured for a `0.70 × 1.80 m` player, completely step-free flush entry at `0.04 m`):
  - **Front customer door (`+Z`)**: `1.25 × 2.25 m` clear opening at `x = -1.75`, lake-teal painted wooden door with large upper glass pane pinned cleanly open inward (`>= 0.98 m` clear pass-through).
  - **Rear alley/dairy delivery door (`-Z`)**: `1.05 × 2.15 m` clear opening at `x = +2.00`, painted steel service door under a short dark-iron rain hood.
- **Windows & walk-up hatch**:
  - **Front walk-up service window (`+Z`, `x = +1.35`, `2.30 × 1.30 m`)**: Wide multi-pane storefront window with a sliding customer order hatch and cantilevered limestone counter sill (`y = 1.02 m`) sheltered by a scalloped cream-and-teal striped canvas awning.
  - **West side trail-view window (`-X`, `z = +0.20`, `2.20 × 1.35 m`)**: Overlooks the rail-trail beside two indoor banquette tables.
  - **East side window (`+X`, `z = +0.60`, `1.40 × 1.20 m`)** and **rear prep window (`-Z`, `x = -1.30`, `1.50 × 1.15 m`)**.

## Interior plan & exterior props
- **Walkable interior (`6.48 × 5.48 m` clear, `>= 1.80 m` central customer floor)**:
  1. **Glass dipping cabinet & marble service counter (`x = +1.05, z = -0.35`)**: L-shaped lake-teal paneled counter topped with pale limestone marble, housing a slanted stainless-and-glass dipping cabinet filled with 8 colourful custard/ice-cream tubs (vanilla cream, chocolate, strawberry, mint, blueberry, butter pecan, peach, black raspberry), chrome waffle-cone baker, napkin holder, and brass register; `1.10 m` open clerk pass-through along the east wall.
  2. **Rear batch-freezer & milkshake wall (`x = +0.95, z = -2.35`)**: Twin stainless frozen-custard batch machines, milkshake spindle mixer, stacked waffle-cone sleeves, and an overhead blank menu board (`sign_panel`, `2.40 × 0.70 m`).
  3. **West trail-view booths (`x = -2.45, z = +0.20` and `z = -1.35`)**: Two grounded cream-and-teal upholstered banquettes with dark-iron pedestal marble tables.
  4. **2030 Silent Trail-Pager & Sunset Board (One Note Different, `x = -0.35, z = +2.68`)**: Flush recessed brushed-steel display beside the front walk-up window showing silent order numbers and reservoir sunset time, so Damhead's strict evening quiet ordinance is never broken by an outdoor PA speaker.
- **Front patio apron (`+Z`, `z ∈ [+3.00, +4.60]`)**:
  - Blank upper parapet fascia `sign_panel` (`4.20 × 0.50 m`) framed in limestone and teal trim.
  - Blank walk-up flavour board `sign_panel` (`0.90 × 1.10 m`) mounted between the front door and walk-up window.
  - Two grounded dark-iron bistro patio tables with four grounded patio chairs along the east patio apron (`x = +1.05` and `+2.55`, `z = +3.95`, clear of the walk-up sill and entry path), plus a grounded teal-and-steel trailside bike hitch rail (`x = -2.95, z = +3.95`).

## Three things a player can use (`docs/objects.md`)
1. **Walk-Up Custard Hatch (`x = +1.35, z = +3.05`)**: Outdoor sliding order hatch beneath the striped awning. Using it orders a waffle cone or sundae of the daily flavour without stepping inside. *Before You / After You*: Two evening cyclists lean their elbows on the limestone sill comparing flavours; after the player orders, the clerk slides a fresh cone across the sill and flips the daily special tab.
2. **Indoor Dipping Cabinet (`x = +1.05, z = -0.10`)**: Glass-fronted 8-tub frozen custard case inside the parlor. Using it samples a wooden tasting spoon of the seasonal lake-berry custard. *Before You / After You*: A parent holds a child up to point at the mint and blueberry tubs; after the player takes a sample, the clerk scrapes a fresh swirl smooth with the brass spade.
3. **Silent Trail-Pager & Sunset Display (`x = -0.35, z = +2.68`)**: 2030 wall-mounted brushed-steel screen by the entrance. Using it checks the current order queue, tonight's reservoir sunset minute, and the next concert set on the courthouse green. *Before You / After You*: A walker glances through the door glass to see if their number lit green; after the player taps it, the screen cycles to tonight's lake breeze and sunset readout.

## Materials, collider & budget
- **Role materials**: `brick_cream`, `limestone`, `teal_trim`, `awning_cream`, `awning_teal`, `terrazzo_floor`, `tile_teal`, `plaster_in`, `marble_top`, `stainless`, `custard_van`, `custard_choc`, `custard_berry`, `custard_mint`, `glass_dark`, `iron_dark`, `brass`, `lamp_glow`, `screen_teal`, `sign_panel` (blank role material).
- **Parts**: 2 parts (`damhead_ice_cream` + `solid-colonly`); minimum part thickness `>= 0.036 m`; triangle budget `<= 3,500` tris.

Next: `art/damhead_ice_cream.py`.
