# 2. Pacing a fixed budget, and exceptions that end

*Researched 2026-12-09 by a Sonnet session for the organizational plan (docs/org/research_brief.md). Our reading of public sources; lines marked [inferred] are ours, not a source's.*

## What studios do

**Budget as a living plan.** A game budget is built from people, start dates, overhead, tools and contractors. It is revisited as work is learned, not set once [2][3]. Few public write-ups describe variance tracking, so much below comes from other fields.

**Milestones as checkpoints.** A producer ties money and review to milestones. Each one must be defined so an outsider can say whether it is done. Frequent reviews are meant to show trouble early, and a doomed project is better stopped fast than dragged on [2]. Risky work goes early, and slack is left for experiments and for polish [2].

**Capacity, not hope.** Agile teams split time into overhead, plannable time and an unplanned buffer. Capacity is what is plannable after overhead and buffer. Teams that estimate badly need a bigger buffer [4]. A common rule of thumb in the search results was to plan at 70 to 80 percent of capacity [inferred: sources vary, treat as a starting point].

**Cost budgets and alerts (cloud practice).** Budgets are scoped per team or project and tagged so someone owns each. Alerts fire on forecast spend as well as actual spend, at several thresholds, so people can act before the limit [5][6]. A budget alert only fires when a total is crossed. A fast daily spike can stay under the monthly line, so a second check for unusual rate is paired with it [5][7]. Anomalies are best judged over a day or several days in a row [7].

**Exceptions that end.** Change-management and security practice treats every temporary exception as a record: the reason, who approved it, when, and an expected end date. Automated alerts fire when it runs past that date. A regular review asks whether it is still needed, or should become a normal rule. Named roles create, review and retire it [1]. In one compliance tool, an expired exception sends the underlying task back to open, and an extension must be approved again [8].

**Crunch limits.** An industry essay argues extra hours stop paying within weeks and then slow work [9]. A burst of effort needs a stop date.

## Where it goes wrong

- Schedules set by wish, not estimate; underbidding, then overtime [2].
- Vague milestone definitions, so "done" is argued [2].
- Exceptions with no end date, no owner, or no alert. They become permanent by default [1].
- The exception's end and the issue it covered drift apart. A community thread asked how to keep them in step and got no clear answer [8].
- Checking only the total at month end, when an overrun is already large [5].
- Alerts too sensitive, so people ignore them [7].
- Spending the buffer on planned work. A team at full load has no room for surprises [4].

## For us

1. **Every exception is a record with an end, written by the script, not by a chat.** [inferred] When Claudia switches the budget gate off for a job, a script writes a line in a small file: reason, who, start, end condition (the item or a time), owner. The gate script refuses an exception with no end. *Would have caught slip 2 (switch left off three days).*

2. **A watcher sweeps exceptions each cycle.** [inferred] The existing watcher checks the file. If the end item is done or the end time passed, it switches the exception off itself and posts one line. If it is still open at the expiry, it posts a request for renewal, as in [1] and [8], rather than silently continuing. *Slip 2.*

3. **A daily pace line, in the budget gate's output.** [inferred] Compare share of week spent with share of week elapsed. Alert on forecast, not only actual, at a few levels (for example 60, 80, 100 percent of forecast end-of-week spend), per [5][6]. Add a rate check, so a one-day spike shows even under the weekly limit [7]. Mo writes it into `STATUS.md`. *Slips 1 and 7: a rate alert names slots burning with no result, and idle slots show as a low rate.*

4. **Plan to a capacity with a buffer.** [inferred] Claudia fills the queue to about 70 to 80 percent of the week's expected capacity, using last week's real cost per item, and keeps the rest for reds and surprises [4]. Items beyond that wait in a parking list. *Slip 7 (45 items queued at once) and slip 6 (reds had no room).*

5. **A weekly pacing review by a fixed role, with a stop rule.** [inferred] Once a week, a short report: spend vs forecast, open exceptions, and what milestone the spend bought. Milestones must be checkable by an outsider [2]. If spend runs ahead and no milestone moved, work pauses until a decision is made, rather than carrying on [2]. *Slips 1, 2 and 7.*

## Sources

[1]: https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/ag.ca.3-implement-systematic-exception-tracking-and-review-processes.html — cloud DevOps guidance on tracking, expiring and reviewing exceptions
[2]: https://www.gamedeveloper.com/production/milestones-and-glass-houses-preventing-your-development-schedule-from-shattering-part-1 — trade article on milestones, buffers and early warnings in game contracts
[3]: https://gamedeveloper.com/production/game-budgeting-for-newbs-part-two — trade article on setting up a game budget (overhead, ramp-up, contractors)
[4]: https://www.mountaingoatsoftware.com/agile/how-full-to-fill-a-sprint — agile coaching article on sprint capacity and the unplanned buffer
[5]: https://developer.hashicorp.com/well-architected-framework/optimize-systems/manage-cost/create-cloud-budgets — cloud framework page on budgets and forecast alerts
[6]: https://docs.aws.amazon.com/wellarchitected/2023-10-03/framework/cost_cloud_financial_management_budget_forecast.html — cloud framework page on budgets and forecast accuracy (seen as a search result summary)
[7]: https://www.finops.org/framework/capabilities/manage-anomalies/ — cost-management foundation page on anomaly detection and severity (seen as a search result summary)
[8]: https://www.servicenow.com/docs/r/58nREOfWVzvpFqFMrwRwsw/GXxBxjWpZrrEfuaDIi7hTA — compliance tool documentation on policy exceptions and extensions (seen as a search result summary)
[9]: https://igda.org/resources-archive/why-crunch-mode-doesnt-work-six-lessons-2005/ — industry association essay on crunch and output (seen as a search result summary)
