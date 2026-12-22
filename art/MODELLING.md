# Modelling log

Start with the [approved visual reference and in-game checks](ART_DIRECTION.md) for new work and revisions.

How Open City's models are made, and what was learned making each one. The point of
keeping this is that the next model, and the next project, starts from what worked.

Every model is three things kept together:

| What | Where | Why |
|---|---|---|
| The script that builds it | `art/<name>.py` | The model can be rebuilt, changed and reviewed like code. Raising the detail later is an edit, not a redo. |
| The numbers | `art/data/<name>.json` | Triangles, size, parts, joints, colour roles, build time. Written by the build, never by hand. |
| A picture | `art/data/<name>_front.png`, `_back.png` | So the log can be read without opening anything. |

The model file itself goes to `mods/<mod>/models/<name>.glb`, where the game loads it
straight from disk.

## How to build

    python art/build.py            # every model
    python art/build.py person     # one

Needs Blender (found automatically in the usual places, or set `OC_BLENDER`). Blender runs
with no window. Nothing else is needed: no add-ons, no manual steps.

## The rules every model follows

1. **Metres, Z up, facing Blender's -Y** (the front view shows the model's face). In the game
   that is +Z, the way vehicles already point. +X is the model's own left.
2. **Rests on the ground at Z = 0, centred on the origin.**
3. **Anything that moves or comes off is its own object**, named in lower_snake_case, with
   its **origin at the joint it hangs from** (shoulder, hip, hinge, axle), parented to what it
   hangs from. This one rule gives animation (rotate the object) and destruction (unparent
   the object) with no skeleton and no keyframes.
4. **Colour by role.** Materials are named for what they are ("skin", "shirt", "paint",
   "glass"), not for a colour. The game recolours roles per object, so one model is many
   people or many cars.
