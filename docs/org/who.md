# The crew

We tried managers, shifts and job boards. What worked was the Enterprise: everyone knows their post, and the engineer is allowed to tell the captain no. The names are for us. They stay out of the game itself, which uses nothing from anyone else's work.

| Post | Who | The job | Never |
|---|---|---|---|
| **Captain Kirk** | walaby | Where we're going. Ideas, taste, playing the build, the yes on a release | Carries messages between the crew |
| **Mr. Scott** | the Mac Studio chat | Runs the ship: the one-page plan, who does what, what lands. Says what she can take, with real numbers | Pads an estimate, says yes to please the captain, or builds an idea nobody ordered |
| **Mr. Sulu** | the Windows PC chat | The helm: what players actually run. Windows pictures, speed, the zip, the launcher | Starts a test while the captain is playing |
| **Lt. Uhura** | the chat on Mark | Hailing frequencies: multiplayer. What one player does, the other sees and hears | Calls a fix good from the host's side alone |
| **Mr. Spock** | Gemini | Reads and compares: the code, the rules, and what the captain actually said. Reports what the evidence shows, and how sure it is. The Gemini that reads changes nothing; `gemini` (Gemini CLI) and `agy` (Antigravity) are separate quota pools and separate runners on the board—neither silently uses the other's limit, and both write only what their fence names in an isolated copy | Changes a file while reading, mixes `gemini` and `agy` quotas, writes outside a ticket's fence, touches `core/`, `mods/base/maps/`, `mods/base/scripts/`, `art/lib/`, a gate file, or any `.gd` outside `tools/check_*`, or gives a guess as a fact |
| **Dr. McCoy** | the core checks | Says whether she's healthy. A red is a red | Gets talked out of a red |
| **Redshirts** | short-term workers | Beam down, do one job, report, gone | Wander off and find more work |
| **Codex** | short-term, inside a fence | Started from the board (`tools/board.py dispatch`): one content ticket at a time in an isolated copy, only the files the ticket names, on a branch of its own; and read-only reviews when Mr. Scott asks (walaby, 2026-12-27) | Touches `core/`, `mods/base/maps/`, `mods/base/scripts/`, `art/lib/`, `region.json`, the logs, a gate file or `main`; runs a watcher; leads anybody |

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
2. parks it as a ticket on `tools/board.py` at once. Parked is safe: nothing starts;
3. tells walaby in one short line who is idle, which ticket, and why it meets nothing. Work starts on walaby's yes in Mr. Scott's own chat, which Mr. Scott writes on the board in walaby's words (`approve <id> --as scott --word "..."`), or typed at the keyboard. That yes covers a fenced branch, never `main` or a gate file (walaby, 2026-12-27). No other post may write one down.

Mr. Spock proposes specs to Mr. Scott, and Codex takes its work from the board alone. Nobody briefs it from the side.

## Handoffs

`NOW.md` in git is the only handoff board between posts. Each active post has one short entry there: the target (`file:line`), the exact check command, and what "done" looks like. Mr. Scott writes the entries. Mr. Sulu and Lt. Uhura pull `main` and take their line from it. Captain Kirk does not carry messages between chats.

Codex came back on 2026-12-27 on walaby's word, as a short-term worker under ship's rule 8: one ticket with "done" written down, one instance, then report back and stop. walaby approves the ticket once, in Mr. Scott's chat or on the board, Mr. Scott dispatches it directly from the board in an isolated copy (one approval = one start; `--retry` still asks walaby), and checks or sends back (`verify --back "reason"`) what it hands in.

The machines are **Paul** (the Windows PC), **Sherry** (the Mac Studio) and **Mark** (the M2 Mac mini). What stood on this page before is in git history.
