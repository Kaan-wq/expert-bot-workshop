@echo off
rem Start the workshop on Windows: double-click this file.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\start_windows.ps1"
if errorlevel 1 pause
