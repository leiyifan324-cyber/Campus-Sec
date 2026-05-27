@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating virtual environment...
  py -3 -m venv .venv
)
echo [2/3] Installing dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
echo [3/3] Starting local lab at http://127.0.0.1:5000
echo Close this window to stop the lab.
".venv\Scripts\python.exe" app.py
endlocal
