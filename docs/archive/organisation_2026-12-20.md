# CLAUDE.md and NOW.md words replaced on 2026-12-20 16:55

Replaced by walaby's decisions after the reconciliation of 2026-12-20 (DEVLOG 6c82cf956). Kept word for word.

## CLAUDE.md, the section "How the work runs" as it stood

## How the work runs (walaby, 2026-12-14)

"I feel like the project has escaped my control and I dont know whats going on anymore. too many chat agents have confused things and complicated workflows." Asked whether to shrink these rules and `NOW.md` to what is live: "Yes, do both". This one section replaces "The builder keeps the list full", "One builder, one list" and "Who a session is"; their text is in `docs/archive/organisation_2026-12-14.md`, and a part comes back here on his word.

- **walaby talks to one chat: Claude, on the PC**, about ideas and playtests. Claude writes what he says into `NOW.md` as items and builds the PC's. What he decides is written into the repository when he says it, never left to a chat's memory.
- **One list**: `NOW.md`, kept short. Every item names one place or one thing, its lane, the cheapest model that can do it, and a test that says when it is done. Nothing that is not on it is started.
- **One builder a machine**, each on its own lane's items. The Mac's watcher takes the top of "Queue for the Mac". **A second Mac builder runs on Mark** (walaby, 2026-12-14: "set up the second builder on mark"): the watcher's slot 2 (`OC_SLOT=2 tools/watch.sh`), in its own checkout, taking only items marked `(alongside)`: the reds, from ChatGPT's diagnoses. More builders, the pool, the roles (Ada, Vera, Dot, Sam) and the manager's queuing stay frozen until he says.
- **The session that lands a job keeps the list full** ("I just want there to be a workflow that is independent of me assigning tasks"): before it ends, if fewer than two items are left, it adds the next. Reds from the newest sweep first (the core set before the rest), then the DEVLOG's "Backlog (in order)". No lead that has to be woken, no bridge between chats, no timers.
- **All three stay busy** (walaby, 2026-12-14: "I just need you three to stay busy"). Claude builds. Gemini designs and draws, and ChatGPT diagnoses, each from a standing pack that does not run out (`staging/gemini/PACK.md`, `staging/chatgpt/PACK.md`), pasted to it once. Each writes only inside its own folder under `staging/`: never `core/`, `mods/`, `tools/`, `NOW.md`, the DEVLOG or these rules. A Claude builder checks what they leave and lands it as a list item. Claude on the PC keeps both packs stocked.
- **Nobody signs off their own work.** A job is done when its check passes, its DEVLOG entry is written and it is pushed. The sweep judges each pushed build.
- **Tokens go on the game** ("we need to manage our token limits better, thats what the problem is"). No session is started to manage, review or report on another unless he asks. No new management script, and no review of the whole project while an earlier review's findings are still open.
- **A job in the other machine's lane is said, not done**, until he says "do it here". Work in no lane (a launcher, a site, a server) is his to hand out. Every chat on a machine is that machine: the same lane, the same `NOW.md`.
- **When this section needs changing, it is rewritten, not added to.** The old words go to `docs/archive/`.


## CLAUDE.md, the line that named the main chat

  - **Main chat in Codex** (walaby, 2026-12-15). Keep one active assignment in `NOW.md` with the

## NOW.md, its line on the main chat

- walaby talks to ChatGPT in Codex on Sherry. As main chat, ChatGPT records his decisions here as items and under "walaby's direction" in the DEVLOG, and keeps the Gemini, ChatGPT and Claude-AG packs stocked. Claude in the desktop app on the Windows PC keeps the PC queue, including 515 to 517.
