# Tries the game's own updater (core/updater.gd) end to end on Windows, against a stand-in
# for GitHub on this machine (tools/updater_server.py, which answers out of this checkout's
# git history), so nothing is fetched from anywhere.
# It makes a player's copy of the last commit (tools/pack.ps1), then, for each case, marks
# it as an older commit, spoils it (a script deleted, the version number changed, a mod of
# the player's own added) and starts it as a double-click does: no switches, in a window.
#   - files one by one: the copy fetches what changed, starts again, and is whole and newest
#   - nothing new: nothing is fetched
#   - a commit GitHub does not know: the whole zip instead
#   - a fetch that fails half way: nothing is changed
#   - no network: it says so and stays as it is
#   - the approved branch (item 721): a copy that follows "approved" takes no newer commit of main
#     while the approved one is the commit it has; with no approved build yet it says it is the
#     newest, not that GitHub could not be reached; and when "approved" moves on it updates to it
#   - the import cut off (NAM-86): the commit is not marked installed while models have no import,
#     the copy says so, and the next start prepares them and marks it
#   - a file held open by another program (Windows will not overwrite it): the rest is put in
#     place, that one is kept and written at the next start, before anything loads, and the
#     log names it (walaby, 2026-12-06: "it keeps saying 1/97 couldnt be written", item 30)
# Needs python, Godot's own program (see tools/pack.ps1), no copy of the game running, and
# the work committed (the copy is made from the last commit). About four minutes.
# Ends UPDATER: PASS or FAIL.
# Usage:  powershell -File tools/updater_test.ps1 [-Old HEAD~2] [-Keep] [-Port 8766] [-Only held]
param(
    [string]$Old = "HEAD~2",     # the older commit the copy is told it is
    [int]$Port = 8766,
    [switch]$Keep,               # use the copy in .test/updater/OpenCity from the last run, if it is of this commit
    [string]$Only = ""           # "held" or "cut": only that case (otherwise every case runs)
)
$proj = Split-Path -Parent $PSScriptRoot
$T = Join-Path $proj ".test\updater"
$game = Join-Path $T "OpenCity"
$exe = Join-Path $game "OpenCity.exe"
$failed = 0; $said = 0; $case = 0
function Say($ok, $what) { $script:said++; if (-not $ok) { $script:failed++ }; "UPDATER " + $(if ($ok) { "ok" } else { "FAIL" }) + ": $what" }
function Copies { @(Get-CimInstance Win32_Process -Filter "Name like 'godot%' or Name like 'OpenCity%'" | Where-Object { $_.CommandLine -notmatch '--editor(\s|$)' -and $_.CommandLine -notmatch '--headless' }).Count }    # (a teammate's headless test is not a game being played)
if ((Copies) -ne 0) { "UPDATER: NOT RUN, a copy of the game is running"; exit 2 }
if (@(& git -C $proj status --porcelain --untracked-files=no).Count -ne 0) { "UPDATER: NOT RUN, there is work not committed (the copy is made from the last commit)"; exit 2 }
$new = (& git -C $proj rev-parse HEAD).Trim()
$oldSha = (& git -C $proj rev-parse $Old).Trim()
$version = ""; if ((Get-Content -Raw (Join-Path $proj "project.godot")) -match '(?m)^config/version="([^"]*)"') { $version = $Matches[1] }
New-Item -ItemType Directory -Force $T | Out-Null
# The script that is deleted from the copy: one of the game's own that changed between the two commits, so the update brings it back.
$lost = @(& git -C $proj diff --name-only $oldSha $new | Where-Object { $_ -like 'core/*.gd' -and $_ -ne 'core/updater.gd' }) | Select-Object -First 1
if (-not $lost) { "UPDATER: NOT RUN, no script in core/ changed between $Old and the last commit: pass an older -Old"; exit 2 }
$lostHere = Join-Path $game ($lost -replace '/', [char]92)

