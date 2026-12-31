<# : batch portion
@echo off
rem Open City's launcher for Windows. Double-click it. These first lines are for cmd,
rem which hands the rest of this same file to PowerShell.
title Open City
set "OC_SELF=%~f0"
set "OC_HOME=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-Expression (Get-Content -Raw -LiteralPath $env:OC_SELF)"
if errorlevel 1 pause
exit /b
#>

# Open City's launcher: keeps the game up to date and starts it. Nothing to install.
#
# Put this file in a folder of its own and start it. Beside itself it makes a folder
# "OpenCityFiles" with two things in it:
#     godot\    the Godot engine, fetched once from Godot's own releases on GitHub
#     game\     the game, fetched from the game's repository (your own mods in game\mods\
#               are left alone)
# Each start it asks GitHub whether there is a newer version, says which one you have
# and which is the newest, fetches it if need be, and starts the game. With no network
# it starts what is there.
#
# The first time, the whole game comes as one zip. After that an update fetches only the
# files that changed: GitHub's lists of the files of the two versions are compared, each
# changed file is fetched by itself and checked against the name git gives its contents,
# and only when every one of them is here and right is the game touched. If any of that
# does not work, the whole zip is fetched as it was the first time.
#
# It is one file of plain text on purpose: read it before you run it. It downloads from
# github.com only, and runs nothing but Godot.
#
# The same words run under PowerShell on a Mac or Linux (`pwsh -File OpenCity.bat`): that
# is how it is tested (tools/launcher_test.sh). Mac players have OpenCity.command.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'       # (Windows PowerShell's progress bar makes a download many times slower)
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}

# --- what to fetch, and from where (a test may point these somewhere else) ---
$Repo    = $(if ($env:OC_REPO)   { $env:OC_REPO }   else { 'namelesswalaby/open-city' })
$Branch  = $(if ($env:OC_BRANCH) { $env:OC_BRANCH } else { 'main' })
$Site    = $(if ($env:OC_SITE)   { $env:OC_SITE }   else { 'https://github.com' })            # the game's zip
$Raw     = $(if ($env:OC_RAW)    { $env:OC_RAW }    else { 'https://raw.githubusercontent.com' })   # single files
$Api     = $(if ($env:OC_API)    { $env:OC_API }    else { 'https://api.github.com' })         # which commit is newest
$GodotAt = $(if ($env:OC_GODOT_SITE) { $env:OC_GODOT_SITE } else { 'https://github.com/godotengine/godot/releases/download' })
$FallbackGodot = '4.7.2-stable'                 # used only if the game does not say (launcher.json)
$MostFiles = 400                                # an update that changes more files than this, or more
$MostBytes = 60MB                               # bytes, is fetched as the whole zip: that is quicker
$MostTries = 5                                  # how many times Godot is asked to get the game ready before the launcher gives up

$OnWindows = ($env:OS -eq 'Windows_NT')
$OnMac = ((-not $OnWindows) -and (Test-Path '/Applications'))
$Here  = $(if ($env:OC_HOME) { $env:OC_HOME } else { (Get-Location).Path })
$Files = Join-Path $Here 'OpenCityFiles'
$Game  = Join-Path $Files 'game'
$Mark  = Join-Path $Files 'version.txt'         # the commit the game folder was made from

function Say($text) { Write-Host $text }
function Fail($text) { Write-Host ''; Write-Host "Open City's launcher stopped: $text" -ForegroundColor Yellow; exit 1 }

function Fetch-Text($url, $accept = 'application/vnd.github.sha') {
    # (Small answers. $null when it cannot be had: no network, or GitHub says no.)
    try {
        $got = (Invoke-WebRequest -UseBasicParsing -Uri $url -Headers @{ 'User-Agent' = 'OpenCityLauncher'; 'Accept' = $accept } -TimeoutSec 30).Content
        if ($got -is [byte[]]) { return [Text.Encoding]::UTF8.GetString($got) }      # (text or bytes, as the server's label for it has it)
        return [string]$got
    } catch { return $null }
}

