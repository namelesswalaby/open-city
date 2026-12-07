# Does each slot of tools/watch.ps1 take only its own items? (walaby, 2026-12-06: "Make as many slots
# as you need".) Runs watch.ps1 -DryRun -Fixture on fixture NOW.md files, with OC_SLOT 1, 2 and 3, and
# its own state folder and STATUS.md (so neither the real tries nor the budget decide), and checks:
# slot 1 never takes an "(alongside)" or "(slot N)" item, slot 2 never takes anything but "(alongside)",
# slot 3 only "(slot 3)"; a claim "- PC 2 · ..." keeps slot 2 busy and not slot 1, and the other way
# round; only slot 1 answers mail; slot 2's heartbeat says "PC 2". Ends WATCHSLOT: PASS or FAIL.
#   powershell -NoProfile -File tools/check_watch_slot.ps1
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("oc_watchslot_" + $PID)
New-Item -ItemType Directory -Force $Tmp | Out-Null
$Utf8 = New-Object System.Text.UTF8Encoding $false
$bad = @(); $n = 0

$status = Join-Path $Tmp "status.md"
$b = '{"all": {"share": 100.0, "spent": 0.0}, "day": "' + (Get-Date -Format "yyyy-MM-dd") + '", "fable": {"share": 5.0, "spent": 0.0}}'
[IO.File]::WriteAllText($status, "# Status`n`n<!-- budget $b -->`n", $Utf8)

function Write-Now([string]$inhand, [string]$queue, [string]$inbox = "", [string]$pool = "") {
    $f = Join-Path $Tmp "now.md"
    $text = "# Who is doing what, now`n`n## In hand`n`n$inhand`n`n## Queue for the Mac (Claudia), in order`n`n1. [bea] (alongside) **a Mac job**`n`n## Queue for the PC (Claude), in order`n`n$queue`n`n## Pool`n`n$pool`n`n## Back to Claudia`n`n## Back to Claude`n`n$inbox`n`n## Waiting`n"
    [IO.File]::WriteAllText($f, $text, $Utf8)
    return $f
}
function Run-Slot([int]$slot, [string]$now) {
    $d = Join-Path $Tmp "state$slot"; New-Item -ItemType Directory -Force $d | Out-Null
    $env:OC_SLOT = "$slot"; $env:OC_WATCH_DIR = $d; $env:OC_MANAGE_STATUS = $status
    try { return (& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Root "tools/watch.ps1") -DryRun -Fixture $now 6>&1 2>&1 | Out-String) }
    finally { Remove-Item Env:OC_SLOT, Env:OC_WATCH_DIR, Env:OC_MANAGE_STATUS -ErrorAction SilentlyContinue }
}
# want: "start:<text in the item>", "idle", "busy", "mail", or a regex with "re:"
function Test-Case([string]$name, [int]$slot, [string]$now, [string]$want) {
    $script:n++
    $out = Run-Slot $slot $now
    $claim = if ($slot -eq 1) { "PC" } else { "PC $slot" }
    $ok = switch -regex ($want) {
        '^start:(.*)$' { $out -match ("WATCH: DRY: would start .* on " + [regex]::Escape($claim) + ": [0-9]+\. .*" + [regex]::Escape($Matches[1])) }
        '^idle$'       { $out -match 'WATCH: idle: nothing queued' -and $out -notmatch 'would start' }
        '^busy$'       { $out -match ("WATCH: idle: " + [regex]::Escape($claim) + " has a claim in hand") -and $out -notmatch 'would start' }
        '^mail$'       { $out -match 'WATCH: DRY: would answer' }
        '^pool:(.*)$'  { $out -match ("WATCH: DRY: would take the pool's top line for " + [regex]::Escape($claim) + " .*: P[0-9]+\. .*" + [regex]::Escape($Matches[1])) }
        '^re:(.*)$'    { $out -match $Matches[1] }
    }
    $line = (($out -split "`r?`n") | Where-Object { $_ -match 'WATCH: (idle|DRY: would)' } | Select-Object -First 1)
    if ($ok) { Write-Host "CHECK slot $slot, $name`: ok ($line)" }
    else { Write-Host "CHECK FAIL slot $slot, $name`: wanted $want`n$out"; $script:bad += "slot $slot, $name" }
}

$mixed = "1. [bea] (alongside) **ALONG one**`n2. [bea] (slot 3) **THREE one**`n3. [bea] **PLAIN one**`n4. [bea] **PLAIN two**"
$f = Write-Now "" $mixed
Test-Case "an alongside item at the top is left for slot 2" 1 $f "start:PLAIN one"
Test-Case "takes the alongside item"                        2 $f "start:ALONG one"
Test-Case "takes its own (slot 3) item"                     3 $f "start:THREE one"
Test-Case "its heartbeat names the slot"                    2 $f "re:DRY: heartbeat: PC 2 heartbeat"

$f = Write-Now "" "1. [bea] **PLAIN one**`n2. [bea] (slot 3) **THREE one**`n3. [bea] (alongside) **ALONG one**"
Test-Case "an alongside item further down is still not taken" 1 $f "start:PLAIN one"
Test-Case "an alongside item further down is found"          2 $f "start:ALONG one"

$f = Write-Now "" "1. [bea] **PLAIN one**`n2. [bea] (slot 3) **THREE one**"
Test-Case "no alongside item: takes nothing" 2 $f "idle"
$f = Write-Now "" "1. [bea] (alongside) **ALONG one**`n2. [bea] (slot 3) **THREE one**"
Test-Case "only marked items: takes nothing" 1 $f "idle"

$f = Write-Now "- PC 2 · item 9: something · tools/x · since 2026-12-06 10:00" $mixed
Test-Case "slot 2's claim does not make slot 1 busy" 1 $f "start:PLAIN one"
Test-Case "its own claim makes it busy"              2 $f "busy"
$f = Write-Now "- PC · item 9: something · tools/x · since 2026-12-06 10:00" $mixed
Test-Case "its own claim makes it busy"              1 $f "busy"
Test-Case "slot 1's claim does not make slot 2 busy" 2 $f "start:ALONG one"

$f = Write-Now "" $mixed "- 2026-12-06 10:00 · Claudia · a question [ask]"
Test-Case "answers mail"                 1 $f "mail"
Test-Case "answers no mail, takes its item" 2 $f "start:ALONG one"

# the pool (item 91): an idle slot takes the top line the PC may take ("(pc)" or "(any)"); its own item comes first
$pool = "P1. [bea] **a Mac pool job**`nP2. [bea] (pc) **PC POOL one**`nP3. [bea] (any) **ANY POOL one**"
$f = Write-Now "" "1. [bea] (alongside) **ALONG one**" "" $pool
Test-Case "nothing of its own: takes the pool's top PC line, never the Mac's" 1 $f "pool:PC POOL one"
Test-Case "its own item first, the pool after"                               2 $f "start:ALONG one"
Test-Case "an idle slot 3 takes from the pool too"                           3 $f "pool:PC POOL one"
$f = Write-Now "- PC 3 · pool P2: PC POOL one · the files its item names · since 2026-12-06 21:00" "" "" "P3. [bea] (any) **ANY POOL one**"
Test-Case "a pool claim in hand makes it busy"                               3 $f "busy"
Test-Case "the next slot takes the next line, an (any) one"                  4 $f "pool:ANY POOL one"

Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
if ($bad.Count -eq 0) { Write-Host "WATCHSLOT: PASS ($n cases)"; exit 0 }
Write-Host ("WATCHSLOT: FAIL ($($bad.Count) of $n): " + ($bad -join "; ")); exit 1
