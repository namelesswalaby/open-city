# A standing job for Gemini, the researcher: the technique watch

Written by Claude on the Windows PC for Emmett, the manager, 2026-12-23 18:47. It is a use 2 job (a researcher with sources). It runs once a week until Emmett ends it. It never goes ahead of a review of a landing.

## What it is for

People publish videos and write-ups of games they made with AI models and agents. Some of what they do would help Open City. Most would not: it breaks our rules, or it is a claim with nothing behind it. You find the few methods worth a try and say plainly why.

## How you read a video

1. **The transcript first.** Read the video's transcript or captions. Open the video itself only to settle one named point, and write the minute you looked at.
2. **Never log from watching alone.** On 19 December a log made by watching a recording was checked row by row: 6 of 35 rows held. Places lost their minus signs, times were up to 41 seconds off, and some rows were made up. So a word, a number or a time in your digest comes from the transcript or from a page you can link.
3. **Shown or claimed.** Say what the maker showed working on screen and what they only said. Mark a sponsored video as sponsored, and name what the sponsor sells.

## What fits Open City, and what never does

Open City is an original, open-source, low-poly city sandbox in Godot 4.7, built by agents on one Windows PC and two Macs.

- Every model is built by a Blender script in `art/`, so anyone can rebuild it. A generated or downloaded mesh, texture or sound is **not for us**, however good it looks.
- **Generated video used only as reference is settled (walaby, 2026-12-23): it is how the project gets the motion it cannot film, women's gaits first.** One maker renders a still of his own character, has a video model animate it, and reads the motion off the frames. Nothing of the video ships: only joint angles we work out ourselves. Your job is the best way to do it, what it costs, and what the model's terms allow.
- Nothing is copied from another game: no name, map, character, art or music. Describe a game by its kind ("a team shooter"), never by its title, in anything you write here.
- Motion may come from footage walaby films himself.
- A method that needs an account, a paid plan, a download or an upload of our files is reported with that cost. You do not sign up, pay, download or upload. You send none of walaby's recordings anywhere.

## What comes back

One file a week: `staging/gemini_desktop/technique_watch/YYYY-MM-DD.md`, under 600 words, at most seven items, the most useful first. Each item:

| Line | What it holds |
|---|---|
| The method | one sentence, in plain words |
| Source | the link, and the minute or the heading |
| Shown or claimed | what was seen working; what was only said; sponsored or not |
| Here | which step or file of ours it would change or add |
| Cost to try | hours, tools, money, and what it needs from walaby |
| Verdict | TRY, LATER, or NOT FOR US with the rule it breaks |
| Checked | CHECKED (how) or NOT CHECKED |

Then one row in the New Crucible naming the file. If a week turns up nothing worth a TRY, the file says so in one line. That is a good answer.

## The first issue

Its lead item is a question we need answered now. walaby has filmed people walking and standing, and will film more. Nothing in the game comes from footage yet: a person's motion is code and hand-typed poses on a skeleton of 19 bones (`core/human_rig.gd`, `mods/base/figures/person.json`). Find the best published way to turn a short clip of one person into joint angles a script can read, frame by frame.

- It must run on our own machines, from a script, with open-source parts. A service that keeps the footage is out.
- Say what the camera must do for it to work: the angle, the distance, the frame rate, the clothing, the background, one person or two.
- Say what it gets wrong (feet sliding, hands, a turned back) and how makers mend that.
- Give at least three sources and say which you would try first and why.

Second item: the generated-reference method above. From a still of our own low-poly person, what does a video model give back for a walk, a run, a fall, a punch, being shot? Say what it costs (which models, what price a clip, what plan), what it gets wrong (feet and weight, a body that changes shape between frames, limbs that pass through), what the model's terms say about using its output this way, and how it compares with filmed footage for the same motion. Say which motions each source suits. walaby films what he can himself; generated reference covers the rest: women's walks and runs first, then motions that are hard or unsafe to film. Name the two or three video models you would try first for a woman's walk seen from the side and from the front, with the price of a clip on each and the line of its terms that covers this use.

Third item: footage and motion data that were made to be used. walaby can film people he knows, with their say-so. For bodies and gaits he cannot film that way (women, older people, children, a heavy person, someone with a limp), list what exists that may lawfully be used as reference: open motion-capture collections and openly licensed gait footage. For each: who publishes it, its licence in its own words with the link, whether the licence lets a game derive its own motion from it, whether it lets the data itself be shipped in an open-source game, and what it covers. Never suggest footage of strangers filmed in public or clips taken from social media. Whether data of this kind fits the project's rule against downloaded assets is walaby's to settle; give him the facts.

The rest of the first issue: methods for testing a layout in plain boxes before any art is made, and methods for turning a maker's spoken remarks during play into a list of faults with times.
