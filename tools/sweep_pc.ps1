# The PC's sweep: on each new build pushed to origin/main, runs the Windows-only checks and
# takes the fixed pictures on this PC's graphics card, by script, with no model (walaby,
# 2026-12-06: "lets make sure we're maximizing our local hardware thru the use of tools that
# dont require AI"). What it runs is in tools/sweep_pc.json. The Mac's half is tools/sweep.*.
#
# Start it in the main folder, in a window of its own, and leave it:
#     powershell -File tools/sweep_pc.ps1
# Every five minutes it fetches. A new build (an "Iteration N" or "Windows N" commit, not a NOW
# or STATUS one) is checked out in .test/wt_sweep_pc and swept: each check one at a time, at
# low priority, on port 24691 (never the game's own, nor the second slot's 24611). If several
# builds have landed, it takes the newest and skips those between. Nothing is started while a
# copy of the game with a window is open (tools/godot_running.py): walaby may be playing.
#   - A check that passed at the last sweep and fails now is run once more: red if it fails
#     again, "flaky" if the second run passes.
#   - The pictures are taken when the build changed what they show (sweep_pc.json, "triggers"),
#     once a night after night_hour, and on the first sweep. Each shot is compared with the same
#     shot at the last build that took them (tools/picdiff.gd), and .test/pictures/report.txt
#     lists those that changed by more than the data's threshold. It judges nothing: it says
#     what changed, so that only those shots need looking at.
#   - Results: .test/sweep_pc/<commit>.json (each check: PASS, FAIL, TIMEOUT or SKIPPED, the
#     seconds, the last 30 lines), .test/sweep_pc/lines.txt (one line a sweep), and the same line
#     as an empty commit on the branch sweep/pc (never main, never forced), which the Mac's
#     tools/manage.py can read:  git log -1 --format=%s origin/sweep/pc
#
#     powershell -File tools/sweep_pc.ps1 -Once                 one sweep of the newest build, then stop
#     powershell -File tools/sweep_pc.ps1 -Once -Commit abc123  ... of that commit
#     -Only test,qc        only these checks and picture sets      -NoPictures / -NoChecks
#     -Pictures            take the pictures whatever the build changed
#     -Break launcher      break that check on purpose (its "break" in the data): it must go red
#     -NoPush              push nothing to sweep/pc
#     -SelfTest            the comparison and the verdicts on made-up pictures and checks;
#                          ends SWEEPPC: PASS or FAIL (no window, a few seconds)
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [switch]$Once,
    [string]$Commit = "",
    [string[]]$Only = @(),
    [switch]$Pictures,
    [switch]$NoPictures,
    [switch]$NoChecks,
    [string]$Break = "",
    [switch]$NoPush,
    [switch]$SelfTest
)
$ErrorActionPreference = 'Continue'
$proj = Split-Path -Parent $PSScriptRoot
$cfg = Get-Content (Join-Path $PSScriptRoot 'sweep_pc.json') -Raw | ConvertFrom-Json
$res = Join-Path $proj '.test\sweep_pc'
$pics = Join-Path $proj '.test\pictures'
$wt = Join-Path $proj ($cfg.checkout -replace '/', '\')
New-Item -ItemType Directory -Force $res, $pics | Out-Null
$logFile = Join-Path $res 'sweep.log'
$py = 'python'; if (-not (Get-Command $py -ErrorAction SilentlyContinue)) { $py = 'py' }
if ($Only.Count -eq 1 -and $Only[0] -match ',') { $Only = $Only[0] -split ',' }   # -Only a,b from another shell

function Say([string]$s) { $line = "SWEEPPC $(Get-Date -Format 'HH:mm:ss') $s"; $line; Add-Content $logFile $line }
function Wanted([string]$name) { return ($Only.Count -eq 0) -or ($Only -contains $name) }

# --- The comparison: tools/picdiff.gd, run with no window. Returns its lines.
function Compare-Pictures([string]$old, [string]$new, [string]$diffs, [string]$projFor) {
    $o = Join-Path $res 'picdiff.log'
    $a = @('--headless', '--path', "`"$projFor`"", '-s', 'tools/picdiff.gd', '--', "`"$old`"", "`"$new`"", $cfg.pictures.pixel_delta, $cfg.pictures.report_share, "`"$diffs`"")
    $p = Start-Process $Godot -ArgumentList $a -RedirectStandardOutput $o -RedirectStandardError "$o.err" -PassThru -WindowStyle Hidden
    if (-not $p.WaitForExit(600000)) { & taskkill /T /F /PID $p.Id 2>&1 | Out-Null; return @("PICDIFF: FAIL it did not finish in 10 minutes") }
    return @(Get-Content $o | Where-Object { $_ -like 'PICDIFF*' })
}

# --- Is a copy with a window open (walaby's game, or a session's window)? Then wait.
function Window-Open {
    $last = (& $py (Join-Path $proj 'tools\godot_running.py') 2>$null | Select-Object -Last 1)
    if ($last -match '(\d+) with a window') { return [int]$Matches[1] -gt 0 }
    return $false
}
function Wait-NoWindow([int]$maxMinutes) {
    $t = Get-Date; $said = $false
    while (Window-Open) {
        if (-not $said) { Say "a copy with a window is open: waiting (walaby may be playing)"; $said = $true }
        if (((Get-Date) - $t).TotalMinutes -ge $maxMinutes) { return $false }
        Start-Sleep -Seconds 60
    }
    return $true
}

# --- One check: its script in the sweep's checkout, in a PowerShell of its own that lowers its
# own priority first (so every Godot it starts is low too), with a time limit. A run past its
# limit is stopped with everything it started, by the process id this script was given.
function Run-Check($c, [string]$dir, [string]$tag) {
    $log = Join-Path $dir "$($c.name)$tag.log"
    $args1 = @($c.args | ForEach-Object { "$_" -replace '\{port\}', "$($cfg.port)" })
    $inner = "(Get-Process -Id `$PID).PriorityClass = 'BelowNormal'; & '.\$($c.script -replace '/', '\')' $($args1 -join ' '); exit `$LASTEXITCODE"
    $t = Get-Date
    # Its input is an empty file: nobody is there to press a key, so a "pause" or "Press Enter"
    # reads the end of it and goes on, where with no input given it would wait until its time limit.
    $nul = Join-Path $res 'empty_input.txt'; if (-not (Test-Path $nul)) { Set-Content $nul '' -NoNewline }
    $p = Start-Process powershell -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', $inner) -WorkingDirectory $wt `
        -RedirectStandardInput $nul -RedirectStandardOutput $log -RedirectStandardError "$log.err" -PassThru -WindowStyle Hidden
    $null = $p.Handle                       # without this, a process waited on with a time limit has no exit code
    $verdict = ''
    if (-not $p.WaitForExit([int]$c.seconds * 1000)) { & taskkill /T /F /PID $p.Id 2>&1 | Out-Null; $verdict = 'TIMEOUT' }
    $secs = [int]((Get-Date) - $t).TotalSeconds
    $lines = @(Get-Content $log -ErrorAction SilentlyContinue) + @(Get-Content "$log.err" -ErrorAction SilentlyContinue | Where-Object { $_ })
    if (-not $verdict) {
        $hit = @($lines | Where-Object { $_ -match $c.pass }).Count -gt 0
        $verdict = if ($p.ExitCode -eq 0 -and $hit) { 'PASS' } else { 'FAIL' }
    }
    return [ordered]@{ name = $c.name; verdict = $verdict; seconds = $secs; tail = @($lines | Select-Object -Last 30) }
}

# --- The pictures of one set, in a window, in the sweep's checkout; copied to .test/pictures/<commit>/<set>/.
function Take-Pictures($s, [string]$run) {
    $outName = "sweep_$($s.name)"
    $src = Join-Path $wt ".test\$outName"
    if (Test-Path $src) { Remove-Item $src -Recurse -Force }
    $dst = Join-Path $pics "$run\$($s.name)"
    if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
    New-Item -ItemType Directory -Force $dst | Out-Null
    $log = Join-Path $pics "$run\$($s.name).log"
    # A fixed size (the data's "resolution"), so that every build's shots can be laid one on another.
    $a = @('--path', "`"$wt`"")
    if ($cfg.pictures.resolution) { $a += @('--resolution', $cfg.pictures.resolution) }
    $a += @('--', "--port=$($cfg.port)") + @($s.args) + @("--out=$outName")
    $t = Get-Date
    $p = Start-Process $Godot -ArgumentList $a -RedirectStandardOutput $log -RedirectStandardError "$log.err" -PassThru
    try { $p.PriorityClass = 'BelowNormal' } catch {}
    $done = $p.WaitForExit([int]$s.seconds * 1000)
    if (-not $done) { & taskkill /T /F /PID $p.Id 2>&1 | Out-Null }
    Copy-Item (Join-Path $src '*.png') $dst -ErrorAction SilentlyContinue
    $n = @(Get-ChildItem $dst -Filter *.png).Count
    return @{ done = $done; shots = $n; seconds = [int]((Get-Date) - $t).TotalSeconds; dir = $dst }
}

# --- The line the Mac reads, on sweep/pc: an empty commit on top of the last (as tools/watch.ps1's heartbeat).
$EmptyTree = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
function Push-Line([string]$msg) {
    if ($NoPush) { Say "not pushed (-NoPush): $msg"; return }
    $branch = $cfg.branch
    for ($i = 0; $i -lt 2; $i++) {
        git -C $proj fetch -q origin "+refs/heads/${branch}:refs/remotes/origin/$branch" 2>&1 | Out-Null
        $parent = (git -C $proj rev-parse -q --verify "refs/remotes/origin/$branch" 2>$null)
        $ca = @('-C', $proj, 'commit-tree', $EmptyTree); if ($parent) { $ca += @('-p', $parent) }
        # The message from a file with no byte-order mark: piped, PowerShell 5.1 can put one in front
        # of it (the first line on sweep/pc began with one), and a reader matching "^PC sweep" misses it.
        $mf = Join-Path $res 'line_msg.txt'
        [IO.File]::WriteAllText($mf, $msg, (New-Object System.Text.UTF8Encoding($false)))
        $sha = (git @ca -F $mf 2>$null)
        if (-not $sha) { break }
        git -C $proj push -q origin "${sha}:refs/heads/$branch" 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { Say "pushed to $branch"; return }
    }
    Say "the line could not be pushed to $branch (will try at the next sweep)"
}

# --- State: the last build swept, the last build pictured, the last night pictured.
$stateFile = Join-Path $res 'state.json'
function Get-State { if (Test-Path $stateFile) { return (Get-Content $stateFile -Raw | ConvertFrom-Json) } ; return [pscustomobject]@{ build = ''; pictured = ''; night = '' } }
function Save-State($s) { $s | ConvertTo-Json | Set-Content $stateFile -Encoding utf8 }

function Newest-Build {
    foreach ($l in (git -C $proj log origin/main -n 300 --format="%H`t%s")) {
        $h, $s = $l -split "`t", 2
        if ($s -match $cfg.builds) { return $h }
    }
    return ''
}

function Sweep([string]$commit, [bool]$picturesDue) {
    $short = $commit.Substring(0, 7)
    $subject = (git -C $proj log -1 --format=%s $commit)
    Say "sweeping $short ($subject)"
    $t0 = Get-Date
    # The checkout: made once, moved to the build each time; .godot is kept so models import once.
    if (-not (Test-Path (Join-Path $wt '.git'))) {
        git -C $proj worktree prune 2>&1 | Out-Null
        git -C $proj worktree add -f --detach $wt $commit 2>&1 | Out-Null
    }
    git -C $wt checkout -q -f --detach $commit 2>&1 | Out-Null
    git -C $wt clean -q -f -d -e .godot -e .test 2>&1 | Out-Null
    if ((git -C $wt rev-parse HEAD) -ne $commit) { Say "FAIL: the checkout could not be moved to $short"; return }
    $imp = Start-Process $Godot -ArgumentList @('--headless', '--path', "`"$wt`"", '--import') -RedirectStandardOutput (Join-Path $res 'import.log') -RedirectStandardError (Join-Path $res 'import.err') -PassThru -WindowStyle Hidden
    if (-not $imp.WaitForExit(900000)) { & taskkill /T /F /PID $imp.Id 2>&1 | Out-Null; Say "the import did not finish in 15 minutes" }
    $broken = $null
    if ($Break) {
        $c = @($cfg.checks) + @($cfg.pictures.sets) | Where-Object { $_.name -eq $Break } | Select-Object -First 1
        if (-not $c -or -not $c.break) { Say "FAIL: no check or picture set named $Break has a 'break' in sweep_pc.json"; return }
        $f = Join-Path $wt ($c.break.file -replace '/', '\')
        $text = [IO.File]::ReadAllText($f)
        if (-not $text.Contains($c.break.find)) { Say "FAIL: the break's text is not in $($c.break.file)"; return }
        [IO.File]::WriteAllText($f, $text.Replace($c.break.find, $c.break.replace))
        Say "broken on purpose: $Break ($($c.break.file))"
        $broken = $Break
    }
    $dir = Join-Path $res $short
    New-Item -ItemType Directory -Force $dir | Out-Null
    $prev = $null
    $prevFile = Get-ChildItem $res -Filter '*.json' | Where-Object { $_.Name -ne 'state.json' -and $_.BaseName -ne $short } | Sort-Object LastWriteTime | Select-Object -Last 1
    if ($prevFile) { $prev = Get-Content $prevFile.FullName -Raw | ConvertFrom-Json }
    $results = @()
    if (-not $NoChecks) {
        foreach ($c in $cfg.checks) {
            if (-not (Wanted $c.name)) { continue }
            if (-not (Wait-NoWindow $(if ($Once) { 30 } else { 600 }))) { $results += [ordered]@{ name = $c.name; verdict = 'SKIPPED'; seconds = 0; tail = @('a copy with a window stayed open') }; continue }
            # Each check starts from the build as committed: a check may write into the checkout
            # (build_launcher.ps1 makes the .exe again), and the updater's test refuses uncommitted work.
            if (-not $broken) { git -C $wt checkout -q -f -- . 2>&1 | Out-Null; git -C $wt clean -q -f -d -e .godot -e .test 2>&1 | Out-Null }
            $r = Run-Check $c $dir ''
            $before = $null; if ($prev) { $before = ($prev.checks | Where-Object { $_.name -eq $c.name }).verdict }
            if ($r.verdict -ne 'PASS' -and $before -eq 'PASS' -and -not $broken) {
                Say "$($c.name): $($r.verdict) after a PASS at the last sweep: run once more"
                git -C $wt checkout -q -f -- . 2>&1 | Out-Null; git -C $wt clean -q -f -d -e .godot -e .test 2>&1 | Out-Null
                $r2 = Run-Check $c $dir '_again'
                $r.rerun = $r2.verdict
                if ($r2.verdict -eq 'PASS') { $r.verdict = 'PASS'; $r.flaky = $true }
            }
            Say ("{0}: {1} in {2} s{3}" -f $c.name, $r.verdict, $r.seconds, $(if ($r.flaky) { ' (flaky: failed once, passed again)' } else { '' }))
            $results += $r
        }
    }
    # The pictures.
    $picSummary = $null
    if ($picturesDue -and -not $NoPictures) {
        $st = Get-State
        $lastPic = "$($st.pictured)"
        $run = "$short-$(Get-Date -Format 'yyyyMMdd-HHmm')"
        $report = @()
        $changedAll = 0; $comparedAll = 0
        foreach ($s in $cfg.pictures.sets) {
            if (-not (Wanted $s.name)) { continue }
            if (-not (Wait-NoWindow $(if ($Once) { 30 } else { 600 }))) { Say "pictures $($s.name): skipped, a window stayed open"; continue }
            $tp = Take-Pictures $s $run
            Say "pictures $($s.name): $($tp.shots) shots in $($tp.seconds) s$(if (-not $tp.done) { ' (stopped at its time limit)' })"
            $old = if ($lastPic -and $lastPic -ne $run) { Join-Path $pics "$lastPic\$($s.name)" } else { '' }
            if ($old -and (Test-Path $old)) {
                $diffs = Join-Path $pics "$run\$($s.name)_diff"
                $lines = Compare-Pictures $old $tp.dir $diffs $proj   # (the sweep's own picdiff.gd: a build from before it has none)
                $sum = $lines | Where-Object { $_ -like 'PICDIFF:*' } | Select-Object -Last 1
                if (-not $sum) { $sum = "PICDIFF: FAIL the comparison printed nothing (.test/sweep_pc/picdiff.log)" }
                if ($sum -match '(\d+) of (\d+) changed') { $changedAll += [int]$Matches[1]; $comparedAll += [int]$Matches[2] }
                $report += "[$($s.name)] $sum (against $lastPic)"
                $report += @($lines | Where-Object { $_ -match '^PICDIFF (changed|new|gone) ' } | ForEach-Object {
                    $n = ($_ -split ' ')[2]
                    if ($_ -like 'PICDIFF changed*') { "  $_   diff: .test/pictures/$run/$($s.name)_diff/$n" } else { "  $_" } })
            } else {
                $report += "[$($s.name)] $($tp.shots) shots, nothing to compare with yet"
            }
        }
        $head = "Pictures $run ($subject), against $(if ($lastPic) { $lastPic } else { 'nothing' }): $changedAll of $comparedAll shots changed (a pixel changed: by more than $($cfg.pictures.pixel_delta) of 255; a shot listed: more than $([math]::Round([double]$cfg.pictures.report_share * 100, 1))% of it)"
        $text = @($head, '') + $report
        $text | Set-Content (Join-Path $pics 'report.txt') -Encoding utf8
        $text | Set-Content (Join-Path $pics "$run\report.txt") -Encoding utf8
        $text | ForEach-Object { Say $_ }
        $picSummary = "$changedAll of $comparedAll shots changed"
        if (-not $broken) { $st.pictured = $run; if ((Get-Date).Hour -ge [int]$cfg.night_hour) { $st.night = (Get-Date -Format 'yyyy-MM-dd') }; Save-State $st }
    }
    if ($broken) { git -C $wt checkout -q -f -- . 2>&1 | Out-Null }
    $pass = @($results | Where-Object { $_.verdict -eq 'PASS' }).Count
    $red = @($results | Where-Object { $_.verdict -ne 'PASS' } | ForEach-Object { "$($_.name) ($($_.verdict.ToLower()))" })
    $flaky = @($results | Where-Object { $_.flaky } | ForEach-Object { $_.name })
    $mins = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    $line = "PC sweep $(Get-Date -Format 'yyyy-MM-dd HH:mm') at $short ($($subject.Substring(0, [math]::Min(70, $subject.Length)))): $pass of $($results.Count) passing; red: $(if ($red) { $red -join ', ' } else { 'none' }); flaky: $(if ($flaky) { $flaky -join ', ' } else { 'none' }); pictures: $(if ($picSummary) { $picSummary } else { 'not taken' }); $mins min"
    if ($broken) { $line += "; $broken broken on purpose" }
    $out = [ordered]@{ commit = $commit; subject = $subject; at = (Get-Date -Format 'yyyy-MM-dd HH:mm'); minutes = $mins; broken = $broken; checks = $results; pictures = $picSummary; line = $line }
    if (-not $broken -and -not $Only.Count) { $out | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $res "$short.json") -Encoding utf8 }
    else { $out | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $dir "partial.json") -Encoding utf8 }
    Add-Content (Join-Path $res 'lines.txt') $line
    Say $line
    if (-not $broken -and -not $Only.Count) { Push-Line $line; $st = Get-State; $st.build = $commit; Save-State $st }
}

# --- The self-test: made-up pictures and made-up checks, no window.
if ($SelfTest) {
    Add-Type -AssemblyName System.Drawing
    $T = Join-Path $res 'selftest'
    if (Test-Path $T) { Remove-Item $T -Recurse -Force }
    $A = Join-Path $T 'a'; $B = Join-Path $T 'b'; $C = Join-Path $T 'c'
    New-Item -ItemType Directory -Force $A, $B, $C | Out-Null
    foreach ($i in 1..3) {
        $bmp = New-Object System.Drawing.Bitmap 320, 180
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.Clear([System.Drawing.Color]::FromArgb(40 * $i, 90, 160)); $g.FillEllipse([System.Drawing.Brushes]::Orange, 20 * $i, 30, 120, 90); $g.Dispose()
        $bmp.Save((Join-Path $A "shot$i.png"), [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    }
    Copy-Item "$A\*.png" $B; Copy-Item "$A\*.png" $C
    # In c, shot2 is repainted: a material's colour changed over a fifth of the picture.
    $bmp = [System.Drawing.Bitmap]::FromFile((Join-Path $A 'shot2.png')); $copy = New-Object System.Drawing.Bitmap $bmp; $bmp.Dispose()
    $g = [System.Drawing.Graphics]::FromImage($copy); $g.FillRectangle([System.Drawing.Brushes]::LimeGreen, 0, 0, 64, 180); $g.Dispose()
    $copy.Save((Join-Path $C 'shot2.png'), [System.Drawing.Imaging.ImageFormat]::Png); $copy.Dispose()
    $fails = 0
    function Case([bool]$ok, [string]$what) { if (-not $ok) { $script:fails++ }; "SWEEPPC " + $(if ($ok) { 'ok' } else { 'FAIL' }) + ": $what" }
    $same = Compare-Pictures $A $B (Join-Path $T 'diff_b') $proj
    Case (($same -join "`n") -match 'PICDIFF: 0 of 3 changed') "an unchanged set lists no shot ($(($same | Select-Object -Last 1)))"
    $diff = Compare-Pictures $A $C (Join-Path $T 'diff_c') $proj
    $listed = @($diff | Where-Object { $_ -like 'PICDIFF changed*' })
    Case ((($diff -join "`n") -match 'PICDIFF: 1 of 3 changed') -and $listed.Count -eq 1 -and $listed[0] -match 'shot2\.png share=0\.2') "a shot repainted over a fifth is listed, and only it ($($listed -join '; '))"
    Case (Test-Path (Join-Path $T 'diff_c\shot2.png')) "its diff picture is written"
    # The verdicts: a check that ends with its PASS line and exit 0, one that does not, one past its time.
    $tools = Join-Path $T 'tools'; New-Item -ItemType Directory -Force $tools | Out-Null
    Set-Content (Join-Path $tools 'ok.ps1') '"RESULT: PASS"; exit 0'
    Set-Content (Join-Path $tools 'bad.ps1') '"RESULT: FAIL"; exit 1'
    Set-Content (Join-Path $tools 'slow.ps1') 'Start-Sleep -Seconds 30; "RESULT: PASS"; exit 0'
    $wt = $T
    $v = @()
    foreach ($n in 'ok', 'bad', 'slow') { $v += (Run-Check ([pscustomobject]@{ name = $n; script = "tools/$n.ps1"; args = @(); pass = '^RESULT: PASS'; seconds = 8 }) $T '').verdict }
    Case (($v -join ',') -eq 'PASS,FAIL,TIMEOUT') "a check's verdict: passing, failing and past its time limit read as $($v -join ', ')"
    if ($fails -eq 0) { "SWEEPPC: PASS"; exit 0 }
    "SWEEPPC: FAIL ($fails)"; exit 1
}

# --- The loop.
Say "started; checkout $($cfg.checkout), port $($cfg.port)"
while ($true) {
    git -C $proj fetch -q origin main 2>&1 | Out-Null
    $st = Get-State
    $target = if ($Commit) { (git -C $proj rev-parse $Commit) } else { Newest-Build }
    $night = ((Get-Date).Hour -ge [int]$cfg.night_hour) -and ("$($st.night)" -ne (Get-Date -Format 'yyyy-MM-dd'))
    if ($target -and ($Once -or $target -ne $st.build -or $night)) {
        $due = [bool]$Pictures -or $night -or (-not $st.pictured)
        if (-not $due -and $st.pictured) {
            $base = (git -C $proj rev-parse -q --verify "$(("$($st.pictured)" -split '-')[0])^{commit}" 2>$null)
            if ($base) {
                $changed = @(git -C $proj diff --name-only $base $target)
                $hit = @($changed | Where-Object { $f = $_; @($cfg.pictures.triggers | Where-Object { $f -match $_ }).Count -gt 0 })
                if ($hit.Count -gt 0) { $due = $true; Say "pictures due: $($hit.Count) changed files they show (first: $($hit[0]))" }
            } else { $due = $true }
        }
        if ($target -eq $st.build -and -not $Once) { $NoChecks = $true }   # the night's pictures of a build already checked
        Sweep $target $due
        if (-not $Once) { $NoChecks = $false }
    }
    if ($Once) { break }
    Start-Sleep -Seconds ([int]$cfg.poll_seconds)
}
