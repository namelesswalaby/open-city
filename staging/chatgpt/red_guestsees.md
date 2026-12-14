# Guest visibility | Does the revised shop fixture pass?

Yes on 23e32a39. One headless pair exited 0 with no ERROR or Parse Error. Wall time 41.02 s including guest startup. Expected and observed

```
GUESTSEES: PASS (10 of 10 things the same on the guest within 1 s)
```

The shutter changed from solid and drawn to neither on both peers in 0.29 s. At 4841646 the sweep took 37 s and printed

```
GUESTSEES shutter: FAIL: no shop with a door within 1500 m of the spawn
GUESTSEES: FAIL (9 of 10 things the same on the guest within 1 s)
```

## Range and cause · shown

Last sweep pass 4329f53, first failure 4841646. Region edits were 7f5d1f08 (spawn moved to Damhead inn), 247f6670 (road stop) and 507d89c7 (forecourt access). The spawn move is the likely trigger. The old radius failed before any shutter replication was tried. Iteration 673 (9892fcc2) already changed the search at tools/guest_sees.gd:394 and the missing-fixture message at 255. Relevant landed diff follows. No further change proposed. The nearest eligible shop still wins and the one-second limit stands.

```diff
--- a/tools/guest_sees.gd
+++ b/tools/guest_sees.gd
@@ -394 +394 @@
-	var best_d := 1500.0
+	var best_d := INF
```

Run from an imported clone with Godot on PATH.

```sh
python3 -B - <<'PY'
import subprocess as s,time,os
base=['godot','--headless','--path',os.getcwd()]
t=time.monotonic()

import concurrent.futures as f
def run(role):
 r=s.run(base+['--','--port=25971',role,'--map=base:region','--guestsees'],stdout=s.PIPE,stderr=s.STDOUT,timeout=300,text=True)
 print(role,r.returncode,time.monotonic()-t,[l for l in r.stdout.splitlines() if any(k in l for k in ('ERROR','FAIL','GUESTSEES:','GUESTSEES shutter','Parse Error'))][:12],r.stdout[-150:])
with f.ThreadPoolExecutor(2) as e:
 h=e.submit(run,'--host')
 time.sleep(3)
 run('--join=127.0.0.1')
 h.result()
PY
```

The failing and passing runs used different fixtures at different commits. Same-build intermittency, remote latency and the deliberately late control were not measured.

Next — guest_silence.md.
