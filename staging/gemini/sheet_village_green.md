# The Village Green & The Pond & Oak (`base:village_green`)

## Chosen

- **Block**: `mods/base/blocks/village_green.json` (`base:village_green`, `"Village Green"`). A complete edge-of-Collar hamlet packed onto one block: a stone parish church in the north-west (`nave` `11 × 9 × 24 m`, `18 m` `church_tower`, `1.1 m` stone churchyard wall, ten weathered headstones `stone_0..9`), a `3.6 m` stone war **`memorial`** at the gravel crossroads (`[-8, -4]`), a `9 × 7 m` duck **`pond`** (`[8, 14]`) shaded by seven oaks and two benches, five hedged stone-and-render cottages (`cottage_0..4`) facing inward across the grass, and in the north-east corner a cream-rendered coaching **`pub`** (`20 × 6.8 × 11 m`) fronted by a walk-in **`bar`** (`12 × 3.4 × 7 m`, `#d9d2c0`, timber floor `#5a4636`, `1.4 × 2.2 m` south door, `4.0 × 1.4 m` window; inside: two bar `counter`s, bottle `shelf`, snug `sofa`, and two four-chair tables). Outside the bar stand an oxblood hanging **`pub_sign`** (`#7a2a25`) on a `4.5 m` oak post, two garden benches, two cellar beer `barrel`s (`[34.5, -20]`), and two dark-charcoal awake vehicles (a pickup and a sedan) parked on the gravel forecourt.
- **Name**: **Collar Green** (reusable outlying village-green block on Port Accord's rural fringe), with the parish church of **St Jude on the Green** and the walk-in public house **The Pond & Oak**.
- **Jobs**: `mods/base/people/jobs.json` already routes **Groundskeeper** (`[7, 15]`) and **Retired** (`[10, 16]`) to `base:village_green`. Both are kept verbatim, alongside an optional **Village landlord** (`[11, 23]`) to run the walk-in `bar` of The Pond & Oak.
- **No currency units**: Pints, Sunday roasts, and parish rates use relative phrasing only.

---

## Why it is here (Star Trek V)

Before Port Accord swallowed the lowland meadows around the Plat, these outlying hamlets were older than the docks — a stone parish church on the dry rise, a spring-fed pond where carters watered horses, five cottages with privet hedges, and a rendered coaching inn facing the green. The city ring road stopped just short of swallowing the grass, leaving a slow (`road_speed: 8`) pocket where oak leaves still drift onto the gravel paths and the war memorial still collects wreaths every November.

**The Pond & Oak** is the one unlocked doorway on the block: a `12 × 7 m` front taproom tacked onto the older two-storey inn. By noon retired villagers claim the two benches outside and the snug `sofa` inside; by six commuters from the Collar farms and off-shift mechanics from the ring road park their charcoal pickup and sedan on the gravel apron, roll empty casks beside the east gable, and stay until the landlord turns off the lamp under the hanging red sign.

---

## Who works here

Exact `mods/base/people/jobs.json` schema. The first two rows are canonical in `jobs.json`; the third is an optional addition for the walk-in pub bar:

```json
[
  { "name": "Groundskeeper", "at": ["base:park", "base:sports_ground", "base:village_green"], "share": 1, "hours": [7, 15] },
  { "name": "Retired", "at": ["base:park", "base:village_green", "base:shops"], "share": 10, "hours": [10, 16] },
  { "name": "Village landlord", "at": ["base:village_green"], "share": 1, "hours": [11, 23] }
]
```

- **Groundskeeper** (`07:00–15:00`): Strims around the ten stone headstones (`stone_0..9`) inside the `1.1 m` churchyard wall, rakes the gravel path past the war `memorial`, checks the pond outflow, and empties the crossroads `trash_can`.
- **Retired** (`10:00–16:00`): Walks the loop from the five cottages past the church gate to the pond benches and the pub forecourt, keeping a sharp eye on any unfamiliar car turning off the lane.
- **Village landlord** (`11:00–23:00`): Opens the `1.4 × 2.2 m` south taproom door of The Pond & Oak, shifts the two external beer `barrel`s at `[34.5, -20]`, tends the twin `counter`s and back `shelf`, and serves drinks to the two window tables and the west-wall `sofa`.

---

## Who lives here

`base:village_green` is not currently listed in `mods/base/people/homes.json` (`0` tracked residents at present). Because five physical stone-and-render cottages (`cottage_0..4`) stand on the block, an optional future addition to `homes.json` would be:

```json
{
  "base:village_green": 6
}
```

Until then, the cottages read as quiet commuter and weekend homes whose occupants are out during the middle of the day while retired neighbours and pub regulars animate the green.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/village_green.json`:

1. **The two outside beer barrels (`base:barrel` × 2, medium — carry/roll/throw)**
   - **What they are**: Two timber-and-steel cellar casks sitting outside the east wall of The Pond & Oak (`[34.5, -20]` and `[34.5, -21.2]`), right behind the parked charcoal pickup and sedan.
   - **Use**: Roll both barrels down the gravel path across the green into the `9 × 7 m` duck pond, prop one against the low `1.1 m` churchyard wall, or hoist one straight through the `1.4 × 2.2 m` bar doorway onto the taproom floor.
   - **Before You, After You**: The brewery dray drops full casks on Thursday mornings and collects empties from the east gable. Roll them into the pond and the landlord marches across the grass in wellies fishing them out before the drayman charges a deposit.

2. **The taproom sofa, tables, and eight chairs (`base:sofa` heavy, `base:table` × 2 medium, `base:chair` × 8 light — sit/carry/push)**
   - **What they are**: The cosy interior of the walk-in `bar` (`12 × 7 m`), pairing a heavy snug `sofa` along the west wall with two four-seater tables behind the `4.0 × 1.4 m` front window.
   - **Use**: Sink into the snug sofa by the bar counters, carry light chairs out onto the gravel apron beside the two pub benches to build an impromptu beer garden, or drag the heavy sofa across the narrow `1.4 m` doorway.
   - **Before You, After You**: Regulars hold the west sofa from lunchtime onward. Clear the chairs onto the green and the landlord yells out the doorway before hauling them back inside at dusk.

3. **The two charcoal forecourt vehicles (`base:pickup`, `base:sedan` — enter/drive)**
   - **What they are**: Two matching dark-charcoal awake vehicles (`#2b2f3a`) parked side-by-side on the pub gravel (`[31.5, -14]` and `[35, -13.5]`) under the hanging red `pub_sign`.
   - **Use**: Jump straight into the pickup or saloon and cut diagonally across the open village green, splashing through the `9 × 7 m` pond or skimming past the `3.6 m` war memorial.
   - **Before You, After You**: They belong to a Collar farmer and the landlord's brother-in-law stopping in for an hour. Drive off in the pickup and half the taproom rushes out onto the gravel apron holding pint glasses.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, reflecting Port Accord's rural rim and the One Note Different rule (solar-capped pond aeration sensors, automated speed-limit beacons on the `road_speed: 8` lane, tap-only church donation plates, rural fibre boxes hidden in hedges):

```json
{
  "about": "Lines for staff and regulars on the Village Green (base:village_green).",
  "lines": [
    {
      "id": "vgreen_groundskeeper_01",
      "job": "Groundskeeper",
      "text": "Parish council wired a little solar water-quality bobber into the duck pond, and the ducks spend all morning trying to tip it upside down."
    },
    {
      "id": "vgreen_groundskeeper_02",
      "job": "Groundskeeper",
      "text": "Mind the low stone wall round the churchyard — the mortar's two hundred years old and holds together mostly out of habit."
    },
    {
      "id": "vgreen_groundskeeper_03",
      "job": "Groundskeeper",
      "text": "Keep cars on the gravel strip by the pub; last autumn a delivery driver followed his sat-nav straight across the grass into the memorial step."
    },
    {
      "id": "vgreen_groundskeeper_04",
      "job": "Groundskeeper",
      "text": "All seven oaks on the green are older than the town hall, and they drop enough acorns to dent a bonnet every October."
    },
    {
      "id": "vgreen_retired_01",
      "job": "Retired",
      "text": "Even St Jude's put a contactless card pedestal inside the porch now — vicar says nobody carries coins anymore."
    },
    {
      "id": "vgreen_retired_02",
      "job": "Retired",
      "text": "They painted slow-speed beacons at the lane ends because city commuters kept trying to cut past the green at forty."
    },
    {
      "id": "vgreen_retired_03",
      "job": "Retired",
      "text": "The five cottages fetch twice what a terrace near the Yards does now, mostly bought by Megacorp managers who never trim the privet hedges."
    },
    {
      "id": "vgreen_retired_04",
      "job": "Retired",
      "text": "Best bench in the county is right beside the pond at two o'clock, long as nobody's roaring off the pub gravel."
    },
    {
      "id": "vgreen_landlord_01",
      "job": "Village landlord",
      "text": "Door's open at eleven, snug sofa's first-come first-served, and wipe mud off your boots before stepping on the boards."
    },
    {
      "id": "vgreen_landlord_02",
      "job": "Village landlord",
      "text": "Don't touch the two barrels round the east gable — brewer's van missed us yesterday and those are the last decent bitter casks till Tuesday."
    },
    {
      "id": "vgreen_landlord_03",
      "job": "Village landlord",
      "text": "Half the drinkers from Port Accord drive out here just to escape the camera poles on the Plat, then get grumpy when the Wi-Fi's slow."
    },
    {
      "id": "vgreen_landlord_04",
      "job": "Village landlord",
      "text": "Yes, both charcoal motors out front belong to regulars — touch either door handle and you'll have the whole taproom on the gravel in three seconds."
    }
  ]
}
```

---

## Its sign

- **Swinging inn sign (`pub_sign` at `[34, 3.3, -11]` on the `4.5 m` dark oak post `#3b2e22`)**: Deep oxblood-red painted board `#7a2a25` with gilded cream border and traditional serif lettering `#e8d7a4`, showing a stylised oak leaf arching over three blue ripples:
  - **`THE POND & OAK · FREE HOUSE · FINE ALES & FARE`**
- **Church noticeboard (beside the south nave gate)**: Dark oak frame `#3b2e22` with cream-on-slate lettering `#2d3136`: **`PARISH CHURCH OF ST JUDE ON THE GREEN · ALL WELCOME`**.

---

## What a player will try (the What If rule)

1. **Steal the dark charcoal `pickup` off the pub gravel, smash through the `1.1 m` stone churchyard wall (`yard_wall_e` / `yard_wall_s`), and plough straight through the ten headstones (`stone_0..9`) before launching into the `9 × 7 m` village pond.**
   - *What happens*: The low stone wall catches a low sedan bumper while a pickup clips the masonry hard; weaving round the gravel path past the `3.6 m` war `memorial` lets a chaotic driver splash straight through the duck pond, send both pond benches spinning, and scatter every retiree on the green.

2. **Drive the charcoal `sedan` straight through the `4.0 × 1.4 m` front `glass_pane` of The Pond & Oak's taproom `bar`.**
   - *What happens*: The window breaks clean over the two four-chair tables, pinning chairs against the twin `counter`s and rattling bottles off the back `shelf` while the snug `sofa` stays tucked safely against the west wall.

3. **Carry both outside beer `barrel`s and all eight pub chairs out to the `memorial_step` (`[-8, -4]`) to stage a miniature village festival right in the middle of the gravel crossroads.**
   - *What happens*: Because the war memorial stands right on the junction of the north-south and east-west gravel paths, ringing it with barrels and pub chairs turns the sleepy hamlet centre into a chaotic street party that stops every pedestrian on the green.

Next: staging/gemini/sheet_works.md.
