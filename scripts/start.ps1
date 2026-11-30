# Starts the backend and the frontend, each in its own window.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

if (-not (Test-Path backend\.env)) { throw 'Run scripts\setup.ps1 first.' }

Start-Process powershell -WorkingDirectory $root -ArgumentList '-NoExit', '-Command',
    'backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000'
Start-Process powershell -WorkingDirectory $root -ArgumentList '-NoExit', '-Command',
    'npm --prefix frontend run dev'

Write-Host 'App:            http://localhost:5173'
Write-Host 'API test page:  http://localhost:8000/docs'
Write-Host 'Employee token: REVIEWER_TOKEN in backend\.env'
