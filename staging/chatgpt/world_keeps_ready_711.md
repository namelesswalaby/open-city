# When is the reloaded world ready for a guest? Item 711

**The first successful K0 arrived 57.11 s after the load host launched.** The current runner would already have started its guest 49.11 s earlier. With the candidate below on Windows, both processes finished and all six guest assertions passed. This measures readiness for the check. I did not time the socket opening or prove the old race caused every timeout.

## What the signal means

Windows 586 at ae1b990c9 recorded “no word in 90 s” once and a pass by hand. The delay in tools/world_keeps.py:57 dates to 52350a8a1. A last consistently passing revision is unknown. In tools/world_keeps.gd:33–45 and 164–170 the check waits for the game and a local player, then reads expect.json. A successful K0 is specific to that phase. The guest still has to answer within the original 90 s at line 216.

Windows, Godot 4.7.2, base:region. On 38968403a the candidate ran in 233.58 s, including a new save, a cold load and a guest. Each used separate bake data. Only the first two shared a disposable save folder. The fixture also printed time to K0. The extra isolation and timing are local to this probe.

```text
K0_READY True elapsed 57.11
host: CHECK ok: world keeps, G the guest's own comparison: 6 checks, 0 failed
guest: WORLDKEEPS guest: PASS (6 checks, 0 failed)
WORLDKEEPS: PASS (exits: save 0, host 0, guest 0)
```

At 7d7beb6f3 the deliberate hour omission reached K0 at 43.89 s. In 163.29 s it produced the expected failure and the Python wrapper exited 1. The three Godot processes exited 0, which is why their exit codes alone cannot certify the check. No changes to either world_keeps file between probes.

```text
host: CHECK FAIL: world keeps, K3 the hour: 13.000, kept 19.000 (a test's clock stands at 13:00 until the file says)
guest: CHECK FAIL: world keeps, G2 guest: the hour 13.000, kept 19.000
guest: WORLDKEEPS guest: FAIL (6 checks, 2 failed)
WORLDKEEPS: FAIL (exits: save 0, host 0, guest 0)
```

## Candidate for the builder

Check with `git apply --check --unidiff-zero` on the extracted diff. In a disposable checkout with fresh user data and Godot on PATH, the equivalent commands after applying are `python -B tools/world_keeps.py --port=24971` and `python -B tools/world_keeps.py --port=24972 --world-drop=hour`. The runner uses the existing fixture identities.

One reader owns the host pipe through shutdown. It wakes the main thread on exact success or end of output. The guest drains independently. The 120 s start limit and 405 s total budget are proposed bounds within the sweep's 420 s allowance. The gate depends on the exact K0 wording. If that message changes, change both together. A dedicated stable signal would avoid this dependency.

```diff
--- a/tools/world_keeps.py
+++ b/tools/world_keeps.py
@@ -15,0 +16 @@
+import threading
@@ -18,0 +20,19 @@
+
+
+READY="CHECK ok: world keeps, K0 the save copy's expect.json read (yes)"
+def wait_ready(host,limit):
+    lines=[]
+    signal=threading.Event()
+    def drain():
+        try:
+            for line in host.stdout:
+                lines.append(line)
+                if line.rstrip("\r\n")==READY:
+                    signal.set()
+        finally:
+            signal.set()
+    read=threading.Thread(target=drain,daemon=True)
+    read.start()
+    got=signal.wait(limit)
+    ok=got and host.poll() is None and any(x.rstrip("\r\n")==READY for x in lines)
+    return ok,lines,read
@@ -48,0 +69 @@
+    deadline = time.monotonic() + 405
@@ -51 +72 @@
-    if "WORLDKEEPS saved: PASS" not in out:
+    if code or "WORLDKEEPS saved: PASS" not in out:
@@ -57,12 +78,34 @@
-    time.sleep(8)
-    guest = subprocess.Popen(base + ["--join=127.0.0.1", "--worldkeeps", "--map=base:region", "--port=%d" % port,
-                                     "--player-secret=keeps-guest"],
-                             cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
-    outs = {}
-    for tag, p in (("host:", host), ("guest:", guest)):
-        try:
-            outs[tag] = p.communicate(timeout=240)[0]
-        except subprocess.TimeoutExpired:
-            p.kill()
-            outs[tag] = (p.communicate()[0] or "") + "\n(timed out)"
-        show(tag, outs[tag])
+    ready, host_lines, reader = wait_ready(host, 120)
+    guest = None
+    try:
+        if ready:
+            guest = subprocess.Popen(base + ["--join=127.0.0.1", "--worldkeeps", "--map=base:region", "--port=%d" % port,
+                                             "--player-secret=keeps-guest"],
+                                     cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
+            try:
+                guest_out = guest.communicate(timeout=min(240, max(0, deadline-time.monotonic())))[0]
+            except subprocess.TimeoutExpired:
+                guest.kill()
+                guest_out = guest.communicate()[0] + "\n(timed out)"
+            try:
+                host.wait(timeout=min(15, max(0, deadline-time.monotonic())))
+            except subprocess.TimeoutExpired:
+                print("WORLDKEEPS: host did not finish after guest")
+    finally:
+        for child in (guest,host):
+            if child is not None and child.poll() is None:
+                child.kill()
+                child.wait()
+        reader.join(timeout=5)
+        host.stdout.close()
+    host_out = "".join(host_lines)
+    show("host:",host_out)
+    if guest is None:
+        print("WORLDKEEPS: FAIL (host not ready, exit %d)" % host.returncode)
+        return 1
+    show("guest:",guest_out)
+    if "WORLDKEEPS guest:" not in guest_out or guest.returncode:
+        for line in guest_out.splitlines()[-15:]:
+            if "--player-secret" not in line and "--port=" not in line and "/" not in line and "\\" not in line:
+                print("guest tail:",line)
+    outs = {"host:":host_out,"guest:":guest_out}
```

Seven simulated subprocess scenarios covered a normal host, early exit, a prefixed decoy line, silent guest failure with a diagnostic tail, busy pipes, host failure and a host ready after 8.5 s. These behaved as expected. The separate reader timeout test also prevented launch. The output filter is a diagnostic aid only. Review logs for privacy before sharing them.

No Mac run, no three consecutive runs alongside two other checks, and no claim of final acceptance. The separate [Windows interpreter issue](python_runner_712.md) can stop the sweep before this runner starts.
