# Makes a build of the game that runs without the Godot editor (Windows, 64-bit), in
# .test/build/OpenCity/:
#     OpenCity.exe            the game
#     OpenCity.console.exe    the same, started with a console window that shows what it prints
#     OpenCity.pck            the scripts in core/ and tools/, and the resources referenced through res://, packed
#     mods/                   the base game and the example mod, as the same loose files as here
#     licences/               Godot's own licence and notices
# The base game stays a mod in the build: the loader reads the loose definitions, so whoever has the
# build can change a number in a JSON file or drop a folder into mods/ and start it again.
# The export itself runs on a small copy of the project (.test/build_src/) so that the
# project's own .godot folder, which an open editor is using, is never touched.
# Needs the export templates for your Godot version (Editor > Manage Export Templates).
# Then it checks the build: it starts with no window and in a window, the two-copy test
# passes on it, and a guest run from the build can join a host run from the build.
# Usage:  powershell -File tools/build.ps1 [-Zip] [-NoCheck | -HeadlessCheck] [-Port 24565]
param(
    [string]$Godot = "godot.windows.opt.tools.64.exe",
    [ValidateRange(1,65535)][int]$Port = 24565,
    [switch]$HeadlessCheck,  # only the two single-copy boots after export
    [string]$RoomScript,     # optional shared Windows slot check for single-copy runs
    [switch]$Zip,        # also write .test/build/OpenCity-windows.zip
    [string]$Songs,
    [switch]$NoSongs,
    [switch]$NoCheck     # make the build and stop
)
. (Join-Path $PSScriptRoot '_pack_radio.ps1')
Test-RadioTar
$songMark = if ($NoSongs) { " no songs" } else { "" }
. (Join-Path $PSScriptRoot '_platform.ps1')
if (-not (Test-Path $Godot) -and (Get-Command $Godot -ErrorAction SilentlyContinue)) { $Godot = (Get-Command $Godot).Source }
if (-not (Test-Path $Godot)) { "Godot was not found at $Godot. Pass yours:  -Godot `"C:\path\to\godot.exe`""; exit 1 }
if ($NoCheck -and $HeadlessCheck) { throw "Choose either -NoCheck or -HeadlessCheck" }
if ($RoomScript -and -not ($HeadlessCheck -or $NoCheck)) { throw "Shared slot requires single-copy mode" }
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test"
$src = Join-Path $out "build_src"
$dst = Join-Path $out "build\OpenCity$songMark"
$logs = Join-Path $out "build_logs"
foreach ($d in $src, $dst) { if (Test-Path $d) { Remove-Item $d -Recurse -Force } }
New-Item -ItemType Directory -Force $src, $dst, $logs | Out-Null
$failed = 0
function Say($ok, $what) {
    if (-not $ok) { $script:failed++ }
    "BUILD " + $(if ($ok) { "ok" } else { "FAIL" }) + ": $what"
}
function Run($exe, $name, $arguments, $seconds, [switch]$Shown) {
    if ($arguments -notcontains "--audio-driver") { $arguments = @("--audio-driver", "Dummy") + $arguments }
    $o = Join-Path $logs "$name.log"; $e = Join-Path $logs "$name.err"
    if ($RoomScript) {
        $limit = (Get-Date).AddMinutes(10)
        while (Get-Process -Name "Godot*","OpenCity*","blender" -ErrorAction SilentlyContinue) {
            if ((Get-Date) -gt $limit) { throw "Busy before $name" }
            Start-Sleep -Seconds 5
        }
        & python $RoomScript | Out-Host
        if ($LASTEXITCODE -ne 0 -or (Get-Process -Name "Godot*","OpenCity*","blender" -ErrorAction SilentlyContinue)) { throw "No slot for $name" }
    }
    if ($Shown) { $p = Start-Process $exe -ArgumentList $arguments -RedirectStandardOutput $o -RedirectStandardError $e -PassThru }
    else { $p = Start-Process $exe -ArgumentList $arguments -RedirectStandardOutput $o -RedirectStandardError $e -PassThru @hide }
    $null = $p.Handle      # (without this PowerShell forgets the exit code of a process it started)
    $p.WaitForExit($seconds * 1000) | Out-Null
    $done = $p.HasExited
    if (-not $done) { $p.Kill() }      # (started here, a moment ago, by this script)
    $p.WaitForExit()
    $done = $done -and $p.ExitCode -eq 0
    $lines = @(Get-Content $o -ErrorAction SilentlyContinue) + @(Get-Content $e -ErrorAction SilentlyContinue)
    return @{ done = $done; code = $p.ExitCode; lines = $lines; bad = @($lines | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|^ERROR' -and $_ -notmatch 'unref|PagedAllocator|BUG' }) }
}

# 1. What goes into the pack: the scripts, the project file, the icon. Leave art/ and preview/ out.
robocopy (Join-Path $proj "core") (Join-Path $src "core") /E /NFL /NDL /NJH /NJS /NP | Out-Null
robocopy (Join-Path $proj "tools") (Join-Path $src "tools") *.gd *.uid /NFL /NDL /NJH /NJS /NP | Out-Null
Copy-Item (Join-Path $proj "project.godot"), (Join-Path $proj "icon.svg"), (Join-Path $proj "icon.svg.import"), (Join-Path $proj "export_presets.cfg") $src
# Loose scenes and scripts also load other scenes, scripts, signs, sounds and models
# by res:// path. Some paths are assembled at runtime. Import the whole resource tree
# alongside core/, including its sidecars. Broadcast tracks are played from loose files.
robocopy (Join-Path $proj "mods") (Join-Path $src "mods") /E /XD radio off_air namelesswalaby /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "Could not stage mod resources" }
$preset = Join-Path $src "export_presets.cfg"
# all_resources covers the imported resources. FileAccess also reads raw JSON.
$cfg = (Get-Content $preset -Raw).Replace('exclude_filter="mods/*, ', 'exclude_filter="').Replace('include_filter=""', 'include_filter="*.json"')
if ($cfg -match 'exclude_filter="[^"]*mods/' -or $cfg -notmatch 'include_filter="\*\.json"') { throw "Unexpected resource filters in export preset" }
Set-Content $preset $cfg -Encoding ascii

# 2. Godot reads the copy once (its first import), then exports it.
$r = Run $Godot "import" @('--headless','--path',$src,'--import') 900
if (-not $r.done -or $r.bad.Count) { $r.bad | Select-Object -First 8; throw "Import failed (exit $($r.code), see $logs)" }
$exe = Join-Path $dst "OpenCity.exe"
$r = Run $Godot "export" @('--headless','--path',$src,'--export-release','Windows',$exe) 600
$pck = Join-Path $dst "OpenCity.pck"
$made = $r.done -and $r.bad.Count -eq 0 -and (Test-Path $exe) -and (Test-Path $pck)
Say $made ("Godot exported the program and its pack" + $(if ($made) { " ({0:n0} MB and {1:n1} MB)" -f ((Get-Item $exe).Length / 1MB), ((Get-Item $pck).Length / 1MB) } else { "" }))
if (-not $made) {
    $r.lines | Where-Object { $_ -match 'ERROR|template|preset' } | Select-Object -First 12 | ForEach-Object { "   $_" }
    "RESULT: FAIL"; exit 1
}

# 3. The game's content, loose, beside the program. Without the files the editor makes for itself.
robocopy (Join-Path $proj "mods") (Join-Path $dst "mods") /E /XD namelesswalaby /XF *.import *.uid /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "Could not copy loose mods" }
Install-Radio $dst (& git -C $proj rev-parse HEAD)
$modFiles = @(Get-ChildItem (Join-Path $dst "mods") -Recurse -File)
Say ($modFiles.Count -gt 50) ("mods/ is beside the program as loose files: {0} files, {1:n0} MB" -f $modFiles.Count, (($modFiles | Measure-Object Length -Sum).Sum / 1MB))

# 4. Godot's licence asks that its notice travels with every copy of the engine.
$lic = Join-Path $dst "licences"
New-Item -ItemType Directory -Force $lic | Out-Null
$from = Split-Path -Parent $Godot
$got = 0
foreach ($f in 'LICENSE.txt','COPYRIGHT.txt') {
    if (Test-Path (Join-Path $from $f)) { Copy-Item (Join-Path $from $f) (Join-Path $lic "godot-$f"); $got++ }
}
Say ($got -eq 2) "Godot's licence and third-party notices are in licences/ ($got of 2 found beside the editor)"
@"
Open City
=========
An open-source, open-world crime sandbox. Early and unfinished.

Start OpenCity.exe and choose "Host a game". A second copy, on this machine or another,
can "Join a game" at the host's address (port 24565). OpenCity.console.exe is the same
game with a console window that shows what it prints, for when something goes wrong.

Everything the game is made of is in the mods folder, as plain files: mods/base is the
game itself, mods/example is a small mod to copy from. Change a number in a .json file
and start the game again. A host and its guests need the same mods; the game says so
when they differ.

The game is built on the Godot engine; its licence and notices are in licences/.
The game's own licence is not settled yet.
"@ | Set-Content (Join-Path $dst "README.txt") -Encoding utf8

$all = @(Get-ChildItem $dst -Recurse -File)
"BUILD note: the build is {0} files, {1:n0} MB, in {2}" -f $all.Count, (($all | Measure-Object Length -Sum).Sum / 1MB), $dst
if ($Zip) {
    $zipPath = Join-Path $out "build\OpenCity-windows$songMark.zip"
    if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
    Compress-Archive -Path $dst -DestinationPath $zipPath
    "BUILD note: zipped to {0}, {1:n0} MB" -f $zipPath, ((Get-Item $zipPath).Length / 1MB)
}
if ($NoCheck) { if ($failed -eq 0) { "RESULT: PASS (made, not checked)"; exit 0 } else { "RESULT: FAIL ($failed)"; exit 1 } }

# 5. Does it start? With no window first.
foreach ($map in 'city','region') {
    $options = @('--headless','--','--host',"--port=$Port",'--dump=8')
    $options += "--map=base:$map"
    $r = Run $exe "load_$map" $options 240
    $objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
    $mods = "" + ($r.lines | Where-Object { $_ -like 'Mods:*loaded*' } | Select-Object -First 1)
    $beside = $mods.Contains(($dst -replace '\\','/') + '/mods')
    $errors = @($r.lines | Where-Object { $_ -match 'ERROR|Parse Error|^Mods: refused' })
    $loaded = @($r.lines | Where-Object { $_ -match '^LOAD fixed=311 roaming=(6[6-9]|[78][0-9]) ' })
    # The region starts with fewer fixed objects than the city. Its walkers vary.
    $ok = $r.done -and $errors.Count -eq 0 -and $beside -and $mods.Contains(', 0 refused,') -and ($r.lines -contains "MAP base:$map")
    if ($map -eq 'region') {
        $ok = $ok -and $objects -gt 0 -and ($r.lines -match '^LOAD fixed=[1-9]\d* roaming=\d+ .*players=1$')
    }
    if ($map -eq 'city') { $ok = $ok -and $loaded.Count -gt 0 -and $objects -gt 100 }
    Say $ok ("{0} from loose mods: {1} objects, [{2}], {3} errors" -f $map, $objects, $mods, $errors.Count)
    $errors | Select-Object -First 8 | ForEach-Object { "   $_" }
}
if ($HeadlessCheck) {
    if ($failed) { "RESULT: FAIL ($failed)"; exit 1 }
    "RESULT: PASS (headless city and region)"; exit 0
}

# 6. In a window.
$r = Run $exe "window" @('--','--host',"--port=$Port",'--dump=8') 120 -Shown
$objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100) "it starts in a window: $objects objects listed, $($r.bad.Count) errors"
$r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }

# 7. The two-copy test, both copies run from the build.
$test = & powershell -NoProfile -File (Join-Path $proj "tools\test.ps1") -Game $exe -Port $Port
$test | Set-Content (Join-Path $logs "test.log")
$checks = @($test | Where-Object { $_ -like 'CHECK ok*' }).Count
$bad = @($test | Where-Object { $_ -like 'CHECK FAIL*' })
Say (($test | Select-Object -Last 1) -eq 'RESULT: PASS') "the two-copy test passes on the build: $checks checks ok, $($bad.Count) failed"
$bad | Select-Object -First 5 | ForEach-Object { "   " + $_.Substring(0, [math]::Min(160, $_.Length)) }
$test | Where-Object { $_ -like 'MISMATCHES*' -or $_ -like 'ERRORS*' } | ForEach-Object { "   $_" }

# 8. Somebody with the build hosts; somebody running the project from the editor joins.
# The guest writes its lists after nine seconds and stays until the host quits.
# Allow 200 seconds for loading, then time to write both lists before the host leaves.
$hostLog = Join-Path $logs "mix_host.log"
$h = Start-Process $exe -ArgumentList '--headless','--audio-driver','Dummy','--','--host',"--port=$Port",'--map=base:region','--dump=240' -RedirectStandardOutput $hostLog -RedirectStandardError (Join-Path $logs "mix_host.err") -PassThru @hide
$null = $h.Handle
$joined = $false
$mm = ""
$seen = 0
try {
    $deadline = (Get-Date).AddSeconds(200)
    while (-not $h.HasExited -and (Get-Date) -lt $deadline) {
        if (Select-String -Path $hostLog -Pattern '^HOSTING ' -Quiet) {
            # The guest uses the same staged loose mods as the host.
            $guest = Run $exe "mix_guest" @('--headless','--audio-driver','Dummy','--','--join=127.0.0.1',"--port=$Port",'--map=base:region','--dump=9') 280
            $mm = "" + ($guest.lines | Where-Object { $_ -like 'MODCHECK*' } | Select-Object -First 1)
            $seen = @($guest.lines | Where-Object { $_ -like 'DUMP *' }).Count
            $joined = $guest.done -and $guest.bad.Count -eq 0 -and $h.WaitForExit(30000) -and $h.ExitCode -eq 0
            break
        }
        Start-Sleep -Milliseconds 100
    }
} finally {
    if (-not $h.HasExited) { $h.Kill(); $h.WaitForExit() }
}
$hostErrors = @(Select-String -Path $hostLog,(Join-Path $logs "mix_host.err") -Pattern 'ERROR|Parse Error')
$both = Select-String -Path $hostLog -Pattern '^LOAD .*players=2$' -Quiet
Say ($joined -and $hostErrors.Count -eq 0 -and $both -and $mm -eq 'MODCHECK ok' -and $seen -gt 100 -and ($guest.lines -match '^LOAD .*players=2$')) "a guest run from the build joins a host run from the build and has the same mods: [$mm], the guest listed $seen objects"

# 9. The build moved somewhere else (a folder with a space in its name), with a new mod
# dropped into its mods folder: one small JSON file that adds one thing to spawn.
$moved = Join-Path $out "build moved\Open City"
if (Test-Path (Split-Path -Parent $moved)) { Remove-Item (Split-Path -Parent $moved) -Recurse -Force }
New-Item -ItemType Directory -Force $moved | Out-Null
robocopy $dst $moved /E /NFL /NDL /NJH /NJS /NP | Out-Null
$new = Join-Path $moved "mods\dropped_in"
New-Item -ItemType Directory -Force (Join-Path $new "props") | Out-Null
'{ "id": "dropped_in", "name": "Dropped in by tools/build.ps1", "version": "1" }' | Set-Content (Join-Path $new "mod.json") -Encoding ascii
'{ "name": "Test Cube", "shape": "box", "size": [1, 1, 1], "color": "#40c0ff", "mass": 5 }' | Set-Content (Join-Path $new "props\test_cube.json") -Encoding ascii
$r = Run (Join-Path $moved "OpenCity.exe") "moved" @('--headless','--audio-driver','Dummy','--','--host',"--port=$Port",'--map=base:region','--dump=8') 240
$m2 = "" + ($r.lines | Where-Object { $_ -like 'Mods:* loaded,*' } | Select-Object -First 1)
$counts = '^Mods: (\d+) loaded, (\d+) spawnable things, \d+ maps, 0 refused, from '
$before = [regex]::Match($mods, $counts)
$after = [regex]::Match($m2, $counts)
$added = $before.Success -and $after.Success -and
    [int]$after.Groups[1].Value -eq [int]$before.Groups[1].Value + 1 -and
    [int]$after.Groups[2].Value -eq [int]$before.Groups[2].Value + 1
$objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100 -and $added -and $m2.Contains(($moved -replace '\\','/') + '/mods') -and ($r.lines -contains "MAP base:region")) "moved to a folder with a space in its name and given a new mod, it loads it: [$m2], $objects objects, $($r.bad.Count) errors"
$r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }
Remove-Item (Split-Path -Parent $moved) -Recurse -Force

if ($failed -eq 0) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL ($failed)"; exit 1
