@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || goto fail
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe local.py || goto fail
exit /b 0
:fail
echo Check Python, the connection and the messages above.
pause
exit /b 1
