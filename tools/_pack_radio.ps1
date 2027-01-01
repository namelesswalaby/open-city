# Both Windows builders validate before clearing their output.
function Test-RadioTar {
    if ($NoSongs) {
        if ($Songs) { throw "Choose either -Songs or -NoSongs." }
        return
    }
    if (-not $Songs) { $script:Songs = $env:OPEN_CITY_SONGS }
    if (-not $Songs) { throw "Supply a songs tar with -Songs or OPEN_CITY_SONGS, or choose -NoSongs." }
    $script:Songs = (Resolve-Path -LiteralPath $Songs).Path
    & python (Join-Path $PSScriptRoot "pack_radio.py") $Songs
    if ($LASTEXITCODE) { throw "The songs tar failed verification." }
}

function Install-Radio($Folder, $CommitId) {
    $argsForRadio = @($Folder)
    if ($NoSongs) { $argsForRadio += "--no-songs" }
    else { $argsForRadio += @("--songs", $Songs) }
    & python (Join-Path $PSScriptRoot "pack_radio.py") @argsForRadio
    if ($LASTEXITCODE) { throw "The radio files failed verification." }
    $label = "Open City" + $songMark
    @($label, $CommitId) | Set-Content (Join-Path $Folder "BUILD.txt") -Encoding ascii
}
