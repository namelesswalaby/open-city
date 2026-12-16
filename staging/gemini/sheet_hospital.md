# Building Sheet: `hospital` (Sedge General Hospital)

## Chosen
- **Block**: `base:hospital` (`mods/base/blocks/hospital.json`, title `"Hospital"`, **Sedge General Hospital** — opened in 1974 to take over acute care from the 1863 Old Infirmary in Lowside, `mods/base/lore/city.md` line 431).
- **Structures & exact layout** (read directly from `mods/base/blocks/hospital.json`):
  - **`wards`** (`pos [2, 0, -16]`, `60 × 22 × 20 m` six-storey 1974 pale concrete `#d9d6cc` ribbon-window ward tower carrying a `5 × 5 m` red `#b3261e` cross at `y = 17 m` on its south face).
  - **`wing`** (`pos [-22, 0, 3]`, `20 × 11 × 18 m` three-storey west outpatient wing in `#cfcbbf` with south front door overlooking the 16-bay visitor car park).
  - **`emergency`** (`pos [8, 0, 3]`, `22 × 4.6 × 18 m` walk-in A&E department, `enterable: true`, `#9aa39c` hospital linoleum floor, `#b3261e` red arrival canopy over the `4.0 × 2.8 m` south entrance and `5.0 × 1.8 m` breakable `glass_pane` waiting-room window, plus a `3.2 × 2.8 m` east ambulance-bay entrance opening straight onto two awake `base:ambulance` rigs at `[22.5, 0.3, 7]` and `[22.5, 0.3, 14]`):
    - **Reception & waiting room**: twin triage `counter`s (`[-5.5/-3.1, -1.0]`) with two staff `chair`s behind, four banks of linked metal waiting `seats`, and a ready `trolley` beside the east ambulance doors (`[9.9, 0.515, -1.0]`).
    - **Three rear treatment bays** (behind the `#eef0ea` partition at `z = -3.5` with three `1.4 m` doorways, divided at `x = -3.6` and `+3.6`): each bay holds an examination `trolley`, supply `cabinet`, and clinician `chair` under individual ceiling lights.
  - **Grounds**: `16 × 16 m` painted **H helipad** (`[27, 0, 27]`, marked by four corner `cone`s), painted red cross on the ambulance drop-off apron (`[6, 0, 18]`), 16-bay west car park with four parked visitor vehicles, `bench` × 2, `trash_can`, kerbside `bus_shelter`, and six shade trees along the quiet north perimeter.
- **Jobs**: keeps all three canonical `base:hospital` rows verbatim from `mods/base/people/jobs.json` lines 22–24 (`Nurse`, `Doctor`, `Hospital porter`) and adds `Paramedic` (matching `base:medic` in `mods/base/talk/talk.json` line 15) for the two parked ambulances and east A&E doorway.
- **Currency**: omitted / relative only; no real-world hospital chains, brands, or people.

---

## Why it is here (Star Trek V)

Port Accord opened Sedge General in 1974 when the Victorian Old Infirmary down in Lowside could no longer fit modern theatres, ambulances, or a rooftop/apron helipad, putting up a six-storey ribbon-window concrete block with a red cross visible halfway across the Collar. In 2030 the hospital stays stretched to its seams around the clock: quarry injuries from Stanehollow, motorway pile-ups off the Cutting and the Spine, Wendwater Laboratories shift accidents, and whatever mayhem the player just left on the Circle all funnel through the red canopy and east ambulance doors, while Wendwater's own pharmaceutical contracts keep the three rear treatment `cabinet`s stocked with painkillers and synthetic dressings at municipal rates.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (first three rows verbatim from `mods/base/people/jobs.json` lines 22–24):

```json
[
  { "name": "Nurse", "at": ["base:hospital"], "share": 3, "hours": [7, 19] },
  { "name": "Doctor", "at": ["base:hospital"], "share": 1, "hours": [8, 18] },
  { "name": "Hospital porter", "at": ["base:hospital"], "share": 1, "hours": [20, 6] },
  { "name": "Paramedic", "at": ["base:hospital"], "share": 2, "hours": [0, 24] }
]
```

*(Nurses staff the twin triage `counter`s and rotate through the three partitioned treatment cubicles; doctors move between the `wing` outpatient block and the rear cubicles checking charts; night porters cover `20:00–06:00` wheeling `trolley`s between the ambulance bay and the wards while keeping the quiet waiting room swept; paramedics stage beside the two awake `base:ambulance` vans at `[22.5, 7 / 14]` and walk straight in through the `3.2 m` east bay door.)*

---

## Who lives here

