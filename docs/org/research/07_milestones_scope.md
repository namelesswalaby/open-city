# 7. Milestones and scope

*Researched 2026-12-09 by a Sonnet session for the organizational plan (docs/org/research_brief.md). Our reading of public sources; lines marked [inferred] are ours, not a source's.*

## What studios do

**Milestones are gates, not dates.** A game moves through named stages: prototype, vertical slice, alpha, beta, gold. Each stage has exit criteria, a short list of things that must be true before the team moves on. One studio's published rubric shows how they tighten [1].

- Alpha: roughly feature-complete. A new player from the target audience can play with little guidance. Art may still be placeholder. Performance is only minimally viable.
- Beta: features and content complete. No placeholder art. The target framerate is met in most tests, and the game stays playable in all of them.
- Gold: no serious defects, and the target framerate in every test. Gold is a check that the build is shippable, not more development.

The gate answers one question: what is allowed to change now? After alpha, new features are a risk. After beta, only fixes. [inferred] A milestone is mostly a list of things that wait.

**"Done" has levels.** One production writer describes four levels used in game work [4]. Level one: the idea works well enough to judge. Level two: it works inside the whole game. Level three: good enough to ship. Level four: polished. A level only counts if work sometimes stops there. A feature can rightly stop at level one.

**New ideas go to a parking lot.** The usual advice is simple [3]. Write every new idea down at once, in one document. Never put it straight into the task list. Review the list about weekly, or at each milestone. Each idea gets one of three outcomes: defer, discard, or (rarely) integrate because it clearly strengthens the core without moving the date. Near release, the list accepts only bug fixes. The same source suggests a daily glance at the core goal and a weekly scope review.

**Cutting is done with a test and a timebox.** A student team of 48 set measurable conditions for each risky feature, with a limit of about five days to decide [2]. If the proof was not there, the feature was cut. Plainly late features were simply called.

**Open-ended projects use a ranked list.** Live and early-access games often skip dated milestones. One team keeps a ranked priority list that moves with progress and player feedback [5]. Some items are committed with no date. Others are marked unconfirmed. Fixes that players flagged in week one jumped ahead of new content. 

## Where it goes wrong

- Teams add features during beta, when the gate should have closed the door [1]. [inferred] The cause is a gate nobody enforces.
- The parking lot becomes a dumping ground. Sources warn that it must be reviewed and pruned or it grows without end [3].
- Ideas skip the review and land in the task list, because the person with the idea is also the person who sets priorities.
- Work on later stages starts before the current one is finished, and vague promises to cut scope name no cuts [6].
- A level of "done" used to hide unfinished work [4].
- Most sources here are blogs and teaching material, not studio records. Evidence on how big studios handle a director's flood of ideas is thin. [inferred]

## For us

Our open-ended toybox has no ship date, so we need milestones as scope fences, not as deadlines. [inferred]

1. **A named current milestone in one file, with a short "in" list and an "out for now" list.** Example shape: "Playable toybox 1: walk, drive, fight, one district, no red checks." Each queue item must name which milestone line it serves. An item that serves none is not queued. Would have caught slip 7 (45 items, no milestone).

2. **An idea inbox that is not the queue.** walaby's evening of ideas gets written verbatim into a parking-lot file, each with a date and his words. Nothing in it is queued. Claudia reviews it on a fixed rhythm (weekly, or at each milestone close) and gives each idea one outcome: now, next milestone, or not now, with the reason. walaby sees only the proposed "now" list and can overrule it. Would have caught slip 7, and protects his time for taste (slip 4).

3. **A cap on work in the queue.** For example, no more than the number of free worker slots plus a small buffer is queued for the current milestone. The rest wait in the ranked list. A script counts queue items and flags overflow. Would have caught slip 7; a short queue also makes idle slots (slip 1) obvious.

4. **Levels of done on each item, written in the item.** Items say "level 1: it works in a test," "level 2: works in the game," "level 3: sweep green, in DEVLOG." Vera checks the stated level, not a vague "done." Would have caught slip 6: red checks left standing are not "done". The milestone's exit list should start with "no red checks."

## Sources

[1]: https://www.filamentgames.com/blog/alpha-beta-gold-commitment-high-quality-game-development — a game developer's article defining alpha, beta and gold with exit criteria
[2]: https://www.gamedeveloper.com/programming/-lessons-learned-from-reducing-scope-mid-development- — a producer's account of cutting features with timeboxed go/no-go tests
[3]: https://www.wayline.io/blog/advanced-scope-management-techniques — a blog on parking-lot lists, weekly review and defer/discard/integrate outcomes
[4]: https://mountaingoatsoftware.com/blog/multiple-levels-of-done — an agile article on four levels of done, with a game example
[5]: https://games.gg/deep-rock-galactic-rogue-core/guides/deep-rock-galactic-rogue-core-roadmap-guide/ — a guide to one live game's ranked, undated roadmap
[6]: https://itch.io/blog/631296/game-dev-and-scope — a parable about scope growth and finishing one stage before planning later ones
