@echo off
rem Double-click to set up (first time only), start the app and open the browser.
setlocal
cd /d "%~dp0"

set "NEEDS_SETUP="
if not exist "backend\.venv\Scripts\python.exe" set "NEEDS_SETUP=1"
if not exist "backend\.env" set "NEEDS_SETUP=1"
if not exist "frontend\node_modules" set "NEEDS_SETUP=1"

if defined NEEDS_SETUP (
    where python >nul 2>&1 || (echo Python is not installed or not on PATH. & goto :failed)
    where npm >nul 2>&1 || (echo Node.js is not installed or not on PATH. & goto :failed)
    echo First run: installing packages. This needs an internet connection.
    powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\setup.ps1" || goto :failed
)

call :listening 8000
if errorlevel 1 (
    echo Starting the backend...
    start "KYC backend - keep open" cmd /k backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
) else (
    echo Port 8000 is already in use, so the backend is assumed to be running.
)

call :listening 5173
if errorlevel 1 (
    echo Starting the frontend...
    start "KYC frontend - keep open" cmd /k npm --prefix frontend run dev
) else (
    echo Port 5173 is already in use, so the frontend is assumed to be running.
)

echo Waiting for the app...
powershell -NoProfile -Command "$end = (Get-Date).AddSeconds(60); while ((Get-Date) -lt $end) { try { Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/api/health -TimeoutSec 5 | Out-Null; Invoke-WebRequest -UseBasicParsing http://localhost:5173 -TimeoutSec 5 | Out-Null; exit 0 } catch { Start-Sleep -Seconds 1 } }; exit 1" || (echo The app did not start. Check the backend and frontend windows for errors. & goto :failed)

if not defined NO_BROWSER start "" http://localhost:5173

echo.
echo App:            http://localhost:5173
echo Employee token: REVIEWER_TOKEN in backend\.env
echo To stop the app, close the backend and frontend windows.
if not defined NO_BROWSER pause
exit /b 0

:listening
rem Returns 0 if something is listening on the port given.
netstat -ano -p tcp | findstr /r /c:":%~1 .*LISTENING" >nul && exit /b 0
netstat -ano -p tcpv6 | findstr /r /c:":%~1 .*LISTENING" >nul && exit /b 0
exit /b 1

:failed
echo.
if not defined NO_BROWSER pause
exit /b 1
