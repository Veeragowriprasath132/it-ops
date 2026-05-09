@echo off
REM IT Ops Dashboard - RAG Installation Script
REM This script installs all required dependencies

echo.
echo ===============================================
echo  IT Ops Dashboard - RAG AI Assistant Setup
echo ===============================================
echo.

REM Check if we're in the right directory
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found!
    echo Please run this script from: c:\Users\2388132\Downloads\IT-p\it-ops-insights
    echo.
    pause
    exit /b 1
)

echo Step 1: Activating virtual environment...
call .venv\Scripts\activate.bat

echo.
echo Step 2: Installing dependencies...
echo This may take 2-5 minutes. Please wait...
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies!
    echo Please check your internet connection and try again.
    echo.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo  ✓ Installation Complete!
echo ===============================================
echo.
echo Next steps:
echo.
echo 1. Configure environment (if using OpenAI):
echo    - Open .env file
echo    - Add: OPENAI_API_KEY=sk-your-key-here
echo.
echo 2. Start backend (Terminal 1):
echo    python -m uvicorn app.main:app --reload
echo.
echo 3. Start frontend (Terminal 2):
echo    cd web && python -m http.server 8080
echo.
echo 4. Access dashboard:
echo    http://localhost:8080
echo.
echo 5. Click on "AI Assistant" tab to use RAG
echo.
echo ===============================================
echo.
pause
