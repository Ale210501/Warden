# Script per monitorare servizi Warden

Write-Host ""
Write-Host "WARDEN - STATUS CHECK" -ForegroundColor Cyan
Write-Host ""

# N8N
Write-Host "N8N Email:" -ForegroundColor Yellow
$n8n = docker ps --filter "name=n8n" --format "{{.Status}}"
if ($n8n) {
    Write-Host "  RUNNING - http://localhost:5678" -ForegroundColor Green
} else {
    Write-Host "  STOPPED" -ForegroundColor Red
}

# Server API
Write-Host ""
Write-Host "Server API:" -ForegroundColor Yellow
try {
    Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 2 -ErrorAction Stop | Out-Null
    Write-Host "  RUNNING - http://localhost:8000" -ForegroundColor Green
} catch {
    Write-Host "  STOPPED" -ForegroundColor Red
}

# Dashboard
Write-Host ""
Write-Host "Dashboard:" -ForegroundColor Yellow
try {
    Invoke-WebRequest -Uri "http://localhost:8501" -TimeoutSec 2 -ErrorAction Stop | Out-Null
    Write-Host "  RUNNING - http://localhost:8501" -ForegroundColor Green
    Write-Host "  Login: admin / admin123" -ForegroundColor Cyan
} catch {
    Write-Host "  STOPPED" -ForegroundColor Red
}

# T-Pot
Write-Host ""
Write-Host "T-Pot:" -ForegroundColor Yellow
$tpot = docker ps --filter "name=tpot" | Select-String "tpot"
if ($tpot) {
    Write-Host "  RUNNING - Kibana http://localhost:5601" -ForegroundColor Green
} else {
    Write-Host "  STOPPED" -ForegroundColor Red
}

Write-Host ""
