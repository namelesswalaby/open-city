# What does the other machine see? Runs a host with no window that puts its player through
# a list of steps, and a guest with a window that photographs and measures each one.
# Pictures: .test/watch/. See tools/pair.gd.
# Usage:  powershell -File tools/pair.ps1
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [int]$Seconds = 170,
    [int]$Port = 0               # host and join on this port, not the game's own (a run beside another: tools/sweep_pc.ps1)
)
. (Join-Path $PSScriptRoot '_platform.ps1')
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test\watch"
New-Item -ItemType Directory -Force $out | Out-Null
Get-ChildItem $out -File -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
$pa = @(); if ($Port -gt 0) { $pa = @("--port=$Port") }

$h = Start-Process $Godot -ArgumentList (@('--headless','--path',$proj,'--') + $pa + @('--host','--stage')) `
    -RedirectStandardOutput "$out\host.log" -RedirectStandardError "$out\host.err" -PassThru @hide
Start-Sleep -Seconds 3
$c = Start-Process $Godot -ArgumentList (@('--path',$proj,'--') + $pa + @('--join=127.0.0.1','--watch')) `
    -RedirectStandardOutput "$out\guest.log" -RedirectStandardError "$out\guest.err" -PassThru
$c.WaitForExit($Seconds * 1000) | Out-Null
$h.WaitForExit(15000) | Out-Null
if (-not $c.HasExited) { $c.Kill() }
if (-not $h.HasExited) { $h.Kill() }

Get-Content "$out\host.log" | Where-Object { $_ -like 'STAGE*' } | ForEach-Object { $_.Substring(0, [math]::Min(150, $_.Length)) }
Get-Content "$out\guest.log" | Where-Object { $_ -like 'WATCH*' }
$errs = @()
foreach ($f in 'host.err','guest.err','host.log','guest.log') {
    $errs += Get-Content "$out\$f" -ErrorAction SilentlyContinue | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error|ERROR:' } | ForEach-Object { "[$f] $_" }
}
if ($errs) { "ERRORS:"; $errs | Select-Object -First 20 }
$pass = Select-String -Path "$out\guest.log" -Pattern '^WATCH: PASS' -Quiet
if ($pass -and -not $errs) { "RESULT: PASS"; exit 0 } else { "RESULT: FAIL"; exit 1 }
