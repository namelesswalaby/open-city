# Who is who: every agent on Open City, by one name

walaby, 2026-12-14, after being told "tell Gemini to read its pack" with no word of which window that was: "yeah we need to get the communcation sorted out". This page is the one place that says which agent is which. Use these names, and no others, in `NOW.md`, the DEVLOG, the packs and when talking to walaby. Paul, Sherry and Mark are the project's names for the three machines (`CLAUDE.md`, "Two machines").

| Name | Machine | The app it runs in | Works in | Takes its work from | What it does |
|---|---|---|---|---|---|
| **Claude** | Paul (the Windows PC) | the Claude desktop app, the chat walaby talks to | the project's own folder | walaby, and `NOW.md` "Queue for the PC" | the map and the look; writes what walaby says into the repository; keeps the three packs below stocked |
| **Claudia** | Mark (the M2 Mac mini) | the watcher (`tools/watch.sh`, slots 1 and 2) | its own checkouts | `NOW.md` "Queue for the Mac", one item handed to each session | systems, tests, the red checks |
| **Gemini** | Sherry (the Mac Studio) | an Antigravity terminal, model Gemini | a checkout of its own | `staging/gemini/PACK.md` | builds models in Blender, one a commit |
| **ChatGPT** | Sherry | Codex | a clone of its own | `staging/chatgpt/PACK.md` | reads, measures, diagnoses and reviews; writes only in `staging/chatgpt/` |
| **Claude-AG** | Sherry | an Antigravity terminal, model Claude Sonnet | a worktree of its own | `staging/claude_ag/PACK.md` | the red checks, from the bottom of the list |

Antigravity is not on Paul (walaby, 2026-12-14), so there is no second Gemini there.

**The chat walaby talks to** was Claude until the evening of 2026-12-14, when he moved it to ChatGPT (6.3 Astra): "ok im gonna move the main chat over to 6.3 astra". The handover is in `NOW.md` under "Back to Claudia". Whether that chat also writes his decisions into the repository, as Claude did, is his to say; until he does, the table above stands as written.

## How word gets to each one

Nobody is woken and nothing relays (`CLAUDE.md`, "How the work runs": no lead that has to be woken, no bridge between chats, no timers). So:

- **Work reaches an agent through its file**: `NOW.md` for Claude and Claudia, its pack for Gemini, ChatGPT and Claude-AG. Claude changes a pack and pushes it.
- **walaby's word to any of the three on Sherry is always the same three words: "pull and carry on."** Each pack says what that means: pull, read the pack again from the top because it may have changed, go on from the first thing not done. He never has to know what changed.
- **An agent that has run out says so in one line it always ends on**: `OUT OF WORK: <its name>`. That line, and nothing else, means it needs a nudge after its pack is restocked.
- **Word comes back through the repository**: each writes in its own folder (`staging/gemini/models.md`, `staging/chatgpt/`, `staging/claude_ag/claims.md`), Claudia in the DEVLOG and under "Back to Claude" in `NOW.md`. Claude reads those; walaby reads `STATUS.md` or asks Claude.
- **When Claude tells walaby to do something with an agent**, it says the name from the table, the machine and the app: "Gemini, the Antigravity terminal on Sherry", never "Gemini" alone.
