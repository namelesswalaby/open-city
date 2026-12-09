# Ideas

*Kept by Claudia (`docs/org/plan.md`, sections 5 step 9 and 6). Each of walaby's ideas, in his words, with the time from
the clock and one answer at the weekly plan: **now** (serves the current milestone), **next**, **later** or **no**, with
the reason. An idea becomes a queue item only when it is answered "now". walaby, 2026-12-09: "new ideas should have to survive a crucible": to be answered "now", an idea must name the milestone line it serves, its cost, and a check that can fail; most will wait, and that is the point. The items held on 2026-12-09 move here from
`NOW.md` (step 9, not done yet).*

## Unanswered

- **2026-12-09 16:37 · Delivery gigs, a framework for missions.** walaby: "you know what we could do, we could do like delivery
  jobs like a ups or amazon gig. then maybe the modders could use that framework for missions idk." (Real companies
  named only as the kind of work: ours would be an original courier, as Omni Mart and Borg are original.)
  - What is there: `mods/base/economy/work.json` already holds work picked up at its place and paid from a till,
    "never handed out as missions" (the armoured van's round); `docs/economy.md` plans "a delivery for pay" (a crate
    from one shop to another, paid by the distance) and "work in a vehicle". A courier's day of parcels, by van or
    bike, drop after drop, is that form grown up.
  - Why it fits: a job, not a mission (walaby, 2026-12-09: missions are for modders). Made as a general kind of work
    (a pickup, a list of drops, a clock, pay), it is the means a mission maker needs: a goal set, watched for, and
    paid, from a mod's own data.
  - Claudia's first view, for the weekly plan: **next**, as the start of the economy milestone walaby wants before
    Steam; built as data a mod can extend, and checked by Ada's idea 3 (a mod's mission made on it, `core/` untouched).

- **2026-12-09 16:38 · Police work: simple raids.** walaby: "maybe we could have really simple police missions like swat raids".
  - Claudia's reading: police work as a kind of job, like the courier's (sign on, a target address, clear it, paid),
    not a scripted mission, so it keeps to "missions are for modders". It reuses the delivery framework (a place, a
    goal, pay) and the police and interiors already in the game.
  - First view: **later**, after the delivery gigs prove the framework; then it is a second kind of work on it.

- **2026-12-09 16:38 · The robot player's data for NPCs.** walaby: "we're about to use a script to make a bot player right, maybe
  it can also train on that data for npcs."
  - Claudia's reading: the robot player (Ada's idea 1, `docs/org/milestone.md`) is a script with rules, not a learner.
    Training a model on its runs would be costly, hard to check, and not moddable as data.
  - The better half of the idea: **build the robot as an NPC's brain driving the player's body**, so the same code
    makes people walk, drive and flee, and every fix to one is a fix to the other. Its logs (where it got stuck, where
    traffic jammed, where it fell) then tune the NPCs' routes and numbers, which stay in data files.
  - First view: **now, folded into the robot player** when it is built after M1's reds: one brain for both.
