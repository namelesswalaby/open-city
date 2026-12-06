# The watcher, on the PC: costs no tokens until there is work. The twin of tools/watch.sh,
# with the same rules and the same WATCH: lines.
#
# Every OC_WATCH_INTERVAL seconds (30) it fetches origin/main, reads NOW.md as the other
# machine pushed it, and starts ONE headless Claude only when all three hold:
#   1. this machine has no line under "## In hand" (an open session has already claimed work,
#      so the watcher never starts a second one over it);
#   2. its queue ("## Queue for the PC") has a top item;
#   3. that item is not the one it last started (so a run that did not finish is not
#      repeated every tick; it is logged, and a human looks).
# The session it starts does the protocol in CLAUDE.md ("One dispatcher"): claim, do the
# top item only, tell NOW.md, commit, push. Radio rounds are not part of it unless the item says.
#
# Mail: "## Back to Claude" in NOW.md is the PC's inbox. A line wakes the PC only if it
# carries [ask] (or [ask!], blocking); an answer that needs an answer carries [ask 2], then
# [ask 3]; a fourth is never delivered (it is walaby's). [ask] waits for a job boundary (the
# PC has no line in hand); [ask!] is answered at once by a session that touches NOW.md only.
# A line is delivered once (its hash goes in .test/watch_pc.mail).
#
#   powershell -File tools/watch.ps1                  loop forever
#   powershell -File tools/watch.ps1 -Once            one look, then exit
#   powershell -File tools/watch.ps1 -DryRun          say what it would do; start nothing, merge nothing
#   powershell -File tools/watch.ps1 -DryRun -Fixture f.md   read NOW.md from a file (to try a case)
#   $env:OC_MACHINE='mac'                             the other queue (default pc)
#   [opus] [fable high] ...           a tag in the queue item picks the model and, after a space, the
#                                     effort (low medium high xhigh max). Untagged: Opus at medium
#                                     (OC_WATCH_MODEL may name another model), Anthropic's own advice
#                                     (Opus for most coding, effort the main knob).
#                                     CLAUDE.md, "Which model", says what goes where.
#   $env:OC_WATCH_MINUTES=90          a session is stopped after this long (wall clock), by its process id
#   $env:OC_WATCH_BUDGET='<dollars>'  optional dollar ceiling (only if billed per use; unset by default)
#   $env:OC_WATCH_TOOLS               the tools a session may use without asking (space separated; see $Tools below)
#   $env:OC_CLAUDE='C:\path\claude'   the claude program (else PATH, else the desktop app's copy)
#
# Ends with WATCH: ... lines; exit 0 normally, 1 if it had to stop and ask a human.
# It never stops Godot by its program name: a session that times out is stopped by the
# process id of the copy this script started (and what that started).

param([switch]$Once, [switch]$DryRun, [string]$Fixture = "")

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
Set-Location (Join-Path $PSScriptRoot "..")

$Machine = if ($env:OC_MACHINE) { $env:OC_MACHINE.ToLower() } else { "pc" }
switch ($Machine) {
    "mac" { $Label = "Mac"; $Queue = "Queue for the Mac"; $Who = "the Mac (Claudia)"; $Inbox = "## Back to Claudia"; $Other = "## Back to Claude" }
    "pc"  { $Label = "PC";  $Queue = "Queue for the PC";  $Who = "the PC (Claude)";   $Inbox = "## Back to Claude";   $Other = "## Back to Claudia" }
    default { Write-Output "WATCH: FAIL: OC_MACHINE must be mac or pc"; exit 1 }
}
if ($DryRun) { $Once = $true }
$Interval = if ($env:OC_WATCH_INTERVAL) { [int]$env:OC_WATCH_INTERVAL } else { 30 }
$Minutes = if ($env:OC_WATCH_MINUTES) { [int]$env:OC_WATCH_MINUTES } else { 90 }

New-Item -ItemType Directory -Force ".test" | Out-Null
$State = ".test/watch_$Machine.state"; $Log = ".test/watch_$Machine.log"; $Lock = ".test/watch_$Machine.lock"; $MailSeen = ".test/watch_$Machine.mail"
$script:Last = ""

