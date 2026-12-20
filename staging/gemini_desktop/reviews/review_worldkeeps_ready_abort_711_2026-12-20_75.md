# Review 75 — `#711` Pre-Fix Trap Audit: `tools/world_keeps.py` Guest Launch on Readiness Timeout / Early EOF

**Question:** Beyond Codex's `12:16 ET` finding on `5f7126fce` (`tools/world_keeps.py` still launching the guest after a simulated readiness timeout or early EOF), what process-cleanup, stdout-pipe, and disposable-folder traps must the `#711` follow-up close?  
**Method:** Static audit of `tools/world_keeps.py:1-76`, `tools/sweep.json:371`, and `tools/world_keeps.gd:214, 268-288` (local baseline `adb988b1a` paired with Codex's `12:16 ET` runtime report on `5f7126fce`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the `tools/world_keeps.py` fix and integration; Codex owns independent timeout, early-EOF, and real host+guest verification under load.

---

## Verdict

**1 P0 (wasted `240 s` guest timeout + unkilled host on readiness failure), 2 P1s (stdout pipe buffer deadlock after readiness + leftover `_keeps_<port>` folder on early abort).**

---

## Findings

### P0 — Do not spawn `guest` when `host` readiness times out or hits EOF (`tools/world_keeps.py:55-72`)
- **[READ `tools/world_keeps.py:55-72` & `tools/sweep.json:371`]**:
  - In `5f7126fce`, Codex verified that simulated readiness timeout and early EOF both still spawn `guest` (`tools/world_keeps.py:58`), which then waits up to `240 s` (`:64`) against a dead/unready host before failing — risking `sweep.json:371`'s `420 s` hard cap.
- **Required Fix (`# [NEW]`):**
  - If `wait_ready(host)` returns `False` (timeout or EOF before the host's listening/ready token):
    1. Immediately terminate `host` if still running (`host.kill()`), drain remaining output via `host.communicate(timeout=10)`, and call `show("host:", host_out)`.
    2. **Skip `guest` launch completely.**
    3. Print `WORLDKEEPS: FAIL (host not ready: <timeout|early EOF>, exit <rc>)` and `return 1`.

### P1-1 — Prevent OS stdout pipe deadlock after the readiness loop returns
- **[READ `tools/world_keeps.py:55-64`]**:
  - Because `host` is spawned with `stdout=subprocess.PIPE`, any readiness watcher that reads `host.stdout` until the ready marker and then stops reading while `guest` runs risks filling the OS pipe buffer (`4–64 KB` on Windows/macOS) if `host` logs heavily during world load/join, deadlocking `host` until the `240 s` timeout kills it.
- **Required Fix (`# [NEW]`):** Use a background daemon thread (one per process) that reads `proc.stdout` continuously into a list from launch until EOF, setting a `threading.Event` when the readiness line appears. After `guest` finishes, join both reader threads and concatenate the captured lines cleanly.

### P1-2 — Clean up leftover `_keeps_<port>` save folder on early abort
- **[READ `tools/world_keeps.py:32, 49-53` & `tools/world_keeps.gd:14`]**:
  - `world_keeps.gd` removes `user://worlds/_keeps_<port>/` only at the end of the host run. If `save` fails or `host` aborts before reaching teardown, the stale folder remains on disk for the next run on the same port.
- **Required Fix (`# [NEW]`):** Have `world_keeps.py` remove any stale `_keeps_<port>` directory (or pass a fresh unique suffix / `try ... finally` cleanup) so aborted runs never leave residual state behind.