5. **Geometry for what a player touches, a painted image for what they only see** (walaby,
   2026-12-22: "if these are buildings we cant enter, what do we gain by making them out of
   geometery"; this replaces "no textures (yet)").
   - **Detailed 3D is kept for physics objects** (walaby, the same day: "we can reference more detail in those
     images than we can a bunch of expensive triangles. 3d objects like that should be reserved for physics
     objects to keep the budget down"): cars, props you can knock over, throw, break or pick up, and people.
     The scenery round them is simple shapes with painted detail. The look to match is the painted hardware
     store, `oxgate/look-test`.
   - **A person can repaint it** (walaby, the same day: "its much easier for a human artist to come along and
     update the flat panels if we want hand work done"). Every painted model keeps its image as a plain PNG with
     the front whole and the right way up, and its layout does not move between builds. A picture painted by hand
     wins over the script's and no script ever writes over it (`art/hand/`, being built in `oc_painter.py`).
   - **Windows** (walaby, the same day): a shop you can walk into gets real see-through glass on the ground
     floor ("Yes, all of them", for Main). Its cost is measured on Main's first painted block, and each script keeps
     a switch back to a painted window. Upstairs stays painted, and a real second floor is
     decided "on a case by case basis": say what a player would do up there, and ask. Far versions are always painted.
   - **Geometry**: the outline, whatever sticks out (cornice, awning, porch, sign box), the
     doorway, whatever a body bumps into, climbs or hides behind, and rooms you can walk into.
   - **Painted**: everything flat. Bricks, siding, upper windows and their frames, sills, trim,
     stains, sun fading, grime at the ground, lettering, road paint.
   - **A building or floor nobody can get into is a plain shape with painted walls.** That holds
     for the upper floors of a building whose ground floor is the only one open.
   - The image is small (512 across, 1024 for a big one) and painted by our own script; a street of
     shops can share one of 2048. Walls repeat a small shared tile (brick, siding, stone, shingles), so a
     sheet's room goes to the front, the windows and the sign. Share walls, never signs or stains: a kit piece leaves its sign
     blank for each shop's own. Paint shade and grime, never sunlight: our sun is real. No
     photographs and no picture from another game. Each colour kept as its own material is a surface
     of its own, and each surface is a draw, so one image takes the place of many.
   - Keep a separate role only where the game recolours, lights or breaks that part (rule 4).
   - Small polygons still matter where a big flat face would swing instead of snap.
6. **A model of only boxes has no far level unless it is given one** (Windows 129). Godot's
   importer thins a mesh by merging corners whose normals are within 60 degrees, and a box's
   edges are 90, so it cannot thin one. Either set that mesh's `lods/normal_merge_angle` to 91 in
   its `.import` (`_subresources`, keyed `<file>_<mesh>`) and look at it from 150 m first (thin
   plates fold and merged corners go dark), or build a `<name>_far` model in the same script and
   switch between them with visibility ranges in the scene (`station_open`).
   `python tools/model_audit.py` lists every model whose far level keeps too much, and every one
   placed in a scene with no solid.

## Budgets (seeds, to be revised as models are made)

| Thing | Triangles | Notes |
|---|---|---|
| Person | 150-300 | 204 used |
| Car | 600-1000 | 1012 (sedan, second pass), 884 (pickup), 984 (van). Raised from 300-600: the car is what you look at most, and only a few dozen are ever in view. |
| Street prop | 20-120 | 64 to 94 used (trees, lamp posts) |
| Furniture | 50-230 | 60 (bunk) to 228 (stocked shop shelving); most about 100. A room holds a dozen, a big shop forty. |
| Building nobody can enter | about 600, a tower 1,000 | 1 or 2 surfaces. Rows for buildings: third numbers, 2026-12-22, after San Andreas was measured (median 584 over 1,834 outdoor buildings, about 33 pixels a metre up close) and [painted buildings](../docs/lessons/painted_buildings.md); the frame measurement still to come may move them. |
| Building with rooms you walk into | up to 2,500 for a shop, 8,000 for a big one, rooms counted | Outside 2 surfaces; inside up to 4, as its own node, so the street can hide it past about 40 m. |
| Any building, far away | about 100; a whole block merged into one, 2,500 | 1 surface. Nearly every building has one, built by the same script. San Andreas swapped at 140 m. |
| Light aircraft | 600-900 | 696 (plane), in eleven parts. A guess at a range from one model. |

## Helpers (`art/lib/oc_build.py`)

- `oc.reset()` empties the scene.
- `oc.mat(role, "#rrggbb")` makes a material named for its role.
- `oc.Part(name, origin, parent)` makes an object whose origin is its joint. Geometry is
  given in **world** metres, so a script reads as a list of measurements:
  `part.prism(bottom, top, material)` with each end as `(centre_x, centre_y, z, width, depth)`
  makes a box that can taper and lean; `faces={"back": hair}` paints single faces.
- `part.loft((y, z_bottom, z_top, half_width), (y, ...), material)` is a box stretched
  between two cross-sections of something lying along Y: a bonnet that slopes to the nose.
- `part.beam((x, y, z), (x, y, z), width, height, material)` is a box between any two
  points: a forearm reaching forward and inward, a strut, a rail. `end_width=` and
  `end_height=` taper it. (Added for the driver: `prism` and `loft` can only lean one way.)
- `part.plate(x, outline, thickness, material, side)` is a flat panel of any outline standing
  in the Y-Z plane: a wing with the wheel arch cut out. `oc.arch(y, z, radius, start, end,
  steps)` gives the points of the arch for the outline.
- `part.lathe((x, y), [(z, radius), ...], sides, material)` makes a turned shape: a trunk,
  a tree's crown, a post. A radius of 0 is a point. `material` can be a list, one per band,
  bottom up. `turn=` twists each ring from the last, `lean=` drifts the centre as it rises,
  `squash=` flattens it one way; together they stop a shape looking machined.
- `oc.marker(name, (x, y, z), parent, turn=degrees)` is a named point with no geometry (an
  empty): where something attaches, such as a rider's foot. The game gets a Node3D of that
  name; the record lists it under "markers".
- `oc.export(name, parts)` writes the `.glb` and the numbers. One script may build several
  models: call `oc.reset()` before each.
- `oc.preview(name, size)` renders the two pictures. `middle=(x, y, z)` says where to
  look, for a model that is not built round its zero (the driver reaches forward of it).
- `oc.Part(..., lean=degrees)` tips the finished part about its own X axis, round its
  joint. Model the thing lying flat, give its geometry (and whatever hangs from it) as it
  is before the tip, and the part's own axes are tipped with it: a steering wheel built
  like a plate on a table still turns about its own up axis once it is leaned at a driver.
- `oc.front_seat(part, seat_point, material)` is a cushion, a back and a headrest for
  someone whose seat point is given; `oc.binnacle(part, seat_point, waist, material, dial)`
  is the instrument hump beyond the steering wheel with two pale dial faces. Both are
  placed from the same seat point the vehicle file gives the game, so a car's inside is
  built round where its driver actually is.

---

## Models

### person (2026-12-02) — the first model

![front](data/person_front.png) ![back](data/person_back.png)

**What it is:** a 1.75 m adult, 204 triangles, 11 parts: hips, torso, head, and for each side
upper arm, forearm (with the hand), thigh, shin (with the foot). Five colour roles: skin,
hair, shirt, trousers, shoes.

**Joint heights used (m):** ankle 0.08, knee 0.48, hip 0.90, waist 1.04, shoulder 1.44,
neck 1.50, top of head 1.75; elbow 1.14, wrist 0.87, fingertips 0.76. Shoulders 0.53 apart,
hips 0.18 apart.

**What was tried and what worked**
- *Every part is a tapered box* (wider at the top of a limb than the bottom). Twelve
  triangles each. The taper alone is enough to read as a limb rather than a plank.
- *Hair is two things:* a cap on top of the head, and the back face of the head painted with
  the hair material. No extra geometry for the back.
- *Hands and feet are not separate parts.* They are extra boxes inside the forearm and shin
  objects. Fewer joints to animate; a severed forearm takes its hand with it, which is right.
- *Built right first run.* Giving every measurement in world metres and letting the helper
  subtract the joint position meant no mental arithmetic and no misplaced parts.
- *Walking with no animation data works.* The game swings thighs and upper arms on a sine
  wave driven by how far the body actually moved, and folds the knee while that leg comes
  forward. At 240 lines it reads as a walk. Stride 0.75 m per step looked natural at 1.6 m/s.
- *One model, many people:* shirt, trousers, hair, skin and shoes are each picked from a list
  in the pedestrian's data file. Five lists of 3-8 colours give thousands of combinations.

**What did not work / watch out for**
- The face is blank. With no textures there is nothing to say which way a head faces except
  the hair on the back. Eyes need either a texture or two tiny dark boxes.
- Shoulders are square boxes; a raised arm shows a gap at the armpit from some angles.
- Everyone is the same height and build. A per-person scale (0.92-1.06) would fix that
  cheaply; a second build of the script with different measurements would do it properly.
- The preview renderer (Workbench) works with no window on Windows; that was not certain
  beforehand.

**Numbers:** see `data/person.json` (20.8 kB file, 1.6 s to build).

### sedan (2026-12-02): the first car, in 19 parts

![front](data/sedan_front.png) ![back](data/sedan_back.png)

**What it is:** a four-door saloon, 596 triangles, 19 parts: chassis (floor, sills, pillars,
roof, seats), bonnet, boot lid, windscreen, rear window, four doors (each with its own
window), two headlights, two taillights, two bumpers, four wheels. Nine colour roles: paint,
roof, glass, trim, interior, headlight, taillight, tyre, hub. Wheels sit at x = +/-0.80 m.

**What was tried and what worked**
- *Panels are separate objects, each with its origin where the real one hinges* (bonnet at
  the scuttle, doors at their front edge, boot at the rear window). Nothing opens yet, but
  the day doors open it is one rotation, and a panel knocked off spins off from the right place.
- *The chassis is what is left when everything is gone.* It was modelled first as a complete,
  ugly car (floor, pillars, roof, seats, engine block), then the panels were hung on it. A
  stripped car still looks like a car, not a hole.
- *Wheels ride the physics wheels.* The game moves each modelled wheel under its physics
  wheel, so they spin and steer and follow the suspension with no animation.
- *Two-tone by role.* The roof has its own role, so a police car is the same model with
  paint black and roof white, and lamps on top added by the game.
- *Lamps are roles, not lights.* "headlight" and "taillight" surfaces are made to glow by
  the game; losing a headlight dims the beam on that side.
- *Collision stays simple.* The game keeps two plain boxes for the body. The model is only
  looked at, and hits are assigned to the nearest part by its bounding box.

**What did not work / watch out for**
- No wheel arches: the wheels sit against a flat side. The biggest single thing that would
  make it read as more of a car. Costs about 40 triangles a side.
- The bonnet and boot are flat slabs and the nose is a box. A sloped nose and a crease along
  the side would add shape for very few triangles.
- Glass is see-through because the game makes the "glass" role so; in Blender's preview it
  is solid.
- Nearest-bounding-box hit assignment needed a tie-break (smallest part wins) or a lamp could
  never be hit: it sits inside the bumper's box.
- 596 is at the top of the budget and nearly half of it is the four wheels (8-sided). A
  far-away version with 6-sided wheels and no interior would be about 300.

**Numbers:** see `data/sedan.json`.

### Buildings: detail made in code, not in Blender (2026-12-03)
Not a model file: `core/building_detail.gd` builds it for every building from its size,
colour and place. Logged here because the lessons are modelling lessons.

| Piece | Triangles | Notes |
|---|---|---|
| Pitched roof with eaves, undersides, gable ends | 12 | Changes the outline; the single best value. Ridge runs the long way; rise is a fifth of the span, 1 to 3.2 m. |
| Chimney and cap | 24 | Only on house-sized roofs, three in four of them. |
| Flat roof cap | 12 | One slab 15 cm wider than the walls: a cornice from below, a parapet from above. |
| Rooftop units, stair hut | 12 each | One to three units; a hut on about half. |
| Tower plant room and mast | 36 | Gives the skyline a top. |
| Band round the foot | 12 | One box 6 cm proud of the walls. |
| Door, frame, step, porch | 36 to 48 | On the wall nearest the street. |
| Shop front (glass, posts, door, sign band, awning) | 100 to 140 | Posts every 2.6 m. |
| Window sills, lintel shadow, glazing bars | 0 | Painted by the wall shader. |
| Kerb, paving joints, crossings, stop lines | 0 | Painted by the ground shader. |

What worked:
- **One mesh per building, colour per corner.** However many pieces, one draw. Colours
  stored in a mesh are read as light, not paint: convert with `srgb_to_linear()` or
  everything comes out pale.
- **Pieces that sit proud by different amounts** (4, 6, 8 cm) never flicker against each
  other. Two at the same depth do.
- **Pick from the name and place, not at random,** so every machine and every visit agrees
  without sending anything.
- A roof laid out along x and then mirrored to run along z turns its faces inside out; swap
  top and underside colours (or re-wind) for the other direction.

Cost: about an eighth of the frame rate on a full street (660 to 574 frames a second at
1280x720), from roughly 220 extra draws in view.

### Street things: three trees and two lamp posts (2026-12-03)
`art/street.py`. One part each, because they stand still and there are hundreds of them.

| Model | Triangles | Size | Roles |
|---|---|---|---|
| `tree_oak` | 94 | 8 m, crown 5.5 m across | bark, leaves, leaves_dark |
| `tree_pine` | 92 | 10 m, 4.6 m across at the foot | bark, leaves, leaves_dark |
| `tree_poplar` | 66 | 11 m, 2.4 m across | bark, leaves, leaves_dark |
| `lamp_post` | 76 | 6 m, arm 2 m to the front | metal, lamp |
| `lamp_lot` | 64 | 4.2 m, the same all round | metal, lamp |

How the game uses them (`core/batch.gd`): the model is flattened into one mesh with its
colours painted on the corners, and every copy in a block is drawn in one go. Each tree
is scaled to its own height, turned, made a little fatter or thinner, and given its own
leaf colour; the "lamp" role is kept as a surface of its own so it can glow at night, and
the light is hung just under its middle, so moving the lens in Blender moves the light.

What worked:
- **A darker underside** (`leaves_dark` on the lowest bands) does more than extra
  triangles would. From the street you mostly see a tree from below.
- **Twist every ring** (`turn=`) and squash the crown slightly. A 6-sided crown with
  straight seams looks like a lampshade; twisted, it looks grown.
- **One clump off to the side** breaks the ball outline of a broadleaf for 13 triangles.
- **Conifer skirts start at a small ring, not a point,** underneath, so there is a dark
  face to see from the ground; each skirt's tip hides inside the next.
- **Make thin things stouter than real.** At 240 lines a true 10 cm pole breaks into dots
  a block away. The street pole is 14 to 20 cm, the arm 13 cm; it reads as a pole.
- **A lamp's lens must show from the side.** A lens only on the underside of the head
  cannot be seen from the pavement; a shallow bowl under the cover gives a bright strip.
- **Sink the foot 30 to 40 cm below zero** so the thing still meets the ground on a slope.
- Build a tree at any convenient height: the game divides by the model's height.
- Tinting: the game multiplies the leaf roles by each tree's colour and keeps the
  difference between them, so `leaves_dark` should be the same hue as `leaves`, only darker.

What it cost and saved: 432 lamp posts near the player used to be 864 separate draws and
are now 66 batches; a wood of 64 trees is 2 or 3 draws. A drive across the island went
from 574 to about 730 frames a second at 1280x720, with more to look at.

Not done yet: bins, benches, signs, a bus shelter (still boxes); tree models in the far
view (each far tree is one box, as slim as its kind).

### sedan, second pass (2026-12-03): arches, slopes and trim

![front](data/sedan_front.png) ![side](data/sedan_side.png)

1012 triangles (was 596), the same 19 parts with the same names and joints, so nothing in
the game had to change. One new role, "plate".

| Added | Triangles | Notes |
|---|---|---|
| Wheel arches: 4 wing plates, the bite in each rear door, 4 dark wells | about 250 | The single biggest change to how it reads. |
| Bonnet sloping to the nose, boot sloping to the tail | 0 | Same boxes, ends at different heights. |
| Rub strip down each side | 96 | Breaks up the slab side; lines up across doors and wings. |
| Door handles, mirrors | 72 | Tiny, but they give the eye a scale. |
| Number plates | 24 | On the bumpers, so they come off with them. |

What worked:
- **An arch is a hole plus a shadow.** Cut the arch out of the panel and put a dark slab
  behind it. The tyre then sits in shadow instead of against paint. Without the slab the
  hole just shows the painted tub.
- **Arch radius 8 cm more than the wheel.** Less and the gap vanishes at 240 lines.
- **The rear arch belongs to two parts.** On a four-door car it starts in the back door
  and finishes in the rear wing, so the door's outline has a bite out of its corner. The
  two outlines share the same arch points, so they meet exactly.
- **Slope by section, not by sculpting.** Describing the body as cross-sections along its
  length (`loft`) makes a sloping bonnet a matter of two numbers.
- Lower the headlamps when the nose drops, or they stick up above the bonnet line.

Watch out for:
- A panel of any outline should be a closed solid (front, back and rim). Blender works out
  which way faces point from closed shapes; an open sheet can come out inside out.

### pickup (2026-12-03): the second vehicle

![front](data/pickup_front.png) ![back](data/pickup_back.png)

884 triangles, 17 parts: chassis (frame, engine bay, cab, bed floor and walls), bonnet,
two doors, tailgate (hinged along its bottom edge), windscreen, rear window, two bumpers,
four lamps, four wheels. 4.9 m long, bed 1.64 m wide and 2.1 m long inside, floor 0.78 m up.

What worked:
- **Model what will be used.** The bed is a real hollow with a floor and thick walls, and
  the game's collision boxes are measured from the same numbers, so a crate dropped in
  lands on the floor you see and stays between the walls you see.
- **The game hangs the body from the wheels.** Axles are always 0.34 above the model's
  zero, whatever the wheel size. A bigger wheel lifts the whole body, so model the body
  relative to the axle, not the road.
- **A blunt nose and an upright cab back** are what say "truck"; the same slopes as the
  saloon made it look like a car with a hole in it.
- Thick bed walls (14 cm) with the arch cut right through read well from above and behind,
  which is where you see a pickup from when you drive it.

Not done: the tailgate does not open; when it is knocked off, the invisible wall across
the back of the bed stays.

### street things (2026-12-03): bench, bin, hydrant, post box, sign, bus shelter

![bench](data/bench_front.png) ![bin](data/bin_front.png) ![hydrant](data/hydrant_front.png)
![post box](data/post_box_front.png) ![sign](data/sign_front.png) ![shelter](data/bus_shelter_front.png)

`art/street_things.py`. One part each: bench 96 triangles, bin 82, hydrant 104, post box
60, sign 60, bus shelter 132. Drawn in batches like the trees and lamp posts, a dozen or
so to a block.

What worked:
- **Decide the front first.** Each thing's front (-Y in Blender) is the side you use it
  from: you sit facing it, the slot is on it, the shelter opens on it. The game then only
  needs one word per kind ("road", "pavement", "traffic") to turn it the right way on any
  street.
- **Sink the foot.** Bins, hydrants, posts and plinths start 15 to 20 cm under zero, so
  on a sloping pavement nothing shows a gap. The bench cannot (its legs are the look), so
  it leans with the ground instead (`"tilts"` in its data file).
- **Colour by role, tint by copy.** The bin's body, the hydrant, the sign's face and the
  shelter's name band are roles the game tints per copy from a short list in the data
  file. Four colours of sign from one 60-triangle model.
- **Two-colour detail from a second box.** The sign's bar, the post box's slot and notice,
  the hydrant's cap are thin boxes standing a centimetre or two proud of the face. No
  textures needed, and they survive the coarse picture.
- **Glass as its own role.** The shelter's panes are kept as a separate surface when the
  model is flattened, so the game can give them a see-through material.

Watch out for:
- Anything thinner than about 9 cm (the sign's pole) breaks into dots a block away, the
  same lesson as the lamp post.
- A lathe that does not end at radius 0 is open at that end: fine under the ground or
  inside something else, a hole anywhere you can see.

### person, second pass (2026-12-03): a face, hair to choose from, a belt

`art/person.py`. 528 triangles in the file, 17 parts: the 11 body parts as before, plus
six pieces that hang from the head (short hair, long hair, a bun, a big top, a peaked cap,
a beard). The game keeps one hair piece and maybe the beard, so a person on screen is
about 330 to 380 triangles.

What worked:
- **A face from six small boxes.** Eyes, brows, mouth and ears are boxes standing about a
  centimetre proud of the skull, each in its own colour role; the nose is a wedge. No
  texture. At the game's coarse picture the eyes and mouth read from about ten metres and
  the rest is just "a head", which is right.
- **Variety by swapping pieces, not by more models.** Each hair style is a separate part
  with its origin at the neck, like the head's own. The figure file lists them as
  "variants"; the game deletes all but one. Six styles times six hair colours times five
  skins from one model.
- **Silhouette first.** Long hair to the shoulders, a bun, a peaked cap and a tall top all
  change the outline, which is what you see of a pedestrian most of the time. The beard
  and the brows only matter close up.
- **Width and height from the game, not the model.** The game stretches the whole figure a
  little (wider: x; taller: y and z together). Because every limb swings about the x axis,
  stretching x alone never bends a limb out of shape.

Watch out for:
- Anything hanging from a part must share that part's origin, or it swings about the
  wrong point when the head lolls.
- Dark eyes on dark skin nearly vanish. Not fixed: the eye role could take a lighter
  colour for darker skins.
- A preview picture of this model shows every hair piece at once and is useless; look at
  it in the game (`-- --host --people`).

### van (2026-12-03): the third vehicle

![front](data/van_front.png) ![back](data/van_back.png)

984 triangles, 17 parts: chassis (frame, engine bay, cab, the load space's two flat sides,
roof, corner posts), bonnet, two cab doors, two back doors (hinged at the corners),
windscreen, two bumpers, four lamps, four wheels. 4.9 m long, 1.95 m wide, 2.1 m tall.
Built first time from `art/van.py`, which is the pickup's script with the measurements
changed: that is what the scripts are for.

What says "van" and not "tall car":
- **Flat, upright sides from sill to roof** and a roof at one height from the windscreen
  to the tail. No waist line, no taper.
- **A nose a third the length of a car's** (0.6 m) and a tall windscreen that leans back
  only 0.57 m over its 0.96 m height.
- **No glass behind the cab doors.** One big blank panel each side, with a dark rubbing
  strip to break it up, and the outline of a sliding door on the kerb side (two thin
  strips and a handle: 36 triangles, and it is the first thing you read from the side).
- **Tall thin tail lamps on the corner posts**, either side of two plain doors each with
  a small pane.

Lessons:
- The game puts the wheels the same distance ahead of and behind the middle, so the
  axles must be symmetric in the model (here -1.6 and +1.6) or the wheels sit off their
  arches. The first sketch had the front axle further forward; caught on paper, not in
  the game.
- The front arch decides where the cab door can start. With the axle at -1.6 and a 0.47
  arch the door starts at -1.10; the gap between it and the windscreen pillar became a
  small fixed pane, which vans have anyway.
- The load space's side is one plate with a dark inner face, so when a back door is
  knocked off you look into a dark box, not through the van.

Not done: the back doors and the sliding door do not open; the load space cannot be
loaded (its solid shape is one box).

### pistol, smg, shotgun (2026-12-03): the first things held in a hand

![pistol](data/pistol_side.png) ![smg](data/smg_side.png) ![shotgun](data/shotgun_side.png)

In the game: ![held](data/held_shotgun.png) ![eyes](data/held_pistol_eyes.png)

`art/weapons.py` builds all three in one go. One part each, four colour roles (`metal`,
`grip`, `wood`, `dark`). Pistol 96 triangles and 26 cm; submachine gun 108 and 68 cm with
its wire stock; pump shotgun 120 and 1.15 m. Generic shapes, not copies of any make.

What makes each read at 240 lines:
- **Pistol:** a slide longer than the grip is tall, a grip raked back, and a trigger
  guard. Without the guard it is an L-shaped block.
- **Submachine gun:** a stick magazine *ahead of* the grip and a thin rod of a stock.
  Two things hanging under a box is the whole silhouette.
- **Shotgun:** length, and two colours: a brown stock, a brown pump half-way along a
  dark barrel. The tube under the barrel is one box and is what makes it a pump gun.

The rule that made the game side simple: **the model's zero is where the hand grips
it, and the muzzle points along the game's +Z.** The game puts the zero at the hand
and keeps the model level; nothing else is measured per weapon except where the muzzle
is, which the script already knows.

Lessons:
- **Build a held thing to the figure's reach, not to life.** The person's shoulders are
  0.53 m apart and an arm reaches 0.62 m; a real person is narrower with longer arms.
  With the shotgun's stock on the right shoulder its pump is 0.95 m from the left
  shoulder, so the left hand stops 0.33 m short and rests in the air beside the
  receiver. From behind and from the side it reads as two hands on a long gun; from the
  front you can see the gap. A pump no more than 0.25 m ahead of the grip, or a gun
  held across the body, would close it.
- **Sizes a little over life** (a 26 cm pistol) are right: at 3.5 m behind the player
  the pistol is still only about six pixels long.
- **Arm poses are worked out, not guessed:** `tools/arm_pose.py` takes the point a hand
  should be at and prints the shoulder and elbow angles. Three poses took one run.
- In the first-person view a long gun has to sit well ahead of the camera (0.74 m for
  the shotgun, 0.5 m for the pistol) or its stock fills a quarter of the screen.

Not done: no hands or arms in the first-person view; nothing moves on the models (no
slide, no pump); fists show nothing.

**Numbers:** `data/pistol.json`, `data/smg.json`, `data/shotgun.json` (about a second
for all three).

### driver (2026-12-03): someone at the wheel

![driver](data/driver_front.png) ![driver side](data/driver_side.png)

In the game: ![at the wheel](data/drivers_at_the_wheel.png) ![van](data/driver_van_side.png)

`art/driver.py`. One part, 204 triangles, four colour roles (`skin`, `hair`, `shirt`, and
`wheel` for the steering wheel and its column). A driver **from the waist up**: a torso, a
head with hair, two sleeves down to the elbows, two bare forearms in to a steering wheel,
hands on its rim. No legs: below the waist line a car's doors and its dark inside hide
everything, even with a door off.

The rule that made the game side simple, the same as for guns: **the model's zero is the
one point the game has to place.** Here it is the seat point: on the car's waist line
(where the glass starts), under the driver's spine. A vehicle file gives one position,
`"seat"`, and the same model fits a saloon, a pickup and a van.

Lessons:
- **The steering wheel belongs to the driver, not the car.** Hands in the air in front of
  a torso read as nothing; hands on a dark ring read as driving, at any distance. A parked
  car has no wheel and nobody notices.
- **Check the reach against the windscreen.** The wheel is 0.45 m ahead of the seat point
  and 0.25 m above it. A saloon's screen leans back a metre for every metre it rises, so
  with the seat 0.33 m ahead of the car's middle the wheel and hands stuck out through the
  glass. Rule of thumb: seat point at least 0.5 m behind the glass at wheel height.
- **Glass decides whether an interior exists.** At 53% opaque the driver was a smudge
  from the front; at 35% (`#8fb4c858`) a head and shoulders read in every cab and the
  glass still looks like glass. The dark seats show a little more too.
- **One mesh, shared materials.** A driver is one node, not a figure in fifteen parts,
  and drivers in the same colours share their materials, so forty cars of traffic add
  forty small meshes and a handful of materials.

Not done: the driver does not turn the wheel, lean, or look round; no passengers; the
player's first-person view from the driver's seat (the driver is simply hidden from its
own eyes).

**Numbers:** `data/driver.json`.

### driver, second pass (2026-12-03): parts that move, and the view from the seat

![driver](data/driver_front.png) ![from above the seat](data/driver_seat.png)

From the driver's seat (V while driving): ![seat](data/seat_view.png) ![looking down](data/seat_view_down.png)

![turning left](data/seat_view_turning.png) ![van](data/seat_view_van.png)

From outside: ![wheel turned](data/driver_wheel_turned.png) ![seats](data/seats_from_outside.png)

`art/driver.py`, now nine parts and 276 triangles (was one part, 204). The game
(`core/vehicle.gd`) looks for parts by name and moves the ones it finds; a model without
them is still a driver who just sits there.

| part | zero | what the game does |
|---|---|---|
| `body` | the seat point | nothing |
| `head` | between the eyes | the seat view's camera goes here; the head is not drawn for the player looking out of it |
| `wheel` | the hub | turns about its own up axis with the steering, 75 degrees at full lock (`"wheel_turn"`) |
| `hand_l`, `hand_r` | where the rim runs through the fist | nothing: they hang from the wheel, so they go round with it |
| `upper_l`, `upper_r` | the shoulder | pointed at the elbow |
| `fore_l`, `fore_r` | the elbow | moved to the elbow and pointed at the hand |

The wheel is 30 cm across with eight flats, a bar across and one spoke down, leaning 20
degrees back from upright. The arms are bent by sums, not by an animation: shoulder and
hand are known, the two lengths are fixed, so the elbow lies on a ring; the game takes the
point of that ring on the side the model's own elbow is.

Lessons:
- **A round thing that turns has to be round.** The old rim was a rectangle of four bars,
  34 by 23 cm. Standing still it read as a steering wheel. Turned 75 degrees it would have
  read as a picture frame. Eight flats is the least that reads as a wheel while turning;
  the spoke is what shows that it has turned at all.
- **Build it flat, then lean it.** The wheel's turning line is its own up axis, whatever
  angle the column is at, because the lean is the part's rotation, not baked into its
  corners. The game needs no numbers about the angle.
- **Put the hands on the line the part is leaned about.** At quarter to three they are on
  the wheel's own X axis, so leaning the wheel does not move them, and the arms can be
  modelled against plain measurements.
- **Give the arms reach to spare.** Shoulder to hand is 0.44 m with the wheel straight.
  Arms of 0.26 + 0.28 m get to every point of the turn with 5 cm to spare (the host's
  test turns the wheel from lock to lock in 41 steps and measures). An arm at full
  stretch is a straight stick, so spare reach is also what keeps the elbow looking bent.
- **The zero of the head is the eyes.** One more "the zero is the point the game needs":
  the camera for the seat view is a part's position, with no number in any file.
- **Do not hide your own body, only your head.** Looking down from the seat you see your
  own forearms, sleeves and chest, in your own colours. That is most of what makes it
  feel like sitting in the car, and it costs nothing: it is the model everybody else sees.
- **A bench in one block eats the driver.** The front seats were one dark box from door to
  door, 16 cm higher than the waist line. From outside that was fine. From the seat the
  forearms were inside it and the view down was two hands lying on a table. Seats are now
  a cushion, a back and a headrest each (`oc.front_seat`), placed from the seat point; from
  outside, two seat backs with headrests read better through the glass than the block did.
- **The instruments go where the eyes find them.** From eyes 0.42 m above the seat point
  and 0.1 m ahead of it, a line to something 0.05 m above the seat point and 0.56 m ahead
  passes through the top half of the wheel, above the bar. Two pale faces on a dark hump
  there read as dials. Check the hump's far top corner against a leaning windscreen: the
  saloon's leaves it 2 cm.
- **Far drivers are not drawn.** Nine small parts instead of one is more for the graphics
  card to be told about, so a driver is not drawn beyond 140 m, where it was a few dots
  behind glass.

Vehicles after this pass: saloon 1108 triangles, pickup 980, van 1080 (each gained two
seats and the instruments, and lost a block).

Not done: hands do not cross or shuffle on the rim (the wheel stops at 75 degrees so they
never have to); the driver does not lean or look round; nothing on the dials moves; no
gear lever, mirrors or pedals; no passengers.

**Numbers:** `data/driver.json`, `data/sedan.json`, `data/pickup.json`, `data/van.json`.

### traffic light (2026-12-03): three lamps on a post

![traffic light](data/traffic_light_front.png)

In the game: ![in town](data/traffic_light_in_town.png) ![a junction](data/traffic_lights_junction.png)

`art/traffic_light.py`. One part, 140 triangles, five colour roles: `metal` (the post),
`dark` (the head, a wider plate behind it, the hoods), and `lamp_red`, `lamp_amber`,
`lamp_green` (one lens each).

- **One role per lamp is what lets the game switch them.** The city gives each lens role a
  material that can glow and turns the glow on for one at a time. All the lights that
  change together share one set of three materials, so a town full of lights is two sets:
  switching every lamp in town is six parameter changes.
- **Unlit lenses are a dark shade of their own colour**, not black: red over amber over
  green still reads with nothing lit, and the lit one is unmistakable beside them.
- **Over life size, on purpose.** The head is 0.46 m wide and 1.3 m tall, the lenses
  0.3 m. At the game's 240 lines a true-size head from across a junction is two or three
  pixels and the lamps run together. At this size the lit lamp is a clear square of
  colour from 18 m (the picture a driver gets coming up to the line).
- **The dark plate behind the head** is what makes it read against a pale sky or a pale
  wall: without it the head is a thin dark bar.
- Zero is the foot of the post; the lamps face the model's front (+Z in the game), so the
  game stands it beside a stop line and turns it to face back up the road.
- Found by looking, not by the numbers: the first post in town stood inside a bus shelter.
  The street mix now leaves 5 m clear round every light.

### furniture (2026-12-04): sixteen pieces for rooms

![front](data/furniture_front.png) ![back](data/furniture_back.png)

In the game: ![a cell](data/furniture_cell.png) ![a mess room](data/furniture_mess.png) ![a diner](data/furniture_diner.png)

`art/furniture.py`. Sixteen models, one part each: chair 84 triangles, table 108,
desk 120, bed 108, cell bunk 60, hospital trolley 168, sofa 144,
lockers 132, shop shelving 228, shop counter 72, waiting seats 132,
crate 84, fridge 72, stove 156, filing cabinet 156, toilet 72.
Each is a loose thing in the game (`mods/base/props/<name>.json` with `"model"`): shoved,
carried, welded and thrown like a plain box.

- **All sixteen built right first run** from a list of measurements, the same as the
  person did. Furniture is boxes; `box` and `prism` were all that was needed (no lathe,
  no plates). About two minutes of writing each.
- **The detail that makes a box read as a thing is one proud panel and one dark gap.**
  Locker doors and drawer fronts stand 1.5 cm proud of the body, so the flat shading
  draws the gaps for nothing. A dark vent, a pale label, a steel handle: three tiny boxes
  turn a grey block into a filing cabinet. The fridge is five boxes.
- **Taper soft things, keep hard things square.** Mattress, pillow, cushions and seat
  shells are prisms 2 to 4 cm narrower at the top; frames and tops are plain boxes. That
  one difference is what separates the bed from the table at 240 lines.
- **The front is the side you use it from** (rule 1 already said models face front; for
  furniture it has to be decided per piece and written down): you sit facing the front;
  drawers, doors and the oven are at the front; a counter's front is the customer's side
  and its till faces the back; a bed's head is at the back. The room layouts
  (`tools/furnish.py`) turn each piece by that rule and nothing had to be turned round
  after looking.
- **A thing's position in the game is its middle; a model's zero is its feet.** The game
  now hangs a thing's model with the middle of its bounds on the thing's middle
  (`core/prop.gd`), so a modelled thing is placed exactly like the box it replaced, and
  the solid shape is one box round the whole model. The block generators read the built
  height from `data/<name>.json` to stand each piece on the floor, so a model can be made
  taller without touching any room.
- **Chairs cannot be tucked under tables**, because each is solid as one box: a chair
  drawn up closer than 2.5 cm from the table edge starts inside it and is thrown clear
  when the room wakes. The dining set leaves that gap. It looks a little stiff.
- **First toilet read as a pedal bin**: the whole seat was one dark slab. A white seat
  with a small dark hole reads at once. Dark means "opening" only when there is a rim.
- **A cube fills the preview.** `oc.preview` frames by the model's size and a 1 m cube
  came out as a wall of brown; the crate asks for a wider frame.
- Roles: `paint` is the body of the lockers, cabinet, seats and trolley deck, so the game
  can tint them per room (not used yet); `goods_a/b/c` are what stands on the shelves.

Not done: no doors or drawers that open (each piece is one part); you cannot sit or lie
on anything; one solid box each, so you cannot crawl under a table or stand a thing on a
shelf's shelf; nothing breaks into its pieces; no lamps, sinks, televisions, rugs or
pictures yet; every chair is the same chair.

**Numbers:** `data/<name>.json` for each of the sixteen.

### plane (2026-12-04): a light aircraft, in 11 parts

`art/plane.py`, 696 triangles, 10.4 m span, 7.3 m long, 2.75 m to the top of the fin. An
original high-wing two-seater on three wheels: the plainest shape a small aeroplane can
have, so it reads at a glance from the ground, from behind in flight, and from the seat.
Pictures: `data/plane_front.png`, `plane_back.png`, `plane_side.png`, `plane_top.png`; in
the game `.test/districts/v01..v05` and `.test/flight/`.

What was learned:

- **Hinge the part where the real hinge is and the game needs no numbers.** The elevator,
  rudder and ailerons each have their zero on their hinge line, the propeller on its hub
  and each wing at its root. The game turns a control surface about its own X (the rudder
  about its own upright) and spins the propeller about the aircraft's length, with no
  offsets in any data file. A wing that comes off takes its aileron with it because the
  aileron is the wing's child.
- **A high wing is the right choice for a game.** From the chase camera the wing is a
  clean bar above the body and the bank angle reads from 50 m away; from the seat the
  wing is out of the way and the ground is in view. A low wing would hide the ground from
  the seat and hide the wheels from behind.
- **Separate the blades from the spinner by role, not by part.** The blades carry the
  role `prop` and the spinner `metal`, in one part. The game swaps the `prop` surface for
  nothing and shows a faint disc when the propeller turns fast (`core/vehicle.gd`), so no
  second part was needed and a still propeller is still two blades.
- **A nose wheel is two physics wheels in one place.** The game's vehicles have four
  wheels; the aircraft file puts both front ones on the centre line (`"front_track": 0`)
  and the model gives only one of them a wheel to show.
- The red wing tips, fin top and body band are a role of their own (`stripe`), so the
  ends of the wing can be told from its middle at a distance.
- The cabin is real: floor, dash, two seats, glass all round. The pilot sits on the left
  (the game's seat is the model's SEAT moved to the game's axes).

Not done: no flaps, no doors that open, no lights on the wing tips, the propeller has no
pitch, the wheels have no fairings or brakes to see, one livery (the game tints `paint`;
`stripe` is fixed red). No second type of aircraft, no helicopter.

**Numbers:** `data/plane.json`.

### police station (2026-12-04): the first buildings, and the first with a solid shape of their own

`art/police_station.py` builds three models: the station (7,428 triangles: a brick block
38 x 10 x 20 m whose ground floor is the rooms of a county station and jail, a walk-in
front office, a canopy, a sign board, two blue lamps, a mast), a two-bay garage (492, with
a door into booking) and six metres of yard wall (72). The first version (3,168
triangles) had a solid block and two cells in the front office; the rooms came later the
same day and are listed in the script by "Inside the block".

- **A building is measured the game's way** (x east, y up, z south) through the script's
  `Build` helper, which turns each box into Blender's axes. Walls with doorways and
  windows are one line each: `wall(along, at, from, to, top, material, gaps=[...])`.
- **What you bump into is a second object in the file**, `solid-colonly` (a mesh of every
  wall's box) or `solid-convcolonly` (one plain box). Godot's importer makes a
  `StaticBody3D` of it and leaves its mesh out. So a building's model carries its own
  collision, and a row of bars is drawn bar by bar but solid as one thin wall.
- **A building reaches below its zero** (a "footing" box 1.5 to 2 m down) so that on a
  slope, where the ground is levelled under it and falls away at the edges, nothing shows
  underneath. The yard wall does the same and is set end to end, so a run steps downhill.
- **The floor is drawn, not solid:** the ground under a building is the land itself,
  levelled; the floor is a sheet 2 cm above it.
- These models are used by a block scene (`mods/base/blocks/police_station.tscn`), which
  instances the imported `.glb`. They are not loaded from the loose file as props are.
- Not good yet: windows are flat dark panes; no doors that open; the sign has no letters;
  the main block cannot be entered; nothing casts a lamp's glow.


### country and shore (2026-12-05): pole, fence, gate, rocks, reeds, boat, jetty

![pole](data/telegraph_pole_front.png) ![gate](data/field_gate_front.png) ![rock](data/rock_a_front.png)
![reeds](data/reeds_front.png) ![boat](data/boat_front.png) ![jetty](data/jetty_front.png)

`art/country.py`. One part each: telegraph pole 76 triangles, fence 48, field gate 132,
rocks 70, 36 and 66, reeds 132, boat 108, jetty 132 (the game's own test holds a street
thing to 140: the first gate, boat and jetty were over it and lost a brace, a lining and
their cross-beams). Drawn in batches like the
pavement's things; a field has up to 68 lengths of fence.

What worked:
- **A rock is a lathe that is not allowed to be round.** Five or six sides, each ring
  turned from the last, the centre drifting as it rises, squashed one way. Three sizes
  as three models, not one model scaled: the solid box is then the right size too.
- **A fence is a length, not a run.** One 5 m piece with its posts a quarter of the way
  in from each end, so pieces stood end to end have evenly spaced posts and no post is
  doubled. The game leans each piece to the slope along its length.
- **An open gate folded back against the fence** keeps the gateway clear for a car and
  keeps the gate out of the field, where it would be in the way of whatever is there.
- **The jetty's zero is on its deck, where it leaves the land**, and it carries 2 m of
  deck behind that to bury in the bank, and legs far longer than they look: the game
  stands it at the water's height and the sea bed falls away under it.

What did not:
- The boat's bottom and sides do not quite meet at the bow: a sliver shows from below.
  Not fixed; a boat on the shore is seen from above.

### car parks (2026-12-05): ticket machine, trolley bay, shopping trolley

![machine](data/ticket_machine_front.png) ![bay](data/trolley_bay_front.png) ![trolley](data/shopping_trolley_front.png)

`art/car_park.py`. One part each: ticket machine 96 triangles, trolley bay 108, shopping
trolley 180 (a loose prop, so the street things' limit of 140 does not apply to it).

What worked:
- **The bay is four posts, a rail down each side and across the back, and a roof**, with
  nothing across the front for a trolley to catch on. Its file says `"holds": true` so the map audit lets things stand in it.
- **The trolley's basket is five thin solid panels, not wire**: at this size wire reads as
  a pale box anyway, and a mesh of bars would cost hundreds of triangles.

What to watch:
- A prop's data file must give the model's real size (the game's test measures it): the
  trolley is 0.56 x 1.01 x 0.96, not the round numbers first written down.

### skateboard (2026-12-06): a deck, two trucks, four wheels, and the rider's feet

![front](data/skateboard_front.png) ![side](data/skateboard_side.png) ![top](data/skateboard_top.png)

`art/skateboard.py`, 416 triangles in 7 parts: deck (origin in the middle of the deck),
truck_f and truck_b (origin at the pivot, where the hanger meets the baseplate), and four
wheels (origin on the axle), all side by side, none hanging from another. Deck 0.80 x 0.20 m, 12 mm thick, its top 92 mm off the ground;
54 mm wheels, 0.36 m between the trucks; nose and tail kick up 45 mm. Its data file is
a prop's (`mods/base/props/skateboard.json`), with the looks, feet and sounds added.

What worked:
- **The rider's feet are markers**: `oc.marker(name, at, parent, turn)` (new) makes an
  empty that arrives in the game as a Node3D of that name, and the record lists it under
  "markers". `foot_front` is over the front truck's bolts, `foot_back` on the start of the
  tail, both turned 90 degrees (a rider stands across the board).
- **The deck is eleven lofts along it**, the kick a smooth curve (rise ~ t^1.4) and the
  ends narrowing in three steps: from the side and from above it reads as a board, not a
  plank. The top is "grip", the rest "paint"; a "graphic" band down the underside is the
  same wood colour in the plain look, so as a plain prop (which tints only "paint") it
  shows nothing.
- **Three looks are colour sets for the roles** (plain wood, painted red with a yellow
  band and wheels, night blue with cyan). `python tools/check_skateboard.py pictures`
  renders each to `.test/skateboard/`.

What to watch:
- **A prop's parts must not hang from parts that are moved.** The game measures a prop's
  model one level deep (each mesh by its place in its parent, `core/prop.gd` `_bounds`):
  with the wheels hung from the trucks and the trucks from the deck, the game's own check
  ("rooms are furnished") found it standing 0.07 m off its zero and 0.21 m tall, not
  0.137. `tools/check_skateboard.py` now measures it the game's way too.
- Eight-sided wheels (12 made it 512 triangles for a thing 0.8 m long). Up close they are
  plainly octagons.

### mill village (2026-12-06): the grist mill, its wheel and stones, the dam, the covered bridge

Made on the Mac at walaby's word, from reference photographs walaby supplied (none of them
in the repository, none used as a texture); the PC places them and owns their look.
`art/mill.py` (mill 15,732 triangles with its solid shape, wheel 1,464, runner stone 156),
`art/mill_dam.py` (2,804), `art/covered_bridge.py` (8,004).

- **Measured the game's way through `art/lib/oc_game.py`**: the police station's `Build`
  helper made shared, plus a section swept along a path (the dam's crest is one cross-section
  swept along a shallow arc), slabs of any outline (the ledges), a gable roof as one wedge,
  and a round-arched opening drawn on a wall.
- **What turns is a model of its own, zero on its axle**, and turns under a Node3D with
  `core/blocks/turn.gd` in the block scene. The angle comes from the clock, so it needs no
  network. The wheel has no solid shape; the pit's walls give it 0.2 to 0.3 m either side,
  and `tools/mill.gd` checks its whole sweep against every solid thing.
- **Stairs are drawn as steps and solid as one ramp** under them (a 35 degree slope, inside
  a body's 46): a body walks up a ramp where it would catch on each step's edge.
- **The walls you can see through have something solid in them** (a thin box in every
  window gap), so nobody walks out of a fourth-floor window.
- **The bridge's tie beams are solid**: drawn only, they let a tall vehicle through them,
  and the headroom check measured the ceiling (5.2 m) instead of the beams (4.6 m).

What to watch:
- The mill is 15,700 triangles, twice the police station: the siding's battens and every
  window's muntins are separate boxes. If it costs too much in the far view, the muntins go
  first.
- The sign board is blank on purpose: no real name on anything.

### bus (2026-12-07): the city bus, built round the service's points

`art/bus.py`, queue item 182 (the service is Iteration 362). A low-floor single-decker of its own
design, 11 m by 2.5 m by 3.1 m, 2,128 triangles in 14 parts: the city's blue ("paint", from the
vehicle file's colour), a cream roof and window rail ("roof"), a mustard belt ("stripe") and doors
("door"), a dark skirt. Two double doors on the kerb side, a driver's cab with its own seat and
dials on the other, benches along the walls, yellow poles, two lamp strips in the ceiling
("lamp"), a black destination board over the windscreen and a small one at the back ("board").

What was learned:
- **Build round the game's numbers, not the other way.** Every point the service reads (the
  driver's seat, the doorways, the space the riders stand in, the axles) is in
  `mods/base/vehicles/bus.json`, and the script's constants are copied from it with the game's
  (x, y, z) turned to Blender's (x, -z, y). The service needed no change.
- **The road is under zero.** The game hangs the body from the wheels with the axles about
  0.11 m under the file's `wheel_y`: here 0.44, so the road is at -0.06.
- **Cut doorways from the bottom edge of the lower wall** (a notch in the plate's outline,
  like a wheel arch), and build the window band in stretches between them: the plate helper
  takes any outline, but not holes.
- **What shows through an arch is whatever is behind it.** The first wheel hump inside was
  lining-coloured and showed white through the front arch: humps and wells are dark ("trim").
- **The board's words are not in the model.** The game writes the route's name on it
  (`"signs"` in the vehicle file, the text from the route file), so a new route needs no Blender.
- **A box model has no far level** (rule 6): the chassis's `lods/normal_merge_angle` is 91 in
  its `.import`.

Not done: the doors vanish when open rather than fold or slide (the game hides the figure's
"doors" parts, as it hid the stand-in's panels); the rear wheels are one wide tyre standing for
a pair; no route number, no stop names, no interior advertising.