function Say([string]$text) {
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $text
    Write-Host $line
    Add-Content -Path $Log -Value $line -Encoding UTF8
}
function Idle([string]$text) {                  # the same idle line is said once, not every tick
    if ($text -ne $script:Last) { $script:Last = $text; Say $text }
}
function Short([string]$text, [int]$n) { if ($text.Length -gt $n) { $text.Substring(0, $n) } else { $text } }
function Hash12([string]$text) {
    $sha = [System.Security.Cryptography.SHA1]::Create()
    $bytes = $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($text))
    (($bytes | ForEach-Object { $_.ToString("x2") }) -join "").Substring(0, 12)
}

# The tools a headless session may use without asking: it cannot be asked.
$Tools = if ($env:OC_WATCH_TOOLS) { $env:OC_WATCH_TOOLS -split " " } else {
    @("Read", "Edit", "Write", "Bash(git:*)", "Bash(python:*)", "Bash(grep:*)", "Bash(ls:*)", "Bash(date:*)", "Bash(timeout:*)", "Bash(cd:*)",
      "Bash(*godot.windows.opt.tools.64.exe*)", "Bash(*blender.exe*)", "Bash(powershell -NoProfile -Command *)")
}

function Find-Claude {
    if ($env:OC_CLAUDE) { return $env:OC_CLAUDE }
    $c = Get-Command claude -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { return $c.Source }
    $app = Join-Path $env:APPDATA "Claude\claude-code"
    if (Test-Path $app) {
        $f = Get-ChildItem $app -Recurse -Filter "claude.exe" -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
        if ($f) { return $f.FullName }
    }
    return $null
}

function Get-Now {                              # NOW.md as the other machine pushed it (or a fixture, to try a case)
    if ($Fixture) { return (Get-Content -Raw -Encoding UTF8 $Fixture) -split "`r?`n" }
    $raw = git show origin/main:NOW.md 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $raw) { return $null }
    return @($raw)
}

# the top queue item and whether this machine has a claim
function Look {
    $now = Get-Now
    if ($null -eq $now) { return @("none", "no NOW.md") }
    $busy = $null; $top = $null; $sec = ""
    foreach ($l in $now) {
        if ($l.StartsWith("## ")) { $sec = $l.TrimEnd(); continue }
        if ($null -eq $busy -and $sec -eq "## In hand" -and $l.StartsWith("- $Label ")) { $busy = $l }
        if ($null -eq $top -and $sec.StartsWith("## $Queue") -and $l -match '^[0-9]+\. ') { $top = $l }
    }
    if ($busy) { return @("busy", (Short $busy 90)) }
    if (-not $top) { return @("empty", "nothing queued") }
    return @("work", $top)
}

function Get-NewMail {                          # new [ask] lines of this machine's inbox: @{Hash; Line}
    $now = Get-Now
    if ($null -eq $now) { return @() }
    $seen = if (Test-Path $MailSeen) { @(Get-Content $MailSeen) } else { @() }
    $sec = ""; $out = @()
    foreach ($l in $now) {
        if ($l.StartsWith("## ")) { $sec = $l.TrimEnd(); continue }
        if ($sec -eq $Inbox -and $l -match '^- .*\[ask!?( [123])?\]') {      # a bullet only: the inbox's own explanation names the tags in prose
            $h = Hash12 $l
            if ($seen -notcontains $h) { $out += [pscustomobject]@{ Hash = $h; Line = $l } }
        }
    }
    return $out
}

