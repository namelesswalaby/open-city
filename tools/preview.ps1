# Makes the scenes you can open in the Godot editor to see the city: one for each kind of
# block (preview/blocks/<name>.scn) and one of the whole map (preview/city.scn).
# The city is built from the data files in mods/ when the game starts, so no scene file
# holds it; this plays the game with no window and saves what it builds. See tools/preview.gd.
# The scenes are snapshots: run this again after changing a block, a model or the map.
# Usage:  powershell -File tools/preview.ps1                      everything (about 4 minutes)
#         powershell -File tools/preview.ps1 -Only hangars,park   only these blocks
#         powershell -File tools/preview.ps1 -Pictures            also save a picture of each to .test/preview/ (opens a window)
param(
    [string]$Godot = "G:\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe",
    [string[]]$Only = @(),
    [switch]$Pictures,
    [int]$Seconds = 900
)
. (Join-Path $PSScriptRoot '_platform.ps1')
if (-not (Test-Path $Godot)) { "Godot was not found at $Godot. Pass yours:  -Godot `"C:\path\to\godot.exe`""; exit 1 }
$proj = Split-Path -Parent $PSScriptRoot
$out = Join-Path $proj ".test\preview"
New-Item -ItemType Directory -Force $out | Out-Null
$what = '--preview'
if ($Only.Count -gt 0) { $what = '--preview=' + ($Only -join ',') }
$p = Start-Process $Godot -ArgumentList '--headless','--path',$proj,'--','--host',$what `
    -RedirectStandardOutput "$out\bake.log" -RedirectStandardError "$out\bake.err" -PassThru @hide
$p.WaitForExit($Seconds * 1000) | Out-Null
if (-not $p.HasExited) { $p.Kill(); "The bake did not finish in $Seconds seconds and was stopped." }
Get-Content "$out\bake.log" | Where-Object { $_ -like 'PREVIEW*' }
$errs = @()
foreach ($f in "bake.err","bake.log") {
    $errs += Get-Content "$out\$f" -ErrorAction SilentlyContinue | Where-Object { $_ -match 'SCRIPT ERROR|Parse Error' } | ForEach-Object { "[$f] $_" }
}
if ($errs) { "ERRORS:"; $errs | Select-Object -First 20 }
$pass = Select-String -Path "$out\bake.log" -Pattern '^PREVIEW: PASS' -Quiet
if ($pass -and $Pictures) {
    $look = @('--path',$proj,'-s','tools/preview_look.gd')
    if ($Only.Count -gt 0) { $look += '--'; $look += $Only }
    $q = Start-Process $Godot -ArgumentList $look -RedirectStandardOutput "$out\look.log" -RedirectStandardError "$out\look.err" -PassThru
    $q.WaitForExit(300 * 1000) | Out-Null
    if (-not $q.HasExited) { $q.Kill() }
    Get-Content "$out\look.log" | Where-Object { $_ -like 'LOOK*' }
    $pass = Select-String -Path "$out\look.log" -Pattern '^LOOK: PASS' -Quiet
}
if ($pass -and -not $errs) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL"; exit 1
