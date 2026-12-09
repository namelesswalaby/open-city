# 3. Using what is already known

*Researched 2026-12-09 by a Sonnet session for the organizational plan (docs/org/research_brief.md). Our reading of public sources; lines marked [inferred] are ours, not a source's.*

## What studios do

**Postmortems.** Game magazines publish them in a fixed shape: five things that went right, five that went wrong [1]. Researchers have mined hundreds of them for common pitfalls [2].

**Incident reviews in operations.** These are stricter. Objective triggers decide when one is written, such as data loss or a long outage. A senior group checks the draft for depth. Reviewers also check that follow-up actions are sensible and get priority. Finished reviews go into a shared collection. Leaders keep it alive with a "review of the month", reading groups that revisit old cases, and role-play of past incidents [3].

**Design docs.** An engineering design doc has a required "alternatives considered" section. Alternatives include an existing system that nearly fits, buying one, or doing nothing. Some templates add a "prior art" line linking sources used. A small group of early readers reviews it, then the wider team. The section also stops settled options being argued again [4][5].

**Checklists.** Aviation and surgery use short checklists at fixed pause points, such as before the first incision. The pause is for review and planning, not for doing work [6]. Good ones are short, name an owner for each item, and are tested under real pressure. Early cockpit lists taught a lesson: people ticked items that were not done, so the list should record the actual value, not a tick [7].

**Lessons programs.** A space agency's policy required managers to review past lessons through the project's life [8]. A later audit found managers did not routinely search the lessons system [9]. The fix people recommend is to make review part of project start, not optional [10].

## Where it goes wrong

- **Writing is not reading.** A lessons store nobody is made to open does nothing. The agency audits above found the policy existed and was not followed [8][9].
- **Hard to find.** The agency's database was hard to search, so managers asked colleagues instead [8].
- **No owner.** Nobody was in charge of the whole effort, and nobody had time set aside [8].
- **Rules lose their context.** A lesson squeezed into a short rule can fail when the situation differs [10].
- **People leave, documents stay.** Lessons survive, judgment walks out [10]. [inferred] For us, every session is a leaver.
- **Same problems recur.** In one sample of 24 game postmortems, scope trouble appeared in 17. The author read this as teams repeating mistakes without knowing others made them [1].
- **Postmortems are selective.** Authors pick their own top items, and silence proves nothing [1].
- **Checklists fail** when too long, interrupted, or without clear owners [7].

## For us

1. **A prior-art line in every item (rule, plus a script).** Before a builder or Ada starts, the item must carry a line: "Known answer checked: <lessons file entry>, or none found, searched for <terms>." Design docs force this with "alternatives considered" [4]. A script refuses to claim an item whose text lacks the line. Catches slip 3: the lessons file said how, and was skipped.

2. **"Not needed yet" must be justified and revisited (rule).** [inferred] Any lesson marked deferred needs a written trigger ("needed when frame time exceeds X") and a date. Mo lists deferred lessons whose trigger has been met by measurements already in the repository. Catches slip 3 directly: the measurement showed lag, and that was the trigger.

3. **A measure-last pause point (checklist).** Borrowing the pause idea [6]: before any item that begins "measure", "profile" or "investigate", the session stops and runs a three-line check. Is there a lessons entry on this symptom? Is there a prior item? Is the cheapest known fix cheaper than the measurement? Catches slip 3.

4. **An index a script can search (script).** The agency's database failed on search [8]. [inferred] A short keyword index of `docs/lessons/` (symptom, then entry) lets a script match item text and print the hits into the session's brief. Sessions have no memory, so the brief must carry the answer, not a pointer to be remembered.

5. **A weekly review of deferrals and red checks (rhythm).** Like the reading groups and review-of-the-month in operations [3], one Mo pass lists lessons marked deferred, and old failing checks, with their age. Catches slip 3 and slip 6 (tests red for weeks).

## Sources

[1]: https://www.gamedeveloper.com/audio/dissecting-the-postmortem-lessons-learned-from-two-years-of-game-development-self-reportage — trade article analysing 24 magazine-format game postmortems and their limits
[2]: https://www.microsoft.com/en-us/research/?p=238008 — research abstract: analysis of 155 game postmortems for best practices and pitfalls
[3]: https://sre.google/sre-book/postmortem-culture/ — operations handbook chapter on blameless postmortem triggers, review, and shared collections
[4]: https://www.industrialempathy.com/posts/design-doc-a-design-doc/ — essay on what a software design doc contains, alternatives, and review
[5]: https://publish.obsidian.md/davidgasquez/Design+Docs — personal notes collecting design doc templates, including prior art and alternatives sections
[6]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3160593 — medical paper on the surgical safety checklist and its aviation roots, with pause points
[7]: https://psnet.ahrq.gov/perspective/what-makes-good-checklist — patient-safety article on checklist design, testing, and failure causes
[8]: https://www.govinfo.gov/content/pkg/GAOREPORTS-GAO-02-195/html/GAOREPORTS-GAO-02-195.htm — government audit of a space agency's sharing of lessons learned
[9]: https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf — inspector general report (seen in search summary only) on project managers not searching the lessons system
[10]: https://www.pmi.org/learning/library/organizational-amnesia-repeating-avoid-mistakes-2886 — project management article on organizational amnesia (page blocked; read through search summaries only)
