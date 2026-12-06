# Does tools/watch.ps1 ask the budget gate (tools/manage.py gate) before a queue session?
# Runs watch.ps1 -DryRun on a fixture NOW.md, with a STATUS.md of its own (OC_MANAGE_STATUS),
# one case at a time, and ends WATCHGATE: PASS or WATCHGATE: FAIL.
#   powershell -NoProfile -File tools/check_watch_gate.ps1
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("oc_watchgate_" + $PID)
New-Item -ItemType Directory -Force $Tmp | Out-Null
$today = Get-Date -Format "yyyy-MM-dd"
$bad = @()

function Write-Now([string]$item) {
    $f = Join-Path $Tmp "now.md"
    $text = "# Who is doing what, now`n`n## In hand`n`n## Queue for the Mac (Claudia), in order`n`n## Queue for the PC (Claude), in order`n`n$item`n`n## Back to Claudia`n`n## Back to Claude`n`n## Waiting`n"
    [System.IO.File]::WriteAllText($f, $text, (New-Object System.Text.UTF8Encoding $false))
    return $f
}
function Write-Status([double]$spent, [double]$share) {
    $f = Join-Path $Tmp "status.md"
    $b = '{"all": {"share": ' + $share + ', "spent": ' + $spent + '}, "day": "' + $today + '", "fable": {"share": 5.0, "spent": 0.0}}'
    [System.IO.File]::WriteAllText($f, "# Status`n`n<!-- budget $b -->`n", (New-Object System.Text.UTF8Encoding $false))
    return $f
}
function Test-Case([string]$name, [string]$item, [double]$spent, [string]$want) {
    $now = Write-Now $item
    $env:OC_MANAGE_STATUS = Write-Status $spent 13.8
    $out = (& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Root "tools/watch.ps1") -DryRun -Fixture $now 6>&1 2>&1 | Out-String)
    Remove-Item Env:OC_MANAGE_STATUS
    $got = if ($out -match 'WATCH: hold: BUDGET: hold') { "hold" } elseif ($out -match 'WATCH: DRY: would start .*BUDGET: go') { "go" } else { "neither" }
    $line = (($out -split "`r?`n") | Where-Object { $_ -match 'WATCH: (hold|DRY)' } | Select-Object -Last 1)
    if ($got -eq $want) { Write-Host "CHECK $name`: $got ($line)" }
    else { Write-Host "CHECK FAIL $name`: wanted $want, got $got`n$out"; $script:bad += $name }
}

Test-Case "a builder item with share left goes"      "1. [bea] **a job**"   3.1  "go"
Test-Case "a builder item on a spent share holds"    "1. [bea] **a job**"   14.0 "hold"
Test-Case "walaby's ! item goes on a spent share"    "1. [bea!] **a job**"  14.0 "go"
Test-Case "the verifier goes on a spent share"       "1. [vera] **a check**" 14.0 "go"

Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
if ($bad.Count -eq 0) { Write-Host "WATCHGATE: PASS (4 cases)"; exit 0 }
Write-Host ("WATCHGATE: FAIL: " + ($bad -join "; ")); exit 1
