# City-block public entrance survey: `entrance-bank-Buildings_Tower`

- **Post-index city-block pass (`RESERVE.md`):** block `bank` · entrance node `Buildings/Tower` · model `bank_tower`
- **Verified placement:** `-1,-4` · scene `mods/base/blocks/bank.tscn`
- **Source:** `art/bank.py` (blob `9fc4c63e`) · GLB `mods/base/models/bank_tower.glb` (`1222656` bytes, `22272` tris, bbox `61.00 × 82.49 × 38.50 m`)
- **Status:** `survey-done` · **Next eligible key:** `entrance-mega_mart-Buildings_Store`
- **Proof views:** [`entrance-bank-Buildings_Tower_current.jpg`](entrance-bank-Buildings_Tower_current.jpg) (Blender 5.3.0 EEVEE current GLB) · [`entrance-bank-Buildings_Tower_drawing.svg`](entrance-bank-Buildings_Tower_drawing.svg)

## Entrance & route measurement
- **Approach & sightlines (street / seated driver `1.20 m` / pedestrian `1.65 m`):** Street approach across the grand south stair (z=+24..+18 m) up +4.00 m to the banking-hall landing (z=+18..+16 m), central revolving door (x=0.0 m), and twin side doors (x=±6.0 m).
- **Tightest clearance & ground contact:** 22.0 m wide stone stair rising 4.00 m over 6.00 m (20 risers) to the +4.00 m public banking hall, with 4 ground-level street ATMs set in the granite plinth at x=±19/±22 m.

## Finding
- Demonstrated problem: the entire `4.00 m` vertical rise public stair (`art/bank.py`, `z = 18..24 m`) has zero handrails on either side and no step-free ramp anywhere on the podium, leaving the main Open City Bank banking hall inaccessible to mobility users and unguarded along its steep 20-step flight.

## Matching Godot in-game check
- Stand at the foot of the south stair of `bank` (-1, -4) at pedestrian eye height (`1.65 m`) and climb to the `+4.00 m` revolving door landing; verify the missing stair handrails and lack of any ramp route.

## Missing evidence
- Missing: Godot live street-level capture confirming sidewalk grade contact at the foot of the `z = +24.0 m` stair.
