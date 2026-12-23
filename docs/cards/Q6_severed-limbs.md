# Q6: a cut-off limb matches the body it came from (old item 586)

**Who:** Sherry, "Spare on Sherry". **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `core/figure.gd` (`sever`, `_cap_stump`) and `core/human_rig.gd` (`draw`, `detach`, `ragdoll`).
**Must not touch:** robots and any figure with no new skin, what it takes to cut a limb, blood, the trunk opened or blown apart (the piece after this one).

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-17 that a severed limb does not match the person it came from.
- A person has two bodies: the old one of block parts, kept hidden, and the new single skin drawn over it. `sever()` makes the old block part visible and drops that, so the arm on the ground is the old arm (`core/figure.gd`, `core/human_rig.gd`; from the manager's notes, read and not run).
- When a standing person loses anything, `draw()` puts the whole person back to the old block body. As a ragdoll the new skin is kept and the lost bones are shrunk to nothing, so the way to hide a limb exists (`core/human_rig.gd`).
- Iteration 923 changed `core/figure.gd` today: loose pieces now know whose body they came from. Build on it (DEVLOG, Iteration 923).

**Do**
1. Write `tools/limb_match.gd` (`--limbmatch`). Four street people of different outfits and builds, and a player. Cut a forearm, then a shin, standing, then as a ragdoll. L1: the person still shows the new skin. L2: the loose piece is the new skin's own limb, same colours. L3: its length and width are within 10% of the limb before the cut. L4: the lost limb is not drawn on the body.
2. Keep the new skin when only arms or legs are lost, and shrink their bones in every pose. Land this piece.
3. Give the loose piece the limb cut from the new skin's mesh, with the person's own material. Make each cut mesh once for a body design and keep it.
4. Fit the red caps to the new limb's thickness.

**Done when**
- The person, the stump and the piece look like one body, standing and lying. The longest frame when six limbs come off at once is given before and after.
- **Check:** `-- --host --limbmatch` prints `LIMBMATCH: PASS`, after L1 and L2 failed on today's code. `tools/check.sh wounds limp goreswitch goreplaces clothes` still passes.
- **Shown to fail:** `--limbmatch-break=blocks` (the old switch put back) prints `LIMBMATCH: FAIL`.
- **Guest:** the same check read on a guest.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: one person before a cut, then with an arm and a leg off, standing and lying, before and after the change.

**If a choice comes up:** if cutting the skin's mesh does not work, land step 2 alone and say what is in the way of step 3. If an error about a light and a geometry being unpaired appears, stop and report its lines: old item 582's crash had it (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q43, who struck first, if nobody has it.
