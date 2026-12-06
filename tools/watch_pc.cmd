@echo off
rem Starts the PC's watcher (tools/watch.ps1) in its own window, minimized. Do not close that window:
rem closing it stops the watcher, and the PC then takes no work until it is started again.
rem The watcher logs "WATCH: stopped cleanly" on a normal end, so a closed window shows as a line on the next start.
rem   tools\watch_pc.cmd       the first slot
rem   tools\watch_pc.cmd 2     the second slot beside it: only items marked (alongside), in .test\wt_pc2, port 24611
pushd "%~dp0.."
if "%~1"=="" (
  start "Open City watcher: do not close" /min powershell -NoProfile -ExecutionPolicy Bypass -File tools\watch.ps1
) else (
  start "Open City watcher, slot %~1: do not close" /min cmd /c "set OC_SLOT=%~1&& powershell -NoProfile -ExecutionPolicy Bypass -File tools\watch.ps1"
)
popd
