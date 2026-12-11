# The watcher, on the PC: costs no tokens until there is work. The twin of tools/watch.sh,
# with the same rules and the same WATCH: lines; the roster (who does what, on which model,
# at which effort, with which tools) is read from tools/roles.json through tools/watch_role.py,
# the same file the Mac's watcher reads.
#
# Every OC_WATCH_INTERVAL seconds (30) it fetches origin/main, reads NOW.md as the other
# machine pushed it, and starts ONE headless Claude only when all three hold:
#   1. this machine has no line under "## In hand" (an open session has already claimed work,
#      so the watcher never starts a second one over it);
#   2. its queue ("## Queue for the PC") has a top item;
#   3. that item is not the one it last started (a run that did not finish is tried once more
#      after OC_WATCH_RETRY_WAIT seconds, then left for a human: the log says so).
# The session it starts does the protocol in CLAUDE.md ("One dispatcher"): claim, do the
# top item only, tell NOW.md, commit, push. Radio rounds are not part of it unless the item says.
#
# Mail: "## Back to Claude" in NOW.md is the PC's inbox. A bullet line wakes the PC only if it
# carries [ask] (or [ask!], blocking); an answer that needs an answer carries [ask 2], then
# [ask 3]; a fourth is never delivered (it is walaby's). [ask] waits for a job boundary (the
# PC has no line in hand); [ask!] is answered at once. A mail session works in a checkout of
# its own (.test/wt_pc), so it never disturbs a job in hand. A line is delivered once (its hash
# goes in .test/watch_pc.mail). Only bullet lines count: the inbox's own explanation names the
# tags in prose.
#
# After every queue session the watcher posts one line under "Back to Claudia" (who, done or
# FAILED, its cost); a verifier's session posts its report there. Every session's cost and
# tokens go to .test/usage.csv. It updates itself: when a pull brings a new tools/watch.ps1, it
# restarts on it between sessions.
#
#   powershell -File tools/watch.ps1                  loop forever
#   powershell -File tools/watch.ps1 -Once            one look, then exit
#   powershell -File tools/watch.ps1 -DryRun          say what it would do; start nothing, merge nothing
#   powershell -File tools/watch.ps1 -DryRun -Fixture f.md   read NOW.md from a file (to try a case)
#   powershell -File tools/watch.ps1 -Study [-DryRun]   one study pass (the recordings, Study-Pass below), then exit
#   powershell -File tools/watch.ps1 -Play [-DryRun]    one play pass (walaby's photos and lag files, Play-Pass below), then exit
#   $env:OC_PLAY_SRC                    with -Play: a folder to read in place of the game's user folder (to try a case)
#   $env:OC_MACHINE='mac'               the other queue (default pc)
#   [builder] [architect high] [bea] ...  a tag in the queue item names the ROLE, or a member of
#                                       the team by name (and, after a space, the effort);
#                                       tools/roles.json says what each is. Untagged: builder.
#   $env:OC_WATCH_MINUTES=<n>           overrides the role's time limit (wall clock)
#   $env:OC_WATCH_RETRY_WAIT=600        seconds before a failed session is tried once more
#   $env:OC_WATCH_BUDGET='<dollars>'    optional dollar ceiling (only if billed per use)
#   $env:OC_CLAUDE='C:\path\claude.cmd' the claude program (else claude.cmd / claude.exe on PATH,
#                                       else the desktop app's copy). Never the bare npm shim or
#                                       claude.ps1: cmd.exe hands those to Notepad.
#   $env:OC_GODOT                       the PC's Godot, for the roles' tool sets (set here if unset)
#   $env:OC_SLOT=2                      a second slot beside the first (walaby, 2026-12-06: "Make as many
#                                       slots as you need"), as tools/watch.sh has it: it takes only queue
#                                       items marked "(alongside)", which the first leaves; slot N>=3 takes
#                                       only "(slot N)". It claims as "PC 2", works in .test/wt_pc2, gives
#                                       every Godot run that hosts or joins --port=24611 (24601+10*(N-1)),
#                                       answers no mail, keeps its own state and log (watch_pc2.*) and beats
#                                       heartbeat/pc2. It never moves the main folder (the first slot's
#                                       builder works there): it restarts on a new watch.ps1 once the first
#                                       slot has pulled it. Start it: tools\watch_pc.cmd 2
#
# Heartbeat: every OC_WATCH_BEAT seconds (600), idle or in a session, it pushes an empty commit (the
# empty tree, no files) to the branch heartbeat/<machine> (never main, never forced) whose message
# says what it is doing and since when: "idle: nothing queued since 08:51", "running Bea (builder:
# opus, medium) on item 9 (...) since 07:48, 12 of 90 min", "stopped: ...". To watch it from the
# other machine: git fetch origin heartbeat/pc && git log -1 --format='%cd %s' origin/heartbeat/pc
# Nothing newer than 20 minutes means the watcher is not running (window closed, machine asleep).
# Each beat ends with the game's windows and whose ("[windows: none]", "[windows: 1 this slot's test]",
# "[windows: 1 walaby's]": tools/godot_running.py beat); while a session runs they are looked at every
# minute and a change is beaten at once. tools/manage.py answers "Can you play?" from it (item 29).
# When it has to stop, or gives an item up, it says so under the other machine's inbox with [ask],
# once: every STOP, FAILED TWICE, a session past its time limit, a top item it will not start again.
#
#   $env:OC_WATCH_BEAT=600              seconds between heartbeats
#   $env:OC_WATCH_DIR                   where its state, log, tries and alerts go (default .test; for checks)
#   $env:OC_WATCH_SIMULATE=ok|fail|timeout|login   with -DryRun -Fixture only (tools/check_watch_beat.ps1):
#                                       go through a queue session's path with a stand-in for claude
#   $env:OC_WATCH_LIMIT_SECONDS         with OC_WATCH_SIMULATE: the session's time limit in seconds
#   $env:OC_WATCH_PROMPT_OUT            with OC_WATCH_SIMULATE: write the session's prompt to this file (tools/check_watch_sections.py)
#
# A map item done one section at a time (item 358): the session that finishes a section and leaves the item runs
# tools/sections_done.py, which adds "**Sections done:** <name> (Windows N)" to its line; the changed text is a new
# item to the "started once" rule below, so it is started again for the next section. Its prompt says so ($SectionsTail).
#
# The pool (item 91, as tools/watch.sh): a slot whose own queue has nothing it may take takes the top
# line of "## Pool" in NOW.md that the PC may take (marked "(pc)" or "(any)"; an unmarked line is the
# Mac's). The watcher claims it itself, in one push, before the session (tools/pool.py claim), so two
# slots never take the same line; a failed session's line goes back on top of the pool once.
#
# Ends with WATCH: ... lines; exit 0 normally, 1 if it had to stop and ask a human.
# It never stops Godot by its program name: a session that times out is stopped by the
# process id of the copy this script started (and what that started).

param([switch]$Once, [switch]$DryRun, [string]$Fixture = "", [switch]$Study, [switch]$Play)

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = New-Object System.Text.UTF8Encoding($false)    # what is piped to python: UTF-8 with no byte-order mark, or json.loads fails
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"
Set-Location (Join-Path $PSScriptRoot "..")
$RootDir = (Get-Location).Path
$SelfHash = (git hash-object tools/watch.ps1 2>$null)
. (Join-Path $PSScriptRoot "clear_incoming.ps1")    # Clear-Incoming: before each fast-forward and checkout (item 273)
$PassArgs = @(); if ($Once) { $PassArgs += "-Once" }; if ($DryRun) { $PassArgs += "-DryRun" }; if ($Fixture) { $PassArgs += @("-Fixture", $Fixture) }

