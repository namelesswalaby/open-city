# City-block public entrance survey: `entrance-stanehollow_station-Ramp`

- **Post-index city-block pass (`RESERVE.md`):** block `stanehollow_station` · entrance node `Ramp` · model `station_ramp`
- **Verified placement:** `rail:at=389` · scene `mods/base/blocks/stanehollow_station.tscn`
- **Source:** `art/stanehollow_station.py` (blob `29ae0ba3`) · GLB `mods/base/models/station_ramp.glb` (`17424` bytes, `240` tris, bbox `10.00 × 2.05 × 3.00 m`)
- **Status:** `survey-done` · **Next eligible key:** `entrance-station_open-Station`
- **Proof views:** [`entrance-stanehollow_station-Ramp_current.jpg`](entrance-stanehollow_station-Ramp_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-stanehollow_station-Ramp_drawing.svg`](entrance-stanehollow_station-Ramp_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Street-to-platform stone access ramp climbing +1.00 m from village street level to the back edge of Stanehollow station platform.
- **Tightest clearance & ground contact:** 2.50 m clear flagged width between twin 0.24 m stone kerbs and 0.95 m high iron handrails on both sides over a 10.00 m run.

## Finding
- Demonstrated problem: the ramp climbs `1.00 m` over `10.00 m` (`1 in 10` slope, `art/stanehollow_station.py:26-27`), steeper than the `PACK.md` access standard (`1 in 12` max, requiring `>= 12.0 m` run plus level top/bottom landings and a mid-run landing above `0.76 m` rise).

## Matching Godot in-game check
- Walk up `Ramp` at `stanehollow_station` (Stanehollow, rail at=389) from street level (`+x = 10.0 m`) to the platform edge (`x = 0.0 m`); verify kerb/handrail grounding and note the `1:10` gradient.

## Missing evidence
- Missing: Godot live grade transition check at the bottom coping (`x = 10.0 m`) against terrain.
