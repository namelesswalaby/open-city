# Testing the economy before building it

*A plan by Claude on the PC, 2026-12-18, evening, for walaby (his word: "id like to do more tests for economy before we implement it, can we make a plan for that?"). Nothing here is built. The design it tests is `docs/economy.md` (Ada, 2026-12-08), with three Gemini proposals beside it: `staging/gemini_desktop/reply_window4_economy.md`, `reply_window4_next.md` and `reply_window4_economy_2.md`.*

## Why test first

The designs disagree on things that decide how money feels:

| Question | `docs/economy.md` (Ada) | Gemini window 4 (`reply_window4_economy.md`, then `reply_window4_next.md`) | Gemini's second answer (`reply_window4_economy_2.md`) |
|---|---|---|---|
| Where the town's money comes from | Tills fill by the hour from the clock; nothing ticks out of sight | Round 2: one fixed supply ($250,000) in a county reserve that never makes new money | Each till opens with a float and can run dry for the day |
| Caught | A fine by level, then a cell with bail (overtaken: walaby has ruled out cells) | 20% of the purse, capped at $150; the car impounded ($40) | 25% of the purse, capped at $150; the car impounded ($120, or free next morning) |
| Dying | A quarter of the purse drops where you fell | The whole purse drops where you fell | 20% of the purse, capped at $60, to the hospital |
| Spawned cars and things | Free, worth nothing to a buyer, no weapons while money is on | Not settled in round 2 | Tagged props: free, but worth $0 and never kept |
| Exile | Not covered | Round 1: walks back (overtaken); round 2: never comes back, and the player returns as someone new | Walks back (overtaken) |

Each is a guess nobody has played. A wrong guess built into `core/` costs far more to undo than a wrong guess in a script.

## The stages, each with its test

### Stage 1. Decide the open questions (walaby, one sitting)
One sheet, made from the table above: for each question, the choices, a recommendation and the default. **Done when** walaby has answered each, or taken the default.

### Stage 2. The prices on paper (Mark, no game)
`tools/economy_table.py`, as `docs/economy.md` section 11 already specifies: it reads a draft of the prices and wages and fails if anything can be bought and sold back for more, if a first gun is out of its band of work minutes, if a full till is worth less than work or a hundred times more, or if a fine is less than the level below. **Done when** it prints `ECONOMY_TABLE: PASS` on the draft and was shown to fail on a broken copy.

### Stage 3. A town's week in a simulation (Mark, no game)
`tools/economy_sim.py`: no Godot, just the stage 1 rules and the stage 2 numbers. It plays a week of game days with a handful of players of set habits: one who only works, one who only robs, one who spends everything, one who never earns, and a griefer who tries every duplication trick the What If lists name. It prints, for each habit: money over time, minutes to the first car, the safe and the respray; how often a till was empty when someone wanted to buy or be paid; and the sum of all money every game hour. **Done when** the sum never changes, a player with $0 can always get going within one job, honest work beats robbery over an evening, and robbery still pays enough to be fun. Each of those is a line that ends PASS or FAIL.

### Stage 4. The smallest thing in the game (Mark, behind a switch)
Only `docs/economy.md`'s first builder job, the purse, money on the ground, one till, one job and one food counter, behind a rule that is **off by default**, so nobody's game changes. A headless check (`--check-money`) adds up every store each minute and fails on a single dollar's difference. **Done when** that check passes over a scripted hour with two players, and fails when one transfer is broken on purpose.

### Stage 5. Play it (walaby and friends, on the PC)
Two short sessions, one with the switch off and one with it on, the same friends. The game writes the ledger. Afterwards, five questions: Did money change what you chose to do? Were you ever stuck? Did spawning things feel cheapened? Did anyone rob a till, and was it worth it? Would you leave it on? **Done when** walaby says go, change, or drop it.

## Where it runs

- Stages 2 and 3 are Python scripts with no game: **Mark** runs them unattended, and the Studio can too.
- Stage 4 is game code in `core/`: the Mac's lane, so **Mark** (or the Studio).
- Stage 5 needs players: the PC, with walaby.
- Stage 1 is walaby's alone.

## What it leaves out

Selling cars, the race purses, the safe and every shop past the first: those wait for stage 5's answer.
