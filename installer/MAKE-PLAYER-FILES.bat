@echo off
rem Makes the two Frontier maps and ZZF's own Accel Axes: see zzf-files\make-player-files.ps1.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0zzf-files\make-player-files.ps1" %*
pause
