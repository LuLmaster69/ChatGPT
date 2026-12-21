@echo off
rem UMBRIQ Shorts launcher for Windows. Same commands as python shorts.py.
rem Usage: shorts.cmd build my-slug   (or doctor, new, speak, sheet, qa, lexicon ...)
setlocal
cd /d "%~dp0"
set "PY=%OTM_PY%"
if "%PY%"=="" set "PY=%USERPROFILE%\Desktop\The Fate\ordinary-time-machine-studio\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" shorts.py %* || exit /b 1
