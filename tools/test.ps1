# Runs a host and a second player with no windows, drives the built-in autotest,
# and checks that both copies agree on where every object ended up.
# Usage:  powershell -File tools/test.ps1
#         pwsh -File tools/test.ps1 -Godot godot -Port 24611      on the Mac, beside another test run
#         powershell -File tools/test.ps1 -Game .test\build\OpenCity\OpenCity.exe    the same, on a build (tools/build.ps1)
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [string]$Game = "",          # a built game to test in place of the project run by Godot
    [double]$Tolerance = 0.3,
    [int]$HostSeconds = 32,      # the host writes its lists after this long, or when its script has finished if that is later
    [int]$ClientSeconds = 70,    # the guest writes its lists when the host says; this is only for a host that never does
    [int]$Port = 0,              # host and join on this port, not the game's own (a second test run beside another)
    [string]$HostArgs = "",      # more switches for the host's first run, and...
    [string]$GuestArgs = ""      # ...the guest's (the kept city's K6: -GuestArgs --bake-dir=empty gives the guest a cache of its own, empty)
)
# A game switch written bare (--name or --name=value) after the parameters goes to the host's first run too, as -HostArgs
# does: the sweep puts a check's fault after its command like that (tools/sweep.json "break": ["--car-sound-break=default"]).
# Anything else left over is a mistake (a misspelt parameter), and the run says so and stops, not ignores it.
$extra = @($args | ForEach-Object { "$_" })
$stray = @($extra | Where-Object { $_ -notmatch '^--[a-z][a-z0-9_-]*(=\S*)?$' })
if ($stray) { "test.ps1: not a parameter, nor a game switch: $($stray -join ' ')"; "RESULT: FAIL"; exit 1 }
. (Join-Path $PSScriptRoot '_platform.ps1')
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test"
New-Item -ItemType Directory -Force $out | Out-Null
# Only this test's own files: .test also holds the watchers' logs and state, the cost and plan
# readings and the manager's state, which this line once deleted with everything else (2026-12-06 09:45).
foreach ($f in @('host.log','host.err','client.log','client.err','host2.log','host2.err','client2.log','client2.err','host3.log','host3.err','client3.log','client3.err')) {
    Remove-Item (Join-Path $out $f) -Force -ErrorAction SilentlyContinue
}

# How a copy is started: Godot running this project, or a built game, which needs no project.
$start = @('--headless','--path',$proj,'--')
if ($Game) { $Godot = (Resolve-Path $Game).Path; $start = @('--headless','--') }
if ($Port -gt 0) { $start += @("--port=$Port") }

$h = Start-Process $Godot -ArgumentList ($start + @('--host','--autotest',"--dump=$HostSeconds") + @($HostArgs -split ' ' | Where-Object { $_ }) + $extra) `
    -RedirectStandardOutput "$out\host.log" -RedirectStandardError "$out\host.err" -PassThru @hide
Start-Sleep -Seconds 2
$c = Start-Process $Godot -ArgumentList ($start + @('--join=127.0.0.1','--bot',"--dump=$ClientSeconds") + @($GuestArgs -split ' ' | Where-Object { $_ })) `
    -RedirectStandardOutput "$out\client.log" -RedirectStandardError "$out\client.err" -PassThru @hide
$h.WaitForExit(($HostSeconds + 30) * 1000) | Out-Null
$c.WaitForExit(10000) | Out-Null
if (-not $h.HasExited) { $h.Kill() }
if (-not $c.HasExited) { $c.Kill() }

function Read-Dump($path) {
    $map = @{}
    foreach ($line in (Get-Content $path -ErrorAction SilentlyContinue)) {
        if ($line -match '^DUMP (\S+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)( moving)?$') {
            $map[$Matches[1]] = @([double]$Matches[2], [double]$Matches[3], [double]$Matches[4], [double]($Matches[5] -ne $null))
        }
    }
    return $map
}
$hd = Read-Dump "$out\host.log"
$cd = Read-Dump "$out\client.log"
$problems = @()
$moving = @()
if ($hd.Count -eq 0) { $problems += "host reported no objects" }
foreach ($k in $hd.Keys) {
    if (-not $cd.ContainsKey($k)) { $problems += "client is missing $k"; continue }
    if ($hd[$k][3] -gt 0 -or $cd[$k][3] -gt 0) { $moving += $k; continue }   # still rolling: its place is not settled
    for ($i = 0; $i -lt 3; $i++) {
        if ([math]::Abs($hd[$k][$i] - $cd[$k][$i]) -gt $Tolerance) {
            $problems += "$k differs: host $($hd[$k] -join ',') client $($cd[$k] -join ',')"; break
        }
    }
}
foreach ($k in $cd.Keys) { if (-not $hd.ContainsKey($k)) { $problems += "client has extra $k" } }