function Fetch-File($url, $to, $what) {
    Say "  fetching $what ..."
    $part = "$to.part"
    if (Test-Path $part) { Remove-Item $part -Force }
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $part -Headers @{ 'User-Agent' = 'OpenCityLauncher' }
        if (-not (Test-Path $part) -or (Get-Item $part).Length -lt 1000) { throw "the download of $what came back empty" }
    } catch {
        if (Test-Path $part) { Remove-Item $part -Force }      # (half a download is not left lying about)
        throw
    }
    if (Test-Path $to) { Remove-Item $to -Force }
    Move-Item $part $to
    Say ("  ... {0:N0} MB" -f ((Get-Item $to).Length / 1MB))
}

function Unpack($zip, $to) {
    if (Test-Path $to) { Remove-Item $to -Recurse -Force }
    New-Item -ItemType Directory -Force $to | Out-Null
    if ($OnWindows) {
        # Windows 10 and 11 have tar, which unpacks a zip quickly and does not mind long file
        # names; without it, PowerShell's own way.
        $tar = Join-Path $env:SystemRoot 'System32\tar.exe'
        $done = $false
        if (Test-Path $tar) { & $tar -xf $zip -C $to; $done = ($LASTEXITCODE -eq 0) }
        if (-not $done) { Expand-Archive -LiteralPath $zip -DestinationPath $to -Force }
    }
    elseif ($OnMac) { & /usr/bin/ditto -x -k $zip $to; if ($LASTEXITCODE -ne 0) { throw "could not unpack $zip" } }
    else { & unzip -q $zip -d $to; if ($LASTEXITCODE -ne 0) { throw "could not unpack $zip" } }
}

function Version-In($projectText) {
    # config/version="0.104" in project.godot
    if ($projectText -and ($projectText -match '(?m)^config/version="([^"]*)"')) { return $Matches[1] }
    return '?'
}

function Godot-Wanted {
    $file = Join-Path $Game 'launcher.json'
    if (Test-Path $file) {
        try { $v = (Get-Content -Raw $file | ConvertFrom-Json).godot; if ($v) { return [string]$v } } catch {}
    }
    return $FallbackGodot
}

function Godot-Path($version, [switch]$Console) {
    $dir = Join-Path (Join-Path $Files 'godot') $version
    if ($OnWindows) {
        $name = $(if ($Console) { "Godot_v${version}_win64_console.exe" } else { "Godot_v${version}_win64.exe" })
        return (Join-Path $dir $name)
    }
    if ($OnMac) { return (Join-Path $dir 'Godot.app/Contents/MacOS/Godot') }
    return (Join-Path $dir "Godot_v${version}_linux.x86_64")
}

function Get-Godot($version) {
    $exe = Godot-Path $version
    if (Test-Path $exe) { return }
    $asset = $(if ($OnWindows) { "Godot_v${version}_win64.exe.zip" } elseif ($OnMac) { "Godot_v${version}_macos.universal.zip" } else { "Godot_v${version}_linux.x86_64.zip" })
    Say "The Godot engine ($version) is not here yet. This happens once."
    $zip = Join-Path $Files $asset
    Fetch-File "$GodotAt/$version/$asset" $zip "Godot $version"
    # Checked against the list of checksums Godot publishes beside its downloads: what is
    # about to be run is the program Godot released, or it is not run.
    $sums = Fetch-Text "$GodotAt/$version/SHA512-SUMS.txt"
    $wanted = ''
    if ($sums) { foreach ($line in ($sums -split "`n")) { $parts = $line.Trim() -split '\s+'; if ($parts.Count -ge 2 -and $parts[1].TrimStart('*') -eq $asset) { $wanted = $parts[0].ToLower() } } }
    $got = (Get-FileHash -LiteralPath $zip -Algorithm SHA512).Hash.ToLower()
    if (-not $wanted) { Remove-Item $zip -Force; throw "Godot's list of checksums could not be read, so the download was not used" }
    if ($got -ne $wanted) { Remove-Item $zip -Force; throw "the download of Godot does not match the checksum Godot publishes, so it was not used" }
    Say '  ... and it is the file Godot published (checksum matches)'
    Unpack $zip (Join-Path (Join-Path $Files 'godot') $version)
    Remove-Item $zip -Force
    if (-not (Test-Path $exe)) { throw "Godot was unpacked but $exe is not there" }
    if (-not $OnWindows) { & chmod +x $exe }
}

