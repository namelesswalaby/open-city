# Makes the copy of the game a player is given (Windows, 64-bit), in .test/pack/OpenCity/:
#     OpenCity.exe      Godot's own program as Godot publishes it, signed by its makers, renamed
#     project.godot, core/, mods/, tools/ ...   the game's files as they are in the repository
#     .godot/           what Godot worked out about the files, so the first start is quick
#     install.json      where this copy came from: the repository, the branch, the commit
#     licences/, README.txt
# Started with a double-click, OpenCity.exe finds the game beside itself. From then on the
# game keeps itself up to date from its title screen (core/updater.gd): no launcher, no
# script, and no program is ever downloaded, only the game's files.
# What a player's copy leaves out is listed in launcher.json ("leave_out").
# Godot's program is the official one, fetch Godot_v<version>_win64.exe.zip from
# Godot's releases on GitHub once and unpack it into .test/godot_official/, or pass -Godot.
# A copy follows the branch "approved" by default (item 721; walaby, 2026-12-20, asked whether
# handed-out copies should update to whatever was pushed last: "Pinned by default"): it updates only
# to a build walaby has approved, when he (or Claude on his word, never on its own) moves that
# branch to it: git push origin <sha>:refs/heads/approved. Until the branch exists, a copy says it
# is the newest. -FollowMain makes the old kind, following the tip of main (for testers).
# -Pinned makes a copy that stays at its commit (item 501, for a playtest: every player on one
# build): no install.json, so core/updater.gd asks nobody and fetches nothing, and the zip
# carries the commit in its name (OpenCity-windows-<sha7>.zip). Give it an -Out of its own:
# the default folder is wiped by every run, and its update.log with it.
# Usage:  powershell -File tools/pack.ps1 [-Zip] [-Pinned | -FollowMain] [-NoCheck] [-Port <n>] [-Commit <sha>] [-Out <folder>]
param(
    [string]$Godot = "",
    [string]$Commit = "HEAD",
    [string]$Out = "",
    [string]$Repo = "namelesswalaby/open-city",
    [string]$Branch = "approved",   # the branch the copy follows (item 721); -FollowMain for "main"
    [ValidateRange(1,65535)][int]$Port = 24565,   # the port the load check hosts on
    [switch]$Zip,       # also write OpenCity-windows.zip beside the folder
    [switch]$Pinned,     # a copy that never updates itself: no install.json
    [switch]$FollowMain, # the old kind: follows the tip of main
    [string]$Songs,
    [switch]$NoSongs,
    [switch]$NoCheck
)
. (Join-Path $PSScriptRoot '_pack_radio.ps1')
Test-RadioTar
$songMark = if ($NoSongs) { " no songs" } else { "" }
$ErrorActionPreference = 'Stop'
if ($FollowMain) { $Branch = "main" }
$proj = Split-Path -Parent $PSScriptRoot
$conf = Get-Content -Raw (Join-Path $proj "launcher.json") | ConvertFrom-Json
if (-not $Godot) { $Godot = Join-Path $proj (".test\godot_official\Godot_v{0}_win64.exe" -f $conf.godot) }
if (-not (Test-Path $Godot)) { "PACK FAIL: Godot's own program was not found at $Godot (see the top of this file)"; "RESULT: FAIL"; exit 1 }
if (-not $Out) { $Out = Join-Path $proj ".test\pack\OpenCity" }
$failed = 0
function Say($ok, $what) { if (-not $ok) { $script:failed++ }; "PACK " + $(if ($ok) { "ok" } else { "FAIL" }) + ": $what" }
function Run($arguments, $seconds, $log, $from) {
    $arguments = @("--audio-driver", "Dummy") + $arguments
    $p = Start-Process (Join-Path $Out "OpenCity.exe") -ArgumentList $arguments -WorkingDirectory $from -RedirectStandardOutput $log -RedirectStandardError "$log.err" -PassThru -WindowStyle Hidden
    $null = $p.Handle      # (without this PowerShell forgets the exit code of a process it started)
    $p.WaitForExit($seconds * 1000) | Out-Null
    $done = $p.HasExited
    if (-not $done) { $p.Kill() }      # (started here, a moment ago, by this script)
    return @{ done = $done; code = $(if ($done) { $p.ExitCode } else { -1 }); lines = @(Get-Content $log -ErrorAction SilentlyContinue) + @(Get-Content "$log.err" -ErrorAction SilentlyContinue) }
}

if ($NoSongs -and -not $Out.EndsWith($songMark)) { $Out += $songMark }
if (Test-Path $Out) { Remove-Item $Out -Recurse -Force }
New-Item -ItemType Directory -Force $Out | Out-Null
$logs = Join-Path (Split-Path -Parent $Out) "logs"
New-Item -ItemType Directory -Force $logs | Out-Null

