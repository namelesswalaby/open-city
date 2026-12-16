# Building Sheet: `car_dealer` (Tallis Motors — Old Highway Car Dealer)

## Chosen
- **Block**: `base:car_dealer` (`mods/base/blocks/car_dealer.tscn`, title `"Car dealer"`, standing on the Old Highway in `out_roads`, *"motels and car dealers on the old highway"*).
- **Models & scene**:
  - `car_dealer_showroom.glb` at `(-8, 0, -14)` (`walk_in = true`, `30 × 16 × 7 m`, full-height glass south front with open `2.4 × 2.7 m` double doors at local `x = +4.0`, deep `#c8202c` red fascia carrying glowing `#ff3040` `CARS` neon tubes, `11.5 m` red eastern architectural fin with lit `#ffffff` neon stripe, polished `#d6d3cc` showroom floor holding two angled display sedans `Show1` crimson and `Show2` pearl-white, plus an `8 × 5 m` glazed north-east sales office with open `1.0 × 2.2 m` doorway furnished with `Desk`, `DeskChair`, `Chair1`, `Chair2`, and `Cabinet`, and `Bin` near the glass).
  - `car_dealer_shed.glb` at `(26, 0, -22)` (`walk_in = true`, `16 × 12 × 6 m` grey steel service shed with two open `4.2 × 4.2 m` south drive-in bays with rolled-up doors, concrete floor, `Tyres1`/`Tyres2`, `Barrel`, `Shelf`, shut west side door, and `Dumpster` outside at `(38, 0.7, -32)`).
  - **Forecourt**: twelve painted display bays (`Bay1..12` at `z = 6` and `z = 22`) holding ten ready-to-drive vehicles (`Car1..10`: seven sedans, two Borg pickups, one white van), `Cone1`/`Cone2`, two `28 m` strings of red/yellow/blue bunting flagpoles (`Bunting1`, `Bunting2` at `z = 39`), and the `6.8 m` kerbside twin-leg pylon sign (`Sign` at `(-36, 0, 36)`) with red `CARS` neon and yellow `#ffd23a` border tubes on both faces.
- **Name**: **Tallis Motors** (original family name; the existing red fascia and kerb pylon carry the big lit `CARS` sign already modelled in `art/car_dealer.py`).
- **Currency**: omitted / relative only; no real-world dealerships, brands, or people.

---

## Why it is here (Star Trek V)

Tallis Motors has held its Old Highway lot since 1973, when the Collar was still a strip of mud and commuters first started trading buses for driveways. In 2030 it makes steadier money than half the city's flagship dealers for one unsentimental reason: Port Accord's AI traffic cameras seize and auction impounded cars every Thursday morning, and out past the Collar everyone still needs four wheels to get to Wendwater, Oxgate, or the yards. The lot buys fleet sedans and lightly bumped Borg pickups straight off the municipal auction list, cleans the chalk off the windscreens in the two-bay service shed, bolts on matched tyres, and parks them back under the flapping pennants before lunch with finance terms that ask no awkward questions about your city credit score.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/shops.json` and `mods/base/hours/works.json`):

```json
[
  { "name": "Car salesperson", "at": ["base:car_dealer"], "share": 3, "hours": [9, 19] },
  { "name": "Lot manager", "at": ["base:car_dealer"], "share": 1, "hours": [8.5, 19.5] },
  { "name": "Lot mechanic", "at": ["base:car_dealer"], "share": 2, "hours": [8, 17] }
]
```

*(Sales staff pace the twelve forecourt bays from 09:00 to 19:00 wiping rain off bonnets and ushering buyers into `Chair1`/`Chair2`; the lot manager sits at `Desk` inside the glazed NE showroom office (`(2.5, 0.4, -19.5)`) running title transfers and keeping the key rack in `Cabinet`; two mechanics work the open `4.2 m` bays of `car_dealer_shed` from 08:00 to 17:00 swapping tyres, touching up bumpers, and clearing fault lights before a car goes onto the front row.)*

---

## Who lives here

Nobody lives in `base:car_dealer` (not listed in `mods/base/people/homes.json`). After 19:30 the lot empties, `Lamp1..4` and the red/yellow `CARS` neon stay blazing all night over the ten parked cars so passers-by on the Old Highway still see the shine off the bonnets, and only the stray motel guest or midnight car thief wanders under the bunting.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The glazed showroom sales desk & key cabinet (`Desk`, `DeskChair`, `Chair1`, `Chair2`, `Cabinet`)**
   - **Where**: inside the north-east glazed office of `car_dealer_showroom.glb` (`Desk` at `(2.5, 0.4, -19.5)`, `Chair1`/`Chair2` at `(1.8/3.2, 0.46, -18.2)`, `Cabinet` at `(5.5, 0.5, -21.3)`), entered through the open `1.0 × 2.2 m` office doorway.
   - **When used**: sit (`[E] Sit`) in `Chair1`/`Chair2` across from the lot manager to browse the lot's stock sheet or buy a clean-plate car from `Bay1..12` legally, or rifle `Cabinet` (`armful`, 40 kg) when nobody is watching to grab a spare fob for `Show1` or `Show2` without smashing glass.
   - **Before You, After You**: before you walk in, the lot manager sits in `DeskChair` tapping a calculator while a customer in a high-vis jacket slouches in `Chair1` staring out through the office glass at the green Borg pickup (`Car8`); after you leave, the manager prints a fresh windscreen price sheet and walks it out onto the forecourt.

2. **The two showroom display cars (`Show1`, `Show2`) and ten forecourt vehicles (`Car1..10`)**
   - **Where**: `Show1` (crimson sedan at `(-17, 0.3, -15)`) and `Show2` (pearl-white sedan at `(-9.5, 0.3, -16)`) angled on the polished `#d6d3cc` showroom floor inside `car_dealer_showroom.glb`, plus `Car1..10` lined neatly between painted bay lines `Bay1..12` (`z = 6` and `z = 22`).
   - **When used**: inspect paint and specs up close, take a car out for a test drive (`enter` verb), or steal one outright — taking a forecourt car draws immediate shouting from the sales staff and a police call, while driving `Show1` or `Show2` out requires smashing straight through the full-height south glass wall (`GLASS_TOP = 6.2 m`).
   - **Before You, After You**: before you arrive mid-afternoon, a salesperson walks along the front row (`z = 22`) straightening the mirror on the mustard sedan (`Car9`) and chatting with a browser leaning against the white van (`Car4`); after you move on, a mechanic climbs into `Car2` (navy Borg pickup) to move it back toward the service shed for a wiper blade.

