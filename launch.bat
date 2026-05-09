@echo off
REM IT Ops Dashboard - Windows Batch Runner
REM Launches FastAPI backend and frontend servers

cd /d "%~dp0"

setlocal enabledelayedexpansion

REM Set UTF-8 encoding for Python
set PYTHONIOENCODING=utf-8

REM Check if virtual environment should be activated
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Display menu
echo.
echo ========================================
echo  IT Ops Dashboard Launcher
echo ========================================
echo.
echo 1. Run tests
echo 2. Start backend (FastAPI on port 8000)
echo 3. Start frontend (HTTP server on port 8080)
echo 4. Start both servers
echo 5. Initialize database
echo.

setlocal
for /f "tokens=1" %%a in ('choice /c 12345 /n /m "Select option: "') do (
    set choice=%%a
)

if "!choice!"=="1" (
    echo.
    echo Running tests...
    python scripts/test_connections.py
) else if "!choice!"=="2" (
    echo.
    echo Starting FastAPI backend on http://127.0.0.1:8000
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
) else if "!choice!"=="3" (
    echo.
    echo Starting frontend on http://localhost:8080
    cd web
    python -m http.server 8080
) else if "!choice!"=="4" (
    echo.
    echo Starting both servers...
    echo Backend will run on http://127.0.0.1:8000
    echo Frontend will run on http://localhost:8080
    echo.
    echo Starting backend in new window...
    start "IT Ops Backend" cmd /c python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
    timeout /t 2
    echo Starting frontend in new window...
    start "IT Ops Frontend" cmd /c "cd web && python -m http.server 8080"
    echo.
    echo Both servers started. Open http://localhost:8080 in your browser.
) else if "!choice!"=="5" (
    echo.
    echo Initializing database...
    python scripts/init_db.py
) else (
    echo Invalid choice
)
