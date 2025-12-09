#!/usr/bin/env pwsh
# Test completo del sistema Warden

Write-Host ""
Write-Host "=== TEST SISTEMA WARDEN ===" -ForegroundColor Cyan
Write-Host ""

# Test 1: Invio pacchetto al server
Write-Host "1. Test invio pacchetto malevolo..." -ForegroundColor Yellow

$packet = @{
    src_ip = "10.0.0.100"
    dst_ip = "192.168.1.1"
    protocol = "TCP"
    src_port = 54321
    dst_port = 22
    length = 128
    flags = "SYN"
    info = "Suspicious port scanning attempt"
    timestamp = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/packets" `
        -Method Post `
        -Body $packet `
        -ContentType "application/json" `
        -ErrorAction Stop
    
    Write-Host "  OK - Pacchetto inviato" -ForegroundColor Green
    Write-Host "  Response: $($response | ConvertTo-Json -Compress)" -ForegroundColor White
} catch {
    Write-Host "  ERRORE: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "2. Attendi analisi AI e notifica N8N..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "3. Controlla email per notifica!" -ForegroundColor Cyan
Write-Host ""

Write-Host "=== RIEPILOGO ACCESSI ===" -ForegroundColor Cyan
Write-Host "  Dashboard: http://localhost:8501 (admin/admin123)" -ForegroundColor White
Write-Host "  Server API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "  N8N Workflows: http://localhost:5678" -ForegroundColor White
Write-Host "  Kibana (T-Pot): http://localhost:5601" -ForegroundColor White
Write-Host ""
