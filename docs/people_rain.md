# People in the rain: a draft for walaby (NOW item 643)

*Written by Claude, on the PC, 2026-12-18, night. A proposal, not a decision: walaby changes it or approves it, then it is built on the Mac (people are the Mac's lane), with one pose from the PC.*

walaby, 2026-12-18, in a playtest: "its raining but I dont see any disapproval on the card or their demeanor."

## Today

- Everyone out in rain without an umbrella or a doorway gets the same thought, **−4** (`mods/base/people/moods.json`, `"rain"`), and starts the day 4 lower when it rains (`rain_mood`). Everyone, the same.
- −4 is too small to tip anyone into a bad mood's behavior, and the person card says what someone is doing, not how they feel. So nothing shows.
- Already built: umbrellas (`mods/base/looks/umbrella.json`, `core/umbrella.gd`), the wet look on the ground and on clothes, and barks that can ask for the weather (`talk/barks.json`, e.g. "Lovely weather." in drizzle, rain or storm).

## What studies say (Gemini's research, `staging/gemini_desktop/reply_35_research_air_rain_versions.md`)

- **The average mood barely moves in rain, because people split** (one 2011 study of about 500 people over 30 days): about **48% don't care**, **27% are happier** when it rains (they dislike hot sunny days), **17% are summer lovers** (a bit worse in rain), and **9% hate it** (clearly angrier and gloomier).
- **Walking**: on open ground people walk **about 7% faster** to get under cover; in crowded crossings, slower. Routes shorten by about a quarter and people detour under cover. About **15% fewer** people are out.
- **Visible**: umbrellas (about 1 m across) widen the space people keep on a sidewalk; people wait under awnings, doorways and shelters; phones go away.

## The proposal

1. **Each person has a rain taste**, drawn by their own number like their umbrella color, so the same person feels the same way every wet day (`"rain_taste"` in `people/moods.json`):

   | Taste | Share | Rain thought | Card, while it rains |
   |---|---|---|---|
   | hates it | 9% | −12, enough to sulk or snap | "fed up with the rain" |
   | summer lover | 17% | −4 (today's) | (nothing) |
   | doesn't care | 47% | 0 | (nothing) |
   | likes it | 27% | +3 | "enjoying the rain" |

   The shares are the study's; the numbers are a first guess to tune by playing. The ones who hate it are few but show it plainly, which is what the study found and what walaby asked to see.
2. **They hurry and hunch**: without an umbrella, people walk 10% faster with a hunched pose (one new pose, the PC's); with one, at their own pace.
3. **They wait under cover**: a walker whose way passes an awning, a doorway, a bus shelter or a gas canopy stops under it for a while in heavy rain, then goes on. Fewer people come out (15% fewer while it rains).
4. **A line now and then**, by taste: the ones who hate it mutter ("Soaked through."), the ones who like it don't mind ("Town needed a wash."). Barks already take a `weather` condition; a `taste` one is new.

## The check, for the Mac

A `tools/` check that sets rain for one game hour over a street and counts: about 9% of the people out show "fed up with the rain", about a quarter "enjoying the rain", nobody under cover gets the rain thought, and the walkers without umbrellas move faster than those with.

## For walaby

Yes, no, or change: the four tastes and their shares, the card words, the hurry, the waiting under cover. Default if you say nothing: nothing is built.
