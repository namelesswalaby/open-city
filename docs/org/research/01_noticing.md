# 1. Noticing: who sees idle work and slipping dates

*Researched 2026-12-09 by a Sonnet session for the organizational plan (docs/org/research_brief.md). Our reading of public sources; lines marked [inferred] are ours, not a source's.*

## What studios do

In a game studio the producer owns noticing. Other people may help (a scrum master, a lead, a schedule owner for each area), but the producer is the one asked "why is this late?"

A day-in-the-life account of a producer shows a rhythm, not a dashboard [1]. In the morning: triage mail, answer only the urgent. Then a short daily stand-up to see where each person stands and to remind people of dates. Then walking the floor and speaking to each direct report, or at least the key people. Through the day: play the team's build, log bugs, chase missing files, follow up with whoever can clear a block. At the end: read the day's notes to confirm nothing was dropped, and plan tomorrow. Finding a block is half the job; chasing someone to clear it is the other half.

Producers interviewed on scheduling give a slower rhythm on top [2]:

- Teams on scrum keep their task data current, because the burndown chart is only as good as that data. Without fresh entries it shows nothing.
- Leads review a dependency board several times a week. Untracked dependencies were named as the cause of idle time and people "always waiting."
- Each area gets one named schedule owner. One producer held schedule reviews every two months to make up for less direct contact once people owned their own tasks.
- Every project slips. The advice is to cut scope early to protect the polish period.

None of the producers described a formal daily schedule check. The daily part is conversation and play; the written schedule is reviewed on a slower beat.

Small teams compress the same loop. One tiny team used one-week sprints with an hour-long review at week's end: what is finished, what is next [7].

Outside games, ticket tools flag work with no update for N days, skip anything marked long-running, and notify an owner [6]. A human still confirms before closing.

## Where it goes wrong

- **Stand-up as status reading.** People recite ticket numbers and "no blockers"; nothing is inspected [4]. Stand-ups meant to surface blockers, not solve them, still fail when blockers are raised and nobody owns the removal. Work stalls for days while nobody offers help [4].
- **Slow reaction.** Developers complain that a producer slow to act on a technical blocker, or slow to escalate it, turns a small issue into a slip [3].
- **Too much ceremony.** Many meetings and instant-reply messages cost the makers their focus [3]. Noticing must be cheap.
- **Stale data.** A chart or board nobody updates gives false comfort [2].
- **Vague answers.** A producer who accepts a hand-wave about a technical issue cannot judge whether it is a real block [5].
- **Alert fatigue.** Stale-ticket bots flag things still valid [6]; flags like that get ignored. [inferred]

## For us

The studio's noticer is a person with a morning routine. We have no person and no memory between sessions, so the routine must be a script that writes down what it saw, plus one session role that reads it. [inferred, all below]

1. **An idle-slot check in `tools/manage.py`, every watcher cycle.** For each slot, record "last item finished" and "queue items it could take." If a slot has been idle over two hours while an eligible item exists, write a line at the top of `STATUS.md` and post it as `[ask!]` to Claudia. It exempts slots paused on purpose, as ticket tools exempt long-running work. Catches slip 1 (PC slot 2 idle 7 hours; Mac slots 3 to 6 a day).
2. **A daily rounds list, run by a script and read by a session.** The producer's morning routine as a fixed checklist the script fills in with facts: idle slots, switches left off longer than their stated end, red checks and their age, queue length against the milestone. Claudia's first act each session is to read it and answer each line with "acted" or "not an issue because". Catches slips 1, 2 and 6.
3. **An age on every red check and every exception.** Stale-ticket rules key on days since last update. Do the same: a red sweep result older than three days, or an "off until done" switch whose job has left "In hand", is escalated by the script itself. Catches slip 2 (switch off 3 days) and slip 6 (checks red for weeks).
4. **One named owner per area, in a file.** Studios give each area a schedule owner [2]. Name a role for build health, queue length and the budget switch; the status script says whose line is stale. Catches slips 1 and 6.
5. **A queue-size ceiling in `tools/queue_lint.py`.** Warn above a set number of unstarted items per slot. Catches slip 7 (45 items at once).

Keep each alert rare. A flag ignored daily should be tightened or removed.

## Sources

[1]: https://www.gamedeveloper.com/production/a-day-in-the-life-producer — a trade-site article on a game producer's working day
[2]: https://www.gamedeveloper.com/business/q-a-producers-of-the-roundtable-practical-scheduling-for-games — a trade-site roundtable of producers on scheduling and tracking
[3]: https://www.productionalchemist.com/p/top-7-complaints-about-game-producers — a newsletter on common developer complaints about producers
[4]: https://www.scrum.org/resources/blog/daily-scrum-anti-patterns-20-ways-improve — a scrum training body's list of daily stand-up anti-patterns
[5]: https://www.gamedeveloper.com/production/10-tips-increasing-the-effectiveness-of-producers — a trade-site list of tips for producers
[6]: https://community.atlassian.com/t5/Marketplace-Apps-Integrations/Automation-when-there-has-been-no-change-on-a-ticket-after/qaq-p/1632151 — a ticket-tool forum thread on flagging work with no recent change (other vendor pages seen in the same search described the same pattern)
[7]: https://www.gamedeveloper.com/business/the-path-to-become-agile-part-vii-postmortem — a small-team postmortem on one-week sprints
