# Review 36: Item 711 — Host Readiness Signal and Pipe-Lifecycle Edge Cases in `worldkeeps`

**Rule 6 Notice:** Gemini did not run Godot or `git`; every runtime claim below is `[READ]` from live code/data or `[MODELED]` from process-pipe semantics, with runtime confirmation marked `[UNCHECKED]`.

## The question
**Kind 4 (a `"core": true` check failing on startup race — Codex continuous handoff, `#711`):** What breaks if `tools/world_keeps.py` replaces `time.sleep(8)` with a host readiness check ("wait for the host's ready line or poll its port", `NOW.md:206`), and what is the smallest race-free readiness handshake?

## Read
- Commit read from `.git/refs/heads/main`: `97e6e644e` (`[READ .git/refs/heads/main:1]`).
- `NOW.md:206` (`#711` specification, `[READ]`).
- `tools/world_keeps.py:21-73` and `tools/world_keeps.gd:33-46, 164-221, 282-310` (`[READ]`).
- `core/main.gd:172, 184, 423-425, 473-483, 1826, 2095-2130, 2197-2210` (`[READ]`).
- `core/net.gd:49-76, 87-90` (`[READ]`).
- `tools/storm.py:43-56` and `tools/sweep.py:254-260` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & sweep impact | Certainty |
| --- | --- | --- | --- | --- |
| **R36-1** | **P0** | **No host listening line exists today (`MAP base:region` prints BEFORE `city.setup()`, `Net.host()`, and `city.refresh()`), and UDP port polling cannot verify ENet readiness** | `core/main.gd:172` prints `MAP base:region` **before** `city.setup(self, map)` (`[READ core/main.gd:184]`), **before** `_host()` calls `Net.host(_port())` (`[READ core/main.gd:479, 2096]`), and **before** `city.refresh()` (`[READ core/main.gd:2106]`). `Net.host()` binds an `ENetMultiplayerPeer` UDP socket (`[READ core/net.gd:50-55]`) and prints nothing. Thus: (1) launching the guest on `MAP base:region` still races cold `city.setup()` + `city.refresh()` before the UDP socket is bound or polled; and (2) `NOW.md:206`'s alternative ("or poll its port") fails on UDP because local `SOCK_DGRAM` `connect()` succeeds even when no process has bound the port, while sending raw probe bytes injects non-ENet UDP packets into the server socket (`[MODELED]`). An explicit marker printed in `tools/world_keeps.gd` **after** `while not main.in_game or main.local_player() == null: await get_tree().physics_frame` (`[READ tools/world_keeps.gd:37-38]`) guarantees `Net.host(_port()) == OK`, `city.refresh()` finished, and physics frame 1 is actively polling ENet. | **shown** |
| **R36-2** | **P0** | **A guest whose join fails hits `_fail("Could not connect.")`, swaps to `OfflineMultiplayerPeer` (`is_server() == true`) with `in_game == false`, and hangs silently for 240 s** | When a `--join=127.0.0.1 --worldkeeps` guest fails to connect (host not listening yet or handshake timeout), `multiplayer.connection_failed` (`[READ core/main.gd:424]`) or `Net.join() != OK` (`[READ core/main.gd:2124-2125]`) calls `_fail("Could not connect.")` (`[READ core/main.gd:2197-2200]`), which sets `multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()` and updates `status.text` without printing anything or quitting. `in_game` remains `false`, so `tools/world_keeps.gd:37-38` spins on `await get_tree().physics_frame` until `guest.communicate(timeout=240)` kills it (`[READ tools/world_keeps.py:64-67]`), while the host gives up after 90 s (`"no word in 90 s"`, `[READ tools/world_keeps.gd:216-219]`). Guarding `tools/world_keeps.gd:37` for `--join=` copies against `OfflineMultiplayerPeer` and a 45 s join timeout fails fast with an explicit diagnostic line (`[MODELED]`). | **shown** |
| **R36-3** | **P1** | **Reading `host.stdout.readline()` directly in `tools/world_keeps.py` before `host.communicate()` both drops consumed lines from `outs["host:"]` and can block without a timeout** | In `tools/world_keeps.py:64`, `outs["host:"] = p.communicate(timeout=240)[0]` reads only what remains unread in `host.stdout`. Any lines consumed earlier while polling for readiness (`MAP`, early `ERROR`, `SCRIPT ERROR`, or `K0` failures) vanish from `outs["host:"]`, and a synchronous `readline()` loop with no deadline hangs past `secs: 420` (`[READ tools/sweep.json:369]`) if the host stalls before printing the ready line (`[MODELED]`). Collecting `host.stdout` in a background reader thread into a shared list lets the main thread wait up to `90 s` for `"WORLDKEEPS host: ready"` (or early `host.poll() is not None`) while keeping every stdout line intact and continuously draining the OS pipe buffer (`[MODELED]`). | **shown** |
| **R36-4** | **P1** | **`show()` filters out all non-`ERROR`/`CHECK` lines on failure, and `tools/storm.py:45` + `tools/sweep.py:257` carry the same fixed-sleep cold-`base:region` startup race** | `show()` in `tools/world_keeps.py:44-47` prints only lines matching `CHECK`, `WORLDKEEPS`, `ERROR`, `SCRIPT ERROR`, `Parse Error`, or `FILES` (`[READ tools/world_keeps.py:46]`). When `not ok`, printing the last 15 unfiltered lines of `outs["host:"]` and `outs["guest:"]` is required (`[READ NOW.md:206]`). Separately, `tools/storm.py:45` uses the identical `time.sleep(8)` (`[READ tools/storm.py:45]`), and `tools/sweep.py:257` uses `time.sleep(3)` before launching guests (`[READ tools/sweep.py:257]`) across 13 `--map=base:region` guest checks (`ads`, `playinfo_guest`, `perimeter`, `hours_doors`, `guestsees`, `lore`, `farsky_guest`, `trainthrough`, `trainharm`, `metro_voice`, `waterbar`, `quarry_ride`, `jshape`, `[READ tools/sweep.json:24, 32, 119, 125, 177, 282, 329, 335, 345, 365, 419, 452, 467]`). | **shown** |