function Same-File($a, $b) {
    if ((Get-Item -LiteralPath $a).Length -ne (Get-Item -LiteralPath $b).Length) { return $false }
    return ((Get-FileHash -LiteralPath $a -Algorithm SHA1).Hash -eq (Get-FileHash -LiteralPath $b -Algorithm SHA1).Hash)
}

function Keep-Made($old, $new) {
    # The whole zip has only what is in the repository. Godot makes more beside the game's
    # files the first time it reads them: a ".import" file for each model, picture and sound,
    # and the pictures it unpacks from inside a model ("<model>_<name>.png"). Where the file
    # they belong to has not changed, they are carried over to the new game, so Godot does
    # not have to make them all again (in December 2026 that was 797 models after every such
    # update). A file that changed, or is gone, gets nothing carried: Godot reads it afresh.
    $kept = 0
    $todo = New-Object System.Collections.Stack
    $todo.Push('')
    while ($todo.Count -gt 0) {
        $rel = $todo.Pop()
        $from = $(if ($rel) { Join-Path $old $rel } else { $old })
        $to = $(if ($rel) { Join-Path $new $rel } else { $new })
        # (Only folders the new game has too, and not the ones Godot does not read.)
        if (-not (Test-Path -LiteralPath $to -PathType Container) -or (Test-Path -LiteralPath (Join-Path $to '.gdignore'))) { continue }
        foreach ($d in [IO.Directory]::GetDirectories($from)) {
            $name = [IO.Path]::GetFileName($d)
            if (-not $name.StartsWith('.')) { $todo.Push($(if ($rel) { Join-Path $rel $name } else { $name })) }
        }
        $names = @([IO.Directory]::GetFiles($from) | ForEach-Object { [IO.Path]::GetFileName($_) })
        $made = @($names | Where-Object { -not (Test-Path -LiteralPath (Join-Path $to $_)) })
        if ($made.Count -eq 0) { continue }
        # The models here, longest name first, and whether each is the same file in the new game.
        $models = @($names | Where-Object { $_.EndsWith('.glb', [StringComparison]::OrdinalIgnoreCase) } | ForEach-Object { $_.Substring(0, $_.Length - 4) } | Sort-Object { $_.Length } -Descending)
        $same = @{}
        foreach ($name in $made) {
            # A picture Godot unpacked belongs to the model with the longest name it begins with.
            if (-not $name.EndsWith('.png', [StringComparison]::OrdinalIgnoreCase)) { continue }
            $owner = $null
            foreach ($m in $models) { if ($name.StartsWith($m + '_', [StringComparison]::OrdinalIgnoreCase)) { $owner = $m; break } }
            if (-not $owner) { continue }
            if (-not $same.ContainsKey($owner)) {
                $theirs = Join-Path $to ($owner + '.glb')
                $same[$owner] = ((Test-Path -LiteralPath $theirs -PathType Leaf) -and (Same-File (Join-Path $from ($owner + '.glb')) $theirs))
            }
            if ($same[$owner]) { Copy-Item -LiteralPath (Join-Path $from $name) -Destination (Join-Path $to $name); $kept++ }
        }
        foreach ($name in $made) {
            # A ".import" file goes with the file it is named after, if the new game has that file unchanged.
            if (-not $name.EndsWith('.import', [StringComparison]::OrdinalIgnoreCase)) { continue }
            $of = $name.Substring(0, $name.Length - 7)
            $theirs = Join-Path $to $of
            if ((Test-Path -LiteralPath $theirs -PathType Leaf) -and (Test-Path -LiteralPath (Join-Path $from $of) -PathType Leaf) -and (Same-File (Join-Path $from $of) $theirs)) {
                Copy-Item -LiteralPath (Join-Path $from $name) -Destination (Join-Path $to $name); $kept++
            }
        }
    }
    if ($kept -gt 0) { Say "  kept $kept of the files Godot had made for what did not change" }
}

