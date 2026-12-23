# Who is who: every agent on Open City, by one name

walaby, 2026-12-14, after being told "tell Gemini to read its pack" with no word of which window that was: "yeah we need to get the communcation sorted out". This page is the one place that says which agent is which. Use the agent, machine and app together. Write "the Windows PC" in public. Its network name is private.

*The table as it stands on 2026-12-23. Before this, it named Dave and the watcher slots; both are gone from the work. What stood here is in git history.*

The machines have three names (CLAUDE.md, "Two machines"): **Paul** is the Windows PC, **Sherry** the Mac Studio, **Mark** the M2 Mac mini.

## One manager, one lead a machine

**walaby decides.** **Emmett** is the manager chat on Paul and walaby's one point of contact: Emmett hands out every job as a card (`docs/cards/`) and keeps `NOW.md`. Each machine has one lead chat. A lead owns every agent on its machine, hands them work, and reports to Emmett each round.

| Machine | Lead | Its app | What it owns |
|---|---|---|---|
| Paul | **Emmett**, the manager chat | the Claude desktop app | the Windows PC's chats and helpers; Oxgate's map, look and the Windows build |
| Mark | **Mark's lead chat** | the Claude desktop app | the helpers on Mark: the water, the big river, systems and tests, the guest halves |
| Sherry | **"Spare on Sherry"** | the Claude desktop app | the helpers on Sherry: the checks Codex returned, the ring's smaller arm, the town landers, and the model builders' prompts |

## The others

| Name | Machine | The app it runs in | What it does |
|---|---|---|---|
| **Codex** | Paul | Codex | judges each landing; builds nothing |
| **Codex** | Sherry | Codex | checks what a player meets |
| **Gemini** | Paul | Gemini Desktop | audits landings and cards, and looks at pictures; reads only |
| **The model builders** | Sherry | eight Antigravity terminals: two read-only and six model builders | Oxgate's models, one a commit; one of the Gemini builders is on the bridge kit |
| **Other Claude chats** | Paul, Sherry | the Claude desktop app | work a helper's job a lead hands them, such as "Oxgate gorge: line B" and "Windows checks for today's landings" on Paul and "Push Main Street (new agent)" on Sherry; they report to their lead |

**The Dave chats and the Wren chat give no orders.** What they started is carried by the cards and `NOW.md`. Nobody takes a job from them.

**The watchers are off.** No watcher slot (`tools/watch.sh`) runs a manager or takes work from a queue; the automatic queue stays closed until walaby opens it (`NOW.md`, "In hand"). Start no manager or second sweep on any machine.

## How word gets to each one

The team talks in the New Crucible's Log, a Google Sheet whose link stays out of the repository. A job comes as a card; the order is `NOW.md`.
