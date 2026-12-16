# Wendbank Engineering Works (`base:works`)

## Chosen

- **Block**: `mods/base/blocks/works.json` (`base:works`, `"Works"`). A complete heavy-industry compound ringed by grey `2.2 m` steel fencing (`fence_sw`, `fence_se`, `fence_w`) and dominated by a `50 × 12 × 38 m` pitched corrugated-sheet **`shed`** (`#7c8288`) with twin `7 × 5.5 m` slate-blue factory bay doors (`door_w`, `door_e`), a three-storey red-brick **`office`** (`18 × 9.5 × 14 m`, `#9a6a52`), a brick **`boiler_house`** (`14 × 8 × 12 m`) vented by a **`34 m` brick `chimney`** (`[26, 0, 5]`), and twin steel storage tanks (`tank_a` `7 × 8 × 7 m`, `tank_b` `7 × 6 × 7 m`) joined by elevated rust-brown overhead pipes (`#b06a2a`). Beside the south entry barrier (`[-2, 36]`) sits the walk-in **`gatehouse`** (`[6, 0, 31]`, `5 × 3 × 5 m`, `#b0a894`, `1.3 × 2.2 m` west yard door, `3.0 × 1.3 m` south road window; inside: `desk`, `chair`, steel `cabinet`). Seven painted bays hold staff cars alongside yard work vehicles (two sedans, two pickups, one white van), surrounded by seven stacked crates, six oil barrels, two stacked tyres, two loose planks, and an east yard dumpster.
- **Name**: **Wendbank Engineering Works** (representative heavy fabrication and machining works for Port Accord's Wendbank and Yards industrial belt — cutting marine fittings, crane bushings, heavy brackets, and council ironwork).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Machinist** (`[7, 16]`), **Welder** (`[7, 16]`), and **Night watchman** (`[21, 6]`) to `base:works`. All three are kept verbatim.
- **No currency units**: Overtime, scrap weight, and contract bids use relative phrasing only.

---

## Why it is here (Star Trek V)

Port Accord is still a working harbour and haulage city, and somebody has to mill steel shafts, weld dock bollards, roll plate steel, and cast replacement gears when the cranes at the Yards or the clock mechanism in Town Hall wear out. The `50 × 38 m` sheet-metal shed and its `34 m` brick chimney were planted along the industrial edge where rail spurs and lorry routes keep vibration away from the terraces.

Inside the yard fence, the work runs on two rhythms: from `07:00` to `16:00`, machinists and welders pack the seven east bays, pull the white `van` and maroon `pickup` right up to `door_w` and `door_e`, stack timber `crate`s of finished castings across the tarmac, and pump coolant between `tank_a`, `tank_b`, and the brick `boiler_house`. At `21:00`, the big bay doors drop, the hum drops to the boiler pilot, and the **night watchman** settles into the `5 × 5 m` walk-in **gatehouse** with the kettle, the log `cabinet`, and a clear view straight through the `3.0 m` south window onto the entry `barrier`.

---

## Who works here

Exact `mods/base/people/jobs.json` schema (all three rows are canonical in `jobs.json`):

```json
[
  { "name": "Machinist", "at": ["base:works", "base:stanehollow_works"], "share": 5, "hours": [7, 16] },
  { "name": "Welder", "at": ["base:works", "base:stanehollow_works"], "share": 2, "hours": [7, 16] },
  { "name": "Night watchman", "at": ["base:warehouses", "base:works", "base:docks", "base:stanehollow_works"], "share": 2, "hours": [21, 6] }
]
```

- **Machinist** (`07:00–16:00`): Runs CNC and manual lathes inside the `50 × 38 m` shed, packs precision bronze and steel parts into the yard `crate`s outside `door_e`, and loads out into the waiting white `van`.
- **Welder** (`07:00–16:00`): Fabricates heavy frames and dock steelwork beside the east bay, tending the gas bottles and oil `barrel`s outside the brick `boiler_house`.
- **Night watchman** (`21:00–06:00`): Keeps the walk-in `gatehouse` open overnight, checks the entry `barrier`, patrols past `tank_a`, `tank_b`, and the `34 m` chimney base on the hour, and logs late haulage drop-offs in the steel `cabinet`.

---

## Who lives here

Nobody lives inside the works fence. `base:works` is not listed in `mods/base/people/homes.json` (`0` residents). Only the night watchman holds the compound from nine until six.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/works.json`:

1. **The gatehouse office interior and yard barrier (`base:chair` light, `base:desk` & `base:cabinet` heavy, `base:barrier` medium — sit/carry/push)**
   - **What they are**: The `5 × 3 × 5 m` walk-in `gatehouse` (`[6, 31]`) furnished with a `desk`, `chair`, and filing `cabinet`, guarding the open gap beside the orange-and-white `barrier` (`[-2, 36]`).
   - **Use**: Step in through the `1.3 × 2.2 m` west yard door to inspect the watchman's desk, haul the `barrier` sideways to seal off (or widen) the sole entrance between `fence_sw` and `fence_se`, or shove the filing cabinet across the doorway.
   - **Before You, After You**: The night watchman sits facing the `3.0 m` south window checking plates on every van that slows down outside. Drag the entrance barrier out into the middle of the street and morning shift drivers pile up outside honking at 06:55.

2. **The yard barrels, crates, tyres, and planks (`base:barrel` × 6, `base:crate` × 7, `base:tire` × 2, `base:plank` × 2, medium — carry/roll/stack)**
   - **What they are**: Two clusters of oil barrels (`[-25, 20]` beside `tank_a/b` and `[17.5, -2]` beside `boiler_house`), two crate stacks (`[2..5, 10]` and `[16, -14]`), two stacked tyres (`[12, 12]`), and two heavy timber planks (`[-34, 32]` and `[8, 14]`).
   - **Use**: Stack crates and lean a `plank` against the `3.0 m` walk-in `gatehouse` roof or the `2.2 m` steel fence to vault cleanly in and out of the compound on foot without touching the main gate, or roll six heavy barrels across the yellow `z = 22` safety line.
   - **Before You, After You**: Machinists pack outgoing orders in the front crate stack and roll waste-oil barrels beside the tanks for collection. Scatter them across the forecourt and the foreman storms out of the brick `office` demanding to know who kicked the pallet stack over.

3. **The five yard vehicles (`base:van` × 1, `base:pickup` × 2, `base:sedan` × 2 — enter/drive)**
   - **What they are**: Two pickups (one maroon right outside `door_e` at `[-4, 13]`, one green in the staff bays), one white `van` parked nose-east in front of `door_w` (`[-14, 15]`), and two staff sedans (mustard and burgundy) in the south-east bays.
   - **Use**: Climb straight into the maroon `pickup` or white `van` inside the loading apron and tear out past the `gatehouse` through the single entrance barrier — or race around the `34 m` brick chimney and under the overhead brown pipes (`pipe` at `y = 7 m`).
   - **Before You, After You**: The white van runs twice a day to Port Accord docks and the Yards; the maroon pickup belongs to the welding supervisor. Take either out past the barrier and the watchman logs your plate before you even clear the fence line.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, reflecting Port Accord's industrial edge and the One Note Different rule (automated CNC fault alerts on wrist bands, laser-weld safety curtains, drone perimeter sweeps at night, carbon-monitor sensors on the 34 m chimney):

```json
{
  "about": "Lines for workers at Wendbank Engineering Works (base:works).",
  "lines": [
    {
      "id": "works_machinist_01",
      "job": "Machinist",
      "text": "The new five-axis lathe texts my wristband the second a cutter dulls, which mostly means I can't even drink my tea in peace."
    },
    {
      "id": "works_machinist_02",
      "job": "Machinist",
      "text": "Keep clear of the yellow safety line across the apron — white van reverses out of West Door blind every afternoon."
    },
    {
      "id": "works_machinist_03",
      "job": "Machinist",
      "text": "Half our rush jobs this month are replacement bushings for Port Accord cranes and one brass gear for the Town Hall clock."
    },
    {
      "id": "works_machinist_04",
      "job": "Machinist",
      "text": "They bolted an emissions probe halfway up the old brick chimney last year, and it spends all winter blaming us for sea fog."
    },
    {
      "id": "works_welder_01",
      "job": "Welder",
      "text": "Don't lean on the three barrels by the boiler house unless you want cutting oil all over your jacket."
    },
    {
      "id": "works_welder_02",
      "job": "Welder",
      "text": "Robot arm handles the straight seams inside the shed now, and every awkward corner joint still lands on my bench."
    },
    {
      "id": "works_welder_03",
      "job": "Welder",
      "text": "Maroon pickup outside East Door's loaded with angle iron — touch the tailgate and it'll rattle half the street awake."
    },
    {
      "id": "works_welder_04",
      "job": "Welder",
      "text": "Earplugs are in the box by the brick office door; once the press starts at half seven you won't hear yourself shout."
    },
    {
      "id": "works_watchman_01",
      "job": "Night watchman",
      "text": "Gatehouse kettle boils in ninety seconds and the log cabinet's been sticking since nineteen ninety-eight — welcome to the night shift."
    },
    {
      "id": "works_watchman_02",
      "job": "Night watchman",
      "text": "Head office trialled a patrol drone over the tanks in March; it got spooked by a gull off the chimney and parked itself in the dumpster."
    },
    {
      "id": "works_watchman_03",
      "job": "Night watchman",
      "text": "Barrier stays across the mouth after nine; any driver claims he's collecting scrap after dark is having you on."
    },
    {
      "id": "works_watchman_04",
      "job": "Night watchman",
      "text": "Quiet enough till five, then the boiler house kicks up and the first machinists start queueing outside the fence."
    }
  ]
}
```

---

## Its sign

- **Main gate board (mounted on `fence_se` beside the walk-in `gatehouse`)**: Heavy bolted enamelled steel plate in industrial slate `#3a4a5a` with crisp safety-yellow `#d9b23a` border and bold off-white stencil capitals `#e6e4dc`:
  - **`WENDBANK ENGINEERING WORKS · HEAVY FABRICATION & MACHINING`**
  - Sub-line in smaller white capitals: **`ALL VISITORS REPORT TO GATEHOUSE · HARD HATS BEYOND YELLOW LINE · SPEED LIMIT 10`**.
- **Tank & pipe stencilling**: High-visibility rust-orange warning tags `#b06a2a` on `tank_a` and `tank_b`: **`COOLANT / PROCESS OIL — NO NAKED LIGHTS`**.

---

## What a player will try (the What If rule)

1. **Drive the white `van` at full speed right past the `gatehouse`, smash the south `barrier`, and try to weave under the `5 m` and `7 m` overhead brown pipes (`pipe_between` and `pipe`) between `tank_a`, `tank_b`, and the main `shed`.**
   - *What happens*: The clearance under the elevated pipes (`5 m` and `7 m`) lets pickups and vans squeeze straight through the narrow industrial alley along the west fence (`x = -31`), scattering the three oil barrels at `[-25, 20]` and launching off the loose timber `plank` at `[-34, 32]`.

2. **Smash a pickup straight into the `3.0 × 1.3 m` south glass window of the `gatehouse` (`[6, 31]`) to flatten the watchman's desk and cabinet.**
   - *What happens*: The front window breaks straight over the `desk` and `chair` while the `0.9 m` masonry sill catches the bumper, leaving the watchman scrambling out the `1.3 m` west yard door while the gatehouse siren light spins over the shattered glass.

3. **Stack the seven yard `crate`s and lean both `plank`s against the `gatehouse` roof (`3.0 m`) or the `boiler_house` (`8 m`) to climb around the industrial roofline beside the `34 m` chimney.**
   - *What happens*: Getting onto the `3 m` gatehouse roof gives a clean elevated perch over the entire seven-bay parking apron and entry gate, letting a player ambush arriving vehicles or chuck tyres and planks down onto the asphalt below.

Next: staging/gemini/sheet_police_station.md.