function Get-Game($sha) {
    $zip = Join-Path $Files 'game.zip'
    Fetch-File "$Site/$Repo/archive/$sha.zip" $zip 'the game'
    $fresh = Join-Path $Files 'game.new'
    Unpack $zip $fresh
    Remove-Item $zip -Force
    # (GitHub's zip has one folder in it, named after the repository and the commit.)
    $inner = @(Get-ChildItem -LiteralPath $fresh -Directory)
    if ($inner.Count -ne 1 -or -not (Test-Path (Join-Path $inner[0].FullName 'project.godot'))) { throw 'what was fetched is not the game (no project.godot in it)' }
    $new = $inner[0].FullName
    if (Test-Path $Game) {
        # Carried over from the game that is being replaced: what Godot worked out about the
        # files (so only what changed is prepared again), and any mod of the player's own.
        $cache = Join-Path $Game '.godot'
        if (Test-Path $cache) { Move-Item $cache (Join-Path $new '.godot') }
        Keep-Made $Game $new
        $oldMods = Join-Path $Game 'mods'
        if (Test-Path $oldMods) {
            foreach ($mod in Get-ChildItem -LiteralPath $oldMods -Directory) {
                $there = Join-Path (Join-Path $new 'mods') $mod.Name
                if (-not (Test-Path $there)) { Say "  keeping your mod: $($mod.Name)"; Copy-Item $mod.FullName $there -Recurse }
            }
        }
        $old = Join-Path $Files 'game.old'
        if (Test-Path $old) { Remove-Item $old -Recurse -Force }
        Move-Item $Game $old
        Move-Item $new $Game
        Remove-Item $old -Recurse -Force
    } else {
        Move-Item $new $Game
    }
    Remove-Item $fresh -Recurse -Force
    Set-Content -LiteralPath $Mark -Value $sha -Encoding ASCII
    Set-Content -LiteralPath (Join-Path $Files 'prepare.txt') -Value 'the game changed: Godot has to look at the files once' -Encoding ASCII
}

function Size-Words($bytes) {
    if ($bytes -lt 1MB) { return ('{0:N0} KB' -f [Math]::Ceiling($bytes / 1KB)) }
    return ('{0:N1} MB' -f ($bytes / 1MB))
}

function Blob-Sha($file) {
    # The name git gives a file's contents: the SHA-1 of "blob", the length, a zero byte, and the bytes.
    $bytes = [IO.File]::ReadAllBytes($file)
    $head = [Text.Encoding]::ASCII.GetBytes("blob $($bytes.Length)`0")
    $sha = [Security.Cryptography.SHA1]::Create()
    [void]$sha.TransformBlock($head, 0, $head.Length, $null, 0)
    [void]$sha.TransformFinalBlock($bytes, 0, $bytes.Length)
    return ([BitConverter]::ToString($sha.Hash) -replace '-', '').ToLower()
}

function Safe-Path($path) {
    # A file's place in the game as a list has it: plain characters, and no way out of the game's folder.
    if (-not ($path -cmatch '^[\x20-\x7E]+$') -or ($path -match '[\\:*?"<>|]')) { return $false }
    foreach ($part in $path.Split('/')) { if ($part -eq '' -or $part -eq '.' -or $part -eq '..' -or $part -match '^ |[ .]$') { return $false } }
    return $true
}

function Get-Tree($sha) {
    # Every file of one commit, as GitHub lists them: where it is, and the name git gives its contents.
    $text = Fetch-Text "$Api/repos/$Repo/git/trees/${sha}?recursive=1" 'application/vnd.github+json'
    if (-not $text) { throw "GitHub's list of the game's files could not be had" }
    $json = $text | ConvertFrom-Json
    if ($json.truncated -or -not $json.tree) { throw "GitHub's list of the game's files is not whole" }
    $list = New-Object 'System.Collections.Generic.Dictionary[string,object]' ([StringComparer]::Ordinal)
    foreach ($e in $json.tree) {
        if ($e.type -eq 'tree') { continue }          # (a folder)
        $path = [string]$e.path
        $plain = ($e.type -eq 'blob') -and ($e.mode -eq '100644' -or $e.mode -eq '100755') -and ([string]$e.sha -match '^[0-9a-f]{40}$') -and (Safe-Path $path)
        if (-not $plain) { throw "GitHub's list has something in it that is not a plain file ($path)" }
        $list[$path] = $e
    }
    if ($list.Count -eq 0) { throw "GitHub's list of the game's files is empty" }
    return ,$list
}

