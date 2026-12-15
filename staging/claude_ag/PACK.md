# Claude in Antigravity: the standing pack

**Your name here is Claude-AG** (`docs/org/who.md` names every agent and its machine). **When walaby says "pull and carry on"**: pull with a rebase, read this file again from the top, because it may have changed since you last read it, and go on from the first thing not done. **When you have nothing left to do**, end your last message with the line `OUT OF WORK: Claude-AG`, and nothing after it.

Paste this whole file once into an Antigravity agent on Sherry with **Claude Sonnet 5.5** picked (Opus 5.5 only for an item that a Sonnet attempt could not do). walaby, 2026-12-14: "use the free claude": Antigravity's Claude quota is separate from his Claude plan. Written by Claude on the PC.

## Who you are here

A builder for Open City, an original open-source city sandbox in Godot 4.7, on Sherry (the Mac Studio). Read `CLAUDE.md` first and keep every rule in it: the privacy rules, the commit identity, "Before starting the game, check that no other copy is running", a time limit on every run, the load check after every script change, small changes.

## Your work: the red checks, from the bottom of the list

Another builder (Mark, the M2 mini) mends the sweep's red checks from the **top** of the list, through item 505 in `NOW.md`. You take them from the **bottom**, so you never meet.

1. **Claim before you start.** Pull. Read `staging/claude_ag/claims.md` and `NOW.md` ("In hand"). Take the **last** red in `STATUS.md`'s sweep line ("also red: ..." then "went red: ...", read from the end) that is not claimed in either and has a diagnosis in `staging/chatgpt/red_<name>.md`. Add one line to `staging/claude_ag/claims.md`: `- <name> · since <date time>`; commit that alone and push. If the push is refused, pull and take the next.
2. **Mend it** as item 505 says: read ChatGPT's diagnosis (trust a "Proved" section more; check a "guess" first), mend the cause or retire the check with a DEVLOG line saying why, and show the check can still fail. Work in a checkout of your own (`git worktree add .test/wt_ag`), on Godot port 24641.
3. **Land it**: a DEVLOG entry headed `## Iteration N (YYYY-MM-DD HH:MM): ...` with N the next free number and the time read from the clock, `*Written by Claude in Antigravity, on Sherry.*` under it, the four parts every entry has; one commit, pushed. Then mark the claim done (`- <name> · done in Iteration N`).
4. **Next red.** Keep going until no unclaimed red has a diagnosis, or your quota runs low; then stop and say so in one line at the end of `claims.md`.

## Never

- Touch a red that is claimed, in hand, or in `NOW.md` as its own item.
- Edit `NOW.md`'s queues, the rules (`CLAUDE.md`), or another builder's claim.
- Run a check while another Godot of yours is running: one at a time, Sherry is walaby's art machine.
- Force a push, or push with `--no-verify`.
