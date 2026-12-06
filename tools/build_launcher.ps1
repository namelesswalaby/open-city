# Makes launcher/OpenCityLauncher.exe from launcher/OpenCityLauncher.cs, with a copy of
# launcher/OpenCity.bat inside it. Windows only: it uses the C# compiler that comes with
# Windows (.NET Framework 4), so nothing has to be installed, and the program it makes
# runs on any Windows 10 or 11.
# Then it checks the program: started in a folder of its own with nowhere to fetch a
# script from, it must run the script inside it as far as that script's first words.
# Run it again whenever OpenCity.bat or OpenCityLauncher.cs changes, and commit the .exe.
# It also makes launcher/OpenCity-launcher.zip again when that is behind (tools/launcher_zip.py,
# which any machine with Python can run): commit that too.
# Usage:  powershell -File tools/build_launcher.ps1
$proj = Split-Path -Parent $PSScriptRoot
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path $csc)) { "The C# compiler was not found at $csc."; "RESULT: FAIL"; exit 1 }
$src = Join-Path $proj 'launcher\OpenCityLauncher.cs'
$bat = Join-Path $proj 'launcher\OpenCity.bat'
$exe = Join-Path $proj 'launcher\OpenCityLauncher.exe'
# (The script goes in as it is in the repository, with plain line ends, whatever this checkout has.)
$tmp = Join-Path $env:TEMP ("oc_launcher_" + $PID)
New-Item -ItemType Directory -Force $tmp | Out-Null
$inside = Join-Path $tmp 'OpenCity.bat'
[IO.File]::WriteAllText($inside, ([IO.File]::ReadAllText($bat) -replace "`r`n", "`n"), (New-Object Text.UTF8Encoding($false)))
$said = & $csc /nologo /target:exe /platform:anycpu /optimize+ "/out:$exe" "/resource:$inside,OpenCity.bat" $src 2>&1
$said | ForEach-Object { "   $_" }
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $exe)) { Remove-Item $tmp -Recurse -Force; "RESULT: FAIL (it did not compile)"; exit 1 }
"LAUNCHER note: made {0}, {1:n0} KB" -f $exe, ((Get-Item $exe).Length / 1KB)

# The check. Nothing is fetched: the script's address and GitHub's are pointed at nothing,
# so the program must fall back on the script inside it, and that script must get as far
# as saying that GitHub could not be reached (exit code 1).
$try = Join-Path $tmp "a tester's folder"
New-Item -ItemType Directory -Force $try | Out-Null
Copy-Item $exe $try
$old = @{}
$set = @{ OC_LAUNCHER_SCRIPT = 'http://127.0.0.1:9/none'; OC_API = 'http://127.0.0.1:9'; OC_NO_PAUSE = '1' }
foreach ($k in $set.Keys) { $old[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $set[$k]) }
$out = & (Join-Path $try 'OpenCityLauncher.exe') 2>&1 | Out-String
$code = $LASTEXITCODE
foreach ($k in $set.Keys) { [Environment]::SetEnvironmentVariable($k, $old[$k]) }
$kept = Join-Path $try 'OpenCityFiles\launcher-script.txt'
$same = (Test-Path $kept) -and ((Get-FileHash $kept).Hash -eq (Get-FileHash $inside).Hash)
$ok = ($code -eq 1) -and ($out -match 'Open City') -and ($out -match 'GitHub could not be reached') -and $same
"LAUNCHER " + $(if ($ok) { 'ok' } else { 'FAIL' }) + ": with nothing to fetch it runs the script inside it (exit code $code, the script it kept is the one in the repository: $same)"
if (-not $ok) { $out.Trim() -split "`n" | Select-Object -First 8 | ForEach-Object { "   $_" } }
Remove-Item $tmp -Recurse -Force

# The zip a player is sent (launcher/OpenCity-launcher.zip, with OpenCity.bat and a read-me):
# made again if it is behind the .bat, then unzipped and started with nothing to fetch.
$py = 'python'
if (-not (Get-Command $py -ErrorAction SilentlyContinue)) { $py = 'py' }
& $py (Join-Path $proj 'tools\launcher_zip.py')
if ($LASTEXITCODE -ne 0) { $ok = $false }
& $py (Join-Path $proj 'tools\launcher_zip.py') --run
if ($LASTEXITCODE -ne 0) { $ok = $false }
if ($ok) { "RESULT: PASS"; exit 0 }
"RESULT: FAIL"; exit 1
