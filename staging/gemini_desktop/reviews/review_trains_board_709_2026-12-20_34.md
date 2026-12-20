# Review 34: Item 709 — Timer and Label Edge Cases in `tools/trains.gd:_board()` Elapsed-Time Verification

**Rule 6 Notice:** Gemini did not run Godot or `git`; every runtime claim below is `[READ]` from live code/data or `[MODELED]` from arithmetic, with runtime confirmation marked `[UNCHECKED]`.

## The question
**Kind 4 (a `"core": true` check that can fail falsely or pass while broken — Codex continuous handoff, `#709`):** If `tools/trains.gd:_board()` replaces its fixed 1.0 s window (`falls > 0.8 and falls < 1.2`) with independent elapsed ticks (`Time.get_ticks_usec()`), what timer or `Label3D` edge cases can still make `board` flake on a slow machine or pass on a broken board/clock?

## Read
- Commit read from `.git/refs/heads/main`: `97e6e644e` (`[READ .git/refs/heads/main:1]`).
- `tools/trains.gd:31-38, 94-100, 236-253, 372-388` (`[READ]`).
- `core/trains.gd:126-166, 538-601, 678-685, 2055-2060, 2099-2139` (`[READ]`).
- `core/metro_voice.gd:36-47, 164-223` (`[READ]`).
- `tools/lines.gd:80-127` and `mods/base/lines/metro.json:24-27, 51-58` (`[READ]`).
- `tools/sweep.json:334` (`"trains"`, `"core": true`, `"break": ["--trains-break=clock"]`, `[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & player/sweep impact | Certainty |
| --- | --- | --- | --- | --- |
| **R34-1** | **P0** | **`0.25 s` board refresh lag causes a ~25% phase-boundary false FAIL in `later.contains(trains.countdown(then))` (and at integer-second edges in `shown_text != later`)** | `Trains._physics_process` refreshes `(b[0] as Label3D).text` only when `_board_in <= 0.0`, resetting `_board_in = 0.25` (`[READ core/trains.gd:678-684]`), whereas `then := trains.next_at(NAME, STATION, "out")` reads `now()` live (`[READ tools/trains.gd:248]`, `[READ core/trains.gd:153-161, 549]`), and `countdown()` applies `ceili(seconds)` (`[READ core/trains.gd:2120-2126]`). Whenever `next_at` crosses an integer second inside the up-to-`0.25 s` (plus one stalled frame) gap since the last `_board_text()` tick — e.g., last board tick at `6.08 s` (`"0:07"`) and wakeup at `then = 5.96 s` (`"0:06"`) — `later` still holds `"0:07"` while `trains.countdown(then)` demands `"0:06"`, failing `board` on a working build (`[MODELED: 0.25 s / 1.00 s = 25% boundary window]`). Further, if `first = 6.98 s` right after a `6.99 s` tick (`"0:07"`) and the 4th tick lands at `6.001 s` (`"0:07"`) just before `_wait(1.0)` finishes at `5.98 s`, `shown_text` and `later` both have `"0:07"` (`[MODELED]`). | **shown** |
| **R34-2** | **P0** | **Pre-wait floor `next_at > 4.0` allows dwell clamping (`then == 0.0`) or headway wraparound (`falls < 0`) when a stall stretches `_wait(1.0)` past `first`** | `_board()` only waits for `trains.next_at(NAME, STATION, "out") > 4.0` (`[READ tools/trains.gd:244]`). On `tool_line`, `headway = 40.0 s` and `dwell = 10.0 s` (`[READ tools/lines.gd:124]`, `[READ mods/base/lines/metro.json:24, 26]`). If `first = 4.10 s` and parallel load or shader compilation stalls `_wait(1.0)` to `dt = 4.40 s`, the train enters the `10.0 s` station dwell (`tm >= ts and tm < ts + dur`), clamping `next_at` to `0.0` (`[READ core/trains.gd:554-555]`) so `falls = 4.10 - 0.0 = 4.10` under-reads `dt = 4.40` by `0.30 s` (and past `first + 10.0 s` wraps modulo `c["period"]` to `~30 s`, making `falls < 0`, `[MODELED]`). Waiting for `next_at > 12.0` gives a `12 s` stall margin inside every `40 s` headway (`[MODELED]`). | **shown** |
| **R34-3** | **P1** | **Whole-string `later.contains(...)` and `.left(2)` on `"back"` both false-FAIL at `"0:01" -> "now"` / `"1:00" -> "0:59"` transitions and false-PASS when `<  ` row is broken** | `_board_text()` writes three lines: `"%s\n>  %s\n<  %s"` (`[READ core/trains.gd:2139]`), and `MetroVoice.board_words()` sets row 0 (`top`) to `"> Train due: stand back"` or `"< Doors open"` (`[READ core/metro_voice.gd:41, 214-222]`). In `tools/trains.gd:251`, `later.contains(trains.countdown(trains.next_at(NAME, STATION, "back")).left(2))` has two defects: (1) **False FAIL:** if `"back"` was at `0.05 s` on the last `0.25 s` board tick (`"<  0:01"`) and reaches `0.0 s` by line 251 (`countdown(0.0) == "now"`, `.left(2) == "no"`, `[READ core/trains.gd:2121-2122]`), `"0:01"` does not contain `"no"`; likewise crossing `60.02 s -> 59.95 s` flips `"1:01".left(2)` (`"1:"`) to `"1:00".left(2)` (`"1:"`), while crossing `59.05 s -> 58.95 s` is `"0:"`, and crossing `60.00 s` (`"1:00"`, `"1:"`) to `59.98 s` (`"1:00"`, `"1:"`) vs `59.00 s` (`"0:59"`, `"0:"`) flips `"1:"` to `"0:"` inside one `0.25 s` tick (`[MODELED]`); (2) **False PASS:** because `.left(2)` of `"0:28"` is `"0:"` and `later.contains("0:")` searches the entire label, row 1 (`">  0:11"`) satisfies `"0:"` even if row 2 (`"<  --"`) is completely missing or stuck on `"--"` (`[MODELED]`). Also, a `MetroVoice` announcement change on row 0 satisfies `shown_text != later` even if rows 1 and 2 never changed (`[READ core/trains.gd:2134-2139]`). | **shown** |
| **R34-4** | **P1** | **`--trains-break=clock` is a constant `+1.0 s` offset that cancels out in `falls = first - then`, leaving `board` with no negative control in `sweep.json`** | `--trains-break=clock` sets `break_clock = 1.0` at startup (`[READ core/trains.gd:127-128]`), so `now()` returns `local_s() + resume_off + 1.0` on both reads (`[READ core/trains.gd:158-161]`). Because `(t0 + 1.0) - (t1 + 1.0)` cancels `break_clock`, `falls` equals `dt` and `board` still prints `CHECK ok` under `--trains-break=clock` (only guest `speed`/`stopping` catch the host-vs-guest offset, `[READ tools/trains.gd:31-32, 303-323]`). Adding a `--trains-break=board` `[NEW]` fault (skipping `_board_text` updates or freezing `_board_in`, or injecting a `0.5 s` clock jump during `_board`) gives `board` a direct negative control without disturbing `speed`/`stopping`. | **shown** |

## Proposal (smallest diff, preserving existing checks)

In `tools/trains.gd:_board()`, wait for a comfortably positive `"out"` window (`> 12.0 s`), wait past at least `1.25 s` (or await the next `_board_in` refresh so the `Label3D` text is guaranteed fresh after `then`), measure independent monotonic ticks via `Time.get_ticks_usec()`, and parse rows 1 (`>  `) and 2 (`<  `) directly instead of whole-string `.contains()`:

```gdscript
# tools/trains.gd (around lines 236-253)
func _board_row(text: String, prefix: String) -> String: # [NEW]
	for line: String in text.split("\n"):
		if line.begins_with(prefix):
			return line.substr(prefix.length()).strip_edges()
	return ""


func _matches_board_clock(shown_cell: String, now_rem: float, stale_allowance: float) -> bool: # [NEW]
	if shown_cell == trains.countdown(now_rem):
		return true
	# Board text updates every 0.25 s (_board_in in core/trains.gd:680), so the label can
	# legitimately show the ceiling from up to stale_allowance seconds earlier.
	return shown_cell == trains.countdown(now_rem + stale_allowance)


func _board() -> void:
	var b: Array = []
	for x: Array in trains.boards:
		if x[2] == STATION:
			b = x
	if b.is_empty():
		_verdict("board", false, "no board at the station")
		return
	# > 12.0 s (out of 40.0 s headway) prevents a multi-second stall from hitting the 10.0 s station dwell (0.0 clamp).
	await _until(func(): return trains.next_at(NAME, STATION, "out") > 12.0, 60.0)
	var first: float = trains.next_at(NAME, STATION, "out")
	var t0_usec: int = Time.get_ticks_usec() # [NEW]
	var out_before: String = _board_row((b[0] as Label3D).text, ">  ") # [NEW]
	await _wait(1.3) # > 1.0 s + 0.25 s board period so ceili() must advance by >= 1 s even across tick phase
	var dt: float = float(Time.get_ticks_usec() - t0_usec) / 1000000.0 # [NEW]
	var then: float = trains.next_at(NAME, STATION, "out")
	var back_now: float = trains.next_at(NAME, STATION, "back") # [NEW]
	var later: String = (b[0] as Label3D).text
	var out_after: String = _board_row(later, ">  ") # [NEW]
	var back_after: String = _board_row(later, "<  ") # [NEW]
	var falls := first - then
	var step_slop: float = 0.25 + maxf(get_physics_process_delta_time(), 1.0 / 60.0) * 2.0 # [NEW]
	var ok: bool = dt >= 1.0 and dt < 10.0 \
		and absf(falls - dt) < 0.2 \
		and _matches_board_clock(out_after, then, step_slop) \
		and _matches_board_clock(back_after, back_now, step_slop) \
		and out_after != "" and back_after != "" and back_after != "--" \
		and out_before != out_after
	_verdict("board", ok, "the next train out in %.2f s, %.2f s later %.2f s (it fell %.2f s vs %.2f s ticks); the board reads %s" % [
		first, dt, then, falls, dt, later.replace("\n", " | ")])
```

## What I did not check
- Did not run `godot --headless --path . -- --host --trains` on Mac or the Windows PC (`[UNCHECKED]`, Rule 6).
- Did not inspect Codex's uncommitted or unpulled remote branch diff beyond `97e6e644e` (`[UNCHECKED]`); verified directly against `tools/trains.gd` and `core/trains.gd` at `97e6e644e`.
