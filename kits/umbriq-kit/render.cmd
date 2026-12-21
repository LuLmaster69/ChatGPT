@echo off
rem One-click render launcher. Prepared in the cloud; this only renders. No checks.
rem Usage: render.cmd [project]   (default: the project named in launch.txt)
setlocal
cd /d "%~dp0"
set "PROJECT=%~1"
if "%PROJECT%"=="" set /p PROJECT=<launch.txt
set "PY=%OTM_PY%"
if "%PY%"=="" set "PY=%USERPROFILE%\Desktop\The Fate\ordinary-time-machine-studio\.venv\Scripts\python.exe"
set OTM_GPU=1
set OTM_BROWSER=
if not exist node_modules call npm ci --silent || exit /b 1
"%PY%" studio.py build %PROJECT% || exit /b 1
echo DONE %CD%\out\%PROJECT%\%PROJECT%.mp4