Nobody has a home address in `base:hospital` (not listed in `mods/base/people/homes.json`), though every hour of the night finds nurses on break on the front `bench`es, night porters pushing trolleys across the `#9aa39c` linoleum, and an ambulance idling under the east lamps.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The three partitioned rear treatment bays (`trolley` × 3, `cabinet` × 3, `chair` × 3) & front triage `counter`s**
   - **Where**: inside the walk-in `emergency` building (`pos [8, 0, 3]`): twin triage `counter`s just inside the `4.0 m` south door, leading through three `1.4 m` doorways in the `#eef0ea` partition into three individual treatment cubicles (`lights.rooms` at `[-7.2 / 0 / +7.2, -6.1]`).
   - **When used**: step up to the triage `counter` or climb into an open treatment bay beside `cabinet` (`armful` 40 kg) to get patched up to full health (stopping bleeding/bruising after a fight, with a brief nurse check-up) — or raid a `cabinet` in the quiet night shift for a pocket bandage pack without signing your name at reception.
   - **Before You, After You**: before you walk under the red `#b3261e` canopy, a nurse sits behind the west triage `counter` typing notes while a bruised dockworker sits hunched on the metal waiting `seats` (`[4.2, 0.43, 1.5]`); after you leave a cubicle, the nurse rolls the examination `trolley` straight against the partition wall and wipes the cabinet top.

2. **The waiting-room metal `seats` & outside arrival `bench`es (`[-4, 0.45, 13.2]`, `[15, 0.45, 21]`)**
   - **Where**: four linked metal waiting benches inside `emergency` (`seats` kind: `metal`, seats at `0.45 m`, facing the triage counters and `5.0 m` glass window) plus two outdoor timber `bench`es flanking the red-cross ambulance apron and kerbside `bus_shelter`.
   - **When used**: sit (`[E] Sit`) to wait out a storm or watch ambulances and visitor cars roll across the painted red cross, listening to nurses, porters, and patients trade Port Accord gossip without attracting attention.
   - **Before You, After You**: before you sit on the east outdoor `bench` at `[15, 0.45, 21]`, an off-shift porter drinks paper-cup tea looking over at the `16 × 16 m` painted H helipad; after you stand up, a visitor with flowers walks past toward the `wing` outpatient doorway.

3. **The two parked `base:ambulance` vans & `16 × 16 m` painted H helipad (`[27, 0, 27]`)**
   - **Where**: two awake `base:ambulance` vehicles parked nose-south along the east emergency lane (`[22.5, 0.3, 7]` and `[22.5, 0.3, 14]`) right outside the `3.2 m` ambulance door, just north of the `16 × 16 m` dark-asphalt helipad framed by four `cone`s (`[19.2..34.8]`).
   - **When used**: climb into an ambulance (`enter` verb) to drive a nimble, siren-equipped rescue box van across Port Accord (parting city traffic when the lights flash), or land a stolen helicopter cleanly on the `16 × 16 m` H pad right beside the emergency doors for a fast rooftop/medevac extraction.
   - **Before You, After You**: before you round the east corner, a paramedic stands between the two ambulances checking the rear door latch while the `trolley` just inside the `3.2 m` doorway waits with fresh blankets; after you move on, they step back into the A&E bay for a clipboard.

---

## What people say

Four lines for each job, in the exact `mods/base/talk/` schema (One Note Different):

