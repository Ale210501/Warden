# Test N8N Email Notification
Write-Host "Testing N8N webhook..." -ForegroundColor Cyan

$alertData = @{
    source_ip = "192.168.1.100"
    dest_ip = "10.0.0.1"
    description = "TEST ALERT - Port scanning detected"
    timestamp = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
    severity = "high"
    alert_type = "malicious_traffic"
} | ConvertTo-Json

try {
    Write-Host "`nSending test alert to N8N..." -ForegroundColor Yellow
    $response = Invoke-RestMethod -Uri "http://localhost:5678/webhook/send-alert" `
        -Method Post `
        -Body $alertData `
        -ContentType "application/json" `
        -ErrorAction Stop
    
    Write-Host "`n✓ Alert sent successfully!" -ForegroundColor Green
    Write-Host "Check your email inbox (and spam folder)" -ForegroundColor Cyan
    Write-Host "`nResponse:" -ForegroundColor Gray
    $response | ConvertTo-Json -Depth 10
    
} catch {
    Write-Host "`n✗ Error sending alert:" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host "`nMake sure:" -ForegroundColor Yellow
    Write-Host "  1. N8N is running (docker ps | Select-String n8n)" -ForegroundColor Gray
    Write-Host "  2. Workflow is imported and ACTIVE" -ForegroundColor Gray
    Write-Host "  3. Email node is configured with SMTP" -ForegroundColor Gray
}
