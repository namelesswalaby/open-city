# Red check diagnosis: `talk`

*Diagnosed by Gemini on Sherry (Mac, headless Godot 4.7.2; Metal machine, no renderer drawn in headless).*

## The question

Why does `talk` (`--host --talk --talk-alone`) return an empty line id (`""`) on one or more of the eight asks in the `again` check (and sometimes fail `"the key again shuts the box"`), and is the fault in the game or in the check?

## Still red?

**Flaky** (machine-load / frame-rate dependent). Measured at commit `cc05aa930` on this Mac:

1. **Idle Mac, default framerate (PASS in 42 s):**
   Command:
   ```
   godot --headless --path . -- --host --talk --talk-alone
   ```
   Output lines:
   ```
   TALK ok: the same person asked 8 times: 8 different lines, never one again while another was left (item 298; 0 times all said) (clear_1, job_retired_1, edge_near_3, exp_lunch_1, plain_6, warm_2, warm_3, edge_near_2)
   TALK ok: the key again shuts the box (true); walking 7 m off shuts it (open before true, after false)
   TALK: PASS
   ```
   Exit code: `0`.

2. **Simulated busy machine at 15 fps (`--max-fps 15`, FAIL in 56 s — reproduces Windows 475 & Windows 505):**
   Command:
   ```
   godot --headless --max-fps 15 --path . -- --host --talk --talk-alone
   ```
   Output lines:
   ```
   TALK FAIL: the same person asked 8 times: 5 different lines, never one again while another was left (item 298; 0 times all said) (clear_1, , plain_3, , plain_5, , warm_1, )
   TALK FAIL: the key again shuts the box (false); walking 7 m off shuts it (open before true, after false)
   TALK: FAIL (2)
   ```
   Exit code: `1`.

## Expected and actual

- **First failing line (actual, at `cc05aa930` with `--max-fps 15`):**
  ```
  TALK FAIL: the same person asked 8 times: 5 different lines, never one again while another was left (item 298; 0 times all said) (clear_1, , plain_3, , plain_5, , warm_1, )
  ```
  **Expected:**
  ```
  TALK ok: the same person asked 8 times: 8 different lines, never one again while another was left (item 298; 0 times all said) (<8 non-empty line ids>)
  ```
- **Second failing line (actual, at `cc05aa930` with `--max-fps 15`):**
  ```
  TALK FAIL: the key again shuts the box (false); walking 7 m off shuts it (open before true, after false)
  ```
  **Expected:**
  ```
  TALK ok: the key again shuts the box (true); walking 7 m off shuts it (open before true, after false)
  ```

## Where it broke

- **Last recorded sweep pass in `STATUS.md`:** `f71bbfcfe` (Windows 477, 2026-12-18 12:52; `talk` is absent from both the red and flaky lists in `STATUS.md`).
- **Observed PC failures in `DEVLOG.md`:** `67b91cb0c` (Windows 475, 2026-12-18 12:00 — failed on the exact same two verdicts when four checks shared the PC; passed twice alone at `be2e8e9ad` Windows 470 and `67b91cb0c` Windows 475) and `5959f9618` (Windows 505, 2026-12-18 16:19 — failed with `(clear_1, , warm_2 ...)`, and still failed with `perimeter.json` and `talk.gd` reverted).
- **Commits between `be2e8e9ad` (Windows 470) and `5959f9618` (Windows 505) touching `tools/talk.gd`, `mods/base/scripts/talk.gd`, `mods/base/talk/`, or `project.godot`:**
  ```
  git log --oneline be2e8e9ad..5959f9618 -- tools/talk.gd mods/base/scripts/talk.gd mods/base/talk/ project.godot
  5959f9618 Windows 505 (2026-12-18 16:19): The few who don't pretend: the perimeter in people's talk, likelier near the edge
  65d16289f Windows 485 (2026-12-18 14:41): "I know you": a grudge known again is said out loud
  ee5527de4 Windows 484 (2026-12-18 14:37): A bad day can be heard
  36a91e3bf Windows 471 (2026-12-18 11:31): The lines over people's heads in American English
  ```
- **True origin of the latent check bug:** `tools/talk.gd` has only three commits (`6fa74151a`, `7a7a90ca5`, `c280edefa`). The unflushed `Input.parse_input_event()` + `physics_frame` pattern in `_ask()` and `_close()` has been in `tools/talk.gd` since `6fa74151a` (Iteration 366, 2026-12-07), and empty line ids in `again` have been checked since `c280edefa` (Iteration 524, 2026-12-09). None of the Windows 471–505 talk data or script changes caused it; every line in `mods/base/talk/{talk,perimeter,city_life,oxgate_and_commuters,regional_talk}.json` and `mods/living_street/talk/after_work.json` has a non-empty `"id"`.

## The smallest way to see it

```
godot --headless --max-fps 15 --path . -- --host --talk --talk-alone
```

Takes ~56 s on this Mac and deterministically reproduces both the empty line ids `(clear_1, , plain_3, , plain_5, , warm_1, )` and `the key again shuts the box (false)`.

## The cause

**Shown.** **The check (`tools/talk.gd`) is wrong, not the game.**

1. In `tools/talk.gd:221-252`, `_ask()` and `_close()` inject synthetic `T` key presses via `Input.parse_input_event(down)` and `Input.parse_input_event(up)` **without calling `Input.flush_buffered_events()`**, and then await only `get_tree().physics_frame`:
   - `tools/talk.gd:228-235` (`_ask`)
   - `tools/talk.gd:246-252` (`_close`: awaits two `physics_frame` ticks, then immediately returns `talk.open.is_empty()`).
