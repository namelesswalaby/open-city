# Oxgate | Where the sidewalks end

**Missing on the ground.** Opposite the houses on Water Street there is no sidewalk. The map's country roads supply no raised kerbs, marked parking, median barrier or pedestrian refuge. Water Street as a named way ends at Bottom Road (z 9550). The flats drawing takes it to z 9990, another 440 m. A block can supply a local street on its edge without extending that way. Check the gaps beside the parks before promising a continuous walk.

**For item 516.** Use 22 m lot to lot for the current Main and Water street grids, the same as Bottom Road. Keep 40 m reserved for the planned four-lane highway. The game currently has two lanes there. Treat the wider highway as a separate design, with its own sidewalks. Changing a number in the drawing cannot build those features.

| Street | Drawn today | Current two-lane geometry | What to carry forward |
|---|---:|---|---|
| Water, x −8050 | 20 m | 7.6 m way on a 14 m asphalt strip. The Kiln block adds a 4 m sidewalk on the east. | Reserve 11 m on each side, including the missing west walk. Set the east lots' west edge to x −8039. |
| Main, z 7950 | 24 m | Same way. No parking lanes in the map data. | For ordinary blocks use z 7939 and 7961. The drawing's parking and furnishing strips still need an explicit treatment if kept. |
| Highway, x −6450 | 40 m | Same way today. An ordinary pair of blocks would occupy 22 m lot to lot. | Retain x −6470 and −6430 for the agreed design. Test the median and walks before placing frontage. |

## Why the three widths differ

Measured against `24f68c80`, base region. At a straight mid-block section, the road mesh, ground paint and lot boundaries answer three different questions.

1. `mods/base/maps/region.json` gives `row_5_1`, `col_-5_1`, `col_-4_2` and `row_6_1` kind `country`, two lanes, no median, parking or look override. `core/ways.gd:54,175–183,1133–1153,1337–1345` gives nominal paving in metres as `3.5 × lanes + median + 2 × parking + 2 × shoulder`. The country shoulder is 0.30 m per side, kerb null, crossings null, no median colour (`mods/base/ways/ways_look.json:154–173`). A district leaves this kind alone (`core/districts.gd:34,141–147`). Thus 7.0 + 0.6 = **7.6 m**. The drawn edges can wander up to 0.25 m farther out each (`core/ways.gd:1387–1390,3560–3577`).
2. Consecutive way points sit exactly on grid corners here, 100 m apart. They join the road graph (`core/ways.gd:610–615,631–639`). Each adjoining square with that graph edge paints asphalt 7 m from the centre even when the way is narrower (`core/square.gd:26,814–824,1635–1649,1752–1763`). That makes **14 m** across, including the way. The 3.2 m each side beyond the nominal mesh does not add traffic lanes.
3. A normal block paints a walk from 7 to 11 m off centre, including a 0.30 m kerb stripe. This is colour on the ground mesh. The country way adds no raised kerb shape (`core/square.gd:38,1605–1608,1726–1748`, `core/ways.gd:1417`). Two blocks give **22 m** from lot to lot. Open country has its ring disabled (`core/city_shape.gd:100–113`). At Kiln the asphalt runs x −8057 to −8043, then the east walk to −8039. The western square has no corresponding walk.

**Four lanes, if built.** The formula gives 14.6 m plus the median. With the plan's 5 m median that is 19.6 m, or 9.8 m either side. This would cover 2.8 m of each standard 4 m walk, leaving only 1.2 m nominal, below the plan's own 1.5 m floor. The standard walking line is 9 m off centre before the lane guard (`core/city.gd:1005–1013,1169–1199`). The country look also lacks the median colour used by `core/ways.gd:1413–1414`. The planned 27 m roadway, two 4 m verges and two 2.5 m walks need a deliberate cross-section and walking routes. The 40 m reserve preserves room for them.

## What the checks missed

All six original `check()` calls passed. `python -B tools/plan_oxgate_flats.py` reported `the map's blocks match the drawing  pass` and `PLAN_FLATS: PASS`. Lines 257–260 test the alignment of existing points, not the endpoints. Lines 330–340 count houses. They cannot detect different lot edges.