## Proposal (smallest diff across `tools/world_keeps.gd` and `tools/world_keeps.py`)

### 1. `tools/world_keeps.gd` — emit readiness after frame 1 and fail fast on dead guest join
```gdscript
# tools/world_keeps.gd (lines 33-46)
func run(m: Node, which: String) -> void:
	main = m
	phase = which
	name = "WorldKeeps"
	var want_guest: bool = Array(OS.get_cmdline_user_args()).any(func(a): return str(a).begins_with("--join=")) # [NEW]
	var t0 := Time.get_ticks_msec() # [NEW]
	while not main.in_game or main.local_player() == null:
		if want_guest and (multiplayer.multiplayer_peer is OfflineMultiplayerPeer or Time.get_ticks_msec() - t0 > 45000): # [NEW]
			print("WORLDKEEPS guest: FAIL (join did not connect within 45 s; status='%s')" % main.status.text)
			get_tree().quit(1)
			return
		await get_tree().physics_frame
	ws = main.world_save
	if not multiplayer.is_server():
		await _guest()
	elif phase == "save":
		await _save()
	else:
		print("WORLDKEEPS host: ready") # [NEW] — Net.host() bound, city.refresh() done, loop polling ENet
		await _load()
```

### 2. `tools/world_keeps.py` — non-blocking reader thread + 90 s readiness wait + 15-line failure tail
```python
# tools/world_keeps.py (replace lines 55-71; add `import threading` at top)
    def drain_proc(proc, sink):  # [NEW]
        for ln in proc.stdout:
            sink.append(ln)

    host = subprocess.Popen(base + ["--host", "--worldkeeps=load", "--seed=99", "--player-secret=keeps-host"] + common,
                            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    host_lines = []  # [NEW]
    ht = threading.Thread(target=drain_proc, args=(host, host_lines), daemon=True)  # [NEW]
    ht.start()
    deadline = time.monotonic() + 90.0  # [NEW]
    while time.monotonic() < deadline:
        if any("WORLDKEEPS host: ready" in ln for ln in host_lines) or host.poll() is not None:
            break
        time.sleep(0.1)

    guest = subprocess.Popen(base + ["--join=127.0.0.1", "--worldkeeps", "--map=base:region", "--port=%d" % port,
                                     "--player-secret=keeps-guest"],
                             cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    try:
        g_out = guest.communicate(timeout=240)[0] or ""
    except subprocess.TimeoutExpired:
        guest.kill()
        g_out = (guest.communicate()[0] or "") + "\n(timed out)"
    try:
        host.wait(timeout=240)
    except subprocess.TimeoutExpired:
        host.kill()
        host.wait()
        host_lines.append("(timed out)\n")
    ht.join(timeout=2.0)
    outs = {"host:": "".join(host_lines), "guest:": g_out}
    for tag in ("host:", "guest:"):
        show(tag, outs[tag])
    ok = "WORLDKEEPS: PASS" in outs["host:"] and "WORLDKEEPS guest: PASS" in outs["guest:"]
    ok = ok and host.returncode == 0 and guest.returncode == 0 and code == 0
    if not ok:  # [NEW]
        for tag in ("host:", "guest:"):
            tail = outs[tag].splitlines()[-15:]
            print("%s --- last %d lines ---" % (tag, len(tail)))
            for ln in tail:
                print("%s %s" % (tag, ln))
```

## What I did not check
- Did not verify whether Godot 4.7.2 headless `print()` flushes piped `stdout` per line on Windows without `fflush` (`[UNCHECKED]`; if C stdio block-buffers piped `stdout` on Windows, writing a 0-byte sentinel `ws.folder + "host.ready"` alongside `print("WORLDKEEPS host: ready")` or setting `PYTHONUNBUFFERED` does not affect Godot's C runtime — verify line arrival timing in one Windows run).
- Did not run `python tools/world_keeps.py` or `--world-drop=*` negative controls (`[UNCHECKED]`, Rule 6).