2. In Godot 4, `Input.use_accumulated_input` is enabled by default, so `Input.parse_input_event()` buffers events until the idle (`process_frame`) input flush — **not** on `physics_frame`.
3. `project.godot:36` sets `common/max_physics_steps_per_frame=4` (at 60 Hz physics). Whenever the machine is busy enough that an idle frame drops below ~30 fps (e.g., 4 checks sharing the PC in Windows 475/505, or `--max-fps 15`), Godot runs 2–4 `physics_frame` ticks inside a single idle frame before flushing buffered input.
4. Trace of both failures under that condition:
   - **`closes` failure (`tools/talk.gd:156`):** `_close()` queues `[close_down, close_up]`, awaits two `physics_frame`s inside the same idle frame before input is flushed, and checks `talk.open.is_empty()` while `mods/base/scripts/talk.gd:471` (`_unhandled_input`) has not received the key yet -> returns `false` (`the key again shuts the box (false)`).
   - **Empty line id in `again` (`tools/talk.gd:111-117`):**
     - Ask `i = 0` succeeds (`clear_1`; `talk.open` is now non-empty).
     - `await _close()` queues `[close_down, close_up]` and returns after two `physics_frame`s **before** that event is flushed.
     - Ask `i = 1` calls `_ask()`, whose line 222 directly runs `talk._close()` (`talk.open = {}`) while `close_down` is **still buffered**, then queues `[ask_down, ask_up]` behind it (`tools/talk.gd:228-231`).
     - On the next idle-frame flush, Godot delivers both `T` presses back-to-back to `mods/base/scripts/talk.gd:471-489` (`_unhandled_input` -> `press()`):
       1. `close_down` arrives while `talk.open.is_empty()` is `true` -> sends `talk_to.rpc_id(1, ...)` -> on the host (`call_local`), `said()` sets `talk.open` synchronously.
       2. `ask_down` arrives immediately afterward in the same flush while `talk.open.is_empty()` is `false` -> `talk.press()` line 479 (`if not open.is_empty(): _close(); return`) **immediately closes the box again** (`talk.open = {}`).
     - `_ask()`'s loop (`tools/talk.gd:233-236`) sees `talk.open.is_empty() == true` for the entire 2.0 s timeout and returns `{}`. Line 114 records `str({}.get("line", ""))` -> `""`.
     - The following `await _close()` sees `talk.open.is_empty() == true` at line 241 and exits without queuing a key, resetting the queue so ask `i = 2` succeeds (`plain_3`), `i = 3` cancels (`""`), `i = 4` succeeds (`plain_5`), `i = 5` cancels (`""`), `i = 6` succeeds (`warm_1`), and `i = 7` cancels (`""`).
5. Other checks in `tools/` already flush after `parse_input_event` for this exact reason: `tools/alive.gd:105-106`, `tools/control_feel.gd:102-103`, `tools/minimap.gd:165-166`, `tools/pad_feel.gd:344-345`, and `tools/roam.gd:107-108`.
6. The game itself does not drop line ids: `mods/base/scripts/talk.gd:332` always copies `chosen.get("id", "")` from lines that all carry non-empty ids, and a real player cannot call `talk._close()` directly behind an unflushed key event.

## A fix

Flush buffered input events right after each `Input.parse_input_event()` in `tools/talk.gd`'s `_ask()` and `_close()`, matching `tools/alive.gd`, `tools/control_feel.gd`, `tools/minimap.gd`, `tools/pad_feel.gd`, and `tools/roam.gd`. This keeps every assertion and `--talk-break=*` fault completely intact without loosening the check.

```diff
--- a/tools/talk.gd
+++ b/tools/talk.gd
@@ -226,9 +226,11 @@ func _ask() -> Dictionary:
 	var down: InputEvent = e.duplicate()
 	down.pressed = true
 	Input.parse_input_event(down)
+	Input.flush_buffered_events()
 	var up: InputEvent = e.duplicate()
 	up.pressed = false
 	Input.parse_input_event(up)
+	Input.flush_buffered_events()
 	var waited := 0.0
 	while waited < 2.0 and talk.open.is_empty():
 		await get_tree().physics_frame
@@ -244,9 +246,11 @@ func _close() -> bool:
 	var down: InputEvent = e.duplicate()
 	down.pressed = true
 	Input.parse_input_event(down)
+	Input.flush_buffered_events()
 	var up: InputEvent = e.duplicate()
 	up.pressed = false
 	Input.parse_input_event(up)
+	Input.flush_buffered_events()
 	await get_tree().physics_frame
 	await get_tree().physics_frame
 	return talk.open.is_empty()
```

## What you did not check

- Did not apply or run the proposed diff against `tools/talk.gd` (with `--max-fps 15`, at default fps, or with `--talk-break=off`), per `DIAGNOSE.md` rule 1 (no edits outside `staging/gemini/`).
- Did not run the two-process multiplayer guest half (`--host --talk` + `--join=127.0.0.1 --talk`).
- Did not test on the Windows PC under multi-check load; verified on the Mac (headless) with `--max-fps 15` to force multiple physics steps per idle frame.
- Did not inspect why the Windows 505 note saw `FAIL (3)` when `perimeter.json` and `talk.gd` were reverted (presumably the same timing failure hitting a third verdict — e.g. `asked` or `stops` — under heavier PC load during that run).
