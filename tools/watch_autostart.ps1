# Starts the PC's watcher by itself at sign-in (item 344). The PC restarted in the night of 2026-12-09
# (between 03:22 and about 05:00) and nothing started tools/watch.ps1 again, so the PC took no work for
# two hours until walaby started it by hand. This puts a shortcut in the signed-in user's Startup folder
# that runs tools\watch_pc.cmd (the same starter as by hand: the watcher minimized, in a window titled
# "Open City watcher: do not close") after a short wait for the network. Nothing needs administrator
# rights except -ActiveHours. A second start is harmless: watch.ps1 refuses to run twice for one slot.
#
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Install          the first slot
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Install -Slot 2  a second slot's own shortcut
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Remove [-Slot N]
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Status           which shortcuts are there, and what they run
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Why [-Hours 24]  what shut or restarted the PC lately
#                (System log: 1074 a planned restart and who asked for it, 6008 / 41 an unexpected one,
#                 6005 / 6006 the log starting and stopping, Windows Update's 19 / 20 / 43 installs)
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -ActiveHours 18-12  (as administrator)
#                Windows Update's active hours: no automatic restart from 18:00 to 12:00. Windows allows
#                at most 18 hours; outside them it may restart, and the shortcut brings the watcher back
#                once someone signs in (or Windows signs in by itself after an update, if that is on).
#   powershell -ExecutionPolicy Bypass -File tools\watch_autostart.ps1 -Check            build the shortcut's
#                description without writing it and check it (the target exists, it runs watch_pc.cmd
#                from the project's root, minimized); ends WATCH_AUTOSTART: PASS or FAIL.
#                $env:OC_AUTOSTART_BREAK=1 points it at a starter that is not there, so it must FAIL.
param([switch]$Install, [switch]$Remove, [switch]$Status, [switch]$Why, [switch]$Check,
      [int]$Slot = 1, [int]$Hours = 24, [int]$Delay = 60, [string]$ActiveHours = "")

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Startup = [Environment]::GetFolderPath("Startup")

function Spec([int]$n) {
    $starter = Join-Path $Root "tools\watch_pc.cmd"
    if ($env:OC_AUTOSTART_BREAK -eq "1") { $starter = Join-Path $Root "tools\no_such_starter.cmd" }
    $slotArg = if ($n -gt 1) { " $n" } else { "" }
    $name = if ($n -gt 1) { "Open City watcher, slot $n.lnk" } else { "Open City watcher.lnk" }
    $cmd = Join-Path $env:SystemRoot "System32\cmd.exe"
    # timeout gives the network (and git's credentials) a minute after sign-in; watch_pc.cmd then
    # opens the watcher in its own minimized window and this one closes.
    [pscustomobject]@{
        Path = Join-Path $Startup $name
        Target = $cmd
        Starter = $starter
        Arguments = "/c timeout /t $Delay /nobreak >nul & `"$starter`"$slotArg"
        WorkingDirectory = $Root
        WindowStyle = 7          # minimized
        Description = "Starts the Open City watcher (tools\watch.ps1) at sign-in"
    }
}

function Write-Link($s) {
    $sh = New-Object -ComObject WScript.Shell
    $l = $sh.CreateShortcut($s.Path)
    $l.TargetPath = $s.Target; $l.Arguments = $s.Arguments; $l.WorkingDirectory = $s.WorkingDirectory
    $l.WindowStyle = $s.WindowStyle; $l.Description = $s.Description
    $l.Save()
}

if ($Check) {
    $bad = @()
    foreach ($n in 1, 2) {
        $s = Spec $n
        if (-not (Test-Path $s.Target)) { $bad += "slot ${n}: cmd.exe not found at $($s.Target)" }
        if (-not (Test-Path $s.Starter)) { $bad += "slot ${n}: the starter is not there ($(Split-Path -Leaf $s.Starter))" }
        if (-not (Test-Path (Join-Path $s.WorkingDirectory "tools\watch.ps1"))) { $bad += "slot ${n}: the working folder is not the project's root" }
        if ($s.Arguments -notmatch 'watch_pc\.cmd"') { $bad += "slot ${n}: it does not run watch_pc.cmd" }
        if ($n -gt 1 -and $s.Arguments -notmatch "watch_pc\.cmd`" $n$") { $bad += "slot ${n}: the slot is not passed on" }
        if ($s.WindowStyle -ne 7) { $bad += "slot ${n}: not minimized" }
        if ((Split-Path -Parent $s.Path) -ne $Startup) { $bad += "slot ${n}: not in the Startup folder" }
    }
    if (Test-Path (Join-Path $Root "tools\watch_pc.cmd")) {
        $c = Get-Content (Join-Path $Root "tools\watch_pc.cmd") -Raw
        if ($c -notmatch '/min powershell[^\r\n]*-File tools\\watch\.ps1') { $bad += "watch_pc.cmd no longer starts tools\watch.ps1 minimized" }
    }
    $bad | ForEach-Object { "WATCH_AUTOSTART: FAIL $_" }
    if ($bad.Count) { "WATCH_AUTOSTART: FAIL ($($bad.Count))"; exit 1 }
    "WATCH_AUTOSTART: PASS (2 slots' shortcuts described, 7 points each)"; exit 0
}

