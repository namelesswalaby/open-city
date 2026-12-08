#!/usr/bin/env python3
"""Every PowerShell script in the repository parses (Iteration 397).

Windows 141 pushed a `tools/watch.ps1` with a string opened by ' and closed by ", untested on the PC (its
session could not run PowerShell); the PC's watcher restarts on a pushed new version of itself, so it
stopped at 17:32 and the PC took no work until it was mended and started again. The Mac has PowerShell
(`pwsh`, Homebrew), so the sweep parses every .ps1 on every build and the next such fault is red within
minutes, before a watcher restarts on it.

    python3 tools/ps_parse.py                 # every tracked *.ps1
    python3 tools/ps_parse.py FILE ...        # these files only (to show it can fail: an old copy)

Prints one `PS_PARSE: FAIL <file>:<line>: <message>` line a fault (the first three a file), then
`PS_PARSE: PASS (N files)` or `PS_PARSE: FAIL (N)`. Without pwsh: `PS_PARSE: PASS (skipped: no pwsh)`.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PS = r"""
$bad = 0
foreach ($f in $args) {
  $e = $null; $t = $null
  [void][System.Management.Automation.Language.Parser]::ParseFile($f, [ref]$t, [ref]$e)
  if ($e) { $bad++; $e | Select-Object -First 3 | ForEach-Object { "PS_PARSE: FAIL ${f}:$($_.Extent.StartLineNumber): $($_.Message)" } }
}
"BAD=$bad"
"""


def main(argv):
    pwsh = shutil.which("pwsh") or shutil.which("powershell")
    if not pwsh:
        print("PS_PARSE: PASS (skipped: no pwsh)")
        return 0
    files = [os.path.abspath(a) for a in argv[1:] if not a.startswith("--")]
    if not files:
        out = subprocess.run(["git", "ls-files", "*.ps1"], cwd=ROOT, capture_output=True, text=True).stdout
        files = [os.path.join(ROOT, f) for f in out.split()]
    if not files:
        print("PS_PARSE: FAIL (no .ps1 files found)")
        return 1
    planted = None
    if "--break" in argv:   # P100: a planted file with a string opened by ' and closed by " (Windows 141's fault)
        with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False) as b:
            b.write("$x = 'opened here\"\nWrite-Output $x\n")
        planted = b.name
        files = files + [planted]
    # -File, never -Command: words after -Command are joined onto the command and run, so the files would
    # be run, not parsed (the first version of this tool did exactly that, and passed a broken file)
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False) as s:
        s.write(PS)
    try:
        r = subprocess.run([pwsh, "-NoProfile", "-NonInteractive", "-File", s.name] + files,
                           capture_output=True, text=True, timeout=120)
    finally:
        os.unlink(s.name)
        if planted:
            os.unlink(planted)
    bad = None
    for line in r.stdout.splitlines():
        if line.startswith("PS_PARSE: "):
            print(line.replace(ROOT + os.sep, ""))
        elif line.startswith("BAD="):
            bad = int(line[4:])
    if bad is None:
        print("PS_PARSE: FAIL (pwsh gave no answer: %s)" % (r.stderr.strip().splitlines() or ["?"])[-1][:200])
        return 1
    print("PS_PARSE: " + ("FAIL (%d)" % bad if bad else "PASS (%d files)" % len(files)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
