@echo off
cd /d "%~dp0"

echo ===========================================
echo 🚀 Starting Valorant AI Coach Project
echo ===========================================

:: Activate virtual environment
echo.
echo 🧠 Activating virtual environment...
call .venv\Scripts\activate

:: Start backend in new terminal
echo.
echo ⚙️ Launching FastAPI backend on port 8000...
start "Backend" cmd /k "cd backend && uvicorn server:app --host 127.0.0.1 --port 8000 --reload"

:: Start frontend in new terminal
echo.
echo 🌐 Launching React frontend on port 5173...
start "Frontend" cmd /k "cd frontend && npm run dev"

:: Wait and verify backend status
echo.
echo 🕒 Waiting for backend to start (checking port 8000)...
set "RETRIES=0"
:check_backend
timeout /t 3 /nobreak >nul
powershell -Command "(Invoke-WebRequest -Uri http://127.0.0.1:8000/health -UseBasicParsing).StatusCode" > temp.txt 2>nul
set /p STATUS=<temp.txt
del temp.txt >nul 2>&1

if "%STATUS%"=="200" (
    echo ✅ Backend running successfully at http://127.0.0.1:8000
) else (
    set /a RETRIES+=1
    if %RETRIES% lss 10 (
        echo 🔄 Attempt %RETRIES%: Backend not ready yet, retrying...
        goto check_backend
    ) else (
        echo ❌ Backend failed to start after multiple attempts.
        pause
        exit /b
    )
)

:: Once backend is ready, wait a few more seconds
timeout /t 5 /nobreak >nul

:: Open the browser automatically
echo.
echo 🖥️ Opening Valorant AI Coach dashboard...
start "" http://localhost:5173

echo ===========================================
echo ✅ All systems operational!
echo - Backend: http://127.0.0.1:8000
echo - Frontend: http://localhost:5173
echo ===========================================

pause
