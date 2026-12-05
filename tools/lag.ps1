# How long do a guest's own car, shots and carried things take to answer? Runs a host with
# no window and a guest (no window either) that drives a car, fires a pistol and carries a
# crate, timing the answers.
# See tools/lag.gd. Log files: .test/lag/.
# Usage:  powershell -File tools/lag.ps1 [-Lag 150] [-NoPredict] [-Window]
#   -Lag        pretend the network takes this many milliseconds there and back
#   -NoPredict  the old way, for comparing: nothing of the guest's moves until the host says
#   -Window     give the guest a window (it has none by default)
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [int]$Lag = 0,
    [switch]$NoPredict,
    [switch]$Window,
    [int]$Seconds = 150
)
. (Join-Path $PSScriptRoot '_platform.ps1')
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test\lag"
New-Item -ItemType Directory -Force $out | Out-Null
$tag = "lag$Lag" + $(if ($NoPredict) { "_old" } else { "" })
$guestArgs = @('--path',$proj,'--','--join=127.0.0.1','--lagtest',"--lag=$Lag")
if (-not $Window) { $guestArgs = @('--headless') + $guestArgs }
if ($NoPredict) { $guestArgs += '--no-predict' }

$h = Start-Process $Godot -ArgumentList '--headless','--path',$proj,'--','--host','--rule=base:traffic=0','--rule=base:pedestrians=0','--rule=base:police=0' `
    -RedirectStandardOutput "$out\host_$tag.log" -RedirectStandardError "$out\host_$tag.err" -PassThru @hide
Start-Sleep -Seconds 3
$c = Start-Process $Godot -ArgumentList $guestArgs `
    -RedirectStandardOutput "$out\guest_$tag.log" -RedirectStandardError "$out\guest_$tag.err" -PassThru @hide
$c.WaitForExit($Seconds * 1000) | Out-Null
if (-not $c.HasExited) { $c.Kill() }
if (-not $h.HasExited) { $h.Kill() }      # (this host was started here, a moment ago, by this script)

Get-Content "$out\guest_$tag.log" | Where-Object { $_ -like 'LAG*' }
$errs = @()
foreach ($f in "host_$tag.err","guest_$tag.err","host_$tag.log","guest_$tag.log") {
    $errs += Get-Content "$out\$f" -ErrorAction SilentlyContinue | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|ERROR:' } | ForEach-Object { "[$f] $_" }
}
if ($errs) { "ERRORS:"; $errs | Select-Object -First 20 }
$pass = Select-String -Path "$out\guest_$tag.log" -Pattern '^LAG: PASS' -Quiet
if ($pass -and -not $errs) { "RESULT: PASS"; exit 0 }
# A failed run's logs are kept under another name, so the next run does not write over them.
$stamp = Get-Date -Format "MMdd_HHmmss"
foreach ($f in "host_$tag.log","guest_$tag.log","guest_$tag.err") { Copy-Item "$out\$f" "$out\failed_${stamp}_$f" -ErrorAction SilentlyContinue }
"RESULT: FAIL (logs kept as $out\failed_${stamp}_*)"; exit 1
