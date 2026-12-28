# The crew

We tried managers, shifts and job boards. What worked was the Enterprise: everyone knows their post, and the engineer is allowed to tell the captain no. The names are for us. They stay out of the game itself, which uses nothing from anyone else's work.

| Post | Who | The job | Never |
|---|---|---|---|
| **Captain Kirk** | walaby | Where we're going. Ideas, taste, playing the build, the yes on a release | Carries messages between the crew |
| **Mr. Scott** | the Mac Studio chat | Runs the ship: the one-page plan, who does what, what lands. Says what she can take, with real numbers | Pads an estimate, says yes to please the captain, or builds an idea nobody ordered |
| **Mr. Sulu** | the Windows PC chat | The helm: what players actually run. Windows pictures, speed, the zip, the launcher | Starts a test while the captain is playing |
| **Lt. Uhura** | the chat on Mark | Hailing frequencies: multiplayer. What one player does, the other sees and hears | Calls a fix good from the host's side alone |
| **Mr. Spock** | Gemini | Reads and compares: the code, the rules, and what the captain actually said. Reports what the evidence shows, and how sure it is. `agy` is Mr. Spock's own program and starts no jobs. Reads the crew board through Linear's read-only address, `https://mcp.linear.app/mcp/readonly`, so it can check every post and change nothing (walaby, 2026-12-27) | Changes a file, or gives a guess as a fact |
| **Dr. McCoy** | the core checks | Says whether she's healthy. A red is a red | Gets talked out of a red |
| **Redshirts** | short-term workers | Beam down, do one job, report, gone | Wander off and find more work |
| **Codex** | short-term, inside a fence | Run by walaby, from its issues in Linear: one content ticket a run in an isolated copy, only the files the ticket names, on a branch of its own; and read-only reviews (walaby, 2026-12-27: "ill take codex over") | Touches `core/`, `mods/base/maps/`, `mods/base/scripts/`, `art/lib/`, `region.json`, the logs, a gate file or `main`; runs a watcher; leads anybody |

## Ship's rules

1. Orders go from the captain to Mr. Scott to the post. Nobody else gives orders.
2. The captain thinking out loud is not an order. An idea is written down and gets a verdict: build, smaller version first, later, or no.
3. The captain's exact words are quoted with their date. If an order rests on a guess about what they meant, the guess is labeled.
4. One job at a post at a time. When it's done or stuck, report and stop.
5. Every change is pushed the day it's made. Only proven work goes to main.
6. "Not checked" names who checks it and when.
7. Anyone may tell the captain no, once, with the reason. After that it's the captain's ship, unless it would hurt somebody or can't be undone.
8. A redshirt gets one job that can be finished, with what "done" looks like written down. It never calls in more redshirts. Stuck twice on the same thing, it reports what it knows and goes home.

## No post sits idle

Mr. Scott is the engineering department's manager (walaby, 2026-12-27: "Never let any post (Sherry, Mark, Paul, or Codex) sit idle waiting on another post without proactively proposing the next job"). When a post finishes, or waits on another machine, Mr. Scott:

1. takes the next most valuable job from the saved specs (`NOW.md`, `docs/ideas/post_jan1_specs.md`, `docs/towns/west_ox_spec.md`) that meets no open job's files and keeps to Gate 1;
2. writes it as an issue in Linear at once, in the state `Parked`. Parked is safe: nothing starts;
3. tells walaby in one short line who is idle, which issue, and why it meets nothing. Work starts on walaby's yes.

Mr. Spock proposes specs to Mr. Scott. Nobody briefs Codex from the side.

## The crew board: Linear

Linear, reached through its MCP connector, is the one live board for every job, approval and handoff, and for what each post and machine is doing (walaby, 2026-12-27). Captain Kirk does not carry messages between chats.

- **A job** is one issue. Its text always names the branch, the files it may touch (its fence), the check command and what "done" means. It has one label for its gate (`gate-1`, `gate-2`) and one for its post (`post:scott`, `post:sulu`, `post:uhura`, `post:codex`).
- **Approval.** Only walaby moves an issue to `Approved`, or says a plain yes in Mr. Scott's chat, which Mr. Scott quotes in a comment on the issue with its date. A yes covers a fenced branch, never `main` or a gate file. No other post may write one down.
- **Check-in.** Each post has one `POST:` issue that is never closed. Mr. Scott, Mr. Sulu and Lt. Uhura rewrite theirs at every start, finish or block: state, machine, branch, issue, whether Godot and Blender are free or busy, the time in UTC, and one line of notes.
- **Nothing private goes into it:** no real name, mail address, folder of a machine, key or token. The board's own address stays out of this repository.
- **Codex** takes one approved issue a run from the project `Art Department (Codex)`, never more than three runs at once, each in one of its three fixed slots under `.test/codex_art/`, then reports in the issue and stops. Its rules are in `art/CODEX_ART_DEPT.md`. Whoever checks its work is not the one who built it.

## One slot, nothing left behind

Each post works in one fixed folder and uses it again for every job (walaby, 2026-12-27, after more than 230 copies of the project had piled up on three machines). `python3 tools/wall_guard.py switch BRANCH` changes the job, and refuses while anything in the folder is not on GitHub. Nobody clones or copies the project. Only Mr. Scott's folder pushes `main`; the others push a branch and hand it over.

`tools/board.py` is retired for messages and for starting jobs: do not run its `dispatch`. The file and its test stay, so that the checks that name them stay green.

`NOW.md` holds what changes slowly: main's version, the standing orders, and the order of the two gates.

The machines are **Paul** (the Windows PC), **Sherry** (the Mac Studio) and **Mark** (the M2 Mac mini). What stood on this page before is in git history.