$markFile = Join-Path $game "install.json"
$fresh = -not ($Keep -and (Test-Path $markFile) -and ((Get-Content -Raw $markFile) -match $new))
if ($fresh) {
    $packed = & powershell -NoProfile -File (Join-Path $PSScriptRoot "pack.ps1") -NoCheck -Out $game -Repo "t/game"
    $packed | Where-Object { $_ -like 'PACK FAIL*' } | ForEach-Object { "   $_" }
    Say (($packed | Select-Object -Last 1) -eq 'RESULT: PASS') ("a player's copy of commit {0} was made (version {1})" -f $new.Substring(0, 7), $version)
} else { Say $true ("the player's copy of commit {0} from the last run is used (version {1})" -f $new.Substring(0, 7), $version) }

$broken = Join-Path $T "broken.txt"
Set-Content $broken "" -Encoding ascii
$approved = Join-Path $T "approved.txt"      # the commit the stand-in's "approved" branch is at (empty: no such branch yet)
Set-Content $approved "" -Encoding ascii
$server = Start-Process python -ArgumentList @("`"$(Join-Path $PSScriptRoot 'updater_server.py')`"", '--port', $Port, '--newest', $new, '--broken', "`"$broken`"", '--approved', "`"$approved`"") -RedirectStandardOutput (Join-Path $T "server.log") -RedirectStandardError (Join-Path $T "server.err") -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 2
$env:OC_REPO = "t/game"; $env:OC_RAW = "http://127.0.0.1:$Port/raw"; $env:OC_SITE = "http://127.0.0.1:$Port/site"; $env:OC_UPDATE_QUIT = "1"
$env:OC_UPDATE_PICTURE = (Join-Path $T "box.png")       # what the box looks like half way through the first case
$here = "http://127.0.0.1:$Port/api"

function Spoil($mark, $branch = "main") {
    (@{ repo = "t/game"; branch = $branch; commit = $mark } | ConvertTo-Json) | Set-Content $markFile -Encoding ascii
    Remove-Item $lostHere -Force -ErrorAction SilentlyContinue
    $p = Join-Path $game "project.godot"
    (Get-Content -Raw $p) -replace '(?m)^config/version="[^"]*"', 'config/version="0.001"' | Set-Content $p -Encoding ascii -NoNewline
    New-Item -ItemType Directory -Force (Join-Path $game "mods\my_own_mod") | Out-Null
    '{ "id": "my_own_mod", "name": "Mine", "version": "1" }' | Set-Content (Join-Path $game "mods\my_own_mod\mod.json") -Encoding ascii
}
# Starts the copy as a double-click does and waits until it has said how the update went
# and stopped (OC_UPDATE_QUIT). What it wrote in update.log, and how long it took.
function Play($api, $seconds, $during = $null) {
    $log = Join-Path $game "update.log"
    Remove-Item $log -Force -ErrorAction SilentlyContinue
    $env:OC_API = $api
    $began = Get-Date
    $first = Start-Process $exe -WorkingDirectory $game -PassThru
    $lines = @()
    while (((Get-Date) - $began).TotalSeconds -lt $seconds) {
        Start-Sleep -Milliseconds 500
        $lines = @(Get-Content $log -ErrorAction SilentlyContinue)
        if ($during) { & $during $lines }
        if ($lines | Where-Object { $_ -like '*stopping, as the test asked*' }) { break }
    }
    $took = ((Get-Date) - $began).TotalSeconds
    Start-Sleep -Seconds 2
    # Whatever is still running of what was started here (the copy, or the copy it restarted as) is stopped by its process id.
    $ids = @($first.Id) + @($lines | ForEach-Object { if ($_ -match 'started: process (\d+)') { [int]$Matches[1] } })
    foreach ($id in ($ids | Sort-Object -Unique)) {
        $p = Get-Process -Id $id -ErrorAction SilentlyContinue
        if ($p -and $p.Path -eq $exe) { $p.Kill() }
    }
    $script:case++
    Copy-Item $log (Join-Path $T ("case_{0}.log" -f $script:case)) -ErrorAction SilentlyContinue
    return @{ lines = $lines; took = $took; starts = @($lines | Where-Object { $_ -like '*started: process*' }).Count; text = ($lines -join "`n") }
}
function Whole {
    $same = (Test-Path $lostHere) -and ((Get-FileHash $lostHere).Hash -eq (Get-FileHash (Join-Path $proj $lost)).Hash)
    $v = (Get-Content -Raw (Join-Path $game "project.godot")) -match ('(?m)^config/version="' + [regex]::Escape($version) + '"')
    $mark = (Get-Content -Raw $markFile) -match $new
    $mod = Test-Path (Join-Path $game "mods\my_own_mod\mod.json")
    $clean = -not (Test-Path (Join-Path $game "update")) -and -not (Test-Path (Join-Path $game "update.zip"))
    return @{ ok = ($same -and $v -and $mark -and $mod -and $clean); says = "the deleted script ($lost, without which the game does not load) is back and the same as the repository's: $same, the version number is $version again: $v, marked as the newest commit: $mark, the player's own mod is still there: $mod, nothing left lying about: $clean" }
}

