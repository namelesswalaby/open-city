# Dot-sourced by every script in tools/ straight after its param block, so that one set
# of scripts serves Windows and macOS:
#   $hide    splat it on Start-Process in place of -WindowStyle Hidden, which PowerShell
#            refuses anywhere but Windows (a --headless copy has no window there anyway)
#   $Godot   when the default (the Windows machine's path) is not on this machine, the
#            usual macOS place is tried. Passing -Godot always wins.
$onWindows = ($null -eq $IsWindows) -or $IsWindows      # ($IsWindows does not exist in Windows PowerShell 5)
$hide = @{}
if ($onWindows) { $hide = @{ WindowStyle = 'Hidden' } }
if ($Godot -and -not (Test-Path $Godot)) {
    foreach ($try in @($env:OC_GODOT, '/Applications/Godot.app/Contents/MacOS/Godot')) {
        if ($try -and (Test-Path $try)) { $Godot = $try; break }
    }
}
