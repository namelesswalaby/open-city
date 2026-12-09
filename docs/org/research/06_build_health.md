# 6. Build health

*Researched 2026-12-09 by a Sonnet session for the organizational plan (docs/org/research_brief.md). Our reading of public sources; lines marked [inferred] are ours, not a source's.*

## What studios do

**A daily build with a smoke test.** The oldest rule is still the clearest. Every day, the whole project is compiled, linked and run through a smoke test. The test is shallow at first and grows with the project. Without it, the daily build is only a compile check [1]. A build counts as good when it compiles, has no showstopper, and passes the smoke test. Each project sets how strict that bar is [1].

**A broken build is the top job.** Whoever broke it stops other work until it is fixed [1]. Big projects add a small build group that keeps the build and the smoke test alive [1].

**Layers by speed.** Runs on every check-in are quick: build, confirm the program starts. Nightly runs are heavy: automated play through test levels, tracking memory and speed [2][3].

**Failure reaches the right people.** One studio's build server mailed failures to the requester and to those likely to fix them, with the log. Nightly results went to nearly everyone as a colour-coded sheet, crashes in red [3]. A large engine's tooling goes further. It finds the suspect changes between the last good run and the first failure. It posts the issue in a chat thread, names the suspects, and lets one claim or decline it. It also sends scheduled lists of unresolved issues [4].

**Triage on a rhythm.** Project manager, QA and developers meet regularly. Severity says how much a bug hurts the game now; crashes and progress blockers rank highest. Priority orders bugs of equal severity [5]. Blockers are fixed at once. The rest go into planned work with time set aside [5]. [inferred] Severity is QA's call; priority is the producer's.

**Flaky tests get a lifecycle.** One build-tool team reruns a failed test at once. If it still fails, it is tagged flaky and moved to a nightly quarantine run, so coverage stays. Flaky tests are reviewed weekly. When they pass about 1% of the suite, the whole team spends one or two days fixing them [6]. Quarantine is for tests that fail only sometimes. [inferred] A test that fails every time is a broken test, and hiding it hides a real bug.

## Where it goes wrong

- Frequent breaks make the "do not break the build" rule hard to take seriously [1].
- Schedule pressure weakens discipline just when the build matters most [1].
- Reruns hide real problems, and people click rerun hoping for green. Quarantined tests leave sight and pile up until a fix-it day is needed [6].
- Triage fails when duties are unclear, when fix time is underestimated, and when triage data is never analysed to see repeat causes.
- Automated play through a game is hard to build, game-specific, and cannot judge fun. Weigh each new check against the time it saves [3].

## For us

1. **Red means stop (a rule).** A check that is red on the last good build blocks new feature items, in the same way the build-breaker stops other work [1]. The sweep's fix item jumps ahead of every feature item in its lane, and the watcher does not claim a feature while a red fix is queued. Would have caught slip 6: eight reds sat behind new features, and the sweep queued them without making them first.

2. **A named owner and a clock per red check (a rule plus a script).** The sweep names a culprit: the iteration whose commit first turned it red (a bisect, as the large tooling does [4]). It sets a due time, say 24 hours. Past it, the check is escalated to the top of Claudia's list. Slip 6 again: nobody owned `walkabout_rain` or `bus`, so nobody was late.

3. **A daily health line (a rhythm, free script).** One post each morning: the red count, age of the oldest red, queue depth by kind. Nothing to read when green. This is the scheduled unresolved-issues report [4] in our form. It could show idle slots too (slip 1).

4. **Triage once a day, by Claudia, with two levels (a rhythm).** Severity: *blocks play* (crash, cannot start, cannot finish a core loop) versus *rough*. Priority is Claudia's call, never walaby's. Blockers are fixed that day; the rest are ordered by the milestone [5]. Slips 4 and 7: she decides, with a default.

5. **Separate "flaky" from "broken" in the sweep (a script).** On red, rerun once. Passes on rerun: tag flaky, run it nightly, count it, and fix at a threshold [6]. Fails twice: broken, rule 1 applies. [inferred] Without it, noise would make rule 1 hard to take seriously [1].

## Sources

[1]: https://stevemcconnell.com/articles/daily-build-and-smoke-test/ — a 1996 article on daily builds, smoke tests and broken-build rules
[2]: https://www.gamedeveloper.com/programming/opinion-how-to-improve-build-stability — a programmer's opinion on build stability: continuous builds, review, and tests
[3]: https://gamedeveloper.com/programming/automated-build-and-test-systems-for-games — an account of an in-house automated build and test system for games
[4]: https://dev.epicgames.com/documentation/unreal-engine/horde-build-health-for-unreal-engine — a game engine's build-health tooling documentation: issue ownership, culprit finding, reports
[5]: https://hacknplan.com/the-bug-triage-process/ — a project-tool vendor's guide to bug triage, severity and priority
[6]: https://blog.gradle.org/how-we-handle-flaky-tests-in-gradle — a build-tool team's flaky-test retry, quarantine and fix-it-day process
