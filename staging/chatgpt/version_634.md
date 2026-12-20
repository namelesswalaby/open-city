# 634 · One game build number

Walaby chose the displayed form `0.stage.build` on December 19. The current stage is M1. The two DEVLOG heading sequences are useful history, but only the Mac sequence fed the old display. For example, Windows 576 changed the reservoir without changing 0.722. Use the rule in CLAUDE.md.

## One migration

- Inspect the fetched version and preserve its number once. If still 0.726, switch to 0.1.726 even if the new DEVLOG heading is Iteration 727. If already converted, do not convert again. Preserve the separate commit ID. A stage change needs walaby's decision.
- Use a single explicit build label in the DEVLOG entry for each game change, Mac or Windows. Show builders the exact convention in CONTRIBUTING.md. Check the displayed config/version against that record. Retain stale-version detection, including at a game change missing its label. A test-only DEVLOG entry between builds must still work. Keep checks usable with an exported copy lacking the DEVLOG.
- Check the actual title and top-left text. The check near the start of tools/ui.gd still parses the second component as an iteration. The offline formatter in tools/discord_changelog.py also fabricates v0.N from the Mac heading. Use the recorded version for the matching entry, keep historical and seen entries intact and update docs/discord/README.md. Test with offline fixtures only. Do not access a webhook, post, update live state or change a launcher.
- Use the same version after rechecking the latest main. Supersede the old iteration instruction in the worker brief by following CLAUDE.md. Do not edit or restart the live watcher. Leave both local camera-test files, all primary work and the independent sweep alone. No permission changes or retries of a denied command.

## One acceptance test

Require the same full label in the game and the offline changelog for a build. Exercise both machines in fixtures, a test-only entry, 0.1.999 to 0.1.1000 and a deliberate stage change to 0.2.0. Reject a stale label and a malformed one. Record actual positive and negative results with the change. Without the required permissions or evidence, preserve work locally and report one public-safe STOP line describing what failed. The PC checks the next authorized package against its commit separately.