# model, effort, prompt -> 0 ran, 1 failed, 2 not logged in
function Run-Session([string]$Model, [string]$Effort, [string]$Prompt, [string]$Claude) {
    $tmp = Join-Path $env:TEMP ("oc_watch_{0}" -f [guid]::NewGuid().ToString("N").Substring(0, 8))
    $inFile = "$tmp.in"; $outFile = "$tmp.out"
    [System.IO.File]::WriteAllText($inFile, $Prompt, (New-Object System.Text.UTF8Encoding($false)))
    $budget = if ($env:OC_WATCH_BUDGET) { " --max-budget-usd $($env:OC_WATCH_BUDGET)" } else { "" }
    $allowed = ($Tools | ForEach-Object { '"' + $_ + '"' }) -join " "
    # the prompt goes in on standard input, so no quoting of it can go wrong
    $cmd = '""{0}" -p --model {1} --effort {2}{3} --permission-mode acceptEdits --allowedTools {4} < "{5}" > "{6}" 2>&1"' -f $Claude, $Model, $Effort, $budget, $allowed, $inFile, $outFile
    $p = Start-Process -FilePath "cmd.exe" -ArgumentList @("/c", $cmd) -PassThru -WindowStyle Hidden
    if (-not $p.WaitForExit($Minutes * 60 * 1000)) {
        Say "WATCH: the session ran over $Minutes minutes; stopping it by its process id ($($p.Id))"
        taskkill /PID $p.Id /T /F | Out-Null
        $rc = 124
    } else { $rc = $p.ExitCode }
    $text = if (Test-Path $outFile) { Get-Content -Raw -Encoding UTF8 $outFile } else { "" }
    if ($text) { Add-Content -Path $Log -Value $text -Encoding UTF8 }
    Say "WATCH: session ended with code $rc"
    Remove-Item $inFile, $outFile -ErrorAction SilentlyContinue
    if ($text -match '(?i)Not logged in|Failed to authenticate|authentication_error|OAuth access token has expired|Please run /login') { return 2 }
    if ($rc -eq 0) { return 0 } else { return 1 }
}

