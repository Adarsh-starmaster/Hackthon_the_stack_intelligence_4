# One-time setup:  powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)

function Confirm-Step($name) { if ($LASTEXITCODE -ne 0) { throw "$name failed." } }

python -m venv backend\.venv
Confirm-Step 'Creating the virtual environment'
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Confirm-Step 'Installing Python packages'
npm --prefix frontend ci
Confirm-Step 'Installing frontend packages'

if (-not (Test-Path backend\.env)) {
    $token = 'demo-' + [guid]::NewGuid().ToString('N').Substring(0, 16)
    (Get-Content backend\.env.example) -replace '^REVIEWER_TOKEN=.*', "REVIEWER_TOKEN=$token" |
        Set-Content backend\.env -Encoding ascii
    Write-Host 'Created backend\.env with a new reviewer token.'
}

backend\.venv\Scripts\python.exe -m sample_data.generate
Confirm-Step 'Generating sample files'
Write-Host 'Setup complete. Next run scripts\start.ps1'
