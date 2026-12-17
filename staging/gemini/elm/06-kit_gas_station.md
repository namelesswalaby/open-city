# Row 06 · `kit_gas_station` (OutGasStation · `oxgate_strip_4w`, rechecked at `5e`)

- **Cell · scene · child**: `-65,79` · `mods/base/blocks/oxgate_strip_4w.tscn` · `Buildings/OutGasStation` (rechecked at `mods/base/blocks/oxgate_strip_5e.tscn`)
- **Scene transforms**:
  - `4w`: `Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, 14.0, 0, -9.0)` (local `+Z` canopy faces East toward Elm Street)
  - `5e`: `Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, -10.0, 0, -7.5)` (local `+Z` canopy faces West toward Elm Street, 180° opposite)
- **Source**: `art/kit_gas_station.py` (git blob `d49088d9d418e1f5a44aeae09420b378bdb94f08`)
- **Reuse count & every use**: **6 live instances** across `mods/` and `tools/` (zero `.gd` script overrides):
  - `mods/base/blocks/oxgate_strip_2e.tscn` (`1`), `2w` (`1`), `3e` (`1`), `4w` (`1`), `5e` (`1`), `7w` (`1`)
  - `tools/make_oxgate_crossroads.py:31` (`"gas station": ("kit_gas_station", 18.0, 17.0, 6.1, 0.3)`)
- **Metrics (live untouched GLB)**: `2,532` tris (`1,812` seen across `20` surfaces + `720` `solid-colonly`), `150,988` bytes, bbox `18.00 × 17.00 × 6.10 m`.
- **Live claims / owners**: None conflicting in `NOW.md`.
- **Status**: **`keep`** (survey & measured drawing complete; already meets Elm Street finish & clearance standards).

## Evidence

- Current view (Blender 5.3.0 EEVEE, `58°` vFOV, canopy `h = 1.25 m` w/ Borg 220 + ice chest to door `h = 1.65 m`): [06-kit_gas_station_current.jpg](06-kit_gas_station_current.jpg)
- Measured section & walkway plan drawing (including `5e` recheck): [06-kit_gas_station_drawing.svg](06-kit_gas_station_drawing.svg)

## One Thing to Prove — Survey Verdict (**KEEP**)

> *Check the 14 × 6.4 canopy edge against a 4.60 clearance. Walk past the ice chest to the 2 × 2.25 door. Recheck the same kit at 5e.*

- **Canopy clearance**: `14.0 × 6.4 m` canopy (`CAN_BOT = 4.60 m`, `CAN_TOP = 5.65 m`) with teal/amber fascia bands and 6 under-canopy `lamp_canopy` soffit panels clears the `1.90 m` Borg 220 by `2.70 m` (and semis/box trucks cleanly) with a `5.2 m` clear center drive lane between the two pump islands.
- **Walk past ice chest to store door (human contact `1.75 m` / `1.65 m` eye)**: The bagged-ice chest (`x = -2.25`, `1.65 × 1.56 × 0.80 m`) sits flush on the `0.14 m` sidewalk apron leaving `0.425 m` lateral gap to the framed `2.00 × 2.25 m` doorway (`x = -1.00..+1.00`), `0.74 m` clear sidewalk in front (`z = -0.54..+0.20`), and `1.16 m` clearance beneath the teal awning. Unlike several other strip kits, `kit_gas_station` **already frames both its windows and its `2.00 × 2.25 m` doorway** in dark `frame` jambs and transom.
- **Recheck at `oxgate_strip_5e`**: Turning 180° onto the east side of Elm Street keeps the canopy nearest the highway and flips the ice chest from south to north of the doorway with identical clearances and sightlines.
- **Verdict**: **KEEP** (optional non-urgent future touch only: add swung-in door leaves/pulls inside the framed opening and a compact register on the cashier counter).

## Missing Checks

- Live Godot runtime capture (`4w` & `5e`, noon & rainy `21:00`), GPU ms across all 6 repeated instances, and interactive canopy/door walk test.

## Next Action

Mark **keep**; no model changes required.
