# Continuing the visual planning pass

Use this during an authorized Gemini planning shift. The [standing pack](PACK.md) owns the assignment. The [index](reserve.csv) points to existing objects in the region. A row is a candidate for a drawing. It gives no permission to build, change game files, spend credits or start a worker.

## Before handing off a shift

The lead checks the latest shared claims, [receipts](models.md) and remaining allowance. Record the requested end time with timezone or duration, usage limit if supplied, any narrower scope, last pushed result and first two independent jobs. Work inside the owner's limits even if the index is full. If usage cannot be verified, say so. Never assume a fresh allowance or enable paid overflow.

Size the work from comparable deliveries. On Dec 16, Elm Street 01 landed at 23:21 and 14 at 23:52 Eastern. That is about 25 follow-up surveys per hour. Eight hours at that pace takes about 200 eligible surveys. Leave extra room for skips. Count completed, duplicate, held and claimed rows as zero. If coverage is short, name the next source of eligible work in advance and report the gap. A full list alone cannot establish runtime. Report **staged** for a pushed pack, **picked up** only with a fresh claim or result, and **delivered** only for verified pushes. A closed session needs a new start.

## Taking the next job

1. Keep any claim in hand. Check shared main, [NOW](../../NOW.md), [models](models.md), other staged sheets and recent changes. Work serially. If someone owns a site, the source moved, a plan already answers the question or a decision is pending, leave that item alone and move on. Record the reason and reference once. Resume a partial sheet in place.
2. Use the first eligible **study**, then **site** row in [reserve.csv](reserve.csv). Skip a blocked row immediately. The key is the pair of work type and name. The model names on a study row form one family. The first member is the example at the indicated scene node. Reuse the same drawing to note meaningful variant differences. A site row checks the relationship between two objects in one cell. Skip it if the individual studies already show that relationship.
3. Before each drawing compare the cell in [region.json](../../mods/base/maps/region.json), the named child in `mods/base/blocks/<block>.tscn`, the referenced GLB, its `art/data/<model>.json` and the generating source. Confirm the transform, dimensions and other uses. The index covers direct scene instances at ddb649ca. Check scripts and overrides separately. Leave Gully’s, the Elm Street trials, people, in-hand work and paused sites alone.
4. Save the current view, a measured annotated plan or section and the answer to the row’s question under `staging/gemini/surveys/<work>-<key>`. Use the [art direction](../../art/ART_DIRECTION.md) and [Elm example](elm/02-kit_tire_shop.md). Show the path, tightest dimension, eye height and contact point appropriate to the site. Name one thing worth keeping or one demonstrated problem. State the matching in-game check and any missing evidence. A closed facade can be the correct result. No invented interiors, duplicate drawings, live edits or new model trials.
5. Follow the pack’s handoff convention. In [models.md](models.md) record the key, source revision, proof links, status and next eligible key. Verify the pushed result. Continue immediately while authorized. A review holds that asset and dependent changes only. When time or quota ends, leave the last verified result, outstanding questions, and exact resume point. Never start another worker to continue.

## First three, if still open

- **Furniture store**, cell (−64, 78), 3e Anchor. From 40 m on the road and at eye height, can you find the recessed customer doors between the two broad showcases? Dimension the 1.20 m recess, 2.40 m opening and first turn onto the 4.80 m promenade.
- **Three-bay tire centre**, (−65, 79), 4w Anchor. Trace the Borg through the middle bay and rear opening at x=4.10. Mark mirror and driver-exit space at the lift. Elm Street 02 already covers the separate two-bay shop.
- **Medical offices**, (−63, 76), Offices1. Trace the patient approach from Station Street and from parking. Compare both recessed vestibules and mark the actual threshold height. Use one sheet for the repeated office kit.

## If the index runs out early

Keep to existing assets and the same type of measured planning work. Check fresh main for newly placed buildings with an entrance and a question the index leaves unanswered. Then use the pack’s existing city-block list. Take one unexamined public entrance at a time in block name order, police station last. Use the actual entrance node as the key. Compare street and seated sightlines to the first usable point only if the route is genuinely different. Reuse existing drawings. Skip blocked, identical or already answered cases.

If there is no eligible work left, report the last push, outstanding holds and remaining time or unknown usage, ending with `OUT OF WORK: Gemini`. No idle polling, new construction or automatic restart.
