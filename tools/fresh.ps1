# Does a fresh copy of the project run? Makes one the way a download or a git clone would
# arrive (everything but what git ignores: .godot, .test, CLAUDE.local.md, and .git itself), in
# .test/fresh/, and then, in the copy:
#   1. looks through its text files for this machine's own paths and names;
#   2. has Godot import the models (godot --headless --import: what opening the editor once
#      does), then starts the game with no window. Blocks that are scenes are assembled from
#      imported models, so a copy that was never imported cannot build them;
#   3. starts it in a window (unless -NoWindow);
#   4. runs the two-copy test (tools/test.ps1) from the copy;
#   5. opens three of the editor preview scenes with no game running (tools/preview_look.gd).
# Prints one FRESH line for each and ends with RESULT: PASS or FAIL. The copy is left in
# .test/fresh/ to look at; it is made again each time.
# Usage:  powershell -File tools/fresh.ps1 [-NoWindow]
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [switch]$NoWindow,
    [int]$Port = 0               # every run that hosts uses this port, not the game's own (tools/sweep_pc.ps1)
)
. (Join-Path $PSScriptRoot '_platform.ps1')
if (-not (Test-Path $Godot)) { "Godot was not found at $Godot. Pass yours:  -Godot `"C:\path\to\godot.exe`""; exit 1 }
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test"
$copy = Join-Path $out "fresh"
$logs = Join-Path $out "fresh_logs"
if (Test-Path $copy) { Remove-Item $copy -Recurse -Force }
New-Item -ItemType Directory -Force $copy, $logs | Out-Null
# /E every folder, /XD leave these out, the rest keeps robocopy quiet. Its exit code is under 8 when it worked.
robocopy $proj $copy /E /XD (Join-Path $proj ".godot") (Join-Path $proj ".test") (Join-Path $proj ".git") /XF "CLAUDE.local.md" /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { "FRESH FAIL: the copy could not be made (robocopy said $LASTEXITCODE)"; "RESULT: FAIL"; exit 1 }
$files = @(Get-ChildItem $copy -Recurse -File)
$failed = 0
function Say($ok, $what) {
    if (-not $ok) { $script:failed++ }
    "FRESH " + $(if ($ok) { "ok" } else { "FAIL" }) + ": $what"
}
Say ($files.Count -gt 100) ("a copy of {0} files, {1:n0} MB, with no .godot folder" -f $files.Count, (($files | Measure-Object Length -Sum).Sum / 1MB))

# 1. This machine's own paths and names. A default path to Godot or Blender in a tool is
# allowed (each says how to give another); a user's folder or a mail address is not.
$text = $files | Where-Object { $_.Extension -in '.gd','.json','.md','.py','.ps1','.tscn','.godot','.cfg','.txt','.import','.svg' }
$own = @()
foreach ($f in $text) {
    $n = 0
    foreach ($line in [System.IO.File]::ReadLines($f.FullName)) {
        $n++
        if ($line -match '[A-Za-z]:[\\/]Users[\\/]|/home/[a-z]|@[a-z0-9-]+\.(com|net|org)\b') { $own += "{0}:{1}: {2}" -f $f.FullName.Substring($copy.Length + 1), $n, $line.Trim().Substring(0, [math]::Min(110, $line.Trim().Length)) }
    }
}
Say ($own.Count -eq 0) ("no text file names a user's own folder or a mail address ({0} files read)" -f $text.Count)
$own | Select-Object -First 10 | ForEach-Object { "   $_" }
$drive = @($text | Where-Object { $_.Extension -ne '.md' } | Select-String -Pattern '[A-Za-z]:\\(?!path)' -List | ForEach-Object { $_.Path.Substring($copy.Length + 1) })
"FRESH note: {0} files hold a path on a drive of this machine, as a default that can be changed: {1}" -f $drive.Count, ($drive -join ', ')

function Run($name, $arguments, $seconds, [switch]$Hidden) {
    $o = Join-Path $logs "$name.log"; $e = Join-Path $logs "$name.err"
    if ($Hidden) { $p = Start-Process $Godot -ArgumentList $arguments -RedirectStandardOutput $o -RedirectStandardError $e -PassThru @hide }
    else { $p = Start-Process $Godot -ArgumentList $arguments -RedirectStandardOutput $o -RedirectStandardError $e -PassThru }
    $p.WaitForExit($seconds * 1000) | Out-Null
    $done = $p.HasExited
    if (-not $done) { $p.Kill() }      # (started here, a moment ago, by this script)
    $lines = @(Get-Content $o -ErrorAction SilentlyContinue) + @(Get-Content $e -ErrorAction SilentlyContinue)
    return @{ done = $done; lines = $lines; bad = @($lines | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|^ERROR' -and $_ -notmatch 'unref|PagedAllocator|BUG' }) }
}

# 2. Import, as opening the editor once would, then with no window.
$r = Run "import" @('--headless','--path',$copy,'--import') 300 -Hidden
$imported = @(Get-ChildItem (Join-Path $copy ".godot\imported") -Filter "*.scn" -ErrorAction SilentlyContinue).Count
$models = @($files | Where-Object { $_.Extension -eq '.glb' }).Count
Say ($r.done -and $imported -ge $models -and $models -gt 0) "Godot imports the copy with no window: $imported of $models models imported"
$pa = @(); if ($Port -gt 0) { $pa = @("--port=$Port") }
$r = Run "load" (@('--headless','--path',$copy,'--') + $pa + @('--host','--dump=8')) 120 -Hidden
$objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
$mods = $r.lines | Where-Object { $_ -like 'Mods:*' } | Select-Object -First 1
Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100) "it starts with no window and builds the town: $objects objects listed, [$mods], $($r.bad.Count) errors"
$r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }

# 3. In a window.
if (-not $NoWindow) {
    $r = Run "window" (@('--path',$copy,'--') + $pa + @('--host','--dump=8')) 120
    $objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
    Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100) "it starts in a window: $objects objects listed, $($r.bad.Count) errors"
    $r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }
}

# 4. The two-copy test, run from the copy on the copy.
$test = & powershell -NoProfile -File (Join-Path $copy "tools\test.ps1") -Godot $Godot -Port $Port
$test | Set-Content (Join-Path $logs "test.log")
$checks = @($test | Where-Object { $_ -like 'CHECK ok*' }).Count
$bad = @($test | Where-Object { $_ -like 'CHECK FAIL*' })
Say (($test | Select-Object -Last 1) -eq 'RESULT: PASS') "the two-copy test passes there: $checks checks ok, $($bad.Count) failed"
$bad | Select-Object -First 5 | ForEach-Object { "   " + $_.Substring(0, [math]::Min(160, $_.Length)) }
$test | Where-Object { $_ -like 'MISMATCHES*' -or $_ -like 'ERRORS*' } | ForEach-Object { "   $_" }

# 5. The editor previews, opened with no game running.
if (-not $NoWindow) {
    $r = Run "previews" @('--path',$copy,'-s','tools/preview_look.gd','--','city','hangars','town_hall') 120
    $ok = @($r.lines | Where-Object { $_ -like 'LOOK ok*' }).Count
    Say ($r.done -and ($r.lines -contains 'LOOK: PASS')) "the editor previews open there with no game running: $ok of 4 lines ok"
    $r.lines | Where-Object { $_ -like 'LOOK FAIL*' } | ForEach-Object { "   $_" }
}

$made = @(Get-ChildItem $copy -Recurse -File -Force | Where-Object { $_.FullName.Substring($copy.Length) -notlike '\.test\*' }).Count - $files.Count
"FRESH note: running it added $made files to the copy outside .test (what Godot makes for itself: .godot, .uid and .import files)"
if ($failed -eq 0) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL ($failed)"; exit 1
