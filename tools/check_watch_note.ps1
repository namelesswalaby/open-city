# Does the PC's watcher lose a note when someone pushes beside it? (NOW.md item 9, 2026-12-06)
#
# Builds a scratch remote and two checkouts of it: the watcher's (A) and Claudia's (B). The watcher
# posts a report under "Back to Claudia" and closes the queue item above it, as it does for Vera;
# a pre-push hook in A makes B, once, renumber the next queue item and push first, so that A's push
# is refused and its lines meet B's edit, as at 07:48 that morning. Post-Note is taken, unchanged,
# from two versions of tools/watch.ps1 (its functions are read out of the file, the loop is not run):
#   the old one (default c8969f9, Windows 33): one pull --rebase, one push -> the note must be LOST
#   the one in this folder:                     five fresh tries          -> the note must be KEPT,
#                                               the item closed and B's renumbering kept too.
# A third case refuses every push: the new one must log STOP-NOTE and come to an end.
# Ends with WATCH-NOTE: PASS or FAIL. -Old '' skips the old one.
#
#   powershell -File tools/check_watch_note.ps1 [-Old <commit>]

param([string]$Old = "c8969f9")
$ErrorActionPreference = "Continue"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"
$OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Base = Join-Path ([IO.Path]::GetTempPath()) ("oc_watch_note_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force $Base | Out-Null
$Utf8 = New-Object System.Text.UTF8Encoding($false)

$Item = "7. [vera] **Check Windows 31 (a stand-in)**: run the tests again."
$Next = "8. [bea] **The next job**: something else."
$Fixture = @"
# Who is doing what, now

## In hand


## Queue for the PC (Claude), in order

$Item
$Next

## Back to Claudia

- 2026-12-06 07:00 · an older line

## Back to Claude

"@ -replace "`r`n", "`n"

function Run-Case([string]$name, [string]$scriptText, [switch]$Refuse) {
    $d = Join-Path $Base $name
    New-Item -ItemType Directory -Force $d | Out-Null
    $bare = Join-Path $d "remote.git"; $A = Join-Path $d "A"; $B = Join-Path $d "B"
    git init -q --bare -b main $bare
    git clone -q $bare $A 2>&1 | Out-Null
    [IO.File]::WriteAllText((Join-Path $A "NOW.md"), $Fixture, $Utf8)
    git -C $A -c user.name=t -c user.email=t@t add NOW.md
    git -C $A -c user.name=t -c user.email=t@t commit -q -m seed
    git -C $A push -q origin HEAD:main 2>&1 | Out-Null
    git clone -q $bare $B 2>&1 | Out-Null
    foreach ($c in @($A, $B)) { git -C $c config user.name t; git -C $c config user.email t@t }
    New-Item -ItemType Directory -Force (Join-Path $A "tools") | Out-Null
    Copy-Item (Join-Path $Repo "tools/watch_role.py"), (Join-Path $Repo "tools/roles.json") (Join-Path $A "tools")
    # Claudia's edit, once, while the watcher is between its fetch and its push
    $mark = (Join-Path $d "pushed_once") -replace '\\', '/'
    $bp = $B -replace '\\', '/'
    $hook = @"
#!/bin/sh
$(if ($Refuse) { "exit 1   # the remote can never be reached: every push is refused" })
[ -e '$mark' ] && exit 0
: > '$mark'
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
cd '$bp' && sed -i 's/^8\. \[bea\]/7. [bea]/' NOW.md && git commit -q -am 'NOW: Claudia renumbers the queue' && git push -q origin HEAD:main
exit 0
"@ -replace "`r`n", "`n"
    [IO.File]::WriteAllText((Join-Path $A ".git/hooks/pre-push"), $hook, $Utf8)

    # the watcher's state, as watch.ps1 sets it up
    $script:RootDir = $A; $script:Log = Join-Path $d "watch.log"; $script:DryRun = $false; $script:Machine = "pc"
    $script:Label = "PC"; $script:Who = "the PC (Claude)"; $script:Other = "## Back to Claudia"; $script:Alerts = Join-Path $d "alerts"
    $script:WorkDir = ""; $script:NoteFailing = $false
    $env:OC_WATCH_NOTE_WAIT = "1"
    $ast = [System.Management.Automation.Language.Parser]::ParseInput($scriptText, [ref]$null, [ref]$null)
    $fns = $ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $false)
    foreach ($f in $fns) { . ([scriptblock]::Create($f.Extent.Text)) }

    $note = "- 2026-12-06 07:51 · Vera, verifier (opus, medium), on the PC · Report on: Check Windows 31 · all passed (token-n7q4)"
    Push-Location $A
    try { Post-Note "## Back to Claudia" $note $Item } finally { Pop-Location }

    git -C $B fetch -q origin
    $now = (git -C $B show origin/main:NOW.md) -join "`n"
    $r = [pscustomobject]@{
        Hooked  = Test-Path (Join-Path $d "pushed_once")
        Note    = $now.Contains("(token-n7q4)")   # an ASCII token: the line itself carries a middle dot, read back through the console's code page
        Closed  = -not $now.Contains($Item)
        Renumb  = $now.Contains("7. [bea] **The next job**")
        StopLog = (Test-Path $script:Log) -and ((Get-Content $script:Log -Raw) -match 'STOP-NOTE')
    }
    Write-Host ("WATCH-NOTE: {0}: Claudia pushed in between: {1}; note on the remote: {2}; item closed: {3}; her renumbering kept: {4}; STOP-NOTE in the log: {5}" -f $name, $r.Hooked, $r.Note, $r.Closed, $r.Renumb, $r.StopLog)
    return $r
}

$bad = @()
if ($Old) {
    $oldText = (git -C $Repo show "${Old}:tools/watch.ps1") -join "`n"
    if (-not $oldText) { $bad += "could not read tools/watch.ps1 at $Old" }
    else {
        $o = Run-Case "old" $oldText
        if (-not $o.Hooked) { $bad += "old: the push in between did not happen (the case was not made)" }
        if ($o.Note) { $bad += "old: the note survived, so this case does not show the fault" }
    }
}
$n = Run-Case "new" ((Get-Content -Raw -Encoding UTF8 (Join-Path $Repo "tools/watch.ps1")))
if (-not $n.Hooked) { $bad += "new: the push in between did not happen (the case was not made)" }
if (-not $n.Note) { $bad += "new: the note was lost" }
if (-not $n.Closed) { $bad += "new: the item was not closed" }
if (-not $n.Renumb) { $bad += "new: Claudia's renumbering was lost" }
if ($n.StopLog) { $bad += "new: STOP-NOTE was logged" }
# every push refused: five tries, then STOP-NOTE in the log, a try at saying so in the inbox, and an end (no loop)
$t0 = Get-Date
$f = Run-Case "refused" ((Get-Content -Raw -Encoding UTF8 (Join-Path $Repo "tools/watch.ps1"))) -Refuse
if ($f.Note) { $bad += "refused: a note went up through a remote that refuses every push (the case was not made)" }
if (-not $f.StopLog) { $bad += "refused: no STOP-NOTE in the log" }
if (((Get-Date) - $t0).TotalSeconds -gt 120) { $bad += "refused: it took over 120 seconds" }

Remove-Item $Base -Recurse -Force -ErrorAction SilentlyContinue
if ($bad.Count) { $bad | ForEach-Object { Write-Output "WATCH-NOTE: bad: $_" }; Write-Output "WATCH-NOTE: FAIL"; exit 1 }
Write-Output "WATCH-NOTE: PASS"; exit 0
