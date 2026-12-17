# Study: `kit_mailbox_cluster` — Farm-lane mailbox cluster & parcel locker (`oxgate_edge_s4`)

- **Reserve key:** `study-kit_mailbox_cluster` (`staging/gemini/reserve.csv` row 29)
- **Site verified in `mods/base/maps/region.json`:** cell `(-61, 85)` → `base:oxgate_edge_s4` (`turn = 0`)
- **Block & placement:** `mods/base/blocks/oxgate_edge_s4.tscn` · node `Buildings/Mailboxes` · `Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, 10.0, 0, -40.0)` (rotated `180°` so local `+Z` mailbox doors and 2030 cyan tap strip face due North `-Z` toward the road)
- **Source blob:** `5e10e31d9ec29cbf18ae4213a84197109a1ac70c` (`art/kit_mailbox_cluster.py`)
- **Built asset:** `mods/base/models/kit_mailbox_cluster.glb` (`25,240 B`, `312` tris: `kit_mailbox_cluster` `300` tris / 12 surfaces, `solid-colonly` `12` tris / 1 surface; bbox `1.95 × 0.54 × 1.44 m`)
- **Reuse:** `1` live instance (`oxgate_edge_s4.tscn`); `0` runtime `.gd` references; `1` layout generator reference (`tools/make_oxgate_edge.py:84`).
- **Status / verdict:** `keep`
- **Proof & drawing:** [study-kit_mailbox_cluster_current.jpg](study-kit_mailbox_cluster_current.jpg) · [study-kit_mailbox_cluster_drawing.svg](study-kit_mailbox_cluster_drawing.svg)

## Question

> Locate the public approach or operating point and measure its tightest clearance at human height.

## Measured findings

1. **Public approach & operating point on `oxgate_edge_s4`:**
   - Placed at `(10.0, 0, -40.0)` facing North (`-Z`), the cluster stands right at the north road edge `2.25 m` west of the gravel farmhouse `Drive` (`x = 12.25..15.75, z = -43.0..-1.0`) and `12.0 m` west of `FarmStand` (`22.0, 0, -38.0`), completely clear of trees (nearest pine scatter starts south at `z = -28 m`).
   - All four operating doors face due North (`local +Z`) at ergonomic height for both a standing pedestrian (`1.75 m` / `1.65 m` eye) and a roadside mail/delivery vehicle window:
     - Three rural mailboxes along the welded steel crossbar (`y = 1.08..1.33 m`): old canted rusty-galvanised box with drooping flag (`x = -0.76`), mid-age matte-black box with upright red flag (`x = -0.35`), and new white enamel box (`x = +0.06`) with bright-amber newspaper tube mounted below (`y = 0.85..1.01 m`).
     - Separate **2030 solar-capped parcel locker** (`x = +0.78 m`, cabinet `y = 0.78..1.40 m`, solar cap `1.44 m`) with a dark parcel door (`y = 0.87..1.23 m`) and glowing cyan tap/PIN strip at `y = 1.31 m` (`0.34 m` below eye level, ideal chest/shoulder reach).

2. **Tightest clearance at human height & ground contact:**
   - The open roadside approach in front (`+Z`) is completely unobstructed across the full `1.95 m` cluster span.
   - Between the welded mailbox bar (`east edge x = +0.17 m`) and the standalone parcel locker (`west edge x = +0.55 m`) sits a clean **`0.38 m` clear gap** (`0.19 m` clear between adjacent mailbox bodies along the crossbar), keeping the two operating stations visually and physically distinct.
   - `solid-colonly` covers only the single welded steel T-post (`0.10 × 1.05 × 0.10 m` at `x = -0.35`), so approaching vehicles or pedestrians never snag on invisible wide boxes. Both the T-post (`x = -0.35`) and the parcel locker's steel post (`x = +0.78`) seat flush at `y = 0.00 m`.
   - Visual inspection of [study-kit_mailbox_cluster_current.jpg](study-kit_mailbox_cluster_current.jpg) confirms clean gusset welds, distinct canted silhouette on the dented box, crisp yellow newspaper tube, readable cyan tap strip, and zero floating parts or z-fighting in `312` triangles.

## One thing worth keeping

Keep `kit_mailbox_cluster` as built: in `312` triangles with a lean single-post collider, its three distinct mailbox ages plus the adjacent 2030 cyan-striped solar parcel locker anchor the farm-lane junction cleanly at human reach (`1.08–1.31 m`).

## Matching in-game Godot check (when live verification runs)

1. Load cell `(-61, 85)` (`oxgate_edge_s4`) at noon and rain-21; stand on the north road edge at `(10.0, 0, -41.5)` at `1.65 m` eye height to confirm both post feet sit flush on `land_ground` turf and the cyan locker strip reads cleanly against the road shoulder.
2. Pull a Borg 220 alongside the north verge at `(10.0, 0, -42.0)` to verify the `1.08–1.31 m` box/locker doors align naturally with cab window height.

## Missing evidence

- No live Godot 4.7.2 runtime screenshots (noon or rain-21), GPU frame-time measurements, or interactive pull-up check (staging worktree has no `.godot/` import cache; current proof is a Blender 5.3.0 EEVEE render of `mods/base/models/kit_mailbox_cluster.glb`).
- No surrounding `oxgate_edge_s4` gravel `Drive`, turf slope, or `FarmStand` rendered in the isolated Blender proof.
