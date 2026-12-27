@echo off
rem Makes the three Frontier maps and ZZF's own Accel Axes: see zzf-files\make-player-files.ps1.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0zzf-files\make-player-files.ps1" %*
pause
