# Tries what the Windows launcher (launcher/OpenCity.bat) does when Godot stops getting the game
# ready before it has read every model. That happened on 2026-12-28: Godot ended after 542 of 797
# models, the launcher started the game anyway, and 255 models (whole buildings) were missing.
#
# Nothing is fetched from outside. A small stand-in game is made from a few of this checkout's
# models and served from this machine in place of GitHub. Godot is the one named by GODOT (the
# editor program, which is what --import needs); a stand-in beside it (tools/launcher_whole_stub.cs,
# built here with Windows' own C# compiler) lets Godot finish and then takes away the ".import"
# files of some models, which is what an import that stopped early leaves behind.
#
# What it tries:
#   1. a first start from an empty folder whose first import stops early: it must end with no
#      model waiting, and say it asked Godot again;
#   2. a start with nothing new: Godot is not run;
#   3. a copy that already has models waiting and no mark to prepare (a player's copy from before
#      this fix): the next start must mend it;
#   4. an update that can only come as the whole zip (one model changed, one gone, one new): no
#      model waiting, and the files Godot made for the models that did not change are still there;
#   5. a model Godot never gets ready: the launcher must stop asking, say how many are missing,
#      keep its mark and still start.
# The game itself is not started (OC_NO_START). Ends LAUNCHERWHOLE: PASS or FAIL (exit code 1).
#
#   $env:GODOT = '<the Godot 4.7 editor program>'
#   powershell -File tools/launcher_whole.ps1                      (about two minutes; no copy of the game may be running)
#   powershell -File tools/launcher_whole.ps1 -Launcher <a .bat>   another launcher instead: an older one must FAIL here
#   OC_TEST_DIR=<folder>   where it works (default: .test\launcher_whole under this checkout). A new folder each run.
param([string]$Launcher = '')

$ErrorActionPreference = 'Stop'
$proj = Split-Path -Parent $PSScriptRoot
if (-not $Launcher) { $Launcher = Join-Path $proj 'launcher\OpenCity.bat' }
$Launcher = (Resolve-Path -LiteralPath $Launcher).Path
$godot = $env:GODOT
if (-not $godot -or -not (Test-Path -LiteralPath $godot)) { 'LAUNCHERWHOLE: NOT RUN, set GODOT to the Godot editor program'; exit 2 }
$running = @(Get-CimInstance Win32_Process -Filter "Name like 'godot%' or Name like 'OpenCity%'" | Where-Object { $_.CommandLine -notmatch '--editor(\s|$)' })
if ($running.Count -gt 0) { 'LAUNCHERWHOLE: NOT RUN, a copy of the game or of Godot is running'; exit 2 }
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path $csc)) { "LAUNCHERWHOLE: NOT RUN, the C# compiler was not found"; exit 2 }
$py = 'python'
if (-not (Get-Command $py -ErrorAction SilentlyContinue)) { $py = 'py' }

$base = $(if ($env:OC_TEST_DIR) { $env:OC_TEST_DIR } else { Join-Path $proj '.test\launcher_whole' })
$T = Join-Path $base (Get-Date -Format 'HHmmss')
$serve = Join-Path $T 'serve'
$Version = '4.7.2-stable'
$Port = 8791
$failed = 0
function Check($ok, $text) { if ($ok) { "LAUNCHERWHOLE ok: $text" } else { "LAUNCHERWHOLE FAIL: $text"; $script:failed++ } }

