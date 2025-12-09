#!/usr/bin/env pwsh
# Test N8N Webhook dopo attivazione workflow

Write-Host "`n=== TEST N8N WEBHOOK (DOPO ATTIVAZIONE) ===" -ForegroundColor Cyan

$alert = @{
    source_ip = "10.20.30.40"
    dest_ip = "192.168.1.1"
    description = "Suspicious port scanning detected - TEST"
    severity = "high"
    timestamp = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
} | ConvertTo-Json

Write-Host "`nInvio alert a N8N..." -ForegroundColor Yellow
Write-Host "URL: http://localhost:5678/webhook/send-alert" -ForegroundColor Gray

try {
    $response = Invoke-RestMethod -Uri "http://localhost:5678/webhook/send-alert" `
        -Method Post `
        -Body $alert `
        -ContentType "application/json" `
        -ErrorAction Stop
    
    Write-Host "`n✓✓✓ SUCCESSO! ✓✓✓" -ForegroundColor Green
    Write-Host "`nWebhook ricevuto correttamente!" -ForegroundColor Green
    Write-Host "Response: $response" -ForegroundColor White
    Write-Host "`n📧 Controlla la tua email (anche spam)!" -ForegroundColor Cyan
    Write-Host "`n✓ N8N è configurato correttamente!" -ForegroundColor Green
    
} catch {
    Write-Host "`n✗✗✗ ERRORE ✗✗✗" -ForegroundColor Red
    Write-Host "`nMessaggio: $($_.Exception.Message)" -ForegroundColor Yellow
    
    if ($_.Exception.Message -like "*404*") {
        Write-Host "`n❌ Workflow ancora non attivo!" -ForegroundColor Red
        Write-Host "`nCosa fare:" -ForegroundColor Yellow
        Write-Host "  1. Apri N8N: http://localhost:5678/workflows" -ForegroundColor White
        Write-Host "  2. Apri il workflow 'Send Alert Email'" -ForegroundColor White
        Write-Host "  3. Clicca sul toggle 'Inactive' (diventa 'Active')" -ForegroundColor White
        Write-Host "  4. Salva il workflow" -ForegroundColor White
        Write-Host "  5. Rilancia questo script" -ForegroundColor White
    } elseif ($_.Exception.Message -like "*500*") {
        Write-Host "`n❌ Errore nel workflow (probabilmente SMTP)!" -ForegroundColor Red
        Write-Host "`nControlla:" -ForegroundColor Yellow
        Write-Host "  - Credenziali email corrette" -ForegroundColor White
        Write-Host "  - Gmail: usa App Password (no password normale)" -ForegroundColor White
        Write-Host "  - SMTP host/port corretti" -ForegroundColor White
    } else {
        Write-Host "`nErrore sconosciuto. Controlla:" -ForegroundColor Yellow
        Write-Host "  - Container N8N running: docker ps | Select-String n8n" -ForegroundColor White
        Write-Host "  - Workflow attivo in N8N UI" -ForegroundColor White
    }
}

Write-Host "`n" -NoNewline
