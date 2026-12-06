# Does an aircraft fly the same for a guest? Runs a host with no window and a guest (no
# window either) that takes off, climbs, turns, stalls and glides a light aircraft, with
# its own machine doing the flying and the host putting it right.
# See tools/flight.gd. Log files: .test/flight/.
# Usage:  powershell -File tools/flight.ps1 [-Lag 150] [-Extra --throttle]
#   -Lag     pretend the network takes this many milliseconds there and back
#   -Extra   one more switch for both copies (--throttle: the network library as it comes, for comparing)
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [int]$Lag = 0,
    [string]$Extra = "",
    [int]$Seconds = 400,
    [int]$Port = 0               # host and join on this port, not the game's own (a run beside another: tools/sweep_pc.ps1)
)
. (Join-Path $PSScriptRoot '_platform.ps1')
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test\flight"
New-Item -ItemType Directory -Force $out | Out-Null
$tag = "lag$Lag" + $Extra.Replace('-', '_')
$more = @()
if ($Extra) { $more = @($Extra) }
if ($Port -gt 0) { $more += @("--port=$Port") }
$h = Start-Process $Godot -ArgumentList (@('--headless','--path',$proj,'--','--host','--rule=base:traffic=0','--rule=base:pedestrians=0','--rule=base:police=0') + $more) `
    -RedirectStandardOutput "$out\host_$tag.log" -RedirectStandardError "$out\host_$tag.err" -PassThru @hide
Start-Sleep -Seconds 3
$c = Start-Process $Godot -ArgumentList (@('--headless','--path',$proj,'--','--join=127.0.0.1','--flight',"--lag=$Lag") + $more) `
    -RedirectStandardOutput "$out\guest_$tag.log" -RedirectStandardError "$out\guest_$tag.err" -PassThru @hide
$c.WaitForExit($Seconds * 1000) | Out-Null
if (-not $c.HasExited) { $c.Kill() }
if (-not $h.HasExited) { $h.Kill() }      # (this host was started here, a moment ago, by this script)

Get-Content "$out\guest_$tag.log" | Where-Object { $_ -like 'FLIGHT*' }
$errs = @()
foreach ($f in "host_$tag.err","guest_$tag.err","host_$tag.log","guest_$tag.log") {
    $errs += Get-Content "$out\$f" -ErrorAction SilentlyContinue | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|ERROR:' } | ForEach-Object { "[$f] $_" }
}
if ($errs) { "ERRORS:"; $errs | Select-Object -First 20 }
$pass = Select-String -Path "$out\guest_$tag.log" -Pattern '^FLIGHT: PASS' -Quiet
if ($pass -and -not $errs) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL"; exit 1