```json
{
  "lines": [
    {
      "id": "hosp_nurse_1",
      "job": ["Nurse"],
      "hours": [7, 19],
      "text": "If you're bleeding on the lino, bay two's open. If you're just hiding from a patrol car, the waiting seats are over by the glass."
    },
    {
      "id": "hosp_nurse_2",
      "job": ["Nurse"],
      "text": "Half the dressings in those cabinets have Wendwater's teal stripe on the box now. Works fine, costs the council double."
    },
    {
      "id": "hosp_nurse_3",
      "job": ["Nurse"],
      "mood": ["warm"],
      "text": "We patched up three people from the Old Hole track last Sunday and two of them went straight back for the final heat."
    },
    {
      "id": "hosp_nurse_4",
      "job": ["Nurse"],
      "saw": "crime",
      "text": "Get that weapon out of A&E! There's a police dispatch line straight off the triage desk!"
    },
    {
      "id": "hosp_doc_1",
      "job": ["Doctor"],
      "hours": [8, 18],
      "text": "Six floors of wards upstairs and the only room anybody in Port Accord ever sees is the ground-floor red canopy."
    },
    {
      "id": "hosp_doc_2",
      "job": ["Doctor"],
      "text": "People walk out of here patched up after a crash and get straight back onto the Cutting at eighty. Keeps us in business."
    },
    {
      "id": "hosp_doc_3",
      "job": ["Doctor"],
      "mood": ["short"],
      "text": "Don't lean on the examination trolley — I've got a broken collarbone coming through the east doors."
    },
    {
      "id": "hosp_doc_4",
      "job": ["Doctor"],
      "mood": ["warm"],
      "text": "Old Infirmary down in Lowside was all high steps and draughty brick. Ugly as this concrete block is, the floors are flat."
    },
    {
      "id": "hosp_porter_1",
      "job": ["Hospital porter"],
      "hours": [20, 6],
      "text": "Night shift's mostly pushing trolleys past the reception desk and keeping people from parking on the painted H."
    },
    {
      "id": "hosp_porter_2",
      "job": ["Hospital porter"],
      "weather": ["rain", "storm"],
      "text": "Rain turns the Spine into a bowling alley. Every storm night both ambulances run warm till six."
    },
    {
      "id": "hosp_porter_3",
      "job": ["Hospital porter"],
      "mood": ["warm"],
      "text": "Bench by the red cross is quiet at three in the morning — you can hear the Wend ferry bell if the wind sits west."
    },
    {
      "id": "hosp_porter_4",
      "job": ["Hospital porter"],
      "mood": ["short"],
      "text": "Leave those four cones round the helipad where they are. Pilot hates landing blind."
    },
    {
      "id": "hosp_medic_1",
      "job": ["Paramedic"],
      "text": "East doorway's three metres wide so we can roll straight off the back step without catching an elbow."
    },
    {
      "id": "hosp_medic_2",
      "job": ["Paramedic"],
      "mood": ["short"],
      "text": "Keep clear of the ambulance bay. If a call drops in the Circle we pull out in ten seconds."
    },
    {
      "id": "hosp_medic_3",
      "job": ["Paramedic"],
      "text": "City cameras beat the 999 call half the time now — we get the junction coordinates before the witnesses stop shouting."
    },
    {
      "id": "hosp_medic_4",
      "job": ["Paramedic"],
      "mood": ["warm"],
      "text": "Need a stitch or a breather? Step under the red canopy — nobody here asks how you caught the bruise."
    }
  ]
}
```

---

## Its sign

- **Name over the door**: **SEDGE GENERAL HOSPITAL — EMERGENCY** (white sans-serif capitals across the `#b3261e` red arrival canopy fascia at `y = 3.4 m`, backed high overhead by the `5 × 5 m` red cross `cross_bar`/`cross_post` bolted to the `#d9d6cc` six-storey ward tower at `y = 17 m` and the matching red cross painted straight onto the concrete arrival apron at `[6, 0, 18]`).
- **Colours (hex)** (strictly matching `mods/base/blocks/hospital.json`):
  - Emergency canopy, tower cross & apron cross: `#b3261e` (clinical emergency crimson)
  - Lettering & helipad H markings: `#d8d8d0` / `#eef0ea` (clean off-white)
  - 1974 concrete ward tower & wing: `#d9d6cc` / `#cfcbbf` (weathered pale precast)
  - A&E linoleum floor: `#9aa39c` (institutional sage-grey)
- **Lettering**: crisp mid-1970s municipal sans-serif capitals in stark white along the red steel canopy edge, readable immediately from the kerb bus shelter and incoming ambulances turning off the street.

---

## What a player will try (the What If rule)

1. **Driving an ambulance or compact car straight through the `4.0 × 2.8 m` south emergency entrance — or straight in the `3.2 × 2.8 m` east ambulance door — and smashing right out through the `5.0 × 1.8 m` waiting-room `glass_pane` window**: Both open doorways easily admit a car or motorbike onto the `#9aa39c` linoleum floor, scattering the four metal waiting `seats` (`armful` 25 kg) and rolling `trolley`s (`armful` 30 kg) across reception while smashing the `5.0 m` breakable `glass_pane` (`glass` kind: `shatter`, `car: goes_through`) showers glass straight across the painted red cross outside and brings police racing from the Circle.
2. **Stealing one of the two parked `base:ambulance` vans (`[22.5, 7 / 14]`) right in front of the paramedics or landing a helicopter squarely on the `16 × 16 m` painted H pad (`[27, 0, 27]`)**: Setting a helicopter down inside the four corner `cone`s (`[19.2..34.8]`) blows the `3 kg` light cones tumbling across the car park while giving a seamless rooftop-style hot extraction straight out of A&E; boosting an ambulance triggers a live police alert while letting you blast through traffic with flashing sirens (and even ram the parked visitor cars in the 16-bay lot on your way out).
3. **Ducking into one of the three partitioned rear treatment cubicles (`z = -8.75..-3.5`) during a gunfight and pushing the `30 kg` `trolley`s and `40 kg` `cabinet`s to block the `1.4 m` doorways**: Every cubicle has solid `#eef0ea` walls and a single `1.4 m` entry, turning the three bays into tight close-quarters cover rooms where loose hospital gear (`trolley`, `cabinet`, `chair`) slides and clatters under gunfire while nurses flee through the wide east ambulance doors.

Next: staging/gemini/sheet_school.md.
