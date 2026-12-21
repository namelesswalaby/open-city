# Three self-test checks red on the Windows PC: diagnosis and fix specifications

*Written by Claude, on the PC, 2026-12-20 22:15. Read-only diagnosis for Gemini to queue: no tool in `tools/` was changed, no Godot was run. Every fix below was tried on a temporary copy of `tools/` under `.test/` (since deleted), never in `tools/`. Both files are **the Mac's lane** (`tools/`, systems and tests): each item is said here, not done, until walaby or Gemini says "do it here". Item numbers are left for Gemini to give (NOW.md's renumber is pending).*

Revision read: `c2b21bed3` (origin/main at 22:00). Python 3.14.3 on Windows 11, `PYTHONUTF8=1`. Paths are from the repository's root.

## Summary

| # | Check that is red | Cause | Kind | Introduced by |
|---|---|---|---|---|
| A | `manage.py selftest`: "the gate's figure: with the logs here it is built in place ..." | `tools/manage.py:1021` skips the in-place figure on Windows on purpose; the check at `tools/manage.py:2900` expects it on every platform | **fault in the test** (the tool does what Iteration 584 says) | `3504d69aa` (2026-12-10, "Iteration 582 (2026-12-10 12:42)" in the message, DEVLOG heading Iteration 584) |
| B | `sweep.py selftest`: "a timed-out run is stopped" | `tools/sweep.py:271` calls `os.killpg`, which Windows' Python does not have; the `AttributeError` is swallowed (`:272`), so nothing is stopped and `p.wait()` (`:284`) waits for the program to end by itself | **Windows difference the Mac never sees**, and a real fault in the tool on Windows (a timed-out Godot would never be stopped) | `e8ec2370d` (2026-12-06, Iteration 176, the sweep's first commit) |
| C | `sweep.py selftest` crashes with `ValueError` when TEMP is on another drive from the repository | `tools/sweep.py:296`: `os.path.relpath(self.path, ROOT)`; on Windows relpath cannot cross drives and raises | **Windows difference the Mac never sees**; a fault in the tool (only the self-test puts logs outside the repository's drive today) | `e8ec2370d` (2026-12-06, Iteration 176) |

---

## A. The gate's figure: the check expects on the PC what the tool deliberately does not do

**Lane:** the Mac's (`tools/manage.py`). **Model:** sonnet low. **Kind:** fault in the test.

**Cause.** `gate_figure()` (`tools/manage.py:1011`) builds the budget figure in place only when `on("gate_local") and here and sys.platform != "win32"` (`tools/manage.py:1021`). Its docstring and the DEVLOG entry that added it (Iteration 584, "the budget gate builds its figure in place") say why: the PC's cost logs hold only its own sessions and the Mac writes the report, so the PC reads the published STATUS.md. The self-test's check at `tools/manage.py:2900-2901` asserts the in-place figure (`isinstance(fig, dict) ...`) on every platform. The very next check (`tools/manage.py:2902`) is already guarded with `if sys.platform != "win32":`, so the author knew the branch and missed guarding this one. Iteration 584's "What was not verified" says nothing was run on Windows.

**Evidence (this PC).**

```
$ python tools/manage.py selftest
MANAGE: FAIL: the gate's figure: with the logs here it is built in place, today's, and the published one is not read (<!-- budget {"day": "2026-12-06", "all": {"spent": 99, "shar)
exit 1
```

It is the only red in the manage self-test here. The figure printed is the published stand-in text (`status(99, 1, 99, 1)`), not a dict: the published STATUS.md was read, as the tool intends on Windows.

`git blame -L1021,1021` and `-L2900,2903 tools/manage.py`: all four lines are `3504d69aa6` (2026-12-10). `git log -S'sys.platform != "win32"' -- tools/manage.py` returns only that commit.

**Fix (smallest, in the test only).** In `gate_figure_checks()`, make the check say what each platform does:

```python
        if sys.platform == "win32":   # the PC reads the published STATUS.md though its logs are here: they hold only its own sessions (gate_figure)
            check("the gate's figure: on the PC, with the logs here, the published STATUS.md is still read (%s)" % (str(fig)[:60],), fig == pub)
        else:
            check("the gate's figure: with the logs here it is built in place, today's, and the published one is not read (%s)" % (str(fig)[:60],),
                  isinstance(fig, dict) and fig.get("day") == "2026-12-06" and fig["all"] == want["all"] and fig["fable"] == want["fable"] and want["all"]["spent"] > 0)
```

**Shown on a copy (`.test/`, deleted after):**
- before: `MANAGE: FAIL: the gate's figure: with the logs here it is built in place ...`, exit 1;
- after: `MANAGE: PASS`, exit 0;
- the new check can fail: with the fix in, and the tool's `and sys.platform != "win32"` removed (a PC that builds in place), `MANAGE: FAIL: the gate's figure: on the PC, with the logs here, the published STATUS.md is still read ({'day': '2026-12-06', 'reset': '2026-...`.

**Done when** `python tools/manage.py selftest` prints `MANAGE: PASS` on the PC and on Mark, and the break above turns it red on the PC.

**For the decision-maker, not the builder.** The alternative fix is in the tool (drop the `win32` condition so the PC builds its figure too). That changes the budget gate's behaviour on the PC and is a budget-rule question, not a repair: it needs walaby or Gemini, and is not recommended as part of this item. Note also that on Windows the later check "a cost log that cannot be read does not stop the gate" passes without exercising the in-place path; this item does not change that.

---

## B. The sweep does not stop a timed-out run on Windows

**Lane:** the Mac's (`tools/sweep.py`). **Model:** sonnet medium. **Kind:** Windows difference (no process groups); a real fault on Windows.

**Cause.** `Run.stop()` (`tools/sweep.py:268-273`):

```python
    def stop(self, p):
        # only the copies this sweep started, by their own process group
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            pass
```

Windows' Python has no `os.killpg` (nor `os.setsid`; `start_new_session=True` at `:260` and `:266` does nothing there). The `AttributeError` is swallowed, and `poll()` then blocks in `self.p.wait()` (`tools/sweep.py:284`) until the program ends by itself. In the self-test the stand-in sleeps 30 s against a 2 s limit, so `got["slow"]["seconds"]` is about 30 and the check at `tools/sweep.py:838` (`< 15`) fails. In a real sweep on Windows a hung Godot would never be stopped. The run is wrapped in Git's `nice`, an MSYS program that starts the real program as a Windows child process, so killing only the wrapper is not enough (below).

**Evidence (this PC).** With TEMP and TMP set to a folder under `.test/` (to get past C):

```
$ python tools/sweep.py selftest
...
SWEEP: FAIL: a timed-out run is stopped
exit 1        (40 s)
```

It is the only red in that run. A minimal reproduction (a scratch script: `nice -n 19 python -c "import time; time.sleep(30)"` started as the sweep starts it, then stopped three ways after 1.5 s):

```
os.killpg exists: False | nice pid 40044 children [50592]
stop() swallowed: AttributeError module 'os' has no attribute 'killpg'
mode now: wait returned after 28.0 s; children still alive: []
mode kill: wait returned after 2.3 s; children still alive: [10288]
mode tree: wait returned after 1.6 s; children still alive: []
```

`now` is today's code; `kill` is `Popen.kill()`, which ends `nice` and **leaves the real program running** (an orphaned Godot, in a sweep); `tree` is `taskkill /T /F /PID <pid>`, which ends the wrapper and its child, by process id only (the rule: never by program name).

`git blame -L268,273 tools/sweep.py` and `-L838,838`: `e8ec2370d7` (2026-12-06). `git log -S'os.killpg' -- tools/sweep.py` and `-S'a timed-out run is stopped'` return only that commit.

**Fix (smallest, in the tool).**

```python
    def stop(self, p):
        # only the copies this sweep started: by their own process group, or on Windows (no process groups) by its id and its tree
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, timeout=30)
            else:
                os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            pass
```

The self-test's own guard (`tools/sweep.py:894-895`, no `pkill` or `killall` in the source) still passes: `taskkill` contains neither.

**Shown on a copy (`.test/`, deleted after):**
- before: `SWEEP: FAIL: a timed-out run is stopped`;
- after (with C's fix too): `SWEEP: PASS`, exit 0, with TEMP under `.test/` (42 s) and with TEMP on its default drive (65 s);
- the existing check can fail: with the fix in and its Windows branch turned off (`if False:`), `SWEEP: FAIL: a timed-out run is stopped`, twice.

**Done when** `python tools/sweep.py selftest` passes the timed-out check on the PC with no stand-in process left running after it, and still passes on Mark (the POSIX branch is unchanged).

---

## C. The sweep's self-test crashes when TEMP is on another drive

**Lane:** the Mac's (`tools/sweep.py`). **Model:** sonnet low. **Kind:** Windows difference; a fault in the tool.

**Cause.** `Run.poll()` returns `"log": os.path.relpath(self.path, ROOT)` (`tools/sweep.py:296`). On Windows `relpath` raises `ValueError` when the two paths are on different drives. The self-test's scheduler block puts its logs in `tempfile.mkdtemp()` (`tools/sweep.py:827`), which on this PC is on another drive from the repository, so the first finished run crashes the whole self-test before any verdict is printed. A real sweep writes its logs under `.test/sweep/` in the repository, so it does not hit this today; any caller that passes a log folder on another drive does.

**Evidence (this PC).** TEMP left on its default drive:

```
$ python tools/sweep.py selftest
    got = run_all(fake, d, d, cores=8, sleep=0.3, window=win, load=lambda: 0.0)
  File ".../tools/sweep.py", line 365, in run_all
    res = r.poll()
  File ".../tools/sweep.py", line 296, in poll
    return {... "log": os.path.relpath(self.path, ROOT)}
  File "<frozen ntpath>", line 763, in relpath
ValueError: path is on mount '<the temp drive>', start on mount '<the repository's drive>'
exit 1        (3 s)
```

(The drive letters are replaced here by the privacy rule.) No `SWEEP:` verdict line is printed at all, so a caller that greps for `SWEEP: PASS|FAIL` sees nothing.

`git blame -L296,296 tools/sweep.py`: `e8ec2370d7` (2026-12-06); `git log -S'os.path.relpath(self.path, ROOT)' -- tools/sweep.py` returns only that commit. (`tools/sweep.py:664`, also a `mkdtemp()`, is from `18d67493f`, item 738, today; its stand-in runner never calls `Run.poll()`, so it is not involved.)

**Fix (smallest, in the tool).** A helper above `class Run:`, used at `:296`:

```python
def rel(path, root=None, relpath=os.path.relpath):
    """A log's path from the repository's root; one on another drive (Windows: relpath cannot cross drives) by its name
    alone, never by a folder of this machine."""
    try:
        return relpath(path, root or ROOT)
    except ValueError:
        return os.path.basename(path)
```

and `"log": rel(self.path)}`. The fallback is the file's name only, never its absolute path: the result's `tail` and `log` may be posted, and an absolute path would carry a folder of the machine (the privacy rule).

**The check (runs on the Mac too).** Before the scheduler block, `rel` is asked with `ntpath.relpath` (Windows' rules, importable on any platform) for two made-up Windows paths: one log on a drive other than the root's, which must come back as its file name alone, and one log under the root's `.test\`, which must come back as `.test\<name>`. If `rel` raises, the check prints the error in its name instead of crashing:

```python
    import ntpath
    try:
        far = rel(<a log path on one drive>, <a root on another drive>, ntpath.relpath)
    except ValueError as e:
        far = "raised: %s" % e
    check("a log on another drive is named by its own name, not a crash (%s)" % far,
          far == "slow.log" and rel(<root>\\.test\\s.log, <root>, ntpath.relpath) == ".test\\s.log")
```

(Drive letters are left out of this file by the privacy rule; any two different letters do.)

**Shown on a copy (`.test/`, deleted after):**
- before: the `ValueError` crash above, exit 1, no verdict line;
- after (with B's fix too): `SWEEP: PASS`, exit 0, with TEMP on its default drive (65 s) and under `.test/` (42 s);
- the new check can fail: with `rel` catching the wrong exception (`KeyError`), `SWEEP: FAIL: a log on another drive is named by its own name, not a crash (raised: path is on mount '<drive>', start on mount '<drive>')`.

**Done when** `python tools/sweep.py selftest` passes on the PC with TEMP on its default drive and on Mark, and the break above turns the new check red on both.

---

## Order and how to land

B and C touch the same file and are both needed for the sweep self-test to go green on the PC with TEMP on its default drive: land C first (it turns a crash into a verdict line), then B. A is independent. Each is one commit, its own DEVLOG entry, the load check owed only if a script under `core/` or `mods/` changes (none here). Each needs a Mac-side run on Mark before acceptance (the POSIX branches must be unchanged).

## What was not checked

- **Nothing was run on a Mac.** That the fixes leave Mark's self-tests green is reasoned (the POSIX branches are untouched; the new `rel` check uses `ntpath`, which ships with every Python), not shown.
- **One unexplained red, once.** In one of four runs of the sweep self-test with B's fix switched off, "a machine that stays busy delays an alone check, never stops it" was also red. It did not recur in two instrumented reruns of the same variant (each showed `a3` PASS in 1 to 2 s at load 99.0), nor in either run with the fixes in, nor in the unfixed run. Its cause was not found; treat it as a possible flake to watch, not as part of these items.
- **The real sweep on Windows** (`tools/sweep.py` loop with Godot) was not run: no Godot was started. That `taskkill /T` ends a timed-out headless Godot and its guest is reasoned from the stand-in reproduction, not shown.
- **`nice` on Windows** comes from Git's tools on this PC's PATH; a Windows machine without them was not tried.
- **Other Windows differences in `tools/`** were not surveyed. `os.kill(pid, 0)` in `loop()` (`tools/sweep.py:616`) was checked on this PC's Python 3.14.3 and only tests whether a process is alive (it left a test process of its own running; a dead pid raised `OSError`); older Pythons on Windows were not tried.
- Whether the PC should keep reading the published STATUS.md for the budget gate (A's tool-side alternative) is a budget-rule question left to walaby or Gemini.