$Machine = if ($env:OC_MACHINE) { $env:OC_MACHINE.ToLower() } else { "pc" }
switch ($Machine) {
    "mac" { $Label = "Mac"; $Queue = "Queue for the Mac"; $Who = "the Mac (Claudia)"; $Inbox = "## Back to Claudia"; $Other = "## Back to Claude" }
    "pc"  { $Label = "PC";  $Queue = "Queue for the PC";  $Who = "the PC (Claude)";   $Inbox = "## Back to Claude";   $Other = "## Back to Claudia" }
    default { Write-Output "WATCH: FAIL: OC_MACHINE must be mac or pc"; exit 1 }
}
$Slot = 1
if ($env:OC_SLOT) { if ($env:OC_SLOT -match '^[1-9][0-9]?$') { $Slot = [int]$env:OC_SLOT } else { Write-Output "WATCH: FAIL: OC_SLOT must be a number from 1"; exit 1 } }
$Claim = $Label; $Sfx = ""
if ($Slot -ne 1) { $Claim = "$Label $Slot"; $Sfx = "$Slot"; $Who = "$Who, slot $Slot" }
$Port = 24601 + 10 * ($Slot - 1)                # slot 2: 24611, slot 3: 24621 ...
if ($DryRun) { $Once = $true }
$Interval = if ($env:OC_WATCH_INTERVAL) { [int]$env:OC_WATCH_INTERVAL } else { 30 }
$RetryWait = if ($env:OC_WATCH_RETRY_WAIT) { [int]$env:OC_WATCH_RETRY_WAIT } else { 600 }
if (-not $env:OC_GODOT) { $env:OC_GODOT = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe" }

$Dir = if ($env:OC_WATCH_DIR) { $env:OC_WATCH_DIR } else { Join-Path $RootDir ".test" }
New-Item -ItemType Directory -Force $Dir | Out-Null
$Dir = (Resolve-Path $Dir).Path
$State = Join-Path $Dir "watch_$Machine$Sfx.state"; $Log = Join-Path $Dir "watch_$Machine$Sfx.log"; $Lock = Join-Path $Dir "watch_$Machine$Sfx.lock"
$MailSeen = Join-Path $Dir "watch_$Machine.mail"; $Tries = Join-Path $Dir "watch_$Machine$Sfx.tries"; $Usage = ".test/usage.csv"
$Alerts = Join-Path $Dir "watch_$Machine$Sfx.alerts"
$BeatEvery = if ($env:OC_WATCH_BEAT) { [int]$env:OC_WATCH_BEAT } else { 600 }
$Sim = if ($DryRun -and $Fixture -and $env:OC_WATCH_SIMULATE) { $env:OC_WATCH_SIMULATE.ToLower() } else { "" }
$EmptyTree = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"   # git's empty tree: a heartbeat carries no files
# walaby's privacy (his word, 2026-12-06: "lets create some rules going forward to protect me please"), told to every
# session by Run-Session; the same words as PRIVACY_RULE in tools/watch.sh
$PrivacyRule = 'Privacy: the repository is public, and every file you commit (NOW.md and DEVLOG.md included) and every commit message is published. Never write a folder path from this machine (no /Users/..., C:\Users\..., /Volumes/...; write paths from the project''s root, and say ''the scratchpad'' or ''$TMPDIR'' for temporary ones), a user or machine name, or walaby''s real name or mail address; he is ''walaby''. A picture you commit shows the game alone, never a desktop, a window title or a file browser. tools/hooks/pre-push refuses a push that holds one of these: then take it out of your unpushed commit and push again; never use --no-verify.'
# a verifier's last line, which alone sets the flag on her report (tools/watch.sh, TAIL)
# Item 358: a map item is done one section at a time (CLAUDE.md, the map's lane), and an item is never started twice
# with the same text; so the session that finishes a section and leaves the item changes its line, and is told how.
$SectionsTail = " A map item done section by section (tools/map_sections.json; CLAUDE.md, the map's lane): when you finish one section and the item applies to others not yet done, leave the item in the queue and, in the commit that finishes the section, run 'python tools/sections_done.py <item number> <section> ""Windows N""' on NOW.md: it adds the section to the item's '**Sections done:**' list, which changes the item's text, so the watcher starts it again for the next section (an item left with the same text is never started a second time). When the last section it applies to is done, take the item out as usual."
$VerdictTail = " The LAST line of your final message, alone on its line and unformatted, must be exactly 'VERDICT: PASS' when the change holds, or 'VERDICT: FAIL: <what>' when a test it should pass fails (a failure already known and owned by another item is said in the report, not a FAIL of this change)."
$script:Doing = "starting"
$script:DoingSince = Get-Date
$script:LastBeat = [datetime]::MinValue
$script:Last = ""
$script:Digest = ""
$script:WorkDir = ""
$script:SessionPid = 0                          # the session running now (its windows are "this slot's test")
$script:Windows = ""                            # what the last heartbeat said of game windows

function Say([string]$text) {
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $text
    Write-Host $line
    Add-Content -Path $Log -Value $line -Encoding UTF8
}
function Set-Doing([string]$what) {             # what the heartbeat says, and since when
    if ($what -ne $script:Doing) { $script:Doing = $what; $script:DoingSince = Get-Date }
}
function Idle([string]$text) {                  # the same idle line is said once, not every tick
    if ($text -ne $script:Last) { $script:Last = $text; Say $text }
    Set-Doing (Short ($text -replace '^WATCH: ', '') 140)
}
function Short([string]$text, [int]$n) { if ($text.Length -gt $n) { $text.Substring(0, $n) } else { $text } }
function Hash12([string]$text) {
    $sha = [System.Security.Cryptography.SHA1]::Create()
    $bytes = $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($text))
    (($bytes | ForEach-Object { $_.ToString("x2") }) -join "").Substring(0, 12)
}
function Role-Py { $input | python (Join-Path $RootDir "tools/watch_role.py") @args }   # pipeline input goes to its stdin

