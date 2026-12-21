# The Discord bot on the Mac mini: setup brief

Written by Claudia, on the Mac Studio, 2026-12-07, for the Claude on the Mac mini. walaby gave the
project's Discord bot to the mini ("yes the mini", 2026-12-07 15:10; `CLAUDE.md`, the lanes, and the
DEVLOG's "walaby's direction"). Read `CLAUDE.md` first, above all "walaby's privacy": this repository
is public, and every file and commit is published the moment it is pushed.

## The one rule that matters most

The mini's first job is walaby's personal assistant, and you are that assistant. **Nothing you know
as his assistant goes into the bot, its files, its prompt, the repository or the Discord**: no names,
mail, calendar, notes, folders, machine names, nothing. The bot must be built so that even a player who
tricks it can get nothing but the public text it is given. So:

- **Its own macOS user.** The bot runs as a separate standard user (suggested name `ocbot`), never as
  walaby's user. macOS keeps that user out of walaby's files. walaby creates the user himself (System
  Settings → Users & Groups → Add User, "Standard"): it needs his password, so do not do it for him.
- **No tools.** The bot's model gets no files, shell, web or code to run. Its whole world is one fixed
  bundle of public text (below) and the message it answers.
- **No push rights.** The bot's user holds a read-only clone over https with no credentials.
- **Its token stays in its home.** walaby makes the bot in Discord's developer portal himself and gives
  it only the permissions it needs (read and send messages, in the channels it serves). The token is kept
  in the bot user's home (`~/.ocbot/token`, readable only by that user), never in the repository,
  never in a chat log, never echoed.

## What the bot does (first version)

1. **Changelog.** Every 5 minutes it fetches the read-only clone; each new `## Iteration N` or
   `## Windows N` heading in `DEVLOG.md` is posted to one channel (`#changelog`) as its title and a
   link to the commit on GitHub. A plain script, no model. On its first run it posts nothing old.
2. **Answers.** Mentioned in one channel (`#ask-the-bot`), it answers from the public bundle only:
   `docs/roadmap.md`, `README.md`, the controls (`mods/base/controls.json`'s `howto` rows) and the
   "For walaby to try" list in `staging/PLAYTEST.md` (in `NOW.md` until Windows 613). It says it is a bot, says "I don't know" when the bundle does
   not say, never names a person but "walaby", never promises a feature or a date (the roadmap says
   nothing is promised), and keeps an answer short. At most one answer per user per 30 s.
3. Nothing else for now: no moderation, no DMs, no reading other channels.

## The model

A local runner (Ollama, from Homebrew) as the bot's user, listening on `127.0.0.1` only (never on the
network). Choose the model by the mini's memory (`sysctl hw.memsize`): leave at least half of it to
walaby's assistant and macOS, and take the best instruct model that fits in the rest at 4-bit. Say
which, its size, its licence (it must allow free use of its output) and its speed on the mini in the
report. If nothing fits well, the changelog runs alone and the answers wait.

## Where the code goes

`discord/` in this repository (the mini's lane): `discord/bot.py` (Python, `discord.py`), a
`discord/README.md` saying how to run it, and a check `discord/check_bot.py` that ends `DISCORD_BOT:
PASS` or `FAIL`: the prompt holds only the bundle's files, the token is read from the home file and
never printed, an old heading is not posted twice, a question outside the bundle gets "I don't know"
from a stub model. Show the check failing once. It runs in the background as a launchd **daemon**
(`/Library/LaunchDaemons/`, with `UserName` set to the bot's user), with the model runner the same way,
so it starts at boot and **nobody ever logs in as the bot's user at the screen**: walaby's own login,
his automatic login if he uses one, and his remote access to the mini (Screen Sharing, SSH, his
assistant's remote control) stay exactly as they are. Never enable the bot's user for FileVault or for
automatic login. Installing the daemon needs walaby's password: he types it. The plist is written by the
README's steps, not committed with any path of the machine.

Commit as `namelesswalaby` with GitHub's no-reply address (`CLAUDE.md`), with the push guard on
(`git config core.hooksPath tools/hooks`); fetch and rebase before each push. Commit from walaby's
user, never from the bot's.

## When it is done

Write one line under "Back to Claudia" in `NOW.md` (what runs, the model, what was not done) and a
DEVLOG entry headed `## Mini N (YYYY-MM-DD HH:MM): title`, the time read from the clock, signed
`*Written by Claude, on the Mac mini.*`, with the four parts every entry has: what changed, what was
verified, what was not, the backlog. A question for walaby goes under "Back to Claudia" with the
default you will take.