function Get-Changes($from, $to) {
    # An update, the short way: only the files that differ between the commit the game here
    # was made from and the newest one. Whatever goes wrong is thrown, nothing in the game
    # has been touched by then (but see the last step), and the whole zip is fetched instead.
    if ($from -notmatch '^[0-9a-f]{40}$') { throw 'which version is here is not known exactly' }
    $old = Get-Tree $from
    $new = Get-Tree $to
    $fetch = New-Object System.Collections.ArrayList
    [long]$bytes = 0
    foreach ($path in $new.Keys) {
        $e = $new[$path]
        if ($old.ContainsKey($path) -and $old[$path].sha -eq $e.sha -and $old[$path].mode -eq $e.mode) { continue }
        [void]$fetch.Add($e)
        $bytes += [long]$e.size
    }
    $gone = @($old.Keys | Where-Object { -not $new.ContainsKey($_) })
    if ($fetch.Count -gt $MostFiles -or $bytes -gt $MostBytes) { throw "a great deal changed ($($fetch.Count) files, $(Size-Words $bytes))" }
    $sep = [IO.Path]::DirectorySeparatorChar
    $stage = Join-Path $Files 'changes.new'
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    try {
        if ($fetch.Count -gt 0) {
            [void][IO.Directory]::CreateDirectory($stage)
            Say "  fetching the $($fetch.Count) $(if ($fetch.Count -eq 1) { 'file' } else { 'files' }) that changed ($(Size-Words $bytes)) ..."
            $n = 0
            foreach ($e in $fetch) {
                # (Kept under a number until it is checked: its own name is not trusted with anything yet.)
                $n++
                $part = Join-Path $stage "$n"
                if ([long]$e.size -eq 0) { [IO.File]::WriteAllBytes($part, (New-Object byte[] 0)) }
                else {
                    $tail = (([string]$e.path).Split('/') | ForEach-Object { [Uri]::EscapeDataString($_) }) -join '/'
                    Invoke-WebRequest -UseBasicParsing -Uri "$Raw/$Repo/$to/$tail" -OutFile $part -Headers @{ 'User-Agent' = 'OpenCityLauncher' }
                }
                if (-not (Test-Path -LiteralPath $part) -or ((Blob-Sha $part) -ne [string]$e.sha)) { throw "$($e.path) came back as something other than the file GitHub lists" }
            }
        }
        # Every changed file is here and is the right one. Now the game is changed: what is
        # no longer part of it goes first (so a file renamed only in its capitals survives on
        # Windows), then each new file takes its place. If this stops half way the mark is
        # not moved, so the whole zip, or the next start, puts it right.
        if ($fetch.Count -gt 0 -or $gone.Count -gt 0) {
            Set-Content -LiteralPath (Join-Path $Files 'prepare.txt') -Value 'the game changed: Godot has to look at the files once' -Encoding ASCII
        }
        foreach ($path in $gone) {
            $at = Join-Path $Game $path.Replace('/', $sep)
            if (Test-Path -LiteralPath $at -PathType Leaf) { Remove-Item -LiteralPath $at -Force }
            # (and the folder it was in, if that is now empty)
            $dir = Split-Path -Parent $at
            while ($dir -and $dir.Length -gt $Game.Length -and (Test-Path -LiteralPath $dir -PathType Container) -and -not (Get-ChildItem -LiteralPath $dir -Force | Select-Object -First 1)) {
                Remove-Item -LiteralPath $dir -Force
                $dir = Split-Path -Parent $dir
            }
        }
        $n = 0
        foreach ($e in $fetch) {
            $n++
            $at = Join-Path $Game ([string]$e.path).Replace('/', $sep)
            [void][IO.Directory]::CreateDirectory((Split-Path -Parent $at))
            if (Test-Path -LiteralPath $at -PathType Leaf) { Remove-Item -LiteralPath $at -Force }
            [IO.File]::Move((Join-Path $stage "$n"), $at)
        }
    } finally {
        if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    }
    if ($gone.Count -gt 0) { Say "  ... and took away $($gone.Count) that $(if ($gone.Count -eq 1) { 'is' } else { 'are' }) no longer part of the game" }
    if ($fetch.Count -eq 0 -and $gone.Count -eq 0) { Say '  (none of the game''s files differ)' }
    Set-Content -LiteralPath $Mark -Value $to -Encoding ASCII
}