In memory only, setting both `W_MAIN` and `W_WATER` to 22 produced these results. No drawing or map file was written.

| Drawing | Result and place to check |
|---|---|
| Downtown | 1 conflict at the lofts on Water. The freight row starts at −8040 (`plan_oxgate_downtown.py:149`). Check the alley at line 102 too. |
| Cereal works | 3 conflicts, two old mills and the truck court. Check the lanes and west edge (`plan_oxgate_works.py:46–47,72–76`). |
| Flats | 12 conflicts. `plan_oxgate_flats.py:65` still starts the row at −8040. The west park and school use that same column. |
| Quarter and university | Both pass, but shop fronts still use 7962 and 7938 (`plan_oxgate_quarter.py:100`, `plan_oxgate_university.py:114`). Check the resulting 1 m gaps. |
| Crossroads | **14 shops become zero** and the legend raises `KeyError: 13`. Line 104 of `plan_oxgate_crossroads.py` picks shops only at 7938 or 7962. Derive the two frontages from the width before changing it. Check the parking edges at lines 125–139 too. |

On the built Kiln block between Water and First, the drawing fits eight lots into 79 m (9.875 m each). The builder fits them into 78 m (9.75 m each, `tools/make_oxgate_flats.py:23–24,78–96`). Comparing sorted house centres in x gives up to **0.975 m** difference. Using −8039 for the west lot edge in memory made `PLAN_FLATS: PASS` and left only 0.025 m rounding on both blocks. The two existing scenes already use the correct width.

## Recheck

Run from the project root with Python 3. This changes module values only for this process. The last part tests the single west boundary after observing the failures.

```python
import importlib, sys
sys.path.insert(0, "tools")
import plan_oxgate_downtown as D, plan_oxgate_flats as F, make_oxgate_flats as B
plans = [importlib.import_module("plan_oxgate_" + n) for n in
         ("downtown", "works", "flats", "quarter", "university", "crossroads")]
def centres():
    homes = [D.centroid(h["poly"]) for h in F.layout()["buildings"] if h["use"] == "house"]
    for name, block in B.BLOCKS.items():
        x, z = (100*i for i in block["square"])
        a = sorted(u for u,v in homes if abs(u-x)<50 and abs(v-z)<50)
        b = sorted(x+p[2] for p in B.plan(name)[0] if p[1] in (B.SHOTGUN, B.COTTAGE))
        assert len(a) == len(b)
        print(name, len(a), round(max(abs(i-j) for i,j in zip(a,b)), 4))
for width in (None, 22):
    if width:
        D.W_MAIN = D.W_WATER = width
    print("shops", sum(h["label"]=="shops" for h in plans[-1].layout()["buildings"]))
    for plan in plans:
        try:
            plan.check()
        except KeyError as err:
            print(plan.__name__, "missing legend entry", err)
    centres()
old_cols = F.cols
F.cols = lambda z: [(-8050 + D.W_WATER/2, old_cols(z)[0][1])] + old_cols(z)[1:]
F.check()
centres()
```

**Headless cross-check.** During the [Kiln traffic observation](oxgate_flats_turn.md) at (−8000, 8900), the original game gave the following ground inputs. `paved_at` queries the way alone (`core/ways.gd:816–849`). For eastward offsets 3.49, 3.51, 3.79 and 3.81 m it returned road, shoulder, shoulder and off.

```text
OXWAY name=col_-5_1 lanes=2 width=7.0 outside=0.3 map=base:region player=(-8000.0, 29.0716, 8900.0)
OXGROUND cell=(-80, 89) ring=1.0 roadHalf=7.0 lotHalf=39.0 sides=(1.0, 1.0, 1.0, 1.0)
OXGROUND cell=(-81, 89) ring=0.0 roadHalf=7.0 lotHalf=50.0 sides=(0.0, 1.0, 0.0, 0.0)
```

**Not measured.** No street-level picture, guest comparison, four-lane build or walk along the full riverfront. The opposite sidewalk and highway treatment still need to be seen on Paul.
