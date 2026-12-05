# Runs the two-copy test (tools/test.ps1) several times and says how often it passed,
# which checks failed, and when each copy stopped for a moment (the STALL lines that
# tools/stalls.gd prints). For finding out why a check fails only now and then.
# Each run's logs are kept in .test/runs/<number>/.
# Usage:  powershell -File tools/test_many.ps1 [-Runs 6]
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [int]$Runs = 6
)
. (Join-Path $PSScriptRoot '_platform.ps1')
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test"
$keep = Join-Path $out "runs"
if (Test-Path $keep) { Remove-Item $keep -Recurse -Force }
$passed = 0
for ($i = 1; $i -le $Runs; $i++) {
    $last = & powershell -NoProfile -File (Join-Path $PSScriptRoot "test.ps1") -Godot $Godot | Select-Object -Last 1
    $dir = Join-Path $keep ("{0:d2}" -f $i)
    New-Item -ItemType Directory -Force $dir | Out-Null
    Copy-Item "$out\host.log","$out\client.log","$out\host.err","$out\client.err" $dir -ErrorAction SilentlyContinue
    if ($last -eq 'RESULT: PASS') { $passed++ }
    "run $i  $last"
    foreach ($who in 'host','client') {
        $lines = Get-Content "$dir\$who.log" -ErrorAction SilentlyContinue
        $lines | Where-Object { $_ -like 'CHECK FAIL*' } | ForEach-Object { "   [$who] " + $_.Substring(0, [math]::Min(150, $_.Length)) }
        $lines | Where-Object { $_ -like 'STALL*' -or $_ -like "AUTOTEST a guest's stances*" -or $_ -like 'BOT stances set*' -or $_ -like 'LINK*' } | ForEach-Object { "   [$who] " + $_.Substring(0, [math]::Min(230, $_.Length)) }
    }
}
"PASSED $passed of $Runs"
if ($passed -eq $Runs) { exit 0 } else { exit 1 }
