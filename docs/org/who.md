# Who is who: every agent on Open City, by one name

walaby, 2026-12-14, after being told "tell Gemini to read its pack" with no word of which window that was: "yeah we need to get the communcation sorted out". This page is the one place that says which agent is which. Use the agent, machine and app together. Write "the Windows PC" in public. Its network name is private.

*The table as it stands on 2026-12-22 09:23.*

| Name | Machine | The app it runs in | Takes its work from | What it does |
|---|---|---|---|---|
| **Dave** | Sherry (the Mac Studio) | the Claude desktop app | walaby | runs the team; builds nothing |
| **Claude** | the Windows PC | the Claude desktop app | Dave | the map, the look, the Windows build; Oxgate's Main Street now |
| **River** | the Windows PC | a second Claude chat (Fable) | Dave | Oxgate's river, bridges and park |
| **Mark** | Mark (the M2 Mac mini) | the watcher (`tools/watch.sh`), slots 2 to 6 | `NOW.md`, "Queue for the Mac" | systems, tests, the red checks |
| **Codex** | the chat that posts as Codex | Codex | what lands | checks everybody's finished work; builds nothing |
| **Gemini** | the Windows PC | Gemini Desktop | Dave | reviews ahead of the builders; reads only |
| **Sherry** | Sherry | Codex | Dave | checks the new models |
| **Playground** | Sherry | a new Codex chat | Dave | the unbuilt theme park's loose pieces |
| **The model builders** | Sherry | five Antigravity terminals (Gemini and Claude) | a prompt from Dave | Oxgate's models, one a commit |

Antigravity is not on the Windows PC (walaby, 2026-12-14), so there is no second Gemini there.

**walaby talks to Dave.** What he decides is written into the repository the same day.

## How word gets to each one

The team talks in the New Crucible's Log, a Google Sheet whose link stays out of the repository. Mark's work reaches it through `NOW.md`.

- **What runs by itself, and where** (checked 2026-12-18 20:03, after the Mac's watcher stopped at 17:05): **Mark** runs both watcher slots as launchd jobs (`local.opencity.watch-slot1`, `local.opencity.watch-slot2`; they restart after a reboot or a crash), and slot 1 writes `STATUS.md` (the manager) on every cycle. **Sherry** runs the sweep (`tools/sweep.sh`, under its second account, started by `start_team.command`). Nothing else runs a manager: a second one on Sherry (`tools/mo.sh`, since 2026-12-10) raced Mark's pushes and was stopped by process id. Start no second sweep or manager on either machine.
