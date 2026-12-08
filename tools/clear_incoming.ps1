# Clear-Incoming: untracked files that origin/main now adds stop a fast-forward or a checkout
# (2026-12-08 08:51: Iteration 462 committed 196 .uid files that each checkout's Godot had already
# made untracked, and the PC's watcher stopped: "cannot fast-forward"). The same rule as
# clear_incoming in tools/watch.sh (Iteration 464): Godot's own .uid and .import files are taken out
# (the committed one wins: a uid must be the same everywhere); any other file only when it is byte
# for byte the one coming in. A file with work in it is left, and still stops the move.
# Run in the folder to be moved. Dot-sourced by tools/watch.ps1; tried by tools/check_clear_incoming.py.
# Returns the paths it took out.
function Clear-Incoming([string]$Target = "origin/main") {
    $gone = @()
    $added = @(git -c core.quotepath=off diff --name-only --diff-filter=A HEAD $Target 2>$null)
    foreach ($f in $added) {
        if (-not $f) { continue }
        if (-not (Test-Path -LiteralPath $f -PathType Leaf)) { continue }
        git ls-files --error-unmatch -- $f 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) { continue }                   # tracked here: git's own business
        $take = $false
        if ($f -match '\.(uid|import)$') { $take = $true }
        else {
            $mine = (git hash-object -- $f 2>$null)
            $theirs = (git rev-parse "${Target}:$f" 2>$null)
            $take = ($mine -and $theirs -and $mine -eq $theirs)
        }
        if ($take) { Remove-Item -LiteralPath $f -Force; $gone += $f }
    }
    $global:LASTEXITCODE = 0
    return ,$gone
}
