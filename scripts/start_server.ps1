#!/usr/bin/env pwsh
# Script per avviare Server API Warden

Write-Host ""
Write-Host "WARDEN - SERVER API" -ForegroundColor Cyan
Write-Host "FastAPI Backend Server" -ForegroundColor Cyan
Write-Host ""

Set-Location "C:\Users\ale20\OneDrive\Desktop\Warden"
$env:PYTHONPATH = "C:\Users\ale20\OneDrive\Desktop\Warden"

Write-Host "Directory: $(Get-Location)" -ForegroundColor Yellow
Write-Host "PYTHONPATH: $env:PYTHONPATH" -ForegroundColor Yellow
Write-Host ""
Write-Host "Avvio Server API su http://0.0.0.0:8000..." -ForegroundColor Green
Write-Host ""

# Avvia il server
C:/Users/ale20/AppData/Local/Microsoft/WindowsApps/python3.13.exe -m uvicorn server.api.app:app --host 0.0.0.0 --port 8000 --reload
