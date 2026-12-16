# Port Accord Office Court (`base:offices`)

## Chosen

- **Block**: `mods/base/blocks/offices.json` (`base:offices`, `"Offices"`). Five multi-storey office slabs (`office_w` 12 × 18 × 44 m, `office_e` 12 × 22 × 44 m, `office_s` 44 × 14 × 12 m, `office_nw` 18 × 12 × 12 m, `office_ne` 18 × 16 × 12 m) arranged as a closed rectangle around a twenty-bay central car park (`-18..18` in two rows), softened by four corner tree lawns and four planted strips (twenty-four oaks and poplars). A single north entry drive (`[0, 0, -34]`) funnels every car past two orange cones (`[-3, -24]` and `[3, -24]`) and a small walk-in **`gatehouse`** (`[0, 0, -17]`, `5 × 3 × 4 m`, pale stone `#b3a88e`, `1.4 × 2.2 m` south door, `3.0 × 1.2 m` north glass window, desk and chair inside). Ten awake vehicles sit in the court alongside a south-west `dumpster`, a `trash_can`, and a `base:ticket_machine` on the south-east footpath.
- **Name**: **Mercer Court** (representative civic/commercial office quadrangle for the reusable `base:offices` block — leasing floors to Port Accord's small accountancy practices, conveyancing solicitors, shipping clerks, and overspill council offices).
- **Jobs**: `mods/base/people/jobs.json` already assigns **Clerk** (`[9, 17]`), **Accountant** (`[9, 17]`), **Solicitor** (`[9, 18]`), and **Council officer** (`[9, 17]`) to `base:offices`. All four are kept verbatim, with no invented bloat.
- **No currency units**: Parking tariffs, hourly fees, and lease renewals use relative phrasing only.

---

## Why it is here (Star Trek V)

Not every white-collar worker in Port Accord sits inside Megacorp's shiny glass tower (`base:megacorp_tower`). Somebody still has to audit the haulage firms in the Yards, draw up leases for shop rows, chase overdue council rates, handle probate for hill farms up toward Stanehollow, and stamp port customs manifests when the automated clearance server throws a syntax fault.

Five plain 1970s-and-1980s blocks were thrown round a single courtyard on the Plat to keep those small firms within walking distance of the Town Hall and the Circle. Because all five towers share one north driveway, the landlords built the `5 × 3 × 4 m` stone **gatehouse** dead centre at the yard mouth and later bolted a pay-and-display `ticket_machine` onto the opposite corner. By 08:50 the twenty painted bays are half-full of dull-coloured saloons, one contractor's pickup, and a white stationery van; by 17:15 the north gap between `office_nw` and `office_ne` turns into a three-lane bottleneck of people trying not to pay for an extra hour.

---

## Who works here

Exact `mods/base/people/jobs.json` schema (all four rows are already canonical in `jobs.json`):

```json
[
  { "name": "Clerk", "at": ["base:offices", "base:town_hall"], "share": 8, "hours": [9, 17] },
  { "name": "Accountant", "at": ["base:offices"], "share": 3, "hours": [9, 17] },
  { "name": "Solicitor", "at": ["base:offices"], "share": 1, "hours": [9, 18] },
  { "name": "Council officer", "at": ["base:town_hall", "base:offices"], "share": 2, "hours": [9, 17] }
]
```

- **Clerk** (`09:00–17:00`): Processes invoices, shipping slips, and registry filings across the five blocks; rotates gatehouse reception duty on quiet weeks and steps out to the courtyard lawns at lunch.
- **Accountant** (`09:00–17:00`): Keeps the books for Port Accord's small builders, forecourts, and retail tenants from the upper floors of `office_e` (`22 m`, the tallest block on the quad).
- **Solicitor** (`09:00–18:00`): Works the late hour past five in `office_w` (`18 m`), handling property transfers, tenancy disputes, and appeals against Port Accord's automated traffic-court notices.
- **Council officer** (`09:00–17:00`): Runs overspill planning, licensing, and environmental-health desks out of `office_s` when the main Town Hall has no spare meeting rooms.

---

## Who lives here

Nobody lives in the office quadrangle. `base:offices` is not listed in `mods/base/people/homes.json` (`0` residents). After 18:30 the courtyard belongs to the four sodium lamps, the `ticket_machine`, and whatever late sedan forgot to move before the gatehouse closed.

---

## Three things a player can use

Grounded in `docs/objects.md` heft tiers, verbs, and live entities inside `mods/base/blocks/offices.json`:

1. **The gatehouse desk and swivel chair (`base:desk` heavy, `base:chair` light — push/sit/carry)**
   - **What they are**: The lone office `desk` and `chair` tucked inside the `5 × 3 × 4 m` walk-in `gatehouse`, facing the `3.0 × 1.2 m` north `glass_pane` that watches the incoming drive.
   - **Use**: Sit behind the glass and play courtyard security, pick up the light `chair` and carry it out onto the painted bays to reserve a parking space, or shove the `desk` across the `1.4 × 2.2 m` south door to turn the gatehouse into a tiny concrete bunker.
   - **Before You, After You**: The duty clerk leaves a clipboard and a cold mug on the desk while checking passes. If the player walks off with the chair or wedges the desk in the doorway, the morning clerk spends twenty minutes standing up by the window glaring at anybody who parks near the cones.

2. **The two driveway cones (`base:cone` × 2, light — pick up/carry/throw)**
   - **What they are**: Two orange traffic cones flanking the north entry lane at `[-3, -24]` and `[3, -24]` between `office_nw` and `office_ne`.
   - **Use**: Grab both cones and rearrange the entry chicane, chuck one straight through the gatehouse's `3.0 × 1.2 m` north glass, or set them up on the courtyard asphalt for a ten-car slalom.
   - **Before You, After You**: Placed to keep delivery vans from cutting across the planted strips at `[±13.5, -20.5]`. Kick them across the drive and the next council officer walking in from the street nudges them back with a polished shoe.

3. **The ten parked courtyard vehicles (`base:sedan` × 8, `base:pickup` × 1, `base:van` × 1 — enter/drive)**
   - **What they are**: Ten awake vehicles parked nose-in and nose-out along the twenty white-lined bays (`z = -7` and `z = +7`).
   - **Use**: Pick from eight sedans in subdued office colours (slate, dark blue, olive, burgundy, cream, charcoal, rust), a mustard-gold `pickup`, or a white `van` — all trapped behind a single 8-metre north exit past the gatehouse.
   - **Before You, After You**: Staff arrive between 08:30 and 09:05 and stay parked until late afternoon unless an accountant heads out to a client audit. Stealing the white van or cutting across the painted strips triggers instant plate capture at the north mouth and leaves the owner stranded by the `ticket_machine` at five.

---

## What people say

Exact `mods/base/talk/` schema — four lines per job, reflecting Port Accord's everyday paperwork and the One Note Different rule (automated AI traffic-court appeals, automated pay-by-plate meters, Megacorp contract consolidation, digital planning portals):

```json
{
  "about": "Lines for staff at Port Accord Office Court (base:offices).",
  "lines": [
    {
      "id": "offices_clerk_01",
      "job": "Clerk",
      "text": "The ticket machine on the south corner stopped taking coins two years ago, and half the visitors still kick the slot."
    },
    {
      "id": "offices_clerk_02",
      "job": "Clerk",
      "text": "Three different firms rent floors in the east block, and every courier still dumps all their parcels in our tiny gatehouse."
    },
    {
      "id": "offices_clerk_03",
      "job": "Clerk",
      "text": "If the customs portal hangs before noon we're all stuck printing paper copies like it's nineteen ninety-five."
    },
    {
      "id": "offices_clerk_04",
      "job": "Clerk",
      "text": "Don't park past the two orange cones on the north drive — the van from the stationery warehouse doesn't brake for saloons."
    },
    {
      "id": "offices_accountant_01",
      "job": "Accountant",
      "text": "Half the independent hauliers in the Yards are two late invoices away from being swallowed by Merrocks."
    },
    {
      "id": "offices_accountant_02",
      "job": "Accountant",
      "text": "The software flags every odd receipt automatically now, which mostly means I spend my Tuesday explaining what a pub lunch is to a screen."
    },
    {
      "id": "offices_accountant_03",
      "job": "Accountant",
      "text": "Courtyard rent went up again in April — half what Megacorp Tower charges, and the lifts here still stop a centimetre below the floor."
    },
    {
      "id": "offices_accountant_04",
      "job": "Accountant",
      "text": "Keep your voice down by the west lawn; the partners take client calls under the poplars whenever the air conditioning dies."
    },
    {
      "id": "offices_solicitor_01",
      "job": "Solicitor",
      "text": "Three out of five walk-ins this month are drivers trying to overturn an automated camera-grid fine from the Spine."
    },
    {
      "id": "offices_solicitor_02",
      "job": "Solicitor",
      "text": "The AI magistrate turns round a traffic ruling in four minutes flat, and it takes me four weeks to get a human clerk to read the appeal."
    },
    {
      "id": "offices_solicitor_03",
      "job": "Solicitor",
      "text": "If you're buying a cottage out past Stanehollow, check the quarry blasting easement before you sign anything."
    },
    {
      "id": "offices_solicitor_04",
      "job": "Solicitor",
      "text": "Yes, I'm still here past five; nobody ever remembers to bring their witness until ten to six."
    },
    {
      "id": "offices_council_01",
      "job": "Council officer",
      "text": "We moved planning overspill out of Town Hall three winters back for six weeks, and somehow my filing cabinet is still in South Block."
    },
    {
      "id": "offices_council_02",
      "job": "Council officer",
      "text": "Every shopfront change on the Plat needs an accessibility review now, even if they're only replacing a rotten threshold."
    },
    {
      "id": "offices_council_03",
      "job": "Council officer",
      "text": "Tell the gatehouse if the south-west dumpster's overflowing — the collection contractor won't reverse past ten parked saloons."
    },
    {
      "id": "offices_council_04",
      "job": "Council officer",
      "text": "Half my inbox is complaints about the noise from Wendbank works, and the other half is complaints when a works shifts out of town."
    }
  ]
}
```

---

## Its sign

- **North driveway monolith (beside the `gatehouse`)**: Brushed-stone and dark-bronze tenant directory plinth matching the warm greys of the five blocks — slate-charcoal panel `#3a3d42`, pale stone surround `#b3a88e`, crisp off-white sans-serif lettering `#e6e4dc` arranged in removable tenant slats:
  - Header: **`MERCER COURT · COMMERCIAL & CIVIC OFFICES`**
  - Slats: **`NORTH & WEST — SOLICITORS & CHAMBERS · EAST — CHARTERED ACCOUNTANTS · SOUTH — COUNCIL OVERSPILL & REGISTRY · PERMIT PARKING ONLY`**.

---

## What a player will try (the What If rule)

1. **Drive the white `van` through the narrow gap between `office_nw` and `office_ne` and wedge it sideways right in front of the `gatehouse`, sealing all nine other cars inside the quadrangle.**
   - *What happens*: Because the north entry at `[0, 0, -34]` is the ONLY road out of the enclosed five-building rectangle, corking the `8 m` driveway traps every commuter saloon in the courtyard. At 17:00, clerks and accountants pile out of all five blocks into a walled-in car park with nowhere to turn.

2. **Smash a sedan straight into the `3.0 × 1.2 m` north `glass_pane` of the `gatehouse` and try to park inside the `5 × 4 m` stone hut.**
   - *What happens*: The window shatters right over the `desk` and `chair`, the bonnet stops hard against the `1.0 m` stone sill, and anybody standing inside gets a front-row view of a bumper hovering over their clipboard while both driveway cones spin across the asphalt.

3. **Run a courtyard demolition derby using all ten awake vehicles without ever leaving the block.**
   - *What happens*: The five towering office walls turn the twenty-bay car park into a natural enclosed bowl with zero outside traffic interference — ideal for chaining vehicle swaps, launching off the low planted strips between the oaks and poplars, and knocking the `dumpster` and `trash_can` across the footpath past the `ticket_machine`.

Next: staging/gemini/sheet_park.md.
