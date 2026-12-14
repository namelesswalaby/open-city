# Player package | What accounts for the download and what can be left out?

The old 86 MB figure came from tools/build.ps1 (DEVLOG lines 6954 and 7036). Windows 301 used a different packaging route. No size gate failed and no first regression was measured. DEVLOG:68126 records

> The copy is 5825 files, 1,116 MB; the zip, `.test/build/OpenCity-windows-4f2f02c.zip`, is 978 MB.

## Payload · shown

Recount of the pinned 4f2f02c2 tree using launcher.json at 4f398c0a, 2.046 s.

```sh
python3 -B - <<'PY'
import collections,json,subprocess
skip=json.load(open("launcher.json"))["leave_out"]
tot=collections.Counter()
for line in subprocess.check_output(["git","ls-tree","-rl","4f2f02c2"]).decode().splitlines():
 meta,p=line.split("\t",1)
 if not any(p.startswith(x) if x.endswith("/") else p==x for x in skip):
  tot[p.split("/")[0] if "/" in p else "root"]+=int(meta.split()[-1])
print(sum(tot.values()),tot.most_common())
PY
589487966 [('mods', 424960645), ('docs', 139350347), ('pictures', 12586072), ('tools', 8872765), ('core', 3693906), ('root', 24231)]
```

tools/pack.ps1:53–81 archives the commit, removes exclusions, adds the executable and imports assets. The game tree is 562.2 MiB, including 405.3 MiB of mods and 132.9 MiB of docs. Windows 301 records 381 MiB prepared in .godot, leaving approximately 173 MiB for the engine and other packaged files. All are expanded figures. Compressed contributions cannot be inferred from them.

Keep tools because main.gd references test resources. No direct res://docs/ or res://pictures/ references found in core or base scripts. The current leave_out already excludes art, preview, staging, launcher, GitHub and selected root files. Remove reference material before import, preserving required licenses separately if present.

```diff
--- a/launcher.json
+++ b/launcher.json
@@ -3,1 +3,3 @@
   "leave_out": [
+    "docs/",
+    "pictures/",
```

## First start

```sh
godot --headless --path "$PWD" --import
```

Clean diagnostic clone 23e32a39, 450 s limit, 21.148 s elapsed, exit 0, stderr empty. Full checkout including art, 490 MiB local cache by du. This measures import alone. Windows first playable frame and new ZIP size not measured. launcher/OpenCity.bat:292–303 prepares missing caches. The pinned executable path needs an equivalent bootstrap before distributing a cache-free copy. Keep the cache in that package until a fresh offline extraction can start, list the same 389 objects without errors and restart without another import. Dynamic paths, license inventory and Windows smoke test unverified.

Next — red_dry.md. Churn belongs to Mac item 495.