if ($Install) {
    $s = Spec $Slot
    if (-not (Test-Path $s.Starter)) { "WATCH_AUTOSTART: FAIL the starter is not there: tools\watch_pc.cmd"; exit 1 }
    Write-Link $s
    "WATCH_AUTOSTART: installed $(Split-Path -Leaf $s.Path) in the Startup folder: at sign-in it waits $Delay s, then runs tools\watch_pc.cmd$(if ($Slot -gt 1) { " $Slot" })"
    exit 0
}

if ($Remove) {
    $s = Spec $Slot
    if (Test-Path $s.Path) { Remove-Item $s.Path; "WATCH_AUTOSTART: removed $(Split-Path -Leaf $s.Path)" }
    else { "WATCH_AUTOSTART: there was no $(Split-Path -Leaf $s.Path)" }
    exit 0
}

if ($Status) {
    $found = Get-ChildItem $Startup -Filter "Open City watcher*.lnk" -ErrorAction SilentlyContinue
    if (-not $found) { "WATCH_AUTOSTART: no shortcut in the Startup folder: the watcher does not start by itself" }
    $sh = New-Object -ComObject WScript.Shell
    foreach ($f in $found) {
        $l = $sh.CreateShortcut($f.FullName)
        "WATCH_AUTOSTART: $($f.Name): $($l.Arguments) (window style $($l.WindowStyle))"
    }
    $k = "HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings"
    $a = Get-ItemProperty $k -ErrorAction SilentlyContinue
    if ($a) { "WINDOWS_UPDATE: active hours {0}:00 to {1}:00 (smart active hours state {2})" -f $a.ActiveHoursStart, $a.ActiveHoursEnd, $a.SmartActiveHoursState }
    exit 0
}

if ($Why) {
    $since = (Get-Date).AddHours(-$Hours)
    $boot = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
    "BOOT: last start of Windows at $($boot.ToString('yyyy-MM-dd HH:mm'))"
    $ev = @()
    $ev += Get-WinEvent -FilterHashtable @{ LogName = "System"; Id = 41, 1074, 1076, 6005, 6006, 6008; StartTime = $since } -ErrorAction SilentlyContinue
    $ev += Get-WinEvent -FilterHashtable @{ LogName = "System"; ProviderName = "Microsoft-Windows-WindowsUpdateClient"; Id = 19, 20, 43; StartTime = $since } -ErrorAction SilentlyContinue
    $ev += Get-WinEvent -FilterHashtable @{ LogName = "System"; ProviderName = "Microsoft-Windows-Kernel-Power"; Id = 42, 107, 109; StartTime = $since } -ErrorAction SilentlyContinue
    foreach ($e in ($ev | Sort-Object TimeCreated)) {
        $msg = (($e.Message -split "`r?`n") | Where-Object { $_.Trim() } | Select-Object -First 2) -join " | "
        # leave the user and machine out of what may be pasted elsewhere
        if ($env:USERNAME) { $msg = $msg -replace [regex]::Escape($env:USERNAME), "<user>" }
        if ($env:COMPUTERNAME) { $msg = $msg -replace [regex]::Escape($env:COMPUTERNAME), "<machine>" }
        "EVENT: {0} {1,5} {2}: {3}" -f $e.TimeCreated.ToString("yyyy-MM-dd HH:mm:ss"), $e.Id, ($e.ProviderName -replace '^Microsoft-Windows-', ''), $msg
    }
    if (-not $ev) { "EVENT: none of those in the last $Hours hours" }
    exit 0
}

if ($ActiveHours) {
    if ($ActiveHours -notmatch '^([0-9]{1,2})-([0-9]{1,2})$') { "WATCH_AUTOSTART: FAIL -ActiveHours wants start-end in whole hours, like 18-12"; exit 1 }
    $a = [int]$Matches[1]; $b = [int]$Matches[2]
    $span = ($b - $a + 24) % 24
    if ($a -gt 23 -or $b -gt 23 -or $span -eq 0 -or $span -gt 18) { "WATCH_AUTOSTART: FAIL active hours are 1 to 18 hours long, each end 0 to 23"; exit 1 }
    $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $admin) { "WATCH_AUTOSTART: FAIL setting active hours needs an administrator's PowerShell (or Settings, Windows Update, Advanced options, Active hours: Manually)"; exit 1 }
    $k = "HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings"
    if (-not (Test-Path $k)) { New-Item -Path $k -Force | Out-Null }
    Set-ItemProperty $k -Name SmartActiveHoursState -Type DWord -Value 0
    Set-ItemProperty $k -Name ActiveHoursStart -Type DWord -Value $a
    Set-ItemProperty $k -Name ActiveHoursEnd -Type DWord -Value $b
    "WINDOWS_UPDATE: active hours set to ${a}:00 to ${b}:00: no automatic restart in them"
    exit 0
}

Get-Content $PSCommandPath | Select-Object -Skip 6 -First 17 | ForEach-Object { $_ -replace '^# ?', '' }
