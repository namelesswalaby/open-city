# Vehicle Role: The Ambulance (`base:ambulance`)

*What the ambulance does in Port Accord (and the four towns) when the player is not there (`staging/gemini/PACK.md`, Standing List).*

## Chosen

- **Vehicle & home base**: `base:ambulance` — two live rigs stationed on the east emergency apron of `base:hospital` (`[22.5, 7]` and `[22.5, 14]`, directly outside the `3.2 × 2.8 m` east A&E doors of Sedge General Hospital, plus one rig at Oxgate's crossroads hospital once landed).
- **Design goal**: Turn `base:ambulance` from a parked decoration with a working siren into a living municipal service that responds to ordinary city life (falls, works scrapes, traffic bumps, inter-town transfers) and keeps moving whether or not the player is watching.
- **No currency units**: Ambulance transport and city budgets use relative phrasing only.

---

## Why it is on the road (Star Trek V)

Port Accord is a dense, damp working city: retirees walking the estates and parks, machinists and dockers working heavy iron in Wendbank and the Yards, weekend players twisting knees at `base:sports_ground`, and commuters bumping bumpers on the Spine. Two white-and-red ambulances sitting motionless on the hospital apron all day make Sedge General look closed.

In 2030 (One Note Different), Port Accord's Ambulance Dispatch runs a **predictive staging board** fed by the city's traffic and health-alert grid — quietly nudging one spare rig out to a kerb near the Spine, Lakegate, or Eastfield ten minutes before rush hour or a Saturday match, while keeping the second rig backed into the east A&E bay for immediate city calls.

---

## What it does without the player (autonomous cycle)

Each `base:ambulance` cycles cleanly through five lightweight states driven by the game clock and ordinary world events:

1. **Bay standby (`base:hospital` east apron, `[22.5, 7]` / `[22.5, 14]`)**
   - Default rest state with engine off and lightbar dark. At least one of the two rigs stays at the hospital apron whenever no urgent call is active.
2. **Quiet staging (`siren OFF`, `lights OFF`)**
   - During peak windows (`07:30–09:30`, `16:00–18:30`, and Saturday afternoons `13:00–17:00`), the duty rig drives at normal traffic speed to a kerbside staging spot near `base:filling_station`, `base:sports_ground`, `base:retail`, or the Spine edge, parks cleanly with the crew inside reading tablets or grabbing tea, and returns to base after 30–45 in-game minutes if uncalled.
3. **Routine city callout (`outbound: lights + siren`; `night residential final 40 m: lights only`)**
   - Every `10–18` in-game minutes (capped to one active synthetic call at a time so the city never drowns in sirens), the city picks an ordinary lived-in block weighted by time of day:
     - *Daytime*: `base:works`, `base:docks`, `base:shops`, `base:park`, `base:estate`, `base:school`, `base:sports_ground`.
     - *Night (`22:00–06:00`)*: `base:estate`, `base:terrace`, `base:motel`, `base:filling_station`, or a Spine/Collar junction.
   - Nearest idle ambulance rolls out with flashing lightbar and wailing siren; oncoming and same-lane AI traffic eases toward the kerb and slows to let it clear intersections.
   - **On scene (`25–45 s`)**: Pulls up at the kerb with hazards and amber rear strobes flashing. Two **Paramedic** crew NPCs step out to the pavement or doorway, check the seated/waiting citizen, and escort them into the rear compartment (or pack up and clear if it was a minor check-up).
   - **Return to `base:hospital`**: Drives back to the east A&E apron (`lights only` for routine transfers, `lights + siren` for urgent runs), backs cleanly toward the `3.2 m` east doors, pauses `20 s` for handover and wipe-down, then resets to **Bay standby**.
4. **Scheduled country transfer (`09:30` & `15:30`, `siren OFF`)**
   - Twice a day, one rig makes a calm, non-emergency patient/clinic run out past the Collar toward Stanehollow, Damhead, Tolvermill, or Oxgate and back to Sedge General — giving country roads authentic municipal traffic without constant wailing.
5. **Live world response (Before You, After You)**
   - Whenever any pedestrian is knocked down by AI traffic (or by the player!) or a high-speed road collision occurs on a mapped road, dispatch preempts quiet staging and sends the nearest idle ambulance to the actual crash coordinates. Crews revive or collect the downed pedestrian cleanly instead of letting bodies vanish in thin air.

---

## Crew & ambient talk

Exact `mods/base/people/jobs.json` addition and four lines in `mods/base/talk/` schema:

```json
[
  { "name": "Paramedic", "at": ["base:hospital"], "share": 2, "hours": [7, 19] },
  { "name": "Night paramedic", "at": ["base:hospital"], "share": 1, "hours": [19, 7] }
]
```

```json
{
  "about": "Lines for ambulance crews operating out of Sedge General Hospital (base:hospital).",
  "lines": [
    {
      "id": "ambulance_crew_01",
      "job": "Paramedic",
      "text": "The staging app parks us outside Eastfield shops twenty minutes before school lets out; half the time we just end up buying tea."
    },
    {
      "id": "ambulance_crew_02",
      "job": "Paramedic",
      "text": "Siren goes off on the last street into an estate after eleven — no point waking three slab blocks over a sprained wrist."
    },
    {
      "id": "ambulance_crew_03",
      "job": "Paramedic",
      "text": "Traffic yields fine on the Plat, then somebody with headphones on steps straight off the kerb staring at their screen."
    },
    {
      "id": "ambulance_crew_04",
      "job": "Night paramedic",
      "text": "Two rigs on the east apron, and on a wet Friday both are out past the Collar before midnight."
    }
  ]
}
```

---

## What a player will try (the What If rule)

1. **Tailgate a siren-blaring ambulance down the Spine to surf the traffic gap it clears.**
   - *What happens*: Works brilliantly! Because AI traffic pulls aside for the ambulance's siren cone, a player hugging its rear bumper gets a high-speed shortcut across the Plat — right up until the ambulance brakes hard for a kerbside stop at `base:shops` or a Spine camera pole snaps the player running the red light behind it.
2. **Steal the ambulance off the kerb while the two paramedics are ten paces away checking a citizen in `base:park`.**
   - *What happens*: The paramedics sprint back to an empty kerb, wave their arms, and radio dispatch (who immediately scrambles the second `base:ambulance` from `base:hospital` to finish the call and flags the stolen rig's transponder on the city camera grid).
3. **Flip on a stolen ambulance's siren to part traffic and park inside the east A&E apron.**
   - *What happens*: Civilian drivers yield cleanly to the lights and siren for the first couple of blocks, until the camera grid checks the rig's missing crew badge and hands the pursuit off to Port Accord Police.

Next: staging/gemini/role_fire_engine.md.
