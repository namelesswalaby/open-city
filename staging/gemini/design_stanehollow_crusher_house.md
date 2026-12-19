# Design Sheet — `stanehollow_crusher_house` (Stanehollow 1954 Quarry Stone Crusher & Screening Tower)

## Why it exists
The canonical Stanehollow lore (`mods/base/lore/city.md:665–671`) describes **The Old Hole** and the working quarry beyond: *"Built: a dirt track on the floor of a worked-out pit, tin sheds, **a crusher at the working face beyond.**"* This heavy concrete, galvanized-tin, and structural-steel crusher and screening tower crushes raw quarry limestone into graded road-stone and loads outbound lorries directly through twin drive-under chutes.

## Already there (Stanehollow)
- **Existing models (`art/` & `mods/base/models/`):** `stanehollow_bakehouse`, `stanehollow_borg_forge`, `stanehollow_chapel`, `stanehollow_depot`, `stanehollow_feed_mill`, `stanehollow_firehouse`, `stanehollow_garage`, `stanehollow_institute`, `stanehollow_lime_kiln`, `stanehollow_merrock_house`, `stanehollow_post_office`, `stanehollow_pub`, `stanehollow_quarry_station`, `stanehollow_schoolhouse`, `stanehollow_station`, `stanehollow_stone_sawmill`, `stanehollow_store`, `stanehollow_tea_hut`, `stanehollow_village_hall`, `stanehollow_weighbridge`, `stanehollow_works_shops`, plus `stone_*`.
- **Lore (`mods/base/lore/city.md:665–671`):** Working limestone quarry face and industrial crusher plant beyond the worked-out pit.
- **Gap filled:** The canonical quarry stone crusher and screening tower has no model yet.

## Footprint & massing
- **Overall bounds:** `~17.8 × 10.6 × 13.5 m` (`+Z` lorry loading approach front, `-Z` quarry pit rear, origin `(0, 0, 0)` on ground at center).
- **Concrete drive-through aggregate bunker base (`-5.20..+5.20 m` X, `-3.40..+3.40 m` Z):** Three heavy reinforced concrete piers framing **two wide open drive-through truck loading lanes** (`3.90 m` clear wide × `4.45 m` clear high) beneath tapered steel hopper funnels & clamshell discharge gates, guarded by yellow-and-black steel crash bollards.
- **Two-tier Galvanized Crusher & Screening Tower (`y = 4.60..13.45 m`):** Corrugated galvanized-steel aggregate storage bins (`y = 4.60..9.20 m`) crowned by a narrower jaw-crusher & vibrating-screen penthouse (`9.20..13.45 m`), exterior steel inspection catwalks with safety railings, and twin rear steel dust-cyclone collectors (`-Z`).
- **West Inclined Steel Feed Conveyor & Primary Dump Hopper (`-8.70..-3.40 m` X):** Grounded concrete-and-steel rock dump hopper filled with faceted grey limestone chunks feeding an inclined truss conveyor gallery supported on grounded steel trestle bents up into the crusher headhouse.
- **East Quarry-Stone Operator Control Cabin (`+5.40..+8.40 m` X, `-2.20..+2.20 m` Z):** Coursed grey limestone control cabin with angled steel viewing window, open `+Z` doorway, lever console, and sloped tin roof.

## Doors, stairs & interior
- **Drive-through loading bays (`+Z` to `-Z`):** Two unobstructed `3.90 × 4.45 m` truck lanes straight under the aggregate hoppers.
- **Operator Control Cabin (`+Z`):** Open `1.15 × 2.15 m` step-free doorway (`y = 0.04 m` floor) into a walkable stone cabin housing a steel chute-lever & breaker console and hanging warm cabin lamp.

## Parts, colliders & signs
- **Parts (2):** `stanehollow_crusher_house` (visual) + `solid-colonly` (concrete piers, bollards, crusher tower, feed hopper, trestle bents, control cabin walls & console — both drive-through loading lanes completely unobstructed).
- **Signs (blank `sign_panel`, zero text/brands):**
  1. Wide yellow-and-black framed overhead clearance & aggregate signboard (`5.20 × 0.60 m`) mounted proudly on the `+Z` bunker fascia above the two truck bays.
  2. Safety & stone-grade notice board (`1.28 × 0.82 m`) on the `+Z` front wall of the east operator cabin.
- **Target budget:** `<= 5,500` triangles; minimum thickness `>= 0.03 m`.