$errs = @()
foreach ($f in 'host.err','client.err','host.log','client.log') {
    $errs += Get-Content "$out\$f" -ErrorAction SilentlyContinue | Where-Object { $_ -match 'ERROR|SCRIPT ERROR|Parse Error|WARNING' } | ForEach-Object { "[$f] $_" }
}
$checks = @(Get-Content "$out\host.log" | Where-Object { $_ -like 'CHECK *' }) + @(Get-Content "$out\client.log" | Where-Object { $_ -like 'CHECK *' })      # (the guest's bot makes a few of its own)
$failed = $checks | Where-Object { $_ -like 'CHECK FAIL*' }
$hr = (Get-Content (Join-Path $out "host.log") | Where-Object { $_ -like 'SYNC *' }) -join " | "
$cr = (Get-Content (Join-Path $out "client.log") | Where-Object { $_ -like 'SYNC *' }) -join " | "
if (-not $hr -or $hr -ne $cr) { $problems += "shared state differs: host [$hr] client [$cr]" }
if (-not (Select-String -Path (Join-Path $out "client.log") -Pattern '^MODCHECK ok' -Quiet)) { $problems += "guest did not confirm matching mods" }

# Second, short scenario: a guest who lacks the example mod must be told so.
$h2 = Start-Process $Godot -ArgumentList ($start + @('--host','--dump=6')) -RedirectStandardOutput (Join-Path $out "host2.log") -RedirectStandardError (Join-Path $out "host2.err") -PassThru @hide
Start-Sleep -Seconds 2
$c2 = Start-Process $Godot -ArgumentList ($start + @('--join=127.0.0.1','--skip-mod=example')) -RedirectStandardOutput (Join-Path $out "client2.log") -RedirectStandardError (Join-Path $out "client2.err") -PassThru @hide
$h2.WaitForExit(30000) | Out-Null; $c2.WaitForExit(10000) | Out-Null
if (-not $h2.HasExited) { $h2.Kill() }; if (-not $c2.HasExited) { $c2.Kill() }
$mm = Get-Content (Join-Path $out "client2.log") | Where-Object { $_ -like 'MODCHECK*' }
if (-not $mm -or $mm -notlike '*missing=`["example"`]*') { $problems += "mismatch scenario: expected a missing-mod report, got [$mm]" }

# Third, a board (tools/skate_net.gd, G1 to G6): the guest, on a 150 ms line, rides a board the
# host spawned, rides into a wall, watches the host bail, asks for a board with the host at once,
# grinds a rail, and leaves the game while riding. Each copy prints its own CHECK lines; the host ends SKATENET.
$h3 = Start-Process $Godot -ArgumentList ($start + @('--host','--skatenet')) -RedirectStandardOutput (Join-Path $out "host3.log") -RedirectStandardError (Join-Path $out "host3.err") -PassThru @hide
Start-Sleep -Seconds 2
$c3 = Start-Process $Godot -ArgumentList ($start + @('--join=127.0.0.1','--skatenet','--lag=150')) -RedirectStandardOutput (Join-Path $out "client3.log") -RedirectStandardError (Join-Path $out "client3.err") -PassThru @hide
$h3.WaitForExit(120000) | Out-Null; $c3.WaitForExit(10000) | Out-Null
if (-not $h3.HasExited) { $h3.Kill() }; if (-not $c3.HasExited) { $c3.Kill() }
$board = @(Get-Content (Join-Path $out "host3.log") -ErrorAction SilentlyContinue | Where-Object { $_ -like 'CHECK *' }) + @(Get-Content (Join-Path $out "client3.log") -ErrorAction SilentlyContinue | Where-Object { $_ -like 'CHECK *' })
$checks += $board
$failed = $checks | Where-Object { $_ -like 'CHECK FAIL*' }
if ($board.Count -ne 12) { $problems += "board scenario: $($board.Count) CHECK lines, 12 expected (6 from each copy: G1 to G6, the grind since Iteration 173)" }
if (-not (Select-String -Path (Join-Path $out "host3.log") -Pattern '^SKATENET: PASS' -Quiet)) { $problems += "board scenario: the host did not end SKATENET: PASS" }
foreach ($f in 'host3.err','client3.err','host3.log','client3.log') {
    $errs += Get-Content "$out\$f" -ErrorAction SilentlyContinue | Where-Object { $_ -match 'ERROR|SCRIPT ERROR|Parse Error' } | ForEach-Object { "[$f] $_" }
}

Get-Content "$out\host.log" | Where-Object { $_ -like 'AUTOTEST*' -or $_ -like 'Mods:*' }
$checks
"host   $hr"; "client $cr"
"mismatch scenario: $mm"
Get-Content (Join-Path $out "client.log") | Where-Object { $_ -like 'BOT*' }
"objects: host $($hd.Count), client $($cd.Count), still moving (not compared): $($moving.Count)"
# When did each copy stop for a moment (tools/stalls.gd)? A copy that stops holds every
# message up, so a check that depends on timing can fail for that reason alone.
$late = @()
foreach ($who in 'host','client') {
    $counted = $true
    foreach ($line in (Get-Content "$out\$who.log")) {
        if ($line -like 'STALLS:*') { "$who  $line"; $counted = $false }       # (after this line the copy is only writing its lists)
        elseif ($counted -and $line -like 'STALL *' -and $line -notlike "*the test's own doing*") { $late += "[$who] $line" }
    }
}
if ($late) { "LONG FRAMES that the test did not cause itself:"; $late }
if ($failed -and $late) { "(a check failed and a copy stopped for a moment during the run: the machine may have been busy; run it again before looking for a bug)" }
if ($errs) { "ERRORS/WARNINGS:"; $errs | Select-Object -First 30 }
if ($problems) { "MISMATCHES:"; $problems }
if ($problems -or $errs -or $failed) { "RESULT: FAIL"; exit 1 } else { "RESULT: PASS"; exit 0 }
