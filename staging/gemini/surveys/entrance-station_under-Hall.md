# City-block public entrance survey: `entrance-station_under-Hall`

- **Post-index city-block pass (`RESERVE.md`):** block `station_under` · entrance node `Hall` · model `station_hall`
- **Verified placement:** `rail:at=64` · scene `mods/base/blocks/station_under.tscn`
- **Source:** `art/metro_station.py` (blob `eda13092`) · GLB `mods/base/models/station_hall.glb` (`360268` bytes, `6384` tris, bbox `37.60 × 5.80 × 80.60 m`)
- **Status:** `survey-done` · **Next eligible key:** `entrance-wendwater_station-Hall`
- **Proof views:** [`entrance-station_under-Hall_current.jpg`](entrance-station_under-Hall_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-station_under-Hall_drawing.svg`](entrance-station_under-Hall_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Underground metro station concourse (`South Ditch`, rail at=64) linking the recessed ticket-gate alcove and lift/service door to twin 80.6 m side platforms.
- **Tightest clearance & ground contact:** Wide unobstructed underground platforms with recessed 5-aisle ticket barrier bank, grounded waiting benches, yellow platform edge strips, and ~4.80 m ceiling clearance.

## Finding
- Demonstrated problem: the continuous teal platform wall stripe (`art/metro_station.py`) runs unbroken straight across the platform-side lift/service doorway opening at ~1.6 m eye height, slicing across the open doorway like a horizontal bar.

## Matching Godot in-game check
- Walk along the east platform of `station_under` (South Ditch, rail at=64) past the fare-gate alcove at eye height (`1.65 m`); verify the teal wall band crossing right through the open side doorway.

## Missing evidence
- Missing: Godot live lighting check of the street canopy descent (`Street/Canopy` + `Stair`) into `Hall`.
