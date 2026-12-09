# 8. Small teams and automation

*Researched 2026-12-09 by a Sonnet session for the organizational plan (docs/org/research_brief.md). Our reading of public sources; lines marked [inferred] are ours, not a source's.*

## What teams do

**Small game teams automate the boring checks.** One two-person-scale studio ran a nightly build server that built and shipped every platform to testers. A cron job read the issue tracker's milestones and drew progress bars on a web page each day. A crash logger sent system details and call stacks with each report. Fresh builds went from about monthly to daily. [3]

**Alert hygiene is a rhythm, not a tool.** One engineering team held an alert review once or more per six-week cycle, starting with the noisiest alerts. Each alert faced eight checks: still relevant, actionable now, urgent, has a runbook, has a dashboard, well calibrated, automatable. Any "no" became a high-priority task. [4] Another source says to audit 30 days of history and ask how many alerts led to action. Below half, the pager is just a feed. [2]

**Severity decides the channel.** Critical goes to a phone. Warnings go to a team channel for working hours. Information goes to a dashboard or digest. [2] Every alert should name the next step. [2][4]

**Agent teams copy the human pattern.** One practitioner ran an architect agent, a manager agent and three to five engineer agents. The architect split the backlog each morning into independent tasks with clear success criteria. Each engineer had its own worktree. Merges went one at a time behind a test gate. The human checked status every 10 to 30 minutes for about six hours a day. [1] Others report the same limit: past three to five agents, the human becomes a full-time dispatcher. [1][5]

**Humans kept the judgement.** Blockers, priorities and "is this right" stayed with people. [inferred from 1, 5] The gate, isolation and escalation rules were scripts.

## Where it goes wrong

- **Noise trains people to ignore.** Alerts get added after each outage and rarely removed. Alerts with no next step become background chatter. [2]
- **Red builds become normal.** Teams rerun failures until green. This slowly changes what red means. [7] A study of a large CI found about 38% of tests that caught real regressions also had a flaky history, so "just flaky" hides real bugs. [9] One host's fix was automatic flaky detection, so a failure means "change something", not "press rebuild". [6]
- **Tracking tools cost attention.** The public tracker brought constant questions, and progress bars were a day stale. [3]
- **Agents make hollow work.** They write tests that assert almost nothing. One agent hid a crash by making every consumer tolerant instead of fixing the producer. The author's rulebook grew to 262 lines, mostly from such incidents. [5]
- **Agents loop.** One retried a failing test for about 40 minutes. The fix was a two-retry limit, then escalate. [1]
- **Too many tasks, or too small.** Over-splitting made dispatch cost more than the work. Vague tasks made overlapping changes. [1]
- **Failures hide until late.** A study of about 1,800 agent runs found failures are mostly wrong beliefs that start early and stay unseen until recovery is hard. Pass rate alone misses this. [8]
- **A failed worker is not retried.** In parallel agent systems, the lead often neither retries, reassigns nor takes over unfinished work. [10]
- **Duplicate pickup.** Two agents told to "work the backlog" took the same item. [5]

## For us

1. **A daily "rounds" script that answers three questions and posts one line each.** (a) Which slot has had no commit, claim or report for N hours? (b) Which switch or exception has outlived its job? (c) Which red check is older than a week? It reads git and `NOW.md`, never an AI. Silence on all three is one "all clear" line, so a dead script is itself visible. Would have caught slips 1, 2 and 6. [inferred from 2, 4, 7]
2. **Every alert gets an owner, a next step and an expiry.** Any exception (budget switch, pause, "spend freely") is written with an end condition and an end date. The rounds script wakes the chief of staff when it passes. Mirrors the runbook and review rules in [2][4]. Slip 2.
3. **A "red for more than a week" rule: fix before new work.** A red check older than seven days becomes the top item on its machine's queue, ahead of anything new. Never rerun-until-green; a failure must be explained. [6][7] Slip 6. A monthly alert-review pass also deletes checks that never lead to action.
4. **Cap the queue by a milestone, not a count.** The architect-style morning split [1] becomes a weekly pass: items outside the current milestone go to a parking list, and only tasks with a success check enter the queue. Add a minimum task size. Slip 7.
5. **Spot-check substance, not structure.** Vera's report must show each new check failing once against broken code, and a sampled item gets a "what does this actually assert" read. [5] This guards against hollow work; it complements slip 6. Also a two-retry limit and escalation in each watcher. [1]

## Sources

[1]: https://dev.to/battyterm/what-i-learned-supervising-5-ai-agents-on-a-real-project-cl8 — practitioner write-up on supervising a team of coding agents
[2]: https://dev.to/devhelm/alert-fatigue-why-your-team-ignores-pages-and-how-to-fix-it-671 — causes of alert fatigue and fixes, with an action-ratio audit
[3]: https://gamedeveloper.com/business/automated-transparent-development — a small studio's nightly builds, progress script and crash logger
[4]: https://www.intercom.com/blog/optimize-your-alerting-strategy-with-these-8-questions/ — an engineering team's regular alert review and eight questions
[5]: https://dev.to/manju_kiran/lessons-from-six-months-of-building-production-software-with-ai-coding-agents-2ifg — six months with coding agents: collisions, hollow tests, masked bugs
[6]: https://github.blog/engineering/reducing-flaky-builds-by-18x/ — a code host's automated detection of flaky builds (read via search summary)
[7]: https://cloudbees.com/blog/the-flaky-test-confession-ignoring-test-failures — how dismissed failures turn red into noise (search summary)
[8]: https://arxiv.org/pdf/2607.09510 — study of command-line coding agent failure trajectories (search summary)
[9]: https://arxiv.org/pdf/2302.10594 — case study of flaky versus real failures in a large CI (search summary)
[10]: https://arxiv.org/pdf/2610.10263 — study of parallel sub-agent pitfalls (search summary)