# 1. The game's files as that commit has them, less what a player's copy leaves out.
$sha = (& git -C $proj rev-parse $Commit).Trim()
$tar = Join-Path $env:SystemRoot 'System32\tar.exe'
$archive = Join-Path (Split-Path -Parent $Out) "files.zip"
& git -C $proj archive --format=zip -o $archive $sha
& $tar -xf $archive -C $Out
if ($LASTEXITCODE) { throw "Could not unpack the game" }
Remove-Item $archive -Force
foreach ($skip in $conf.leave_out) {
    $at = Join-Path $Out ($skip.TrimEnd('/') -replace '/', '\')
    if (Test-Path $at) { Remove-Item $at -Recurse -Force }
}
Install-Radio $Out $sha
$files = @(Get-ChildItem $Out -Recurse -File)
Say ((Test-Path (Join-Path $Out "project.godot")) -and (Test-Path (Join-Path $Out "core\updater.gd")) -and -not (Test-Path (Join-Path $Out "art"))) ("the game's files at commit {0}: {1} files, {2:n0} MB" -f $sha.Substring(0, 7), $files.Count, (($files | Measure-Object Length -Sum).Sum / 1MB))

# 2. Godot's program, as published: its signature has to survive the copy and the new name.
Copy-Item $Godot (Join-Path $Out "OpenCity.exe")
$sig = Get-AuthenticodeSignature (Join-Path $Out "OpenCity.exe")
Say ($sig.Status -eq 'Valid') ("OpenCity.exe is Godot's own program and its signature holds: {0}, signed by {1}" -f $sig.Status, ($sig.SignerCertificate.Subject -replace ',.*$', ''))

# 3. Where this copy came from: what the game reads to know there is a newer one.
#    A pinned copy says nothing, so the updater leaves it alone; its commit goes in pinned.txt, for people to read.
if ($Pinned) {
    "This copy is pinned to commit $sha and does not update itself." | Set-Content (Join-Path $Out "pinned.txt") -Encoding ascii
    Say (-not (Test-Path (Join-Path $Out "install.json"))) "pinned: no install.json, so the game looks for no newer version"
} else {
    (@{ repo = $Repo; branch = $Branch; commit = $sha } | ConvertTo-Json) | Set-Content (Join-Path $Out "install.json") -Encoding ascii
}

# 4. Godot looks at every model, picture and sound once.
$r = Run @('--headless', '--path', "`"$Out`"", '--import') 600 (Join-Path $logs "import.log") $Out
$cache = @(Get-ChildItem (Join-Path $Out ".godot") -Recurse -File -ErrorAction SilentlyContinue)
Say ($r.done -and $cache.Count -gt 100) ("Godot has prepared the files: {0} files in .godot, {1:n0} MB" -f $cache.Count, (($cache | Measure-Object Length -Sum).Sum / 1MB))

# 5. Licences and a note.
$lic = Join-Path $Out "licences"
New-Item -ItemType Directory -Force $lic | Out-Null
foreach ($from in @((Split-Path -Parent $Godot))) {
    foreach ($f in 'LICENSE.txt', 'COPYRIGHT.txt') {
        if ((Test-Path (Join-Path $from $f)) -and -not (Test-Path (Join-Path $lic "godot-$f"))) { Copy-Item (Join-Path $from $f) (Join-Path $lic "godot-$f") }
    }
}
Say (@(Get-ChildItem $lic).Count -eq 2) "Godot's licence and third-party notices are in licences/"
@"
Open City
=========
An open-source, open-world crime sandbox. Early and unfinished.

Start OpenCity.exe. It is the Godot engine's own program (signed by Godot's makers), and
the game is the folder of plain files beside it. Keep them together.

$(if ($Pinned) { "This copy is pinned to one version (commit $($sha.Substring(0, 7))) so that everyone in a
session plays the same build. It does not update itself: a newer one comes as a new zip." } elseif ($Branch -eq "main") { "At the title screen the game looks for a newer version and, if there is one, fetches the
files that changed and starts again. This copy follows every change as it is made (a tester's
copy). Nothing to install and no launcher. What it did is written to update.log." } else { "At the title screen the game looks for a newer approved version (the branch '$Branch') and, if
there is one, fetches the files that changed and starts again. It takes only builds that have
been approved, never work in progress. Nothing to install and no launcher. What it did is
written to update.log." })

Choose "Host a game". A second copy, on this machine or another, can "Join a game" at the
host's address (port 24565).

Everything the game is made of is in the mods folder: mods/base is the game itself,
mods/example is a small mod to copy from. A mod of your own in mods/ is left alone by
updates.

The game is built on the Godot engine; its licence and notices are in licences/.
"@ | Set-Content (Join-Path $Out "README.txt") -Encoding utf8

if (-not $NoCheck) {
    # 6. Does it start, and does a double-click find the game? (No --path: started in its own folder, as Explorer does.)
    $r = Run @('--headless', '--', '--host', "--port=$Port", '--dump=8') 150 (Join-Path $logs "load.log") $Out
    $objects = @($r.lines | Where-Object { $_ -like 'DUMP *' }).Count
    $bad = @($r.lines | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|^ERROR' })
    Say ($r.done -and $r.code -eq 0 -and $objects -gt 300 -and $bad.Count -eq 0) "started in its own folder with no path given, it finds the game and loads it: $objects objects listed, $($bad.Count) errors, exit $($r.code)"
    $bad | Select-Object -First 6 | ForEach-Object { "   $_" }
    Say (-not (Test-Path (Join-Path $Out "update.log"))) "a start with switches asks nobody about updates (no update.log)"
}
$all = @(Get-ChildItem $Out -Recurse -File)
"PACK note: the copy is {0} files, {1:n0} MB, in {2}" -f $all.Count, (($all | Measure-Object Length -Sum).Sum / 1MB), $Out
if ($Zip) {
    $zipPath = Join-Path (Split-Path -Parent $Out) $(if ($Pinned) { "OpenCity-windows-$($sha.Substring(0, 7))$songMark.zip" } else { "OpenCity-windows$songMark.zip" })
    if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
    & $tar -a -c -f $zipPath -C (Split-Path -Parent $Out) (Split-Path -Leaf $Out)
    if ($LASTEXITCODE) { throw "Could not make the zip" }
    "PACK note: zipped to {0}, {1:n0} MB" -f $zipPath, ((Get-Item $zipPath).Length / 1MB)
}
if ($failed -eq 0) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL ($failed)"; exit 1