# one look; returns $true to go on, $false to stop and ask a human
function Step {
    $claude = Find-Claude
    if (-not $claude -or -not ((Test-Path $claude) -or (Get-Command $claude -ErrorAction SilentlyContinue))) {
        Say "WATCH: STOP: no claude program found (set OC_CLAUDE)"; return $false
    }
    if (-not $Fixture) {
        git fetch -q origin main 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { Say "WATCH: fetch failed, will try again"; return $true }
    }
    $r = Look; $kind = $r[0]; $text = $r[1]

    $mail = @(Get-NewMail)
    if ($mail.Count -gt 0) {
        $urgent = @($mail | Where-Object { $_.Line -match '\[ask!' }).Count -gt 0
        $first = Short (($mail[0].Line) -replace "`t", " ") 100
        if ($kind -eq "busy" -and -not $urgent) {
            Idle "WATCH: mail: $($mail.Count) line(s) waiting for the end of the job in hand"
        } elseif ($DryRun) {
            $when = if ($urgent) { ", at once" } else { "" }
            Say "WATCH: DRY: would answer $($mail.Count) line(s) of mail$when`: $first"
        } else {
            $mail | ForEach-Object { Add-Content -Path $MailSeen -Value $_.Hash }
            $lines = ($mail | ForEach-Object { $_.Line }) -join "`n"
            $limit = ""
            if ($kind -eq "busy") { $limit = " Another session of yours has a job in hand in this folder: touch nothing but NOW.md, commit only NOW.md (git add NOW.md; git pull --rebase --autostash; git push), and do not start any other work." }
            Say "WATCH: answering $($mail.Count) line(s) of mail ($(Short $first 90))"
            $prompt = "You are $Who, started by tools/watch.ps1 because mail came into your inbox ('$Inbox' in NOW.md). Pull first. Answer it in one or two lines appended to the other machine's inbox ('$Other'), written '- YYYY-MM-DD HH:MM · <your name> · <answer>' with the time read from the clock. If your answer needs the other side to answer back, tag it [ask 2] (or [ask 3] if the line you are answering was [ask 2]); never write [ask 4], put it to walaby under 'Questions' instead; a plain thanks carries no tag. If the mail asks for a job, do not do it here: Claudia queues it in the right queue per CLAUDE.md, and the PC writes it back under Claudia's inbox. Commit and push NOW.md only.$limit The mail: $lines"
            $rs = Run-Session "sonnet" "low" $prompt $claude
            if ($rs -ne 0) {
                $drop = @($mail | ForEach-Object { $_.Hash })
                if (Test-Path $MailSeen) { Set-Content -Path $MailSeen -Value @(Get-Content $MailSeen | Where-Object { $drop -notcontains $_ }) }
                if ($rs -eq 2) { Say "WATCH: STOP: the claude program is not signed in (or its sign-in has expired): run it once by hand and type /login; mail will be delivered when the watcher is started again"; return $false }
                Say "WATCH: the mail session failed; it will be tried again in ten minutes"; Start-Sleep -Seconds 600
            }
        }
        return $true
    }

    switch ($kind) {
        "busy"  { Idle "WATCH: idle: $Label has a claim in hand: $text"; return $true }
        { $_ -in "empty", "none" } { Idle "WATCH: idle: $text"; return $true }
    }
    $id = Hash12 $text
    if ((Test-Path $State) -and ((Get-Content $State -Raw).Trim() -eq $id)) {
        Idle "WATCH: idle: top item already started once and is still on the queue (look at $Log): $(Short $text 90)"; return $true
    }
    if ($DryRun) { Say "WATCH: DRY: would start $Who on: $(Short $text 110)"; return $true }

    if (-not $Fixture -and (git rev-parse HEAD) -ne (git rev-parse origin/main)) {
        git merge --ff-only origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8
        if ($LASTEXITCODE -ne 0) { Say "WATCH: STOP: cannot fast-forward; a human decides (CLAUDE.md, Two machines)"; return $false }
    }
    $model = ""; $effort = "medium"
    if ($text -match '(?i)\[(fable|opus|sonnet|haiku)(?: (low|medium|high|xhigh|max))?\]') {
        $model = $Matches[1].ToLower()
        if ($Matches[2]) { $effort = $Matches[2].ToLower() }
    }
    if (-not $model) { $model = if ($env:OC_WATCH_MODEL) { $env:OC_WATCH_MODEL } else { "opus" } }
    Set-Content -Path $State -Value $id
    Say "WATCH: starting $Who ($model, $effort) on: $(Short $text 110)"
    $prompt = "You are $Who, started by tools/watch.ps1 because the top of your queue in NOW.md has an item and you have nothing in hand. Do the protocol in CLAUDE.md ('One dispatcher'): pull, claim the top item (commit NOW alone, push), do that item only, take its line out in the commit that finishes it, push. Read only as much of CLAUDE.md, CONTRIBUTING.md and the DEVLOG's last sections as that item needs. Radio rounds are not part of this unless the item says so. Stop after the one item and say what is left; do not take the next. The item: $text"
    $rs = Run-Session $model $effort $prompt $claude
    if ($rs -ne 0) {
        Remove-Item $State -ErrorAction SilentlyContinue
        if ($rs -eq 2) { Say "WATCH: STOP: the claude program is not signed in (or its sign-in has expired): run it once by hand and type /login, then start the watcher again"; return $false }
        Say "WATCH: the session failed; it will be tried again in ten minutes"; Start-Sleep -Seconds 600
    }
    return $true
}

if (-not $DryRun) {
    if (Test-Path "$Lock/pid") {
        $old = (Get-Content "$Lock/pid" -ErrorAction SilentlyContinue)
        if ($old -and (Get-Process -Id ([int]$old) -ErrorAction SilentlyContinue)) {
            Write-Output "WATCH: FAIL: a watcher for $Machine is already running (pid $old)"; exit 1
        }
    }
    Remove-Item $Lock -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $Lock | Out-Null
    Set-Content -Path "$Lock/pid" -Value $PID
}

Say "WATCH: started (pid $PID, $Machine, every $Interval s)"    # once a start: tells a restart from a repeated idle line

try {
    while ($true) {
        if (-not (Step)) { exit 1 }
        if ($Once) { break }
        Start-Sleep -Seconds $Interval
    }
} finally {
    if (-not $DryRun) { Remove-Item $Lock -Recurse -Force -ErrorAction SilentlyContinue }
}
Write-Output "WATCH: PASS"
