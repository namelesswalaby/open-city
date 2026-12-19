# Who is who: every agent on Open City, by one name

walaby, 2026-12-14, after being told "tell Gemini to read its pack" with no word of which window that was: "yeah we need to get the communcation sorted out". This page is the one place that says which agent is which. Use the agent, machine and app together. Write "the Windows PC" in public. Its network name is private.

| Name | Machine | The app it runs in | Works in | Takes its work from | What it does |
|---|---|---|---|---|---|
| **Claude** | the Windows PC | the Claude desktop app | the project's own folder | walaby, and `NOW.md` "Queue for the PC" | the map, the look, the Windows build and delivery |
| **Claudia** | Mark (the M2 Mac mini) | the watcher (`tools/watch.sh`, slots 1 and 2) | its own checkouts | `NOW.md` "Queue for the Mac", one item handed to each session | systems, tests, the red checks |
| **Gemini** | Sherry (the Mac Studio) | an Antigravity terminal, model Gemini | a checkout of its own | `staging/gemini/PACK.md` | builds models in Blender, one a commit |
| **ChatGPT** | Sherry | Codex | a clone of its own | `staging/chatgpt/PACK.md` | reads, measures, diagnoses and reviews; writes only in `staging/chatgpt/` |
| **Claude-AG** | Sherry | an Antigravity terminal, model Claude Sonnet | a worktree of its own | `staging/claude_ag/PACK.md` | the red checks, from the bottom of the list |
| **Gemini desktop** | wherever walaby opens it | the Gemini desktop app, chat only | none: it cannot see the project | `staging/gemini_desktop/BRIEF.md`, pasted in whole by walaby; its reply pasted back to Claude, who files it there (`reply_8.md` is the latest) | research and design in words and numbers, never files |

Antigravity is not on the Windows PC (walaby, 2026-12-14), so there is no second Gemini there.

**The chat walaby talks to** was Claude until the evening of 2026-12-14, when he moved it to ChatGPT (6.3 Astra): "ok im gonna move the main chat over to 6.3 astra". The handover is in `NOW.md` under "Back to Claudia". Whether that chat also writes his decisions into the repository, as Claude did, is his to say; until he does, the table above stands as written.

## How word gets to each one

Nobody is woken and nothing relays (`CLAUDE.md`, "How the work runs": no lead that has to be woken, no bridge between chats, no timers). So:

- **Work reaches an agent through its file**: `NOW.md` for Claude and Claudia, its pack for Gemini, ChatGPT and Claude-AG. Claude changes a pack and pushes it.
- **What runs by itself, and where** (checked 2026-12-18 20:03, after the Mac's watcher stopped at 17:05): **Mark** runs both watcher slots as launchd jobs (`local.opencity.watch-slot1`, `local.opencity.watch-slot2`; they restart after a reboot or a crash), and slot 1 writes `STATUS.md` (the manager) on every cycle. **Sherry** runs the sweep (`tools/sweep.sh`, under its second account, started by `start_team.command`). Nothing else runs a manager: a second one on Sherry (`tools/mo.sh`, since 2026-12-10) raced Mark's pushes and was stopped by process id. Start no second sweep or manager on either machine.
- **walaby's word to any of the three on Sherry is always the same three words: "pull and carry on."** Each pack says what that means: pull, read the pack again from the top because it may have changed, go on from the first thing not done. He never has to know what changed.
- **An agent that has run out says so in one line it always ends on**: `OUT OF WORK: <its name>`. That line, and nothing else, means it needs a nudge after its pack is restocked.
- **Word comes back through the repository**: each writes in its own folder (`staging/gemini/models.md`, `staging/chatgpt/`, `staging/claude_ag/claims.md`), Claudia in the DEVLOG and under "Back to Claude" in `NOW.md`. Claude reads those; walaby reads `STATUS.md` or asks Claude.
- **When Claude tells walaby to do something with an agent**, it says the name from the table, the machine and the app: "Gemini, the Antigravity terminal on Sherry", never "Gemini" alone.
