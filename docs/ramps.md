# Ramps, as Indiana builds them (item 660)

*Claude on the PC, 2026-12-19. walaby: "how many fuckin times have I said we need to fix the way the ramps connect cuz the angles and the terrain are all fucked up"; "the lengths of these ramps is fucking incredible".* Every number below is from the **Indiana Design Manual, Chapter 48, Interchanges** (INDOT, 2013 edition with revisions to April 2025: https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%2048%20-%20Interchanges.pdf), read from the PDF's text on 2026-12-19, with its section. What the text does not give is marked **not read**: the length tables are pictures in the PDF (Figures 48-4H and 48-4K, from AASHTO's Green Book Tables 10-3 and 10-5), and their numbers were not extracted.

## The exit (Section 48-4.01)

- **Type**: parallel. "For all new and reconstructed service interchange exit ramps, INDOT's preferred practice is to use the parallel design for single-lane ramps" (48-4.01(01)). A tapered exit needs a director's approval.
- **Beginning taper** of the parallel lane: **300 ft** (91 m) (48-4.01(02), Figure 48-4A).
- **Divergence angle**: **2°17'26", a 25:1 taper**, for all new exits (48-4.01(03)); AASHTO allows 2° to 5°.
- **Deceleration length**: the parallel lane is at least **800 ft** (244 m), more for grades (48-4.01(04)); a tapered exit, 600 ft.
- **Shoulders**: the motorway's shoulder kept to 100 ft before the gore nose, then narrowed to the ramp's right shoulder, **typically 8 ft**, 6 ft at least (48-4.01(08)).
- **Gore** (48-4.01(09)): painted nose (where the stripes meet); dimension nose 4 ft wide; physical nose 14 ft wide; **gore nose 6 ft wide, 20 ft at least with the shoulders**. Clear of obstacles for 100 ft beyond the gore nose; anything within 300 ft breakaway or shielded. Graded area beyond: as flat as practical. Cross slope 2% to the dimension nose.
- **Sight distance**: the gore nose visible at more than stopping sight distance, desirably 25% more; no exit just past a crest (48-4.01(05)).
- **Cross slope rollover** between lanes and gore: 5% at most (48-4.01(07)).

## The entrance (Section 48-4.02)

- **Type**: parallel, "only ... on new and reconstructed ramps" (48-4.02(01)).
- **Merge taper** at the end of the parallel lane: **600 ft minimum (50:1)**; 70:1 with many trucks (48-4.02(02)).
- **Approach curve**: INDOT's standard entrance uses a curve of at least **3,819.72 ft radius (3°), 200 ft long**, before the acceleration lane (48-4.02(03)).
- **Acceleration length**: from Figure 48-4H (**not read**); "desirably total 1200 ft, exclusive of the taper" where traffic approaches capacity.
- Shoulders, rollover and gore as for the exit.

## The ramp itself (Section 48-5)

- **Grades** (48-5.04(01)): 3% to 5% generally; new construction desirably **5% at most** up, **6% at most** down (extreme cases only). Steepest in the middle; **the junctions with the motorway and the landing at the crossroad as flat as practical**; at the motorway, the ramp's grade the same as the motorway's up to the physical nose.
- **Design speed**: Figure 48-5A, by the motorway's (**not read**); at a stop- or signal-controlled terminal the speed near the crossroad is the crossroad's (Chapter 46).
- **The ramp's end at the crossroad** (48-6.05): an intersection (Chapter 46): sight distance past the bridge's piers, abutments and rails; the terminal "should not be near the grade-separation structure".
- **Diamond termini spacing**: not in Chapter 48's text; MoDOT uses **800 ft** (244 m) between them (https://epg.modot.org/index.php/234.2_Diamond_Interchanges).

## Against the game today

| | Indiana | The game (`tools/make_region.py` `interchange()`) |
|---|---|---|
| Exit leaves | a parallel lane: 300 ft taper, then 800 ft beside the motorway | from the motorway's middle line, at once |
| Divergence | 2°17' (25:1) | 12° (`RAMP_LEAVES`); 25° on the east end's two (Windows 530) |
| Entrance joins | a parallel lane, then a 600 ft (50:1) taper | at the middle line, at once |
| Gore | painted, dimension, physical and gore noses; 20 ft clear nose | a junction's wedge of ground |
| Land under the ramp | graded: flat at both ends, 5% at most between | not graded to the ramp |
| Termini on the crossroad | about 800 ft apart (MoDOT) | 480 m (1,575 ft) apart |

## What is built from this

One generator function makes a whole interchange as one unit (Gemini's word): the two terminals on the motorway as above, the ramp's line at 5% at most between flat ends, the land graded under it, the terminals on the crossroad (stop-controlled, or a roundabout: the Guide for Roundabouts), and the MUTCD's signs and markings (Parts 2 and 3: the exit's guide signs, the gore's chevrons, the lane lines). `tools/check_ramps.py` measures every ramp against the table above and fails on today's. The east end is rebuilt first and shown to walaby; nothing else until he says it is right.