# --- the stand-in game: ten small models whose ".import" is not in the repository, two of them painted
# (a painted model has its picture inside it, which Godot unpacks beside it) ---
$models = Join-Path $proj 'mods\base\models'
$plain = @(Get-ChildItem -LiteralPath $models -Filter '*.glb' | Where-Object { $_.Name -notmatch '_painted' -and -not (Test-Path -LiteralPath ($_.FullName + '.import')) } | Sort-Object Length | Select-Object -First 9)
$painted = @(Get-ChildItem -LiteralPath $models -Filter '*_painted_far.glb' | Where-Object { -not (Test-Path -LiteralPath ($_.FullName + '.import')) } | Sort-Object Length | Select-Object -First 3)
if ($plain.Count -lt 9 -or $painted.Count -lt 3) { 'LAUNCHERWHOLE: NOT RUN, this checkout has too few models without a committed .import to build the stand-in game from'; exit 2 }
$A = 'a' * 40; $B = 'b' * 40
function Make-Game($sha, $gameVersion, $names) {
    $root = Join-Path $T "src\game-$sha"
    $m = Join-Path $root 'mods\base\models'
    New-Item -ItemType Directory -Force $m | Out-Null
    Set-Content -LiteralPath (Join-Path $root 'project.godot') -Encoding ASCII -Value @"
config_version=5

[application]
config/name="Open City launcher test"
config/version="$gameVersion"
"@
    Set-Content -LiteralPath (Join-Path $root 'launcher.json') -Encoding ASCII -Value "{ `"godot`": `"$Version`" }"
    foreach ($n in $names.Keys) { Copy-Item -LiteralPath $names[$n] -Destination (Join-Path $m $n) }
    # A folder Godot does not read: a model in it must never be counted as waiting.
    $skip = Join-Path $root 'art'
    New-Item -ItemType Directory -Force $skip | Out-Null
    Set-Content -LiteralPath (Join-Path $skip '.gdignore') -Encoding ASCII -Value ''
    Copy-Item -LiteralPath $plain[0].FullName -Destination (Join-Path $skip 'not_read.glb')
    $zipDir = Join-Path $serve 'site\t\game\archive'
    New-Item -ItemType Directory -Force $zipDir | Out-Null
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::CreateFromDirectory($root, (Join-Path $zipDir "$sha.zip"), [IO.Compression.CompressionLevel]::Fastest, $true)
    $raw = Join-Path $serve "raw\t\game\$sha"
    New-Item -ItemType Directory -Force $raw | Out-Null
    Copy-Item -LiteralPath (Join-Path $root 'project.godot') -Destination $raw
}
$first = [ordered]@{}
foreach ($f in $plain[0..7]) { $first[$f.Name] = $f.FullName }
foreach ($f in $painted[0..1]) { $first[$f.Name] = $f.FullName }
$changed = $plain[1].Name          # in the second version this model is another model's bytes
$gone = $plain[2].Name             # and this one is no longer part of the game
$added = $plain[8].Name            # and this one is new
$second = [ordered]@{}
foreach ($n in $first.Keys) { if ($n -ne $gone) { $second[$n] = $first[$n] } }
$second[$changed] = $plain[3].FullName
$second[$added] = $plain[8].FullName
$second[$painted[2].Name] = $painted[2].FullName
Make-Game $A '0.900' $first
Make-Game $B '0.901' $second
$commits = Join-Path $serve 'api\repos\t\game\commits'
New-Item -ItemType Directory -Force $commits | Out-Null
function Newest($sha) { [IO.File]::WriteAllText((Join-Path $commits 'main'), $sha) }

# --- the tester's folder, with Godot already in it (so nothing has to be fetched) and the stand-in as its console program ---
$home1 = Join-Path $T "a tester's folder"
$files = Join-Path $home1 'OpenCityFiles'
$game = Join-Path $files 'game'
$gdir = Join-Path $files "godot\$Version"
New-Item -ItemType Directory -Force $gdir | Out-Null
Copy-Item -LiteralPath $godot -Destination (Join-Path $gdir "Godot_v${Version}_win64.exe")
$stub = Join-Path $gdir "Godot_v${Version}_win64_console.exe"
$said = & $csc /nologo /target:exe /platform:anycpu /optimize+ "/out:$stub" (Join-Path $proj 'tools\launcher_whole_stub.cs') 2>&1
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $stub)) { $said | ForEach-Object { "   $_" }; 'LAUNCHERWHOLE: FAIL (the stand-in did not compile)'; exit 1 }
$plan = Join-Path $T 'plan.txt'