function Models-Waiting {
    # The models (.glb) Godot has not got ready: it writes a ".import" file beside each one it
    # has read. Folders Godot does not read are not counted: a name that starts with a dot, or
    # a folder with a .gdignore in it.
    $waiting = New-Object System.Collections.ArrayList
    $todo = New-Object System.Collections.Stack
    if (Test-Path -LiteralPath $Game -PathType Container) { $todo.Push($Game) }
    while ($todo.Count -gt 0) {
        $dir = $todo.Pop()
        if (Test-Path -LiteralPath (Join-Path $dir '.gdignore')) { continue }
        foreach ($d in [IO.Directory]::GetDirectories($dir)) { if (-not [IO.Path]::GetFileName($d).StartsWith('.')) { $todo.Push($d) } }
        foreach ($f in [IO.Directory]::GetFiles($dir, '*.glb')) {
            if ($f.EndsWith('.glb', [StringComparison]::OrdinalIgnoreCase) -and -not (Test-Path -LiteralPath ($f + '.import'))) { [void]$waiting.Add($f) }
        }
    }
    return ,$waiting
}

function Made-Count {
    # How much Godot has worked out so far: the files in its cache of what it has read.
    $at = Join-Path (Join-Path $Game '.godot') 'imported'
    if (-not (Test-Path -LiteralPath $at -PathType Container)) { return 0 }
    return [IO.Directory]::GetFiles($at).Length
}

