@echo off
cd /d "%~dp0"
set "PY_EXE=%LOCALAPPDATA%\Python\bin\python.exe"
if not exist "%PY_EXE%" set "PY_EXE=python"

echo Starting Study Planner Web App on http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000
"%PY_EXE%" app.py --host 127.0.0.1 --port 8000
pause