if ($Only -eq "") {
# --- files one by one ---
Spoil $oldSha
$r = Play $here 300
$w = Whole
$n = 0; if ($r.text -match 'put in place: (\d+) files, (\d+) taken away, one by one') { $n = [int]$Matches[1] }
Say ($n -gt 0 -and $r.starts -eq 2 -and $r.text -match 'newest \(have' -and $w.ok) ("told it is commit {0}, the copy fetched {1} files one by one, started again and found itself the newest, in {2:n0} s ({3} starts); {4}" -f $oldSha.Substring(0, 7), $n, $r.took, $r.starts, $w.says)

# --- nothing new ---
$r = Play $here 120
Say ($r.starts -eq 1 -and $r.text -match 'newest \(have' -and $r.text -notmatch 'put in place') ("with nothing new it fetches nothing and says it is the newest, in {0:n0} s" -f $r.took)

# --- a commit GitHub does not know: the whole zip ---
Spoil "0123456789abcdef0123456789abcdef01234567"
$r = Play $here 400
$w = Whole
$n = 0; if ($r.text -match 'put in place: (\d+) files, 0 taken away, from the whole zip') { $n = [int]$Matches[1] }
Say ($n -gt 300 -and $r.starts -eq 2 -and $r.text -match 'newest \(have' -and $w.ok -and -not (Test-Path (Join-Path $game "art"))) ("told it is a commit nobody knows, it fetched the whole zip ({0} files, none of art/), started again and found itself the newest, in {1:n0} s; {2}" -f $n, $r.took, $w.says)

# --- a fetch that fails half way ---
Spoil $oldSha
Set-Content $broken $lost -Encoding ascii
$r = Play $here 120
Set-Content $broken "" -Encoding ascii
$untouched = ((Get-Content -Raw $markFile) -match $oldSha) -and ((Get-Content -Raw (Join-Path $game "project.godot")) -match 'config/version="0.001"') -and -not (Test-Path $lostHere) -and -not (Test-Path (Join-Path $game "update"))
Say ($r.starts -eq 1 -and $r.text -match 'failed \(have' -and $r.text -match ('could not fetch ' + [regex]::Escape($lost)) -and $untouched) ("when one file cannot be fetched nothing is changed: it says so, the copy is as it was and nothing is left lying about ({0}), in {1:n0} s" -f $untouched, $r.took)

# --- no network ---
$r = Play "http://127.0.0.1:9/api" 120
$untouched = ((Get-Content -Raw $markFile) -match $oldSha) -and ((Get-Content -Raw (Join-Path $game "project.godot")) -match 'config/version="0.001"')
Say ($r.starts -eq 1 -and $r.text -match 'offline \(have' -and $untouched) ("with no network it says GitHub could not be reached and stays as it is ({0}), in {1:n0} s" -f $untouched, $r.took)

# --- the approved branch (item 721) ---
# Approved is the commit the copy has, while main has moved on: nothing is fetched.
Spoil $oldSha "approved"
Set-Content $approved $oldSha -Encoding ascii
$r = Play $here 120
$untouched = ((Get-Content -Raw $markFile) -match $oldSha) -and ((Get-Content -Raw (Join-Path $game "project.godot")) -match 'config/version="0.001"')
Say ($r.starts -eq 1 -and $r.text -match 'newest \(have' -and $r.text -notmatch 'put in place' -and $untouched) ("following 'approved' (at the commit it has) while main is at {0}, it fetches nothing and stays as it is ({1}), in {2:n0} s" -f $new.Substring(0, 7), $untouched, $r.took)
# No approved build yet (GitHub's 404 for a branch that does not exist): the newest, not offline.
Set-Content $approved "" -Encoding ascii
$r = Play $here 120
Say ($r.starts -eq 1 -and $r.text -match 'newest \(have' -and $r.text -match 'no newer version has been approved' -and $r.text -notmatch 'offline' -and $r.text -notmatch 'put in place') ("with no approved build yet it says none newer has been approved, not that GitHub could not be reached, and fetches nothing, in {0:n0} s" -f $r.took)
# Approved moves on to the newest commit: the copy updates to it.
Set-Content $approved $new -Encoding ascii
$r = Play $here 300
$w = Whole
Set-Content $approved "" -Encoding ascii
Say ($r.starts -eq 2 -and $r.text -match 'put in place' -and $r.text -match 'newest \(have' -and $w.ok) ("when 'approved' moves to {0} the copy fetches it, starts again and is the newest, in {1:n0} s; {2}" -f $new.Substring(0, 7), $r.took, $w.says)

}

