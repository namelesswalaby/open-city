# West Ox & FOB Toadhop (`country_south_west`, West of Oxgate River) — Master Spec

> Walaby confirmed [West Ox v4](west_ox/west_ox_v4.webp) as the approved layout on December 27, 2026. The [original map gallery](west_ox/README.md) includes the earlier references. Its construction hold ended on 2026-12-31.

**Status:** LOCKED DESIGN SPEC, approved by walaby (2026-12-26). **The construction hold ended on 2026-12-31** (walaby approved finishing West Ox; `NOW.md`). `port/terrain-map-edge-fix` and the audit in section 5 still come first. No `region.json` change outside one map section at a time.
**Prerequisite Engine Fix:** `port/terrain-map-edge-fix` (`core/city.gd` + `core/map_view.gd`, queued on Mark #4) — keeps the west edge dry forested hills beyond the Perimeter Wall (muted borderland on the map, zero fake blue ocean) and keeps the south lake open water to the horizon.  
**Local Name:** **West Ox**  
**Military Designation:** **FOB Toadhop** *(callback to real-world Toad Hop, West Terre Haute, Indiana)*  

---

## 1. Boundary, Conflict Check & Hard Canon

- **Target Strip:** Outer `country_south_west` west of the Oxgate River (`i ≈ -100..-85, j ≈ 55..103`; western `extent` boundary at `x = -10050`).
- **Conflict Status (`docs/towns/sw_spec.md` verified 2026-12-26):** 100% clear of Oxgate (`i = -81..-58, j = 59..78`), `oxgate_gorge` (`x = -8448..-8063`), Site 1 (`i = -41..-26, j = 6..14`), Site 2 (`i = -64..-33, j = 16..47`), and MRMC (`i = -74..-64, j = 0..4`). Existing small west-bank cluster by the middle bridge folds into the West Ox bridgehead.
- **Hard 2030 Guardrails:**
  1. **Zero active prisons or jail cells:** FOB Toadhop is a tactical border garrison and Perimeter cordon, not a prison camp.
  2. **Zero cows / zero dairies** across all surrounding rural homesteads.
  3. **Strict American English & units; zero real-world brands** (original Midwest local business names or Omni Mart).
  4. **`1-mat` painted-sheet + `_far.glb` gate** and **Gully's / "No Dead Interiors" benchmark** on every enterable building.

---

## 2. Two-Layer Historical Identity (The Core Visual Contrast)

West Ox was **already a weathered Midwest river-bottoms slum** before the 2030 Perimeter went up. When the western border gained sudden tactical importance, the military did not rebuild the town — they **bolted sterile, modular tactical infrastructure directly onto the decay**.

### Layer 1 — Pre-Existing West Ox (1970s–2020s Rust-Belt River-Bottoms)
- **Architecture & Props:** Sagging clapboard shotgun houses and duplexes, patched roofs, rusted single-wide & double-wide trailers, corrugated lean-tos, tarp-draped chain-link fences, cracked asphalt, rutted gravel alleys, rusted pickups on blocks, tangled overhead utility poles, and weathered local commercial anchors along the main drag (e.g., bait & pawn shop, dive bar, dead laundromat, cash-only corner market).
- **Palette & 23:00 Night Lighting:** Warm, chaotic, sun-bleached siding, rust brown, faded ochre; dim warm amber (`2400K–2700K`) porch bulbs, half-dead sodium streetlights, and occasional flickering window signs.

### Layer 2 — Tactical Occupation Overprint (2030 Perimeter Cordon)
- **Architecture & Props:** Precast concrete Jersey barriers, Hesco blast walls, modular steel watchtowers with comms/radar masts, khaki/slate prefab barracks, paved concrete motor pool, marked helipad (`H`), steel bridgehead gatehouse, and stenciled yellow/white sector markings painted directly over faded siding and concrete.
- **Palette & 23:00 Night Lighting:** Cold, rigid, brutalist concrete and matte tactical slate/olive; harsh `6500K` cold-white LED floodlight gantries slicing sharply across the warm slum roofs, plus red aviation strobes along the western Perimeter watchtowers.

---

## 3. Locked Spatial Layout (v4 Map Design)

### 3.1 Single River Crossing (Critical Tactical Choke Point)
- **ONE bridge only:** The middle east–west causeway bridge from Oxgate is the **sole road crossing** over the Oxgate River into the entire western territory, choked by a fortified concrete **bridgehead checkpoint**.
- **No north bridge, no south bridge:** Remove any north/south river crossings in this strip so the Oxgate River flows unbroken north and south. Every land vehicle entering or leaving West Ox and the western homesteads funnels through that one bridgehead; alternative entry is strictly by boat, swimming, or helicopter.
- **The one bridge is four lanes wide (walaby, 2026-12-27).** Built in NAM-174: the bridge is a way of its own, `west_ox_bridge`, and `row_5_1` now begins at Water Street. The middle causeway bridge (`row_5_1` at z = 7950, look `main_street_bridge`) goes from two lanes to four (`lanes: 4`, a 14 m roadway and a sidewalk each side), from x = -8050 west into West Ox's main drag. The FOB Toadhop bridgehead checkpoint gets room for inspection lanes and chicanes. The north (`row_4_1`) and south (`row_6_1`) bridges are still removed.

### 3.2 Unbroken Contiguous Town Core (`West Ox`)
- **Single tight grid** straddling the middle east–west commercial drag (West Terre Haute layout DNA — **zero swamp cutting through town**).
- Commercial strip along the main east–west road, tight weathered residential blocks north and south, and a compact trailer court tucked onto the NW edge of the grid.

### 3.3 Raised Levee & Pedestrian/E-Bike Trail (`Levee Trail`)
- **Earthen flood levee** wrapping continuously around the **north, east, and south** outer rims of the West Ox town grid right between the town backyards and the wetlands.
- Topped with a civic **pedestrian / e-bike trail** and **three wooden/steel overlook decks** jutting slightly out over the marshland (direct callback to West Terre Haute's levee trail overlooking the Wabash bottoms).
- **Gameplay role:** Scenic overlook over the wetlands + continuous elevated non-vehicle flanking loop around town and the bridgehead.

### 3.4 Surrounding River-Bottoms Swamp Ring
- Marshy floodplain, wooded scrub, and shallow blue-green slough pockets **surround** the outside of the levee on the **north, east** (turning the middle approach road into a raised causeway into the bridgehead), and **south**.

### 3.5 Organic Winding Rural Roads & Homesteads
- **No straight mile-grid rural roads** north or south of the swamp.
- Gently curving two-lane rural county roads and gravel lanes branch off the north and south sides of West Ox, hug the dry ground around the outer edges of the swampland, and meander through the surrounding farmland.
- **Rural homesteads:** Scattered Midwest farmhouses, rectangular pole barns, outbuildings, and short gravel drives filling the dry farmland north and southwest of the swamp (zero cows).
- **Toad Hop remnant hamlet:** A small scattered cluster of ~6 old houses tucked down on the southern bottoms road (dead-ending naturally without a south bridge) as a direct nod to real-world Toad Hop, Indiana.

### 3.6 FOB Toadhop & Cleared Western Perimeter Strip
- **Perimeter Wall (`x = -10050`):** Razor-straight concrete-and-steel border wall running north–south along the western `extent` edge, studded with evenly spaced watchtowers, floodlights, and red aviation strobes. Beyond the wall, `far_ring` hills remain untouched forested borderland.
- **Cleared Patrol Strip:** Completely cleared empty gravel buffer (zero shacks or houses) between the Perimeter Wall and West Ox's western edge for unobstructed military patrols.
- **FOB Toadhop Compound:** Sharp-edged rectangular fenced military compound stamped right inside the cleared Perimeter strip on the western flank of West Ox, straddling the western road — containing prefab barracks rows, concrete motor pool, marked helipad (`H`), blast walls, and command/comms post.

---

## 4. Gameplay & Occupation Rules (Default — Confirmable Before Build)

- **Default Posture — Tense Garrison (adjustable before implementation):**
  - Civilian traffic and players may pass slowly through the single bridgehead checkpoint into **West Ox**, the **Levee Trail**, and the surrounding **rural homesteads** without instant wanted heat.
  - Immediate military hostility / escalation triggers if the player **breaches FOB Toadhop**, enters the **cleared Perimeter patrol strip**, runs the bridgehead checkpoint hot, or crosses while already wanted.
- **Sandbox & No Bull Loops:** Hot-breaching the single bridge checkpoint, flanking by boat/heli or on foot/e-bike via the Levee Trail, losing heavy patrol vans in West Ox's tight alleys or winding rural back roads, and raiding FOB Toadhop's motor pool / watchtowers.

### 4.1 The garrison and its routines (walaby, 2026-12-27)

**Who is there.** The post stands beside a town of civilians, so it has very few lower enlisted, if any. It is mostly human NCOs and officers (`base:soldier`) and androids (`base:android_officer`).
- **Androids** take the watch that never ends and never changes: the Perimeter's towers, the patrol strip, scanning the lanes at the bridgehead.
- **Human NCOs and officers** supervise, make the calls that concern civilians, and have a veteran's things to say.

**Five routines, like clockwork.** All of it sleeps and costs nothing until a player is near, as `mods/base/scripts/perimeter.gd` does now.

| Routine | What happens |
|---|---|
| Standing post | The four-lane bridgehead on `west_ox_bridge`, and the Perimeter's watchtowers |
| Strip patrol | A straight line along the Perimeter strip, x = -10050 |
| Shift change | 06:00, 14:00 and 22:00: an army truck (`base:army_truck`) to the bridgehead and back |
| The compound | A loop of barracks, motor pool and helipad |
| Oxgate supply run | Mid-morning and mid-afternoon a military utility vehicle crosses the bridge and idles outside Omni Mart or Gully's. The android driver stays at the wheel; a human Staff Sergeant walks out carrying supplies |

**What the game does not have yet** (read on main at `62ca90ca1`):
- Every `base:soldier` is named "Private" (`mods/base/talk/talk.json:14`). NCOs and officers need ranks of their own.
- The army truck is the only military vehicle. The supply run uses it, or a utility vehicle is built.
- Oxgate has a Gully's (`mods/base/blocks/oxgate_strip_3e.tscn`) and no Omni Mart.
- A routine that sleeps has to look right when a player arrives in the middle of it: where the truck and the patrol are follows from the clock, not from when somebody came near.

---

## 5. Pre-Build Implementation Checklist 

1. Confirm `port/terrain-map-edge-fix` is merged on `main` and verified on D3D12.
2. Run a live Python audit of `mods/base/maps/region.json` across `i = -100..-85, j = 55..103` to lock exact cell coordinates for:
   - Middle causeway road & bridgehead checkpoint (and clean removal of any north/south river crossings in this strip).
   - West Ox contiguous town core & raised Levee Trail ring heights.
   - Swamp/slough depressions surrounding the levee.
   - Organic spline/curved rural roads, rural homesteads, and the ~6-house southern Toad Hop hamlet.
   - FOB Toadhop compound footprint + cleared western Perimeter patrol strip along `x = -10050`.
   - The four-lane bridge's east approach at `x = -8050`: done in NAM-174 with nothing to clear: the deck was already 14 m from kerb to kerb, two lanes with a shoulder beside each, and the shoulders became the outer lanes.
3. Author `tools/make_west_ox.py` in disjoint layers (terrain/levee/roads → West Ox core + rural homesteads → FOB Toadhop + Perimeter Wall + checkpoint) with full `1-mat` + `_far.glb` + D3D12 day/23:00 verification.
