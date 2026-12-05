# Makes a build of the game that runs without the Godot editor (Windows, 64-bit), in
# .test/build/OpenCity/:
#     OpenCity.exe            the game
#     OpenCity.console.exe    the same, started with a console window that shows what it prints
#     OpenCity.pck            the scripts in core/ and tools/, and the models block scenes use, packed
#     mods/                   the base game and the example mod, as the same loose files as here
#     licences/               Godot's own licence and notices
# The base game stays a mod in the build: nothing in mods/ is packed, so whoever has the
# build can change a number in a JSON file or drop a folder into mods/ and start it again.
# The export itself runs on a small copy of the project (.test/build_src/) so that the
# project's own .godot folder, which an open editor is using, is never touched.
# Needs the export templates for your Godot version (Editor > Manage Export Templates).
# Then it checks the build: it starts with no window and in a window, the two-copy test
# passes on it, and a guest run from the project can join a host run from the build.
# Usage:  powershell -File tools/build.ps1 [-Zip] [-NoCheck]
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [switch]$Zip,        # also write .test/build/OpenCity-windows.zip
    [switch]$NoCheck     # make the build and stop
)
. (Join-Path $PSScriptRoot '_platform.ps1')
if (-not (Test-Path $Godot)) { "Godot was not found at $Godot. Pass yours:  -Godot `"C:\path\to\godot.exe`""; exit 1 }
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test"
$src = Join-Path $out "build_src"
$dst = Join-Path $out "build\OpenCity"
$logs = Join-Path $out "build_logs"
foreach ($d in $src, $dst) { if (Test-Path $d) { Remove-Item $d -Recurse -Force } }
New-Item -ItemType Directory -Force $src, $dst, $logs | Out-Null
$failed = 0
function Say($ok, $what) {
    if (-not $ok) { $script:failed++ }
    "BUILD " + $(if ($ok) { "ok" } else { "FAIL" }) + ": $what"
}
function Run($exe, $name, $arguments, $seconds, [switch]$Shown) {
    $o = Join-Path $logs "$name.log"; $e = Join-Path $logs "$name.err"
    if ($Shown) { $p = Start-Process $exe -ArgumentList $arguments -RedirectStandardOutput $o -RedirectStandardError $e -PassThru }
    else { $p = Start-Process $exe -ArgumentList $arguments -RedirectStandardOutput $o -RedirectStandardError $e -PassThru @hide }
    $p.WaitForExit($seconds * 1000) | Out-Null
    $done = $p.HasExited
    if (-not $done) { $p.Kill() }      # (started here, a moment ago, by this script)
    $lines = @(Get-Content $o -ErrorAction SilentlyContinue) + @(Get-Content $e -ErrorAction SilentlyContinue)
    return @{ done = $done; lines = $lines; bad = @($lines | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|^ERROR' -and $_ -notmatch 'unref|PagedAllocator|BUG' }) }
}

# 1. What goes into the pack: the scripts, the project file, the icon. Not mods/, art/ or preview/.
robocopy (Join-Path $proj "core") (Join-Path $src "core") /E /NFL /NDL /NJH /NJS /NP | Out-Null
robocopy (Join-Path $proj "tools") (Join-Path $src "tools") *.gd *.uid /NFL /NDL /NJH /NJS /NP | Out-Null
Copy-Item (Join-Path $proj "project.godot"), (Join-Path $proj "icon.svg"), (Join-Path $proj "icon.svg.import"), (Join-Path $proj "export_presets.cfg") $src
# A block that is a Godot scene (mods/<mod>/blocks/<name>.tscn) stays loose with the rest of
# mods/, but the models it is assembled from have to be read by Godot's importer (that is
# what makes their walls solid), so those go into the pack, at the path the scene names.
$sceneModels = @()
foreach ($scene in @(Get-ChildItem (Join-Path $proj "mods") -Recurse -Filter *.tscn | Where-Object { $_.Directory.Name -eq 'blocks' })) {
    foreach ($m in [regex]::Matches((Get-Content $scene.FullName -Raw), 'path="res://([^"]+\.(glb|gltf))"')) { $sceneModels += $m.Groups[1].Value }
}
$sceneModels = @($sceneModels | Sort-Object -Unique)
foreach ($rel in $sceneModels) {
    $to = Join-Path $src $rel
    New-Item -ItemType Directory -Force (Split-Path -Parent $to) | Out-Null
    Copy-Item (Join-Path $proj $rel) $to
    if (Test-Path ((Join-Path $proj $rel) + ".import")) { Copy-Item ((Join-Path $proj $rel) + ".import") ($to + ".import") }
}
# (the project's own preset leaves mods/ out of a pack; this copy holds only those models)
$preset = Join-Path $src "export_presets.cfg"
(Get-Content $preset -Raw) -replace 'exclude_filter="mods/\*, ', 'exclude_filter="' | Set-Content $preset -Encoding ascii
"BUILD note: {0} models used by block scenes go into the pack: {1}" -f $sceneModels.Count, ($sceneModels -join ', ')

# 2. Godot reads the copy once (its first import), then exports it.
$r = Run $Godot "import" @('--headless','--path',$src,'--import') 300
$exe = Join-Path $dst "OpenCity.exe"
$r = Run $Godot "export" @('--headless','--path',$src,'--export-release','Windows',$exe) 600
$pck = Join-Path $dst "OpenCity.pck"
$made = (Test-Path $exe) -and (Test-Path $pck)
Say $made ("Godot exported the program and its pack" + $(if ($made) { " ({0:n0} MB and {1:n1} MB)" -f ((Get-Item $exe).Length / 1MB), ((Get-Item $pck).Length / 1MB) } else { "" }))
if (-not $made) {
    $r.lines | Where-Object { $_ -match 'ERROR|template|preset' } | Select-Object -First 12 | ForEach-Object { "   $_" }
    "RESULT: FAIL"; exit 1
}

# 3. The game's content, loose, beside the program. Without the files the editor makes for itself.
robocopy (Join-Path $proj "mods") (Join-Path $dst "mods") /E /XF *.import *.uid /NFL /NDL /NJH /NJS /NP | Out-Null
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
    $zipPath = Join-Path $out "build\OpenCity-windows.zip"
    if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
    Compress-Archive -Path $dst -DestinationPath $zipPath
    "BUILD note: zipped to {0}, {1:n0} MB" -f $zipPath, ((Get-Item $zipPath).Length / 1MB)
}
if ($NoCheck) { if ($failed -eq 0) { "RESULT: PASS (made, not checked)"; exit 0 } else { "RESULT: FAIL ($failed)"; exit 1 } }

# 5. Does it start? With no window first.
$r = Run $exe "load" @('--headless','--','--host','--dump=8') 120
$objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
$mods = "" + ($r.lines | Where-Object { $_ -like 'Mods:*' } | Select-Object -First 1)
$beside = $mods -like ('*' + ($dst -replace '\\','/') + '/mods*')
Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100 -and $beside) "it starts with no window and builds the town from the mods beside it: $objects objects listed, [$mods], $($r.bad.Count) errors"
$r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }

# 6. In a window.
$r = Run $exe "window" @('--','--host','--dump=8') 120 -Shown
$objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100) "it starts in a window: $objects objects listed, $($r.bad.Count) errors"
$r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }

# 7. The two-copy test, both copies run from the build.
$test = & powershell -NoProfile -File (Join-Path $proj "tools\test.ps1") -Game $exe
$test | Set-Content (Join-Path $logs "test.log")
$checks = @($test | Where-Object { $_ -like 'CHECK ok*' }).Count
$bad = @($test | Where-Object { $_ -like 'CHECK FAIL*' })
Say (($test | Select-Object -Last 1) -eq 'RESULT: PASS') "the two-copy test passes on the build: $checks checks ok, $($bad.Count) failed"
$bad | Select-Object -First 5 | ForEach-Object { "   " + $_.Substring(0, [math]::Min(160, $_.Length)) }
$test | Where-Object { $_ -like 'MISMATCHES*' -or $_ -like 'ERRORS*' } | ForEach-Object { "   $_" }

# 8. Somebody with the build hosts; somebody running the project from the editor joins.
$h = Start-Process $exe -ArgumentList '--headless','--','--host','--dump=14' -RedirectStandardOutput (Join-Path $logs "mix_host.log") -RedirectStandardError (Join-Path $logs "mix_host.err") -PassThru @hide
Start-Sleep -Seconds 2
$g = Start-Process $Godot -ArgumentList '--headless','--path',$proj,'--','--join=127.0.0.1','--dump=9' -RedirectStandardOutput (Join-Path $logs "mix_guest.log") -RedirectStandardError (Join-Path $logs "mix_guest.err") -PassThru @hide
$h.WaitForExit(40000) | Out-Null; $g.WaitForExit(15000) | Out-Null
if (-not $h.HasExited) { $h.Kill() }; if (-not $g.HasExited) { $g.Kill() }
$mm = "" + (Get-Content (Join-Path $logs "mix_guest.log") -ErrorAction SilentlyContinue | Where-Object { $_ -like 'MODCHECK*' } | Select-Object -First 1)
$seen = @(Get-Content (Join-Path $logs "mix_guest.log") -ErrorAction SilentlyContinue | Where-Object { $_ -like 'DUMP *' }).Count
Say ($mm -like 'MODCHECK ok*' -and $seen -gt 100) "a guest run from the project joins a host run from the build and has the same mods: [$mm], the guest listed $seen objects"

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
$before = 0; if ($mods -match '(\d+) spawnable') { $before = [int]$Matches[1] }
$r = Run (Join-Path $moved "OpenCity.exe") "moved" @('--headless','--','--host','--dump=8') 120
$m2 = "" + ($r.lines | Where-Object { $_ -like 'Mods:*' } | Select-Object -First 1)
$after = 0; if ($m2 -match '(\d+) spawnable') { $after = [int]$Matches[1] }
$objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
Say ($r.done -and $r.bad.Count -eq 0 -and $objects -gt 100 -and $m2 -like 'Mods: 3 loaded*' -and $after -eq $before + 1) "moved to a folder with a space in its name and given a new mod, it loads it: [$m2], $objects objects, $($r.bad.Count) errors"
$r.bad | Select-Object -First 8 | ForEach-Object { "   $_" }
Remove-Item (Split-Path -Parent $moved) -Recurse -Force

if ($failed -eq 0) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL ($failed)"; exit 1