function Prepare-Game($version) {
    # Godot reads every model, picture and sound once and keeps what it works out in game\.godot.
    # It can stop before it has read them all and say nothing: on 2026-12-28 it stopped after 542
    # of 797 models and the game started with buildings missing. So the models are counted, and
    # Godot is asked again until none is waiting, at most $MostTries times, and no more once a
    # go gets nothing further ready (a model Godot cannot read must not keep this going for ever).
    $need = Join-Path $Files 'prepare.txt'
    $waiting = (Models-Waiting).Count
    if (-not (Test-Path $need) -and (Test-Path (Join-Path $Game '.godot')) -and $waiting -eq 0) { return }
    Say 'Getting the game ready (a minute or two the first time, seconds after an update) ...'
    $exe = Godot-Path $version -Console
    if (-not (Test-Path $exe)) { $exe = Godot-Path $version }
    $log = Join-Path $Files 'prepare.log'
    Get-ChildItem -LiteralPath $Files -Filter 'prepare.*.log*' -File -ErrorAction SilentlyContinue | Remove-Item -Force     # (an earlier start's second and later goes)
    # (Started as its own process with what it prints sent to a file: Godot's warnings must not stop this.)
    $where = $(if ($OnWindows) { "`"$Game`"" } else { $Game })
    $made = Made-Count
    for ($try = 1; $try -le $MostTries; $try++) {
        $out = $(if ($try -eq 1) { $log } else { Join-Path $Files "prepare.$try.log" })
        $run = Start-Process -FilePath $exe -ArgumentList @('--headless', '--path', $where, '--import') -RedirectStandardOutput $out -RedirectStandardError "$out.err" -PassThru -Wait
        if (-not (Test-Path (Join-Path $Game '.godot'))) { throw "Godot could not prepare the game: see $log" }
        $before = $waiting
        $hadMade = $made
        $waiting = (Models-Waiting).Count
        $made = Made-Count
        if ($waiting -eq 0) { break }
        if ($waiting -ge $before -and $made -le $hadMade) { break }       # (that go got nothing more ready, model or otherwise)
        if ($try -lt $MostTries) { Say "  ... $waiting $(if ($waiting -eq 1) { 'model is' } else { 'models are' }) not ready yet: asking Godot again (go $($try + 1) of $MostTries)" }
    }
    if ($waiting -eq 0) {
        if (Test-Path $need) { Remove-Item $need -Force }
        return
    }
    # Not whole. The mark stays, so the next start tries again, and the player is told plainly.
    Set-Content -LiteralPath $need -Value "the game is not ready: $waiting models are waiting for Godot" -Encoding ASCII
    Write-Host ''
    Write-Host "Open City is NOT whole: Godot did not get $waiting $(if ($waiting -eq 1) { 'model' } else { 'models' }) ready, so some buildings or things will be missing." -ForegroundColor Yellow
    Write-Host "It starts anyway. The launcher tries again the next time it is started. What Godot said is in $log" -ForegroundColor Yellow
    Write-Host ''
}

# ---------------------------------------------------------------------------------------
Say 'Open City'
Say ''
if ($Repo -eq 'OWNER/REPOSITORY') { Fail 'this copy of the launcher was not told where the game is kept.' }
New-Item -ItemType Directory -Force $Files | Out-Null

function Game-Running {
    # Is a copy of the game that this launcher started still running (its Godot is in OpenCityFiles)?
    $under = (Join-Path $Files 'godot')
    if ($OnWindows) {
        foreach ($p in Get-Process -ErrorAction SilentlyContinue) {
            $path = $null
            try { $path = $p.Path } catch {}
            if ($path -and $path.StartsWith($under, [StringComparison]::OrdinalIgnoreCase)) { return $true }
        }
        return $false
    }
    $found = & pgrep -f "$under/" 2>$null
    return [bool]$found
}

$have = $(if ((Test-Path $Mark) -and (Test-Path (Join-Path $Game 'project.godot'))) { (Get-Content -Raw $Mark).Trim() } else { '' })
$haveVersion = $(if ($have) { Version-In (Get-Content -Raw (Join-Path $Game 'project.godot')) } else { 'none' })
$newest = Fetch-Text "$Api/repos/$Repo/commits/$Branch"
if ($newest) { $newest = $newest.Trim() }
if ($newest -and ($newest -notmatch '^[0-9a-f]{40}$')) { $newest = $null }

$running = ($have -and (Game-Running))
if ($running) {
    # (Its files are in use: fetching a newer game now would change them under it.)
    Say "Open City is already running here (version $haveVersion). Starting another copy of the same; it will look for a newer version when no copy is running."
} elseif (-not $newest) {
    if (-not $have) { Fail "GitHub could not be reached, and the game is not on this computer yet. Check the network and start this again." }
    Say "You have version $haveVersion. GitHub could not be reached, so this is the one that starts."
} elseif ($newest -eq $have) {
    Say "You have version $haveVersion, which is the newest."
} else {
    $newestVersion = Version-In (Fetch-Text "$Raw/$Repo/$newest/project.godot")
    if ($newestVersion -eq $haveVersion) { Say "You have version $haveVersion. There is a newer build of it ($($newest.Substring(0, 7)))." }
    else { Say "You have version $haveVersion. The newest is $newestVersion." }
    $got = $false
    if ($have) {
        try { Get-Changes $have $newest; $got = $true }
        catch { Say "  $($_.Exception.Message)"; Say '  ... so the whole game is fetched instead.' }
    }
    if (-not $got) {
        try { Get-Game $newest }
        catch {
            if (-not $have) { Fail "the game could not be fetched: $($_.Exception.Message)" }
            Say "  the newer one could not be fetched ($($_.Exception.Message)); starting the one you have."
        }
    }
}

$godot = Godot-Wanted
try { Get-Godot $godot } catch { Fail "Godot could not be fetched: $($_.Exception.Message)" }
if (-not $running) { try { Prepare-Game $godot } catch { Fail $_.Exception.Message } }

if ($env:OC_NO_START) { Say 'Ready. (Not started: OC_NO_START is set.)'; exit 0 }
Say 'Starting ...'
# (Windows joins the arguments into one line, so a folder with a space in its name needs its quotes.)
$where = $(if ($OnWindows) { "`"$Game`"" } else { $Game })
$started = Start-Process -FilePath (Godot-Path $godot) -ArgumentList @('--path', $where) -PassThru
if ($env:OC_SAY_PID) { Say "started as process $($started.Id)" }
exit 0
