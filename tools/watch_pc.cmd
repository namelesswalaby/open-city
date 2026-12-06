@echo off
rem Starts the PC's watcher (tools/watch.ps1) in its own window, minimized. Do not close that window:
rem closing it stops the watcher, and the PC then takes no work until it is started again.
rem The watcher logs "WATCH: stopped cleanly" on a normal end, so a closed window shows as a line on the next start.
pushd "%~dp0.."
start "Open City watcher: do not close" /min powershell -NoProfile -ExecutionPolicy Bypass -File tools\watch.ps1
popd