# --- the import cut off (NAM-86) ---
# The models' ".import" files are taken from the copy (a whole-zip update loses them), and every
# Godot the copy starts to prepare them is stopped at once, by its process id.
function Waiting {
    @(Get-ChildItem (Join-Path $game "mods\base\models") -Recurse -Filter *.glb | Where-Object { -not (Test-Path -LiteralPath ($_.FullName + ".import")) }).Count
}
if ($Only -eq "" -or $Only -eq "cut") {
    Spoil $oldSha
    $taken = @(Get-ChildItem (Join-Path $game "mods\base\models") -Filter *.glb.import | Select-Object -First 40)
    $taken | Remove-Item -Force
    $script:killed = 0
    $cutIt = {
        param($l)
        Get-CimInstance Win32_Process -Filter "Name like 'OpenCity%'" | Where-Object { $_.ExecutablePath -eq $exe -and $_.CommandLine -match '--import' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; $script:killed++ }
    }
    $r = Play $here 300 $cutIt
    $left = Waiting
    $marked = (Get-Content -Raw $markFile) -match $new
    Say ($taken.Count -eq 40 -and $script:killed -gt 0 -and $left -gt 0 -and -not $marked -and $r.text -match 'not ready') ("with the import cut off {0} times, {1} models are left without an import: marked as the newest commit: {2} (wanted: not), and it says they are not ready: {3}" -f $script:killed, $left, $marked, ($r.text -match 'not ready'))
    # A start whose own import sticks (here: allowed a tenth of a second) goes on, and marks nothing.
    $env:OC_PREPARE_LIMIT = "0.1"
    $r = Play "http://127.0.0.1:9/api" 120
    Remove-Item Env:OC_PREPARE_LIMIT
    $marked = (Get-Content -Raw $markFile) -match $new
    Say ($r.text -match 'preparing at this start, try 1: ended with -1' -and -not $marked -and $r.text -match 'offline \(have') ("an import that outlasts its limit at a start is stopped, the game goes on, and nothing is marked: marked {0} (wanted: not), in {1:n0} s" -f $marked, $r.took)
    $r = Play $here 600
    $left = Waiting
    $w = Whole
    Say ($left -eq 0 -and $w.ok -and $r.text -match 'newest \(have') ("at the next start, left alone, they are prepared ({0} without an import) and only then is it marked: {1}; in {2:n0} s" -f $left, $w.says, $r.took)

    # A newer commit while one is in place and not got ready: measured from the one on disk.
    $mid = (& git -C $proj rev-parse "HEAD~1").Trim()
    Spoil $oldSha
    (@{ commit = $mid } | ConvertTo-Json -Compress) | Set-Content (Join-Path $game "preparing.json") -Encoding ascii
    Get-ChildItem (Join-Path $game "mods\base\models") -Filter *.glb.import | Select-Object -First 5 | Remove-Item -Force
    $r = Play $here 300 $cutIt
    Say ($r.text -match ('comparing from commit ' + $mid.Substring(0, 7))) ("with {0} in place and not got ready, the next update is measured from it, not from the marked {1}: {2}" -f $mid.Substring(0, 7), $oldSha.Substring(0, 7), ($r.text -match ('comparing from commit ' + $mid.Substring(0, 7))))
    Remove-Item (Join-Path $game "preparing.json") -Force -ErrorAction SilentlyContinue
    $r = Play $here 600

    # The power goes while the files are being put in place: the next start finishes, with no network.
    Spoil $oldSha
    $env:OC_UPDATE_DIE_AFTER = "3"
    $r = Play $here 90
    Remove-Item Env:OC_UPDATE_DIE_AFTER
    $marked = (Get-Content -Raw $markFile) -match $new
    $owes = Test-Path (Join-Path $game "preparing.json")
    $list = Test-Path (Join-Path $game "update\pending.json")
    Say (-not $marked -and -not $owes -and $list -and $r.text -notmatch 'put in place:') ("cut off after 3 files were placed: marked: {0} (wanted: not), owed to Godot: {1} (wanted: not yet), the list of what to place is saved: {2}" -f $marked, $owes, $list)
    $r = Play "http://127.0.0.1:9/api" 600
    $w = Whole
    Say ($w.ok -and $r.text -match 'put in place at this start') ("at the next start, with no network, the placing is finished, got ready and only then marked: {0}; in {1:n0} s" -f $w.says, $r.took)
}

