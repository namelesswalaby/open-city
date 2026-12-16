# Vehicle Role: The Fire Engine (`base:fire_engine`)

*What the fire engine does in Port Accord (and Oxgate / the four towns) when the player is not there (`staging/gemini/PACK.md`, Standing List).*

## Chosen

- **Vehicle & home base**: `base:fire_engine` — two live pumpers stationed on the front apron of `base:fire_station` (`[-17, 14]` and `[-6, 14]`, beside the red chief's `base:pickup` at `[5, 14]`), plus Oxgate's three district fire houses (`docs/towns/oxgate.md`, item 37) once placed.
- **Design goal**: Give `base:fire_engine` an unmistakable, grounded daily routine in the city — morning hydrant checks, routine automatic-alarm turnouts, protective road-blocking posture on scene, and live fire/wreck response — so heavy red apparatus feel like working city hardware even when the player stays quiet.
- **No currency units**: False-alarm charges and hydrant maintenance budgets use relative phrasing only.

---

## Why it is on the road (Star Trek V)

Most fire-service work in a real city is not towering infernos — it is false alarms in tower estates, burnt toast in school kitchens, vapour sensors tripping beside airport fuel bunds (`base:hangars`), overheated motor bearings at `base:works`, smoking brakes on a haulage lorry outside `base:depot`, and checking that the street `base:hydrant` caps have not been buried under fresh tarmac.

In 2030 (One Note Different), every commercial kitchen, tower lobby, fuel bund, and industrial works in Port Accord wires its smoke and vapour detectors straight into the **Automated Alarm Grid**. That cuts response times in half — and guarantees that Engine 1 rolls out at least once an hour for a dusty warehouse sensor or an estate hallway toaster, keeping the heavy pumpers visibly moving through the Plat, Eastfield, and the Yards all day.

---

## What it does without the player (autonomous cycle)

Each `base:fire_engine` runs a clean five-state municipal loop:

1. **Apron standby (`base:fire_station`, `[-17, 14]` / `[-6, 14]`)**
   - Engine 1 holds first-out bay standby (`[-17, 14]`); Engine 2 holds second-out standby (`[-6, 14]`) and takes non-emergency inspection circuits so the station is never left completely empty on a routine morning.
2. **Morning hydrant & lane check (`08:30–11:00`, `siren OFF`, `amber/work lights ON`)**
   - Once each morning, Engine 2 rolls out calmly at traffic speed along a loop of mapped `base:hydrant` street-things (outside `base:works`, `base:docks`, `base:depot`, and `base:police_station`). It pauses `20–30 s` at two or three hydrants with amber work beacons blinking while a firefighter steps down to inspect clearances and confirm fire-lane widths (especially narrow alleys and estate gates).
3. **Automatic alarm & smoke callout (`outbound: full lightbar + siren + intersection air horn`)**
   - Every `15–25` in-game minutes (staggered out of phase with `base:ambulance` calls), dispatch generates an ordinary alarm event at a high-risk or dense block:
     - *Industrial / transport*: `base:works`, `base:filling_station`, `base:hangars`, `base:depot`, `base:docks`, `base:warehouses`.
     - *Civic / residential*: `base:estate`, `base:school`, `base:shops`, `base:mall`, `base:mega_mart`, `base:motel`.
   - Engine 1 clears the apron with full red-and-blue strobes, wailing siren, and short low air-horn blasts entering junctions; AI traffic pulls aside and halts cleanly across crossings. (In Oxgate, routing checks active freight trains and detours via Mill Street's underpass or the Viaduct Street overpass per `docs/towns/oxgate.md`'s stopped-train trace.)
   - **On scene (`35–60 s`)**: Pulls up in classic **fend-off blocking posture** — angled slightly across the kerb lane to shield the crew from passing cars — switches from siren to steady scene strobes and side floodlights, and sends two **Firefighter** NPCs to the doorway or alarm box to inspect and reset the panel.
   - **Return to `base:fire_station`**: Cuts emergency lights, merges politely back into traffic, and reverses squarely onto its apron bay.
4. **Airport & forecourt standby escort (`occasional, siren OFF`)**
   - Once per afternoon, if a fuel delivery or heavy aircraft turn is active near `base:hangars` or `base:filling_station`, the red chief `base:pickup` (`[5, 14]`) or Engine 2 makes a quiet site-safety pass and loops back to the station.
5. **Live world response (Before You, After You)**
   - Whenever any vehicle ignites, explodes, or smashes a `base:filling_station` pump island anywhere on the road grid, Engine 1 immediately drops routine loops and responds code-3 straight to the burning wreck — parking in fend-off posture `10–12 m` upwind, knocking down the blaze with its roof monitor / hose spray, and holding scene lights until the smoke clears and the wreck cools.

---

## Crew & ambient talk

Canonical `Firefighter` job in `mods/base/people/jobs.json` plus optional `Night firefighter` coverage and four lines in `mods/base/talk/` schema:

```json
[
  { "name": "Firefighter", "at": ["base:fire_station"], "share": 1, "hours": [8, 20] },
  { "name": "Night firefighter", "at": ["base:fire_station"], "share": 1, "hours": [20, 8] }
]
```

```json
{
  "about": "Lines for fire crews operating out of Port Accord Fire Station (base:fire_station).",
  "lines": [
    {
      "id": "fire_engine_crew_01",
      "job": "Firefighter",
      "text": "Every commercial boiler and tower hallway's wired straight to our alarm board now — three times a shift we turn out for burnt toast in Eastfield."
    },
    {
      "id": "fire_engine_crew_02",
      "job": "Firefighter",
      "text": "Hydrants send pressure readings over the city mesh, sure, but I still walk out with a wrench every Tuesday to make sure nobody parked a skip on top of one."
    },
    {
      "id": "fire_engine_crew_03",
      "job": "Firefighter",
      "text": "Engine One blocks the lane on purpose when we stop; give Port Accord drivers half a kerb and they'll try squeezing a delivery van right past the hoses."
    },
    {
      "id": "fire_engine_crew_04",
      "job": "Night firefighter",
      "text": "Vapour sensors at the airport fuel bund go off whenever fog settles fast — gets the whole watch down the pole before midnight."
    }
  ]
}
```

---

## What a player will try (the What If rule)

1. **Hijack the heavy pumper while Engine 1 is parked angled across `base:shops` on a false alarm and blast straight through a police roadblock.**
   - *What happens*: The fire engine's sheer mass shoves ordinary sedans and barriers aside while firefighters sprint out of the shop doorway waving helmets — instantly drawing a high-priority response from Port Accord Police as the vehicle's GPS beacon broadcasts its hijack.
2. **Park a stolen van directly across the mouth of `base:fire_station` (`[-17, 14]` / `[-6, 14]`) right before an automatic alarm turns out.**
   - *What happens*: Engine 1 fires its air horn and strobes at the blocked apron; if the player refuses to move, the crew switches to the clear second bay (or uses the red chief's `pickup` to nose round the kerb) while dispatch logs an obstruction on the camera pole outside.
3. **Fire the roof water monitor / deck cannon while tearing down Town Hall Square or the Plat.**
   - *What happens*: Pedestrians scatter out of the spray arc, loose light props (`cone`, `trash_can`, `chair`, `ball`) tumble across the flagstones, and the city's camera grid tags a runaway municipal apparatus within two blocks.

Next: all items in staging/gemini/PACK.md are complete; re-check PACK.md on the next pull.