3. **The two-bay open service shed (`car_dealer_shed.glb` & `Tyres1`/`2`, `Barrel`, `Shelf`)**
   - **Where**: east side of the block at `(26, 0, -22)`, entered straight through either open `4.2 × 4.2 m` south bay (`x = 22` or `x = 30`) under `RoomLightShed`, lined with stacked tyres (`Tyres1`/`2`, `light` 9 kg), oil drum (`Barrel`, `armful` 25 kg), and parts rack (`Shelf`, `heavy` 60 kg).
   - **When used**: pull a battered vehicle into either open bay for a quick respray / dent hammer-out / tyre swap during shop hours (paying the mechanic so your car rolls back out clean-bodied), or use the stacked `Tyres1`/`2` and `Cone1`/`2` as loose physics props (`carry`/`throw`) in a yard brawl.
   - **Before You, After You**: before you arrive, a mechanic crouches beside `Barrel` (`(19.5, 0.5, -26.8)`) wiping grease off a ratchet while an air line hisses faintly; after you drive out, he rolls `Tyres2` back onto `Tyres1` and sweeps grit toward the west bay apron.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "dealer_sales_1",
      "job": ["Car salesperson"],
      "text": "One careful previous owner, fresh inspection, and the city plate tracker wiped clean on Tuesday. What colour were you after?"
    },
    {
      "id": "dealer_sales_2",
      "job": ["Car salesperson"],
      "mood": ["warm"],
      "text": "You want the navy Borg pickup in bay two. Half of Stanehollow swears those axles outlast the tarmac."
    },
    {
      "id": "dealer_sales_3",
      "job": ["Car salesperson"],
      "weather": ["rain", "storm"],
      "text": "Step inside the glass — the red saloon's dry and the kettle's on behind the office door."
    },
    {
      "id": "dealer_sales_4",
      "job": ["Car salesperson"],
      "mood": ["short"],
      "text": "If you're just here to kick tyres and lean on the paint, the bus stop's two blocks back toward the Collar."
    },
    {
      "id": "dealer_mgr_1",
      "job": ["Lot manager"],
      "text": "AI courts seize forty cars a week inside the ring and auction half of them by Friday. Best supplier we've ever had."
    },
    {
      "id": "dealer_mgr_2",
      "job": ["Lot manager"],
      "hours": [8, 13],
      "text": "Keep your hands off the key cabinet. Everything on the floor is alarmed to the front desk."
    },
    {
      "id": "dealer_mgr_3",
      "job": ["Lot manager"],
      "mood": ["warm"],
      "text": "My grandfather put that red fin up in seventy-three so you could spot the lot from half a mile down the Old Highway."
    },
    {
      "id": "dealer_mgr_4",
      "job": ["Lot manager"],
      "saw": "crime",
      "text": "That's a showroom car! Somebody shut the bay cones — he's going straight through the glass!"
    },
    {
      "id": "dealer_mech_1",
      "job": ["Lot mechanic"],
      "text": "Two bays, no waiting, long as you don't ask where the spare bumpers came from."
    },
    {
      "id": "dealer_mech_2",
      "job": ["Lot mechanic"],
      "hours": [8, 17],
      "text": "Every city commuter trades their car in the second a sensor blinks. Half the time it's just quarry grit on a wheel hub."
    },
    {
      "id": "dealer_mech_3",
      "job": ["Lot mechanic"],
      "mood": ["short"],
      "text": "Don't park across the west bay — I've got a van coming off the lift in five minutes."
    },
    {
      "id": "dealer_mech_4",
      "job": ["Lot mechanic"],
      "mood": ["warm"],
      "text": "Need a dent knocked flat or a quieter colour before you head back into town? Pull under the red trim."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **CARS** (built in bright red glowing neon tubes `neon` across a `#f4f3ee` white backing panel on the deep `#c8202c` showroom fascia, paired with the `11.5 m` red east fin carrying a vertical white `#ffffff` `neon_stripe`, and repeated on both east and west faces of the `6.8 m` twin-leg kerbside pylon sign `Sign` inside a `#ffd23a` glowing yellow neon border; **TALLIS MOTORS** sits in neat black enamel lettering on the glazed office transom and on the white strip of the shed's `SERVICE` board).
- **Colours (hex)** (matching `art/car_dealer.py` & `car_dealer.tscn` `glow.gd`):
  - Neon `CARS` tubes: `#ff3040` (`Color(1, 0.19, 0.25, 1)`)
  - Pylon border neon: `#ffd23a` (`Color(1, 0.82, 0.23, 1)`)
  - Fin vertical stripe neon: `#ffffff`
  - Fascia, fin, and service-bay trim: `#c8202c` (signal dealership red)
  - Sign backing & showroom walls: `#f4f3ee` / `#e8e8e4` (warm enamel white)
  - Bunting flags & pennants: `#d8232f` red, `#f2c230` yellow, `#2a5fb8` blue
- **Lettering**: bold 1970s squared tubular neon capitals (`0.11 m` tubes) designed to blast red glare across the wet Old Highway tarmac at night, topped by strings of bright primary-colour triangle pennants snapping in the wind along the kerb.

---

## What a player will try (the What If rule)

1. **Hopping into the crimson showroom sedan (`Show1`) or white display sedan (`Show2`) and flooring it straight through the `6.2 m`-tall glass showroom front onto the forecourt**: The showroom floor is flush at ground level and the `2.4 m` open doorway sits off to the right (`DOOR_X = 4.0`), so gunning `Show1` straight south smashes right through the full-height `#2a3e4c` showroom glass panes (`glass` kind: `shatter`, `car: goes_through`) in a huge explosion of shards, clearing the low `0.3 m` plinth and launching right between `Car1` and `Car2` on the forecourt while the lot manager sprints out of the NE office shouting and calling police.
2. **Bowling down the entire `28 m` row of `Bunting1` and `Bunting2` flagpoles or ploughing sideways through all ten parked forecourt cars (`Car1..10`)**: Clipping a parked car in `Bay1..12` sets off a chain-reaction metal domino crunch across the row, popping loose `Cone1`/`2` and setting off overlapping car horns and alarms across the lot; the `6.5 m` bunting poles (`metal` on concrete bases) stop a slow bump or shatter the bonnet at full speed while overhead flags whip wildly and mechanics run out of `car_dealer_shed` waving spanners.
3. **Driving a burning or smoking car straight into `car_dealer_shed.glb` beside `Barrel` and `Tyres1`/`2`, or backing into the twin-leg `Sign` pylon (`(-36, 0, 36)`)**: Slamming a blazing car into the open `4.2 m` service bay sends the mechanics diving out the adjacent bay before the fuel tank blows, launching `Tyres1`/`2` and `Barrel` across the concrete apron while `car_dealer_shed`'s steel shell stays standing; ramming the `0.36 m` twin steel legs of `Sign` stops a car dead with sparks under the buzzing `#ff3040` neon glow.

Next: staging/gemini/sheet_mall.md.
