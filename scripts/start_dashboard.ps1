#!/usr/bin/env pwsh
# Script per avviare Dashboard Warden

Write-Host ""
Write-Host "WARDEN - DASHBOARD" -ForegroundColor Cyan
Write-Host "Streamlit Web Interface" -ForegroundColor Cyan
Write-Host ""

Set-Location "C:\Users\ale20\OneDrive\Desktop\Warden\dashboard"
$env:PYTHONPATH = "C:\Users\ale20\OneDrive\Desktop\Warden"

Write-Host "Directory: $(Get-Location)" -ForegroundColor Yellow
Write-Host "PYTHONPATH: $env:PYTHONPATH" -ForegroundColor Yellow
Write-Host ""
Write-Host "Avvio Dashboard su http://localhost:8501..." -ForegroundColor Green
Write-Host "Login: admin / admin123" -ForegroundColor Magenta
Write-Host ""

# Avvia la dashboard
C:/Users/ale20/AppData/Local/Microsoft/WindowsApps/python3.13.exe -m streamlit run app.py --server.headless false