# --- the stand-in for GitHub ---
$server = Start-Process -FilePath $py -ArgumentList @('-m', 'http.server', "$Port", '--bind', '127.0.0.1', '--directory', "`"$serve`"") -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $T 'server.out') -RedirectStandardError (Join-Path $T 'server.err')
Start-Sleep -Seconds 2

$old = @{}
$set = @{
    OC_SELF = $Launcher; OC_HOME = $home1; OC_REPO = 't/game'; OC_BRANCH = 'main'; OC_NO_START = '1'
    OC_SITE = "http://127.0.0.1:$Port/site"; OC_RAW = "http://127.0.0.1:$Port/raw"; OC_API = "http://127.0.0.1:$Port/api"
    OC_GODOT_SITE = "http://127.0.0.1:$Port/godot"; OC_TEST_PLAN = $plan
    # (Godot keeps its own settings and caches off the system drive's user folders for the length of the test.)
    APPDATA = (Join-Path $T 'appdata'); LOCALAPPDATA = (Join-Path $T 'localappdata'); TEMP = (Join-Path $T 'tmp'); TMP = (Join-Path $T 'tmp')
}
foreach ($d in 'appdata', 'localappdata', 'tmp') { New-Item -ItemType Directory -Force (Join-Path $T $d) | Out-Null }
foreach ($k in $set.Keys) { $old[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $set[$k]) }

$step = 0
function Start-Launcher($what) {
    # The way the .bat hands itself to PowerShell. What it says is kept, and returned.
    $script:step++
    $ErrorActionPreference = 'Continue'      # (a line the launcher's PowerShell writes as an error must not stop the test)
    $out = & powershell -NoProfile -ExecutionPolicy Bypass -Command 'Invoke-Expression (Get-Content -Raw -LiteralPath $env:OC_SELF)' 2>&1 | Out-String
    $script:code = $LASTEXITCODE
    [IO.File]::WriteAllText((Join-Path $T "said_$($script:step).txt"), "== $what (exit code $($script:code))`r`n$out")
    return $out
}
function Waiting { @(Get-ChildItem -LiteralPath (Join-Path $game 'mods') -Recurse -Filter '*.glb' | Where-Object { -not (Test-Path -LiteralPath ($_.FullName + '.import')) }).Count }
function Plan($lines) { if (Test-Path "$plan.go") { Remove-Item "$plan.go" -Force }; Set-Content -LiteralPath $plan -Encoding ASCII -Value $lines }
function Goes { if (Test-Path "$plan.go") { [int](Get-Content -Raw "$plan.go").Trim() } else { 0 } }
$mark = Join-Path $files 'prepare.txt'
$modelsIn = Join-Path $game 'mods\base\models'

try {
    # 1. A first start from an empty folder. The first import "stops early": four models are left without their .import.
    Newest $A
    $short = @($first.Keys)[2..5]
    Plan @($short | ForEach-Object { "1|mods/base/models/$_.import" })
    $out = Start-Launcher 'a first start, the first import stopping early'
    $w = Waiting
    Check ($code -eq 0 -and $w -eq 0 -and -not (Test-Path $mark)) "a first start whose import stops early ends with no model waiting (waiting: $w, Godot was asked $(Goes) times, the mark is $(if (Test-Path $mark) { 'still there' } else { 'gone' }))"
    Check ((Goes) -ge 2 -and $out -match 'asking Godot again') 'and the window says Godot is being asked again'
    Check (-not (Test-Path (Join-Path $game 'art\not_read.glb.import'))) 'a model in a folder Godot does not read is not prepared and not counted'
    $unpacked = @(Get-ChildItem -LiteralPath $modelsIn -Filter '*.png')
    Check ($unpacked.Count -ge 2) "Godot unpacked the painted models' pictures beside them ($($unpacked.Count) pictures)"

    # 2. Nothing new: Godot is not run.
    Plan @()
    $out = Start-Launcher 'a start with nothing new'
    Check ($code -eq 0 -and (Goes) -eq 0 -and (Waiting) -eq 0) "a start with nothing new does not run Godot (it ran $(Goes) times)"

    # 3. A copy from before the fix: models waiting, and no mark to prepare.
    foreach ($n in $short[0..2]) { Remove-Item -LiteralPath (Join-Path $modelsIn "$n.import") -Force }
    $out = Start-Launcher 'a copy with three models waiting and no mark'
    $w = Waiting
    Check ($code -eq 0 -and $w -eq 0 -and (Goes) -ge 1) "a copy that has models waiting and no mark is mended at the next start (waiting: $w, Godot ran $(Goes) times)"

    # 4. A newer version that can only come as the whole zip (no list of its files is served).
    $keep = @($first.Keys | Where-Object { $_ -ne $changed -and $_ -ne $gone })
    $before = @{}
    foreach ($n in $keep) { $before[$n] = (Get-Item -LiteralPath (Join-Path $modelsIn "$n.import")).LastWriteTimeUtc }
    $pictures = @($unpacked | ForEach-Object { $_.Name })
    Newest $B
    Plan @()
    $out = Start-Launcher 'an update that comes as the whole zip'
    $w = Waiting
    Check ($code -eq 0 -and $out -match 'whole game is fetched' -and $w -eq 0 -and -not (Test-Path $mark)) "an update that comes as the whole zip ends with no model waiting (waiting: $w)"
    $carried = @($keep | Where-Object { (Test-Path -LiteralPath (Join-Path $modelsIn "$_.import")) -and (Get-Item -LiteralPath (Join-Path $modelsIn "$_.import")).LastWriteTimeUtc -eq $before[$_] }).Count
    Check ($carried -eq $keep.Count -and $out -match 'kept \d+ of the files Godot had made') "the .import files of the $($keep.Count) models that did not change were carried over, not made again ($carried carried)"
    $stillThere = @($pictures | Where-Object { Test-Path -LiteralPath (Join-Path $modelsIn $_) }).Count
    Check ($stillThere -eq $pictures.Count) "and so were the pictures Godot had unpacked from them ($stillThere of $($pictures.Count))"
    Check (-not (Test-Path -LiteralPath (Join-Path $modelsIn $gone)) -and -not (Test-Path -LiteralPath (Join-Path $modelsIn "$gone.import"))) 'the model that is no longer part of the game is gone, and its .import with it'
    Check ((Test-Path -LiteralPath (Join-Path $modelsIn "$changed.import")) -and (Test-Path -LiteralPath (Join-Path $modelsIn "$added.import"))) 'the changed model and the new one were prepared'
    $again = @(Select-String -LiteralPath (Join-Path $files 'prepare.log') -Pattern 'reimport.*\.glb' -ErrorAction SilentlyContinue).Count
    "LAUNCHERWHOLE note: after that update Godot read $again models again, of $($second.Count)"

    # 5. A model Godot never gets ready (its .import is taken away after every go).
    $never = $keep[0]
    Remove-Item -LiteralPath (Join-Path $modelsIn "$never.import") -Force
    Plan @("*|mods/base/models/$never.import")
    $out = Start-Launcher 'a model that never gets ready'
    $w = Waiting
    Check ($code -eq 0 -and $w -eq 1 -and (Goes) -ge 1 -and (Goes) -le 3) "a model Godot never gets ready does not keep the launcher asking for ever (asked $(Goes) times, waiting: $w)"
    Check ((Test-Path $mark) -and $out -match 'NOT whole' -and $out -match '1 model') 'the window says plainly that one model is missing, and the mark stays for the next start'
    Check ($out -match 'Ready\.') 'and the game is still started'
} finally {
    foreach ($k in $set.Keys) { [Environment]::SetEnvironmentVariable($k, $old[$k]) }
    try { Stop-Process -Id $server.Id -Force } catch {}
}
"LAUNCHERWHOLE note: what each start said is in $T (said_1.txt to said_$step.txt)"
if ($failed -eq 0) { 'LAUNCHERWHOLE: PASS'; exit 0 }
"LAUNCHERWHOLE: FAIL ($failed)"; exit 1
