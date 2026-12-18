# City-block public entrance survey: `entrance-stanehollow_quarry_station-Shelter`

- **Post-index city-block pass (`RESERVE.md`):** block `stanehollow_quarry_station` · entrance node `Shelter` · model `quarry_shelter`
- **Verified placement:** `rail:at=418` · scene `mods/base/blocks/stanehollow_quarry_station.tscn`
- **Source:** `art/stanehollow_quarry_station.py` (blob `79b16d0b`) · GLB `mods/base/models/quarry_shelter.glb` (`13272` bytes, `168` tris, bbox `3.10 × 2.90 × 9.60 m`)
- **Status:** `survey-done` · **Next eligible key:** `entrance-stanehollow_station-Ramp`
- **Proof views:** [`entrance-stanehollow_quarry_station-Shelter_current.jpg`](entrance-stanehollow_quarry_station-Shelter_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-stanehollow_quarry_station-Shelter_drawing.svg`](entrance-stanehollow_quarry_station-Shelter_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Open-fronted 9.00 x 2.30 m stone platform shelter (`-X` open face toward the track) with full-length timber bench on three iron supports at Old Hole Halt.
- **Tightest clearance & ground contact:** 7.80 m clear open front bay x 2.60 m front headroom sloping to 2.30 m at the back wall; grounded timber bench at 0.45 m seat height (`0.45 m` deep) leaving `1.45 m` clear standing depth inside.

## Finding
- Demonstrated problem: the dark stone top course (`art/stanehollow_quarry_station.py:79`, `y = 2.54..2.66 m` along the rear wall `x = 2.10 m`) pokes straight up through the sloped slate roof slab (`y = 2.45..2.58 m` at `x = 2.10 m`), creating a visible grey stone strip protruding above the roof along the entire `9.20 m` length.

## Matching Godot in-game check
- Walk behind and in front of `Shelter` at `stanehollow_quarry_station` (Old Hole Halt, rail at=418) and `stanehollow_station` (same `quarry_shelter.glb` model); verify the rear stone top course protruding above the sloped slate roof.

## Missing evidence
- Missing: Godot live platform check confirming `quarry_shelter` sits cleanly on `quarry_platform` top at `y = +1.00 m`.
