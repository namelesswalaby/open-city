# The Discord changelog poster

`tools/discord_changelog.py` posts one short line per pushed build to the changelog channel: the
game's version, the title of its DEVLOG entry, and a link to the commit on GitHub. It only sends.
It reads nothing from Discord, never reads `NOW.md`, and every line goes through `tools/privacy.py`'s
scan first (a line that fails is not posted and is named on the screen).

- `python3 tools/discord_changelog.py --dry-run` prints what it would post and keeps no state.
- `python3 tools/discord_changelog.py --selftest` ends with `DISCORD_CHANGELOG: PASS` (`--break` shows it can fail).
- The headings it looks for are `## Iteration N (...)` and `## Windows N (...)`. An entry that records `**Version.** 0.S.B` is shown as `v0.S.B` (the same number from either machine, item 634); an entry from before that keeps `v0.N` (Mac) or `Windows build N`; one with no recorded version (a report or test-only entry) is shown by its heading.
  At most 5 lines go in one message. The headings already seen are kept in `.test/discord_changelog.json`.
  The first run posts only the newest 3, so the channel is not flooded.
- The webhook address is read from `~/.config/opencity/discord_changelog_webhook`, a file outside the
  repository that walaby makes (the address on one line). With no file it says so and posts nothing.
  The address is never printed, logged or committed. Messages carry no mentions.

## Running it on the Mac mini (not installed: Claudia installs it)

A launchd job in the test account, a LaunchAgent at `~/Library/LaunchAgents/opencity.changelog.plist`:

- `ProgramArguments`: a small wrapper that runs `git fetch` and a fast-forward `git pull` in the
  checkout, then `python3 tools/discord_changelog.py`; `WorkingDirectory` is the checkout.
- `StartCalendarInterval`: every 30 minutes. The wrapper exits at once on weekdays from 09:00 to
  16:59 (walaby's hours: `date +%u` is 1 to 5 and `date +%H` is 09 to 16). The state file records
  what was posted, so the first run after the quiet hours catches up on everything pushed meanwhile.
- `StandardOutPath` and `StandardErrorPath` go in the scratchpad (`$TMPDIR`), not in the repository.
- Nothing on the mini answers the public: this job only posts.