function Find-Claude {
    if ($env:OC_CLAUDE) { return $env:OC_CLAUDE }
    # cmd.exe must be given something it can run: claude.cmd or claude.exe, never the extensionless
    # npm shim or claude.ps1 (cmd hands those to their file association: Notepad).
    foreach ($name in @("claude.cmd", "claude.exe")) {
        $c = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($c) { return $c.Source }
    }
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

# whether this slot has a claim, else the top queue item it may take, else the top pool line: read by
# tools/pool.py look, the same reading as tools/watch.sh's (slot 1 the unmarked, slot 2 "(alongside)",
# slot N "(slot N)"; the pool's "(pc)" and "(any)" lines)
function Pool-Py { $input | python (Join-Path $RootDir "tools/pool.py") @args }
function Look {
    $now = Get-Now
    if ($null -eq $now) { return @("none", "no NOW.md") }
    $r = @(($now -join "`n") | Pool-Py look --machine $Machine --slot $Slot - 2>&1 | ForEach-Object { "$_" })
    $first = if ($r.Count -gt 0) { $r[0] } else { "" }
    if ($first -match '^(busy|work|pool|empty)\|(.*)$') { return @($Matches[1], $Matches[2]) }
    return @("none", "tools/pool.py look failed: $(Short ($r -join ' ') 100)")
}

function Get-NewMail {                          # new [ask] lines of this machine's inbox: @{Hash; Line}
    if ($Slot -ne 1) { return @() }             # only the first slot answers mail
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

# A mail or report session never works in the folder a builder is using: it gets its own checkout.
function Make-Worktree {
    $wt = Join-Path $RootDir ".test/wt_$Machine$(if ($Sfx) { "${Sfx}n" })"    # slot 2's notes: wt_pc2n, never its builder's wt_pc2
    git worktree remove --force $wt 2>&1 | Out-Null
    if (Test-Path $wt) { Remove-Item $wt -Recurse -Force -ErrorAction SilentlyContinue }
    git worktree prune 2>&1 | Out-Null
    git worktree add -q --detach $wt origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8
    if ($LASTEXITCODE -eq 0) { $script:WorkDir = $wt; return $true }
    $script:WorkDir = ""; return $false
}
function Remove-Worktree {
    if ($script:WorkDir) { git worktree remove --force $script:WorkDir 2>&1 | Add-Content -Path $Log -Encoding UTF8 }
    $script:WorkDir = ""
}
function Post-Note([string]$Section, [string]$Line, [string]$Drop = "", [string]$Msg = "NOW: a session's report") {   # the watcher itself writes a report into NOW.md and pushes it (own checkout);
    if ($DryRun) { Say "WATCH: DRY: would post under $Section`: $Line"; return }
    # $Drop: a queue item to close in the same commit.
    # Each of five tries starts again from origin/main and writes the note (and the drop) afresh, so a
    # push that loses a race, or someone's edit of the lines beside it, is tried again rather than lost.
    # (2026-12-06: one pull --rebase met Claudia's renumbering of the queue, stopped on the conflict, and
    # Vera's report and the closing of her item were lost without a word; the watcher then sat idle an
    # hour on her line. The Mac's post_note in tools/watch.sh does the same.)
    if (-not (Make-Worktree)) { Say "WATCH: could not make a checkout to post a note"; $ok = $false }
    else {
        $ok = $false
        $wait = if ($env:OC_WATCH_NOTE_WAIT) { [int]$env:OC_WATCH_NOTE_WAIT } else { 7 }   # seconds; times the try's number
        Push-Location $script:WorkDir
        try {
            for ($try = 1; $try -le 5 -and -not $ok; $try++) {
                if ($try -gt 1) { Start-Sleep -Seconds (($try - 1) * $wait) }
                git fetch -q origin 2>&1 | Add-Content -Path $Log -Encoding UTF8
                if ($LASTEXITCODE -ne 0) { continue }
                git reset -q --hard origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8
                if ($LASTEXITCODE -ne 0) { continue }
                # the lines go on stdin (`-`): PowerShell 5.1 strips the double quotes inside a native program's argument
                $Line | Role-Py note ($Section -replace '^## ', '') - 2>&1 | Add-Content -Path $Log -Encoding UTF8
                if ($LASTEXITCODE -ne 0) { continue }
                if ($Drop) {
                    $Drop | Role-Py drop - 2>&1 | Add-Content -Path $Log -Encoding UTF8
                    if ($LASTEXITCODE -ne 0 -and $try -eq 1) { Say "WATCH: the item to close was not found in NOW.md (someone took it out already?): $(Short $Drop 90)" }
                }
                git add NOW.md 2>&1 | Out-Null
                $Msg | git commit -q -F - 2>&1 | Add-Content -Path $Log -Encoding UTF8
                if ($LASTEXITCODE -ne 0) { continue }
                git push -q origin HEAD:main 2>&1 | Add-Content -Path $Log -Encoding UTF8
                if ($LASTEXITCODE -eq 0) { $ok = $true; if ($try -gt 1) { Say "WATCH: a note went up at try $try of 5" } }
            }
        } finally { Pop-Location }
        Remove-Worktree
    }
    if (-not $ok) {
        Say "WATCH: STOP-NOTE: a note could not be pushed after 5 tries; it is lost unless a human posts it: under $Section`: $(Short $Line 200)$(if ($Drop) { " (and close: $(Short $Drop 90))" })"
        if (-not $script:NoteFailing) {           # said in the other inbox by item 8's way, if it can be; never from inside its own failure
            $script:NoteFailing = $true
            try { Alert "a note could not be pushed after 5 tries and is lost (the log has it, STOP-NOTE): $(Short $Line 140)" } finally { $script:NoteFailing = $false }
        }
    }
}

# One line under the other machine's inbox, with [ask] so that it wakes that machine; $Key: said once only
function Alert([string]$Text, [string]$Key = "") {
    if ($Key -and (Test-Path $Alerts) -and (@(Get-Content $Alerts) -contains $Key)) { return }
    if ($Key -and (-not $DryRun -or $env:OC_WATCH_DIR)) { Add-Content -Path $Alerts -Value $Key }   # a dry run on the real state never uses up an alarm
    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
    $safe = $Text -replace '\[ask', '(ask'        # the item's own tags never make a second one
    Post-Note $Other "- $stamp · $Who watcher · [ask] $safe" "" "NOW: the $($script:Label)'s watcher: $(Short $safe 60)"   # $script:: Run-Session's own $Label is the item
}
function Stop-Say([string]$why) {               # every STOP: in the log, in the inbox, and in the last heartbeat
    Say "WATCH: STOP: $why"
    Set-Doing "stopped: $(Short $why 120)"
    Alert "STOP: the watcher has stopped and will do nothing until it is started again: $why"
}

function Push-Beat([string]$msg) {              # an empty commit on heartbeat/<machine>, on top of the last one: never main, never forced
    $branch = "heartbeat/$Machine$Sfx"
    for ($i = 0; $i -lt 2; $i++) {
        git fetch -q origin "+refs/heads/${branch}:refs/remotes/origin/$branch" 2>&1 | Out-Null   # fails harmlessly before the first beat
        $parent = (git rev-parse -q --verify "refs/remotes/origin/$branch" 2>$null)
        $ca = @("commit-tree", $EmptyTree); if ($parent) { $ca += @("-p", $parent) }
        $sha = ($msg | git @ca -F - 2>$null)
        if (-not $sha) { break }
        git push -q origin "${sha}:refs/heads/$branch" 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { return }
    }
    Say "WATCH: the heartbeat could not be pushed (will try at the next): $msg"
}
# Says what the watcher is doing, at most every $BeatEvery seconds (-Now: at once)
# Every beat ends with what tools/godot_running.py sees of the game's windows, and whose (NOW.md item 29;
# walaby, 2026-12-06 14:30: "the tracker said yes but I watched a debug window open"): "[windows: none]",
# "[windows: 1 this slot's test]", "[windows: 1 walaby's]", "[windows: ?]". tools/manage.py reads it.
function Windows-Seen {
    $w = @(& python (Join-Path $RootDir "tools/godot_running.py") beat $script:SessionPid 2>$null | Where-Object { $_ -match '^\[windows: ' })
    if ($w.Count -gt 0) { return $w[-1].Trim() } else { return "[windows: ?]" }
}
function Beat([switch]$Now, [string]$Extra = "", [string]$Windows = "") {
    if (-not $Now -and ((Get-Date) - $script:LastBeat).TotalSeconds -lt $BeatEvery) { return }
    $script:LastBeat = Get-Date
    if (-not $Windows) { $Windows = Windows-Seen }
    $script:Windows = $Windows
    $msg = "$($script:Claim) heartbeat $(Get-Date -Format 'yyyy-MM-dd HH:mm'): $($script:Doing) since $($script:DoingSince.ToString('HH:mm'))$Extra $Windows"
    if ($DryRun) { Say "WATCH: DRY: heartbeat: $msg"; return }
    Push-Beat $msg
}

# The flag and verdict that open a verifier's note, from her own last line alone (tools/watch.sh does the same:
# 2026-12-06, any FAIL quoted in a report, even "0 FAIL", set the flag). The verdict comes first, since the
# report is cut at 1500 characters.
function Verdict-Tag([string]$Digest, [int]$Rc) {
    $lines = @($Digest -split "`r?`n")
    $tag = ""; if ($Rc -ne 0) { $tag = "**SESSION FAILED** " }
    if (@($lines | Where-Object { $_ -match '^VERDICT: FAIL' }).Count -gt 0) { $tag = "**A TEST FAILED** " }
    elseif (@($lines | Where-Object { $_ -match '^VERDICT: PASS' }).Count -eq 0) { $tag = "$tag(no verdict line) " }
    $verd = @($lines | Where-Object { $_ -match '^VERDICT: (PASS|FAIL)' } | Select-Object -First 1)
    if ($verd.Count -gt 0) { $tag += (Short $verd[0] 200) + " · " }
    return $tag
}

# Item 202 (Iteration 392 on the Mac; walaby, 2026-12-07: "find ways to save tokens on development cost"):
# --tools loads only the built-in tools the role's set allows, plus Glob and Grep (read-only). Without it every
# session carried every tool's definition (the PC's MCP servers, skills and Chrome too), reread on every turn.
# None of them is in any role's set, so they are left out. Before --allowedTools, which only grants permission.
function Tool-Switches([string[]]$Tools) {
    if ($env:OC_WATCH_ALLTOOLS -eq "1") { return "" }   # the way back, should this PC's claude refuse a switch
    $bt = @("Glob", "Grep") + @($Tools | Where-Object { $_ -in @("Read", "Edit", "Write") })
    if ($Tools | Where-Object { $_ -like "Bash*" }) { $bt += "Bash" }
    return '--tools "' + ($bt -join ",") + '" --strict-mcp-config --disable-slash-commands --no-chrome'
}

# role model effort minutes label prompt claude -> 0 ran, 1 failed, 2 not signed in; $script:Digest holds the session's text
function Run-Session([string]$Role, [string]$Model, [string]$Effort, [int]$Minutes, [string]$Label, [string]$Prompt, [string]$Claude) {
    $tools = @(Role-Py tools $Role | Where-Object { $_ })
    # This PC's python is "python" ("python3" is the Microsoft Store's stand-in), and its Godot
    # is started as "$G" ... from Git Bash: allow both forms where the roster allows the Mac's.
    # (python, and godot_running.py where `ps` is allowed, come from watch_role.py's PC_EXTRA.)
    if ($tools -contains "Bash(python3:*)" -and -not ($tools -contains "Bash(python:*)")) { $tools += "Bash(python:*)" }
    if ($tools | Where-Object { $_ -like "Bash(*godot*" }) { $tools += "Bash(*godot.windows.opt.tools.64.exe*)" }
    $tmp = Join-Path $env:TEMP ("oc_watch_{0}" -f [guid]::NewGuid().ToString("N").Substring(0, 8))
    $inFile = "$tmp.in"; $outFile = "$tmp.out"
    # No session ever hosts on the game's own port (Net.PORT, 24565): walaby plays on this PC, and at 14:30 on
    # 2026-12-06 his game could not host ("Could not host on port ...") while a session's test held it (item 30).
    # Every slot has a port of its own (slot 1: 24601, slot 2: 24611 ...), and a mail session one beside it.
    $sp = $Port; if ($Label -eq "mail") { $sp = $Port + 5 }
    $Prompt = $Prompt + " Never host or join on the game's own port (24565, Net.PORT in core/net.gd): walaby may be playing on this PC and needs it. Give every Godot run of yours that hosts or joins --port=$sp (after --, like the other switches), and every tool that takes a port (-Port in tools/*.ps1) the same; a run that would host on 24565 is not started."
    $Prompt = $Prompt + " " + $PrivacyRule + " (On this PC: Python is 'python', not 'python3'; Godot is " + $env:OC_GODOT + "; the shell is Git Bash; to see whether a copy of Godot is running, and whose, run: python tools/godot_running.py)"
    # Item 200 (walaby, 2026-12-07 15:15: "the PC is doing that midair car test again"): no session opens a game
    # window while one that is not its own is open (his game, a hosted game, another slot's test). Not by asking:
    # every session gets tools/window_guard.py as a PreToolUse hook, which refuses a windowed Godot run then.
    $Prompt = $Prompt + " Game windows (item 200): never open a game window while one that is not your own is open (walaby's game, a hosted game, another slot's test). A hook (tools/window_guard.py) refuses any Bash or PowerShell call that starts Godot without --headless while one is: it says 'WINDOW: refused'. Then run it --headless, or wait with 'python tools/godot_running.py gate --wait=300' and try once more; if it is still refused, log the windowed run as owed and say so in your report. Never get round the hook another way (a script, Start-Process, Python's subprocess)."
    [System.IO.File]::WriteAllText($inFile, $Prompt, (New-Object System.Text.UTF8Encoding($false)))
    if ($Sim -and $env:OC_WATCH_PROMPT_OUT) { [System.IO.File]::WriteAllText($env:OC_WATCH_PROMPT_OUT, $Prompt, (New-Object System.Text.UTF8Encoding($false))) }   # a check reads what a session is told
    $budget = if ($env:OC_WATCH_BUDGET) { " --max-budget-usd $($env:OC_WATCH_BUDGET)" } else { "" }
    $allowed = ($tools | ForEach-Object { '"' + $_ + '"' }) -join " "
    $dir = if ($script:WorkDir) { $script:WorkDir } else { $RootDir }
    $guard = (Join-Path $dir "tools/window_guard.py") -replace '\\', '/'
    $settings = @{ hooks = @{ "PreToolUse" = @(@{ matcher = "Bash|PowerShell"; hooks = @(@{ type = "command"; command = "python `"$guard`""; timeout = 120 }) }) } } | ConvertTo-Json -Depth 8
    $setFile = "$tmp.settings.json"
    [System.IO.File]::WriteAllText($setFile, $settings, (New-Object System.Text.UTF8Encoding($false)))
    # the prompt goes in on standard input, so no quoting of it can go wrong
    $cmd = '""{0}" -p --model {1} --effort {2} --output-format json{3} --permission-mode acceptEdits --settings "{7}" {8} --allowedTools {4} < "{5}" > "{6}" 2>&1"' -f $Claude, $Model, $Effort, $budget, $allowed, $inFile, $outFile, $setFile, (Tool-Switches $tools)
    if ($Sim) {                                 # a check: a stand-in that sleeps past the limit or ends at once; no claude, no usage row
        $nap = if ($Sim -eq "timeout") { 60 } else { 0 }
        $p = Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoProfile", "-Command", "Start-Sleep -Seconds $nap") -PassThru -WindowStyle Hidden
    } else {
        $p = Start-Process -FilePath "cmd.exe" -ArgumentList @("/c", $cmd) -WorkingDirectory $dir -PassThru -WindowStyle Hidden
    }
    $limitSec = if ($Sim -and $env:OC_WATCH_LIMIT_SECONDS) { [int]$env:OC_WATCH_LIMIT_SECONDS } else { $Minutes * 60 }
    $start = Get-Date; $rc = $null
    $script:SessionPid = $p.Id
    while ($null -eq $rc) {                     # wait in short pieces, so the heartbeat goes on while a session runs
        $left = $limitSec - ((Get-Date) - $start).TotalSeconds
        if ($left -le 0) {
            Say "WATCH: the session ran over $Minutes minutes; stopping it by its process id ($($p.Id))"
            taskkill /PID $p.Id /T /F 2>&1 | Out-Null
            $rc = 124
            Alert "a session ran past its time limit ($Minutes min) and was stopped by the watcher: $Label"
            break
        }
        $piece = [int][Math]::Ceiling([Math]::Min([Math]::Min(60, $BeatEvery), $left) * 1000)
        if ($p.WaitForExit($piece)) { $rc = $p.ExitCode; break }
        # look at the windows every piece (a minute at most): a change is beaten at once, so the tracker's
        # "Can you play?" is never more than a minute behind a test window opening or closing
        $w = Windows-Seen
        $ex = ", {0} of {1} min" -f [int][Math]::Floor(((Get-Date) - $start).TotalMinutes), $Minutes
        if ($w -ne $script:Windows) { Beat -Now -Extra $ex -Windows $w } else { Beat -Extra $ex -Windows $w }
    }
    $script:SessionPid = 0
    $raw = if (Test-Path $outFile) { Get-Content -Raw -Encoding UTF8 $outFile } else { "" }
    if (-not $raw) { $raw = " " }
    if ($Sim) {
        $st = switch ($Sim) { "ok" { "STATUS: ok" } "login" { "STATUS: login" } default { "STATUS: error" } }
        $dg = @("(a stand-in session: $Sim)", $st)
    } else { $dg = @($raw | Role-Py digest $Machine $Role $Model $Effort $Label) }
    $script:Digest = ($dg -join "`n")
    Add-Content -Path $Log -Value $script:Digest -Encoding UTF8
    Say "WATCH: session ended with code $rc ($Role, $Model, $Effort)"
    Remove-Item $inFile, $outFile, $setFile -ErrorAction SilentlyContinue
    $status = ($dg | Select-Object -Last 1)
    if ($status -eq "STATUS: login") { return 2 }
    if ($status -eq "STATUS: ok") { return 0 }
    return 1
}

# The study's recordings (Windows 45; walaby, 2026-12-06 11:18: "I'm gonna run around for a while and get
# you reference shots then you will take the video and turn it into frames you can analyze"). Slot 1 only,
# at most every OC_STUDY_EVERY seconds (300), and only with no session running: plain PowerShell and python,
# no model. It runs .test/study/frames.py --new, which cuts every clip in the capture folder it has not cut
# (frames.py remembers them in .test/study/cut.json) into contact sheets in .test/study/sheets/; and once,
# .test/study/read_settings.py on the older game's folder (numbers.txt). Both folders are named only in
# .test/study/folders.txt, on this machine, never committed; the watcher writes a template of it if there is
# none. When there are sheets no session has been given, it posts one "[bea]" study item to the
# PC's queue (for slot 1, which works in the main folder where the sheets are), unless one is already queued. Neither script nor any sheet is in the repository.
$StudyEvery = if ($env:OC_STUDY_EVERY) { [int]$env:OC_STUDY_EVERY } else { 300 }
$script:LastStudy = [datetime]::MinValue
$script:StudySaid = ""
function Study-Pass {
    if ($Slot -ne 1 -or $Fixture -or ($DryRun -and -not $Study)) { return }
    if (-not $Study -and ((Get-Date) - $script:LastStudy).TotalSeconds -lt $StudyEvery) { return }
    $script:LastStudy = Get-Date
    $sd = Join-Path $RootDir ".test/study"
    New-Item -ItemType Directory -Force $sd | Out-Null
    $fp = Join-Path $sd "frames.py"
    $spare = Join-Path $RootDir ".test/wt_pc2/.test/study/frames.py"   # where slot 2's builder wrote it, when it could not write here
    if ((Test-Path $spare) -and (-not (Test-Path $fp) -or (Get-Item $spare).LastWriteTime -gt (Get-Item $fp).LastWriteTime)) {
        Copy-Item $spare $fp -Force; Say "WATCH: study: took frames.py from slot 2's checkout"
    }
    if (-not (Test-Path $fp)) { return }
    $ft = Join-Path $sd "folders.txt"
    if (-not (Test-Path $ft)) {
        $tpl = @("# The study's folders, on this machine only: never committed, never written into NOW.md or the DEVLOG.",
                 "# captures: NVIDIA's capture folder itself (its recorder's own key starts and stops a clip); frames.py --new looks two folders down in it, one per program, the desktop's included. older_game: the older game's own folder, for read_settings.py.",
                 "captures=%USERPROFILE%\Videos", "older_game=")
        [System.IO.File]::WriteAllLines($ft, $tpl, (New-Object System.Text.UTF8Encoding($false)))
        Say "WATCH: study: wrote a template .test/study/folders.txt (captures: NVIDIA's default folder; older_game: empty)"
    }
    $out = @(python $fp --new 2>&1 | ForEach-Object { "$_" })
    $last = ($out | Select-Object -Last 1)
    if ($last -ne $script:StudySaid) { $script:StudySaid = $last; $out | ForEach-Object { Say "WATCH: study: $_" } }
    $fresh = 0
    if ($last -match '^FRAMES: ([0-9]+) new sheets') { $fresh = [int]$Matches[1] }
    # read_settings.py, once: when older_game= is filled in and numbers.txt has not been written from it
    $older = ""; foreach ($l in Get-Content $ft -Encoding UTF8) { if ($l -match '^\s*older_game\s*=\s*(.+?)\s*$') { $older = [Environment]::ExpandEnvironmentVariables($Matches[1].Trim('"')) } }
    $rs = Join-Path $sd "read_settings.py"; $done = Join-Path $sd "numbers.done"
    $numbers = $false
    if ($older -and (Test-Path $older) -and (Test-Path $rs) -and -not (Test-Path $done)) {
        $r = @(python $rs $older 2>&1 | ForEach-Object { "$_" })
        Set-Content -Path $done -Value (Get-Date -Format "yyyy-MM-dd HH:mm")
        Say "WATCH: study: read_settings.py ran once (numbers.txt): $(Short (($r | Select-Object -Last 1)) 120)"
        $numbers = $true
    }
    $pend = Join-Path $sd "unread.txt"
    $owed = 0; if (Test-Path $pend) { $owed = [int]((Get-Content $pend -Raw).Trim()) }
    $owed += $fresh
    $owedNumbers = $numbers -or ((Test-Path (Join-Path $sd "numbers.owed")))
    if ($owed -le 0 -and -not $owedNumbers) { Remove-Item $pend -ErrorAction SilentlyContinue; return }
    Set-Content -Path $pend -Value $owed
    if ($numbers) { Set-Content -Path (Join-Path $sd "numbers.owed") -Value "1" }
    $now = Get-Now
    if ($null -eq $now -or ($now -join "`n").Contains("**Study: read what the recordings give**")) { return }   # one is waiting or in hand: it reads the index whole
    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
    $what = @(); if ($owed -gt 0) { $what += "$owed new contact sheets (``.test/study/sheets/index.md`` lists every sheet by question)" }
    if ($owedNumbers) { $what += "``.test/study/numbers.txt``, written by read_settings.py" }
    # not "(alongside)": slot 1 works in the main folder, where the sheets are; slot 2's sessions cannot read it
    $item = "14. [bea] **Study: read what the recordings give** (the PC's watcher, $stamp, Windows 45: $($what -join '; and ')): read each sheet against its question in ``docs/lessons/study.md`` (J-1 to J-9, B-1 to B-7, D-1 to D-7; numbers.txt: S1 to S5) and fill its 'Found' column: counts and measures where you can (rulers: a person 1.8 m, a car 4.5 m long, a lane 3.5 m; a D clip's frames are 0.5 s apart), and what you see in your own words, saying which game. Sheets nobody can match to a question are listed under 'unnamed'. Never write a clip's name, a file's name or a folder into the repository, and commit no frame or sheet. Open neither game's folder nor the capture folder: the sheets and numbers.txt are all you read."
    Post-Note "## Queue for the PC (Claude), in order" $item "" "NOW: the PC's watcher queues a study session ($(if ($owed -gt 0) { "$owed sheets" } else { "numbers.txt" }))"
    if ($DryRun) { return }
    Remove-Item $pend, (Join-Path $sd "numbers.owed") -ErrorAction SilentlyContinue
}

# The Play pass (item 263; walaby, 2026-12-08: "cmon Claudia we gotta automate remember"): what walaby makes
# in play comes in by itself. Slot 1 only, beside the Study pass, at most every OC_PLAY_EVERY seconds (300),
# only between sessions, no model. tools/play_pass.py copies new pictures (and the note beside each, Mac item
# 264) and lag files from the game's user folder into .test/play/ (ignored by git), and runs
# tools/lag_report.py --cell=100 on the lag rows no session has been given into .test/play/lag_summary.md.
# When there are new pictures, or a summary of slow play, and no reading item is in NOW.md, it queues one
# "[sonnet medium]" item that reads only .test/play/. The user folder is never named in the log or NOW.md.
$PlayEvery = if ($env:OC_PLAY_EVERY) { [int]$env:OC_PLAY_EVERY } else { 300 }
$script:LastPlay = [datetime]::MinValue
$script:PlaySaid = ""
$PlayTitle = "**Read walaby's new photos and lag summary**"
function Play-Pass {
    if ($Slot -ne 1 -or $Fixture -or ($DryRun -and -not $Play)) { return }
    if (-not $Play -and ((Get-Date) - $script:LastPlay).TotalSeconds -lt $PlayEvery) { return }
    $script:LastPlay = Get-Date
    $now = Get-Now
    if ($null -eq $now) { return }                # no NOW.md to read: whether an item waits is not known
    $waiting = ($now -join "`n").Contains($PlayTitle)
    $pp = @("tools/play_pass.py", "--waiting=$(if ($waiting) { 1 } else { 0 })"); if ($DryRun) { $pp += "--dry-run" }
    $out = @(python (Join-Path $RootDir $pp[0]) $pp[1..($pp.Count - 1)] 2>&1 | ForEach-Object { "$_" })
    $last = ($out | Select-Object -Last 1)
    if ($DryRun -or $out.Count -gt 1 -or $last -ne $script:PlaySaid) { $script:PlaySaid = $last; $out | ForEach-Object { Say "WATCH: play: $_" } }
    if ($last -notmatch '^PLAY: owed_photos=([0-9]+) lag_rows=([0-9]+) slow=([01]) queue=1$') { return }
    # tools/roles.json, "play_queues": false (walaby, 2026-12-10): the pass still copies and sums up, and queues no
    # reading session; what it brought in is read from .test/play/ by its owner, with no model
    $pq = $true; try { $pq = (Get-Content (Join-Path $RootDir "tools/roles.json") -Raw | ConvertFrom-Json).play_queues -ne $false } catch { }
    if (-not $pq) { return }
    $photos = [int]$Matches[1]; $rows = [int]$Matches[2]; $slow = $Matches[3] -eq "1"
    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
    $what = @(); if ($photos -gt 0) { $what += "$photos new photos in ``.test/play/photos/``" }
    if ($slow) { $what += "a lag summary of $rows slow rows, ``.test/play/lag_summary.md``" }
    # not "(alongside)": slot 1 works in the main folder, where .test/play/ is; slot 2's sessions cannot read it
    $item = "15. [sonnet medium] $PlayTitle (the PC's watcher, $stamp, item 263: $($what -join '; and ')): read only ``.test/play/``. For each new photo (``.test/play/state.json`` lists them under ``pending``, else ``owed_photos``), say what is wrong in it and where, from the note beside it (the same name, another ending) when there is one. From ``.test/play/lag_summary.md`` (the rows it read are in ``.test/play/new/``), say where play was slow, when, and what rose with it. Write it under ""Back to Claudia"" with ``[ask]``, a line or two a finding, proposing items for Claudia to queue: the look's for the PC, systems' (frame time, traffic, streaming) for the Mac. Never write a file's name, a folder or anything from this machine into the repository, and commit no picture, lag file or summary. Change no code."
    Post-Note "## Queue for the PC (Claude), in order" $item "" "NOW: the PC's watcher queues a reading of walaby's play ($photos photos, $rows lag rows)"
    if ($DryRun) { return }
    git fetch -q origin main 2>&1 | Out-Null
    $after = Get-Now
    if ($null -ne $after -and ($after -join "`n").Contains($PlayTitle)) {   # it went up: what it was posted for is given once it has gone again
        python (Join-Path $RootDir "tools/play_pass.py") --posted 2>&1 | ForEach-Object { Say "WATCH: play: $_" }
    }
}

# The Relay pass (walaby, 2026-12-10): tools/pc_relay.py, beside the Play pass, slot 1 only, at most every
# OC_PLAY_EVERY seconds, only between sessions, no model. Out of git: the GDScript source as Markdown, a file a script
# in .test/gd_mirror/ when HEAD has moved, and once the street reference from the newest videos. Into git: the text files
# its owner leaves in .test/to_repo/ go to staging/ and are pushed, each read by tools/privacy.py's rules first.
# Into the game (walaby, 2026-12-11): data and documents left in .test/gemini_drop/ go to the same path under mods/base/ or
# docs/, are checked (privacy, mod_docs, the load check) and pushed; what fails goes to .test/gemini_rejected/ with a note.
$script:LastRelay = [datetime]::MinValue
$script:RelaySaid = ""
function Relay-Pass {
    if ($Slot -ne 1 -or $Fixture -or $DryRun) { return }
    if (((Get-Date) - $script:LastRelay).TotalSeconds -lt $PlayEvery) { return }
    $script:LastRelay = Get-Date
    $out = @(python (Join-Path $RootDir "tools/pc_relay.py") --mirror --stage --drop 2>&1 | ForEach-Object { "$_" })
    $all = $out -join " | "
    if ($all -ne $script:RelaySaid) { $script:RelaySaid = $all; $out | ForEach-Object { Say "WATCH: relay: $_" } }
}

function Get-Tries([string]$id) {
    if (-not (Test-Path $Tries)) { return 0 }
    $n = 0
    foreach ($l in Get-Content $Tries) { $f = $l -split " "; if ($f[0] -eq $id) { $n = [int]$f[1] } }
    return $n
}

# one look; returns $true to go on, $false to stop and ask a human, "restart" to start again on a new script
function Step {
    $claude = Find-Claude
    if (-not $claude -or -not (Test-Path $claude)) { Stop-Say "no claude program found (set OC_CLAUDE to claude.cmd or claude.exe)"; return $false }
    if (-not $Fixture) {
        git fetch -q origin main 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { Say "WATCH: fetch failed, will try again"; return $true }
        $newest = (git rev-parse -q origin/main:tools/watch.ps1 2>$null)
        if ($Slot -ne 1) {
            # a second slot never moves the main folder (the first slot's builder may be at work in it):
            # it restarts once the main folder's copy has changed, which the first slot's pull does
            if (-not $DryRun -and (git hash-object tools/watch.ps1) -ne $SelfHash) { Say "WATCH: the main folder has a new tools/watch.ps1; restarting on it"; return "restart" }
        } elseif ($newest -and $newest -ne $SelfHash -and -not $DryRun) {
            if ((git rev-parse HEAD) -ne (git rev-parse origin/main)) { Clear-Incoming | Out-Null; git merge --ff-only -q origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8 }
            if ((git hash-object tools/watch.ps1) -eq $newest) { Say "WATCH: a pull brought a new tools/watch.ps1; restarting on it"; return "restart" }
            Idle "WATCH: a new tools/watch.ps1 is on origin but this folder cannot fast-forward to it yet; carrying on with this one"
        }
    }
    try { Study-Pass } catch { Say "WATCH: study: the pass failed: $_" }   # never stops the watcher
    try { Play-Pass } catch { Say "WATCH: play: the pass failed: $_" }     # the same (item 263)
    try { Relay-Pass } catch { Say "WATCH: relay: the pass failed: $_" }   # the same (tools/pc_relay.py)
    $r = Look; $kind = $r[0]; $text = $r[1]

    $mail = @(Get-NewMail)
    if ($mail.Count -gt 0) {
        $urgent = @($mail | Where-Object { $_.Line -match '\[ask!' }).Count -gt 0
        $first = Short ($mail[0].Line) 100
        if ($kind -eq "busy" -and -not $urgent) {
            Idle "WATCH: mail: $($mail.Count) line(s) waiting for the end of the job in hand"
        } elseif ($DryRun) {
            $when = if ($urgent) { ", at once" } else { "" }
            Say "WATCH: DRY: would answer $($mail.Count) line(s) of mail$when`: $first"
        } else {
            if (-not (Make-Worktree)) { Say "WATCH: could not make a checkout for the mail; will try again"; return $true }
            $mail | ForEach-Object { Add-Content -Path $MailSeen -Value $_.Hash }
            $lines = ($mail | ForEach-Object { $_.Line }) -join "`n"
            $limit = " You work in a checkout of your own, so nothing here disturbs a job in hand: touch only NOW.md, commit only it, git pull --rebase before git push, and start no other work."
            Say "WATCH: answering $($mail.Count) line(s) of mail ($(Short $first 90))"
            Set-Doing "answering $($mail.Count) line(s) of mail"
            $d = (Role-Py resolve "[dispatcher]") -split "`t"
            $prompt = "$($d[4]) You are $Who, started by tools/watch.ps1 because mail came into your inbox ('$Inbox' in NOW.md). Pull first. Answer it in one or two lines appended to the other machine's inbox ('$Other'), written '- YYYY-MM-DD HH:MM · <your name> · <answer>' with the time read from the clock. If your answer needs the other side to answer back, tag it [ask 2] (or [ask 3] if the line you are answering was [ask 2]); never write [ask 4], put it to walaby under 'Questions' instead; a plain thanks carries no tag. If the mail asks for a job, do not do it here: Claudia queues it in the right queue per CLAUDE.md, and the PC writes it back under Claudia's inbox. Commit and push NOW.md only.$limit The mail: $lines"
            $rs = Run-Session "dispatcher" $d[1] $d[2] ([int]$d[3]) "mail" $prompt $claude
            Remove-Worktree
            if ($rs -ne 0) {
                $drop = @($mail | ForEach-Object { $_.Hash })
                if (Test-Path $MailSeen) { Set-Content -Path $MailSeen -Value @(Get-Content $MailSeen | Where-Object { $drop -notcontains $_ }) }
                if ($rs -eq 2) { Stop-Say "the claude program is not signed in (or its sign-in has expired): run it once by hand and type /login; mail will be delivered when the watcher is started again"; return $false }
                Say "WATCH: the mail session failed; it will be tried again in $RetryWait seconds"; Start-Sleep -Seconds $RetryWait
            }
        }
        return $true
    }

    switch ($kind) {
        "busy"  { Idle "WATCH: idle: $Claim has a claim in hand: $text"; return $true }
        { $_ -in "empty", "none" } { Idle "WATCH: idle: $text"; return $true }
    }
    $id = Hash12 $text
    if ((Test-Path $State) -and ((Get-Content $State -Raw).Trim() -eq $id)) {
        Idle "WATCH: idle: top item already started once and is still on the queue (look at watch_$Machine.log):$(Short $text 90)"
        Alert "the top of the $Label's queue was started once and is still there, so the watcher will not start it again until it changes or is taken out: $(Short $text 110)" $id
        return $true
    }
    $res = (Role-Py resolve $text) -split "`t"
    $role = $res[0]; $model = $res[1]; $effort = $res[2]; $minutes = [int]$res[3]; $brief = $res[4]
    $name = (Role-Py name $role)
    # the plan's budget (tools/manage.py gate): hold while today's share is spent; walaby's ! items and the verifier go
    $gate = @(python (Join-Path $RootDir "tools/manage.py") gate $text)
    $gateCode = $LASTEXITCODE
    $gateWhy = (($gate | Where-Object { $_ }) | Select-Object -Last 1)
    if ($gateCode -eq 1) { Idle "WATCH: hold: $gateWhy (no try counted): $(Short $text 70)"; return $true }
    if ($DryRun -and -not $Sim) {
        Set-Doing "dry run: would start $name on $(Short $text 70)"
        if ($kind -eq "pool") { Say "WATCH: DRY: would take the pool's top line for $Claim and start $name ($role`: $model, $effort) on it: $(Short $text 110) ($gateWhy)"; return $true }
        Say "WATCH: DRY: would start $name ($role`: $model, $effort) on $Claim`: $(Short $text 110) ($gateWhy)"
        Say "WATCH: DRY: its tools: $(Tool-Switches @(Role-Py tools $role | Where-Object { $_ }))"
        if ($role -eq "verifier") {                 # try the close on a copy of what was read: the item must be found
            $copy = Join-Path ([System.IO.Path]::GetTempPath()) "oc_watch_dry_$PID"
            New-Item -ItemType Directory -Force $copy | Out-Null
            [System.IO.File]::WriteAllText((Join-Path $copy "NOW.md"), ((Get-Now) -join "`n"), (New-Object System.Text.UTF8Encoding($false)))
            Push-Location $copy
            try { $text | Role-Py drop - | Out-Null; $found = ($LASTEXITCODE -eq 0) } finally { Pop-Location }
            $left = @(Get-Content -Encoding UTF8 (Join-Path $copy "NOW.md") | Where-Object { $_.Trim() -eq $text.Trim() }).Count
            Remove-Item $copy -Recurse -Force -ErrorAction SilentlyContinue
            if ($found -and $left -eq 0) { Say "WATCH: DRY: would post her report and close her item (found, taken out of a copy)" }
            else { Say "WATCH: DRY: FAIL: her item would not be closed (not found in NOW.md)" }
        }
        return $true
    }

    $poolClaim = ""
    if ($kind -eq "pool" -and -not $Fixture) {   # the watcher claims the pool line itself: one push, so two slots never take the same line
        if (-not (Make-Worktree)) { Say "WATCH: could not make a checkout to take a pool line; will try again"; return $true }
        Push-Location $script:WorkDir
        try { $po = @(Pool-Py claim --machine $Machine --slot $Slot --time (Get-Date -Format "yyyy-MM-dd HH:mm") 2>&1 | ForEach-Object { "$_" }); $prc = $LASTEXITCODE } finally { Pop-Location }
        Remove-Worktree
        $took = @($po | Where-Object { $_.StartsWith("POOL: took ") }); $cl = @($po | Where-Object { $_.StartsWith("POOL: claim ") })
        if ($prc -ne 0 -or $took.Count -eq 0) { Idle "WATCH: pool: nothing taken: $(Short ([string]($po | Select-Object -Last 1)) 140)"; return $true }
        $text = $took[0].Substring(11); $poolClaim = if ($cl.Count) { $cl[0].Substring(12) } else { "" }
        $id = Hash12 $text
        $res = (Role-Py resolve $text) -split "`t"
        $role = $res[0]; $model = $res[1]; $effort = $res[2]; $minutes = [int]$res[3]; $brief = $res[4]
        $name = (Role-Py name $role)
        Say "WATCH: pool: $Claim took $(Short $text 110)"
        git fetch -q origin main 2>&1 | Out-Null
    }
    $beside = ""
    if ($Slot -ne 1) {
        # its own checkout, kept between sessions (as tools/watch.sh): brought to origin/main before each
        $wt = Join-Path $RootDir ".test/wt_$Machine$Sfx"
        if (-not $Fixture) {
            if (Test-Path $wt) {
                Push-Location $wt
                try {
                    git fetch -q origin main 2>&1 | Add-Content -Path $Log -Encoding UTF8
                    $okf = ($LASTEXITCODE -eq 0)
                    if ($okf) { $cl = Clear-Incoming; if ($cl.Count) { Say "WATCH: took out $($cl.Count) untracked file(s) that origin/main adds in $wt (Godot's own, or the same as the one coming in)" }; git checkout -q --detach origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8; $okf = ($LASTEXITCODE -eq 0) }
                } finally { Pop-Location }
                if (-not $okf) { Stop-Say "the checkout $wt cannot go to origin/main (work left in it?); a human looks"; return $false }
            } else {
                git worktree prune 2>&1 | Out-Null
                git worktree add -q --detach $wt origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8
                if ($LASTEXITCODE -ne 0) { Say "WATCH: could not make $wt; will try again"; return $true }
            }
            $script:WorkDir = $wt
        }
        $beside = " You are slot $Slot on this machine: another of the team is working at the same time in the main folder. Your claim line in 'In hand' starts '- $Claim · '. You work in your own checkout ($wt): run Godot there with --path set to it, never on the main folder. A Godot copy started --headless with another --path is a teammate's test, not walaby's game: you may run your own headless tests beside it; a copy with a window means walaby is playing: then edit and parse-check only. Give every Godot run that hosts or joins --port=$Port (after --, like the other switches), so it never meets the first slot's on the game's own port: two hosts on one port hang (Vera, 2026-12-06: 2 of 9 load checks). Your Windows number is the next free one when you commit; if git pull --rebase brings a Windows entry of the same number, take the next number. Two entries added to DEVLOG.md at the same place are expected: keep both, in order of their times."
    } elseif (-not $Fixture -and (git rev-parse HEAD) -ne (git rev-parse origin/main)) {
        $cl = Clear-Incoming; if ($cl.Count) { Say "WATCH: took out $($cl.Count) untracked file(s) that origin/main adds (Godot's own, or the same as the one coming in)" }
        git merge --ff-only origin/main 2>&1 | Add-Content -Path $Log -Encoding UTF8
        if ($LASTEXITCODE -ne 0) { Stop-Say "cannot fast-forward; a human decides (CLAUDE.md, Two machines)"; return $false }
    }
    Set-Content -Path $State -Value $id
    Say "WATCH: starting $name ($role`: $model, $effort) on $Claim`: $(Short $text 110)"
    $num = if ($text -match '^([0-9]+)\. ') { "item $($Matches[1])" } else { "the top item" }
    Set-Doing "running $name ($role`: $model, $effort) on $num ($(Short ($text -replace '^[0-9]+\. ', '') 70))"
    Beat -Now
    $intro = "You are $Who, started by tools/watch.ps1 because the top of your queue in NOW.md has an item and you have nothing in hand. $brief Do the protocol in CLAUDE.md ('One dispatcher'): pull, claim the top item (commit NOW alone, push), do that item only, take its line out in the commit that finishes it, push."
    if ($kind -eq "pool") { $intro = "You are $Who, started by tools/watch.ps1 because your own queue has nothing for you and the pool in NOW.md ('## Pool') had a line. The watcher has already claimed it for you: your line in 'In hand' is '$poolClaim'. Do not claim it again and take no other pool or queue item. $brief Pull first, then do that item only (CLAUDE.md, 'One dispatcher'), take your In hand line out in the commit that finishes it, and push." }
    $started = Get-Date
    $prompt = "$intro Read only as much of CLAUDE.md, CONTRIBUTING.md and the DEVLOG's last sections as that item needs. Radio rounds are not part of this unless the item says so. Stop after the one item and say what is left; do not take the next. You have $minutes minutes in all and are stopped at the end of them, losing what is not committed: give every tool run a time limit of a few minutes, and once two thirds of your time is gone start nothing new: commit and push what is proven, and write what is not into the DEVLOG's entry.$beside The item: $text"
    if ($role -eq "verifier") { $prompt += $VerdictTail } else { $prompt += $SectionsTail }
    $rs = Run-Session $role $model $effort $minutes (Short $text 60) $prompt $claude
    $script:WorkDir = ""                        # slot 2's checkout stays for the next session; it is not removed
    $poolNote = ""
    if ($kind -eq "pool" -and -not $Fixture) {  # tools/manage.py adds the minutes up: the idle time the pool removed
        $poolNote = "pool $(($text -split '\.')[0]), $([int][math]::Ceiling(((Get-Date) - $started).TotalMinutes)) min · "
        if ($rs -ne 0 -and (Make-Worktree)) {
            Push-Location $script:WorkDir
            try { $ro = @($text | Pool-Py release --machine $Machine --slot $Slot --line - --time (Get-Date -Format "yyyy-MM-dd HH:mm") 2>&1 | ForEach-Object { "$_" }) } finally { Pop-Location }
            Remove-Worktree
            $last = [string]($ro | Select-Object -Last 1)
            Say "WATCH: pool: $last"; $poolNote += "$($last -replace '^POOL: ', '') · "
        }
    }
    if (-not $Fixture) {
        $stamp = Get-Date -Format "yyyy-MM-dd HH:mm"
        if ($role -eq "verifier") {
            $report = Short ((($script:Digest -split "`n") | Where-Object { $_ -notmatch '^STATUS:' }) -join " ") 1500
            $tag = Verdict-Tag $script:Digest $rs
            Post-Note $Other "- $stamp · $name, verifier ($model, $effort), on the $Claim · ${tag}Report on: $(Short $text 70) · $report" $text   # she cannot edit: the watcher closes her item
        } else {
            $cost = ""
            if (Test-Path $Usage) { $cost = ((Get-Content $Usage | Select-Object -Last 1) -split ",")[5] }
            $costText = if ($cost) { "`$$cost at list price" } else { "cost unknown" }
            $word = if ($rs -eq 0) { "done" } else { "**FAILED** (try $((Get-Tries $id) + 1))" }
            $safe = (Short $text 110) -replace '\[ask', '(ask'      # a report never wakes anybody
            Post-Note $Other "- $stamp · $name ($role`: $model, $effort) on the $Claim · $word · $costText · $poolNote$safe"
        }
    }
    if ($rs -ne 0) {
        $n = (Get-Tries $id) + 1
        Add-Content -Path $Tries -Value "$id $n"
        if ($rs -eq 2) { Remove-Item $State -ErrorAction SilentlyContinue; Stop-Say "the claude program is not signed in (or its sign-in has expired): run it once by hand and type /login, then start the watcher again"; return $false }
        if ($n -ge 2) {
            Say "WATCH: FAILED TWICE, not trying this item again; a human looks (the log above): $(Short $text 90)"
            Alert "FAILED TWICE: the watcher will not try this item again; a human looks at its log: $(Short $text 110)" $id
        } else {
            Remove-Item $State -ErrorAction SilentlyContinue
            Say "WATCH: the session failed; it will be tried once more in $RetryWait seconds"
            Set-Doing "waiting $RetryWait s to try once more: $(Short $text 60)"; Beat -Now
            Start-Sleep -Seconds $RetryWait
        }
    }
    return $true
}

if ($Study) { Study-Pass; Write-Output "WATCH: study pass done"; exit 0 }
if ($Play) { Play-Pass; Write-Output "WATCH: play pass done"; exit 0 }
if (-not $DryRun) {
    if (Test-Path "$Lock/pid") {
        $old = (Get-Content "$Lock/pid" -ErrorAction SilentlyContinue)
        # A lock written before Windows last started is stale whatever its pid now names (item 344: after a
        # restart the old pid may belong to some other program, and the watcher started at sign-in would stop).
        $bootAt = try { (Get-CimInstance Win32_OperatingSystem).LastBootUpTime } catch { [datetime]::MinValue }
        $fresh = (Get-Item "$Lock/pid").LastWriteTime -gt $bootAt
        if ($fresh -and $old -and (Get-Process -Id ([int]$old) -ErrorAction SilentlyContinue)) {
            Write-Output "WATCH: FAIL: a watcher for $Machine is already running (pid $old)"; exit 1
        }
    }
    Remove-Item $Lock -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $Lock | Out-Null
    Set-Content -Path "$Lock/pid" -Value $PID
}
# Did the last run stop cleanly? A window closed by mistake, or a killed program, writes no stop line,
# so the last line of the log is then an ordinary one. Read before this start writes its own line.
$LastLine = ""
if (-not $DryRun -and -not $Fixture -and (Test-Path $Log)) {
    $tail = @(Get-Content -Path $Log -Tail 1 -Encoding UTF8)
    if ($tail.Count -gt 0 -and $tail[0] -notmatch '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} WATCH: (stopped cleanly|STOP:|a pull brought a new)') { $LastLine = [string]$tail[0] }
}
Say "WATCH: started (pid $PID, $Machine, slot $Slot, every $Interval s)"    # once a start: tells a restart from a repeated idle line
if ($LastLine -match '^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}):\d{2} ' -and -not $DryRun -and -not $Fixture) {
    # one line in the inbox, so that Claudia knows how long the PC was not running; no tag, so it wakes nobody
    $lastAt = [datetime]::ParseExact($Matches[1], "yyyy-MM-dd HH:mm", $null)
    $gap = [int]((Get-Date) - $lastAt).TotalMinutes
    $stampNow = Get-Date -Format "yyyy-MM-dd HH:mm"
    Post-Note $Other "- $stampNow · $Who watcher · started again; its last line in its log was at $($Matches[1]) ($gap minutes before this start), and it was not stopped cleanly (its window was closed or the program was killed). It wrote nothing in between."
}

$restart = $false
try {
    while ($true) {
        $go = Step
        if ($go -is [string] -and $go -eq "restart") { $restart = $true; break }
        if (-not $go) { Beat -Now; exit 1 }     # the last heartbeat says why it stopped
        Beat
        if ($Once) { break }
        Start-Sleep -Seconds $Interval
    }
} finally {
    if (-not $DryRun) { Remove-Item $Lock -Recurse -Force -ErrorAction SilentlyContinue }
    if (-not $DryRun -and -not $Once -and -not $restart -and $script:Doing -notmatch '^stopped') {
        # Ctrl+C: the last heartbeat says so (a -Once look is not the watcher stopping). A closed window or
        # a sleeping machine gets no say: its beats just end, and the other machine reads that after 20 minutes.
        Set-Doing "stopped (by hand)"; Beat -Now
    }
}
if (-not $DryRun -and -not $restart) { Say "WATCH: stopped cleanly (pid $PID)" }   # written only on a normal end: a closed window never gets here
if ($restart) {
    # start again on the new script, in this same window
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $RootDir "tools/watch.ps1") @PassArgs
    exit $LASTEXITCODE
}
Write-Output "WATCH: PASS"
