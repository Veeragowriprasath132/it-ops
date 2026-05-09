@echo off
REM Install Script for IT Ops Dashboard with RAG AI Assistant
REM Run this from: c:\Users\2388132\Downloads\IT-p\it-ops-insights

echo.
echo ========================================
echo  IT Ops Dashboard - Dependency Install
echo ========================================
echo.

REM Check if venv is activated
if "%VIRTUAL_ENV%"=="" (
    echo ERROR: Virtual environment not activated!
    echo.
    echo Please run this first:
    echo   .\.venv\Scripts\Activate.ps1
    echo.
    pause
    exit /b 1
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo.
echo Installing dependencies from requirements.txt...
echo This may take 3-5 minutes...
echo.

pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Installation failed!
    echo.
    echo Troubleshooting:
    echo 1. Make sure virtual environment is activated
    echo 2. Check internet connection
    echo 3. Try: pip install --upgrade pip
    echo 4. Try: pip install --upgrade setuptools
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Installation Complete!
echo ========================================
echo.

echo Creating necessary directories...
if not exist "data\vector_db" mkdir data\vector_db

echo.
echo Next steps:
echo.
echo 1. Configure environment variables (optional):
echo    - Create/update .env file
echo    - Add: OPENAI_API_KEY=sk-... (if using OpenAI)
echo.
echo 2. Start the backend (Terminal 1):
echo    python -m uvicorn app.main:app --reload
echo.
echo 3. Start the frontend (Terminal 2):
echo    cd web
echo    python -m http.server 8080
echo.
echo 4. Access dashboard:
echo    http://localhost:8080
echo.
echo 5. Click "AI Assistant" (🤖) tab to test RAG system
echo.

pause