# --- a file held open by another program ---
# This script opens one of the changed files with no sharing at all, as a second copy of the game
# or a virus scanner may, until the copy has tried to write it; then lets go. Before item 30 the
# copy said "1 of the N new files could not be written", named none, and stayed at the old commit.
if ($Only -eq "" -or $Only -eq "held") {
Spoil $oldSha
$held = @(& git -C $proj diff --name-only $oldSha $new | Where-Object { $_ -ne $lost -and $_ -ne 'project.godot' -and $_ -ne 'core/updater.gd' -and $_ -match '\.(gd|json)$' -and (Test-Path (Join-Path $game ($_ -replace '/', [char]92))) }) | Select-Object -First 1
if (-not $held) { Say $false "no file that changed between $Old and the last commit is in the copy to hold open: pass an older -Old" }
else {
    $heldHere = Join-Path $game ($held -replace '/', [char]92)
    Set-Content $heldHere "spoiled" -Encoding ascii -NoNewline          # (so that the test sees it written, not only left as it was)
    $script:grip = [System.IO.File]::Open($heldHere, 'Open', 'ReadWrite', 'None')
    $script:wasHeld = $false
    $letGo = {
        param($l)
        if ($script:grip -and ($l | Where-Object { $_ -like '*held for the next start*' -or $_ -like '*could not be written*' -or $_ -like '*failed (have*' })) {
            $script:wasHeld = $true; $script:grip.Close(); $script:grip = $null
        }
    }
    $r = Play $here 300 $letGo
    if ($script:grip) { $script:grip.Close(); $script:grip = $null }
    $w = Whole
    $same = (Get-FileHash $heldHere).Hash -eq (Get-FileHash (Join-Path $proj $held)).Hash
    $named = ($r.text -match ('could not write ' + [regex]::Escape($held) + ' now')) -and ($r.text -match ('put in place at this start: ' + [regex]::Escape($held)))
    $n = 0; if ($r.text -match 'put in place: (\d+) files') { $n = [int]$Matches[1] }
    Say ($script:wasHeld -and $named -and $same -and $r.starts -eq 2 -and $r.text -match 'newest \(have' -and $w.ok) ("with $held held open by another program (no sharing) while the copy updated: it put {0} files in place, and named the one it could not write and kept it for the next start, where it was written before anything loaded: {1}; it is the repository's: {2}; {3} starts (2 wanted), newest at the end; {4}; in {5:n0} s" -f $n, $named, $same, $r.starts, $w.says, $r.took)
}
}

if (-not $server.HasExited) { $server.Kill() }      # (the stand-in server, started here)
$want = 16; if ($Only -ne "") { $want = 7 }
if ($Only -eq "held") { $want = 2 }
if ($said -ne $want) { "UPDATER FAIL: $said verdicts, $want expected"; $failed++ }
if ($failed -eq 0) { "UPDATER: PASS"; exit 0 }
"UPDATER: FAIL ($failed)"; exit 1
