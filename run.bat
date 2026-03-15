@echo off
cd /d "%~dp0"
start "Cassie Debug UI" cmd /k "cd /d %~dp0debug && py -m http.server 8081"
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe -m uvicorn cassie.main:app --reload --host 0.0.0.0 --port 8000
) else (
    py -m uvicorn cassie.main:app --reload --host 0.0.0.0 --port 8000
)
pause
