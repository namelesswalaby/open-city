# City-block public entrance survey: `entrance-police_station-Buildings_Station`

- **Post-index city-block pass (`RESERVE.md`):** block `police_station` · entrance node `Buildings/Station` · model `police_station`
- **Verified placement:** `-6,-7` · scene `mods/base/blocks/police_station.tscn`
- **Source:** `art/police_station.py` (blob `a01aef54`) · GLB `mods/base/models/police_station.glb` (`412236` bytes, `7428` tris, bbox `38.50 × 26.30 × 31.40 m`)
- **Status:** `survey-done` · **Next eligible key:** `entrance-police_station-Buildings_Garage`
- **Proof views:** [`entrance-police_station-Buildings_Station_current.jpg`](entrance-police_station-Buildings_Station_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-police_station-Buildings_Station_drawing.svg`](entrance-police_station-Buildings_Station_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Street approach to the single-storey stone front office of `police_station` (-6, -7), framed by twin blue-lamp posts, blue entrance canopy, and the 1.80 x 2.30 m open lobby doorway (`x = -8.0 m`).
- **Tightest clearance & ground contact:** 1.80 m wide x 2.30 m high open public lobby doorway under a 2.55 m blue canopy, flanked by twin lamp posts at 5.20 m clear spacing; leads directly to the interior front desk window (`4.00 m` wide) and staff/visitation doors.

## Finding
- Demonstrated problem: the `5.00 m` wide front office lobby window (`art/police_station.py:225`, `win_x = -1.50 m, y = 0.90..2.50 m`) is cut as a completely empty hole with zero glass mesh and zero solid collider (`hit()`), allowing any player to jump straight through the front window into the police lobby.

## Matching Godot in-game check
- Stand outside the stone front office of `police_station` (-6, -7) at pedestrian eye height (`1.65 m`); walk through the `1.80 m` blue-canopy doorway, then test the adjacent `5.00 m` front window opening (`x = -1.50 m`) to confirm it lacks glass and collision.

## Missing evidence
- Missing: Godot live interior lighting check of the front desk, jail corridor barred gate, and rear yard step.
