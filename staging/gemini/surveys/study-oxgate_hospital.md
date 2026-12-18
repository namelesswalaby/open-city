# Reserve visual planning study: `oxgate_hospital`

## Verified placement & source
- **Reserve row:** `#134` · `study-oxgate_hospital`
- **Anchor:** cell `-62,77` (`mods/base/maps/region.json` → `base:oxgate_hospital_b1`, `turn 0`), node `Hospital` in [oxgate_hospital_b1.tscn](../../../mods/base/blocks/oxgate_hospital_b1.tscn)
- **Scene transform:** `Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -40.0, 0, 34.0)` (unturned on the `160 × 68 m` main regional hospital rectangle; `+Z` South visitor porte-cochere faces University Ave & visitor parking)
- **Source script:** [art/oxgate_hospital.py](../../../art/oxgate_hospital.py) (blob `6eabd825`)
- **Reuse:** `1` live instance (`oxgate_hospital_b1.tscn`); referenced by `tools/make_oxgate_hospital.py:13,62` and `tools/make_oxgate_edge.py:359-360`.
- **Measured mesh (`mods/base/models/oxgate_hospital.glb`):** `8,808` triangles (`7,824` seen, `984` `solid-colonly`), `488,832` bytes, bounds `160.38 × 26.05 × 68.38 m` (`X × Y × Z`).

## Question answered
> *Locate the public approach or operating point and measure its tightest clearance at human height.*

- **Public approach:** From Visitor Parking (`+Z`), cars pull through the integrated `7.50 m`-deep South porte-cochere (`6.60 m` clear drive-under lane × `4.40 m` clear headroom strictly inside the `160 × 68 m` rectangle) to twin flush (`0.04 m`) main visitor double portals (`3.20 × 2.75 m` at `x = ±6.00, z = +26.50`), opening into the walkable `52 × 58 m` Grand Public Lobby.
- **Tightest clearance at human height (`1.75 m`):** `2.60 m` wide × `2.55 m` high at the East campus doorway (`+X`), `2.80 × 2.65 m` at the North Station St portal (`-Z`), and `3.20 × 2.75 m` at both South visitor doors; inside the concourse, wide `> 6.0 m` corridors clear the `12.0 m` walnut information desk, gift shop, and four lounge islands effortlessly.

## Worth keeping (`keep`)
Flagship regional-hospital massing and circulation: two-storey diagnostic podium (`9.40 m`), five-storey ribbon-window inpatient tower (`22.80 m`), crisp yellow-marked rooftop helipad (`24.40 m`), integrated Borg-220-cleared porte-cochere, and bright terrazzo public lobby all ground cleanly with flush lighting and zero structural defects ([study-oxgate_hospital_current.jpg](study-oxgate_hospital_current.jpg)).

## Godot in-game check
Drive under the South porte-cochere in cell `-62,77` (`oxgate_hospital_b1`) and walk through the Grand Public Lobby from the twin South portals to the North Station Street and East Wing doors at `1.65 m` eye height: verify flush `0.04 m` entry pads and inspect the rooftop helipad from aerial/distant approaches.

## Evidence & gaps
- **Present:** Blender 5.3.0 EEVEE 2-panel render ([study-oxgate_hospital_current.jpg](study-oxgate_hospital_current.jpg)), measured podium/porte-cochere plan & 5-storey section ([study-oxgate_hospital_drawing.svg](study-oxgate_hospital_drawing.svg)), verified `.py` and `.tscn` data.
- **Missing:** Live Godot runtime helicopter-landing / distant LOD readability check of the `24.40 m` rooftop helipad in cell `-62,77`.
