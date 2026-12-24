# Review of `cca2e1af6`

### MEND — Players can pass through the arch supports

`art/kit_bridge_road_180.py:218–226`

The exported picture contains 46 upright columns and 10 cross braces absent from the solid. At `x = 28, z = 2.92`, the column extends from −9.20 to −0.96 m. A horizontal probe at −5 m passes straight through it.

**Recheck** collision along both arch ribs and across the braces. Adding 46 ordinary solid boxes would raise the count to 1,624 triangles, exceeding the 1,550 budget.

### MEND — The clearance check misses obstructions

`art/kit_bridge_road_180.py:316–323`

The check examines visible vertices only. I tested a triangle spanning `x = −21…21` at −10 m and another spanning `z = −4…4` at +1 m. Both passed despite crossing their respective protected spaces. Solid geometry receives no clearance check.

**Recheck** by clipping triangles against both protected spaces in both meshes. Both deliberately obstructed examples must fail.

### MEND — All 72 railing posts have competing top faces

`art/kit_bridge_road_180.py:167–173`

I sampled every post in the exported model. All 72 have concrete and dark concrete faces occupying the same plane at +1.12 m. Each overlaps by 0.30 × 0.18 m, risking visible flicker.

**Recheck** that each exposed post top has one surface, including where the rail meets it.

### MEND — Both river lamps float beneath the arch

`art/kit_bridge_road_180.py:249–252`

The lamp tops are at −2.260 m. The exported arch underside is −2.241 m at the centre and −2.256 m at the lamp edges. Both lamps are detached by roughly 4–19 mm.

**Recheck** that both housings meet the concrete while their illuminated faces remain exposed.

### NOTE — Ordinary country roads would add another set of piers and rails

`art/kit_bridge_road_180.py:9–15`  
`mods/base/ways/ways_look.json:189–192`

The default country road requests piers every 22 m and parapets every 4 m on both sides. A single 180 m stretch would request seven interior pier pairs, including one at the middle of the intended boat channel, and 90 parapet pieces.

The bridge is unplaced, so this remains a placement risk.

**Recheck** with a dedicated road look that suppresses both generated features. Confirm the middle 40 m stays open.

### NOTE — The distant bridge loses its arch connections

`art/kit_bridge_road_180.py:274–302`

The far model removes all 46 columns and three crown saddles. Its central arch reaches −1.206 m, leaving about 0.61 m below the intended slab underside. The recorded claim of the same silhouette overstates the match.

**Recheck** the side view across the distance transition, retaining the 360-triangle limit.

### NOTE — The recorded lamp dimensions differ from the reference

`staging/gemini/models.md:440`  
`art/kit_bridge_road_180.py:151–155`

The reference at `art/oxgate_gorge_bridge.py:356–362` ends its shaft at 4.35 m and places the light at 3.87–4.14 m. This landing ends the shaft at 4.02 m and places the light at 4.02–4.29 m.

**Recheck** the dimensions or describe the changed design in the staging entry.

### CHECKED — Actual clearances, scale and model costs

`art/data/kit_bridge_road_180.json:8–12,35,56`  
`art/data/kit_bridge_road_180_far.json:8–12`

I decoded both committed GLBs and clipped their triangles against the protected spaces.

- Near picture and solid both clear the 7.60 m carriageway above −0.60 m.
- The lowest point inside the central 40 m is −6.247 m, leaving 3.153 m above the specified boat ceiling.
- Near dimensions match 180 × 12.26 × 33.13 m.
- Triangle counts match 3,472 visible, 1,072 solid and 360 distant.
- Both inward-facing date plaques measure 0.60 × 0.40 m.

**Recheck** these measurements after repairs.

## NOT CHECKED

- Godot import, loading, rendering or live collision.
- Actual bank contact, approaches, driving, walking and boat passage at the three proposed crossings.
- Host and guest agreement.
- Runtime cost and distance transitions.
- DEVLOG claims. This landing changes the staging record only.
