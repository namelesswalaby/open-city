# Open City art direction

**The target in walaby's words (2026-12-22), on Main Street's painted shop fronts:** "now THAT looks like a
fuckin properly remastered ps2 game". Hold new buildings, signs and props against this picture: simple shapes, a
painted image with a history in it, no two alike.

![Four painted shop fronts on Main, Oxgate](data/paint_main_row.png)

Walaby chose **Gully’s on Elm Street, Windows 402** on 16 December 2026. Aim for a lived-in PS2-era city. From the road you should know what a place is and how to get in. Up close you should see how people use it. Keep both views convincing while the whole sandbox runs.

| From the street | Through the door |
| --- | --- |
| ![Daylight, the gull, roof trim, glass and walk](../pictures/windows402/gullys_day_hero.png) | ![Booths, pendants and the tiled aisle](../pictures/windows402/gullys_day_lobby.png) |
| ![Night rain, the sign and the warm pavement](../pictures/windows402/gullys_rain_hero.png) | ![The menu, serving counter, cups and trays](../pictures/windows402/gullys_rain_counter.png) |

**The standard for vehicles (walaby, 2026-12-26), on the painted saloon:** "this new look should be the standard going forward". A curved outline, one painted picture for what is flat (lamps, grille, seams, trim, wear), the body colour put on by the game, and the whole unhurt body drawn in a few pieces (`"one_body"` in its figure file, `core/car_body.gd`). `art/sedan_painted.py` is the example. People follow the same idea when their turn comes. Real cars may be studied; no real badge, name or grille, and no private photo in the repository.

## When you touch an asset

1. Find the version that actually appears in play. Start with a picture of it in context. Keep the work that already gives it character, including local colours, lettering, proportions and purpose. Reuse its source, rig, parts and materials where they work. Keep private photos out of the repository. Study their proportions, construction and wear, then draw original details.
2. Check the silhouette at playing distance. Give the eye one clear feature to follow. Then show how the object is made and where people touch it. Gully’s kept its gull and red booths. The window frames have depth, the glass catches sky, cups stand on the counter and light falls where customers walk. A different business should have its own story and palette.
3. Put geometry where it changes the outline, catches light or explains movement. Use a few deliberate tones to separate materials. Paint what is flat into one small image instead of modelling it ([rule 5](MODELLING.md): geometry for what a player touches, an image for what they only see). Use cheap shading before real lights. Keep distant shapes simple. Preserve doors, seats, contact points, collisions, streaming and mod hooks.
4. **Show one finished example in Godot before repeating it.** Match the old and new camera, time, weather and seed at up to 1920 × 1080. Show the approach and close view, check daylight and wet night, then use the object in play. Look for popping, clipping, unreadable signs and detail that flickers in motion. Keep evidence and open questions with the change.
5. Measure the cost where it repeats. Record triangles near and far, surfaces, new texture or mesh storage and the change in draw calls and GPU time for the same view. Compare a crowd, traffic or a street where appropriate. Separate a paused rendering comparison from live frame rate. Windows 402 added about 0.07 ms at the street and 0.24 ms inside on the Windows RTX 3060. Those numbers describe one restaurant.

## Applying it across the city

- **People come next.** Make the same person recognizable at several builds. Separate body fat and muscle from identity and clothing, with room for eating and exercise to change them later. Show how cloth sits on the shoulders, waist and legs. Check the face, profile, walk, seated pose and the distant silhouette. Preserve the common skeleton and the single surface. See [human figures](../staging/chatgpt/human_figures.md).
- **Vehicles** need distinctive profiles, believable wheel wells, glass, lamps and an interior that fits the occupants. Check the moving wheels and the view from the seat.
- **Buildings, interiors and street props** should agree at human height. Look at thresholds, thickness, fixings and signs of use where someone would stand. **Landscape** needs recognizable masses from the road and varied edges where paths meet it.

Use [the modelling guide](MODELLING.md) for construction and budgets. The [Gully’s model](oxgate_gullys.py) and [finish](../mods/base/scripts/gullys_finish.gd) show one implementation. Apply this brief within the assignment in [NOW](../NOW.md), one asset at a time. It changes no assignments or gameplay rules.
