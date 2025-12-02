# Test n8n webhook
$body = @{
    source_ip = "192.168.1.100"
    dest_ip = "10.0.0.1"
    description = "TEST ALERT - Port scanning detected"
    timestamp = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
    severity = "high"
    alert_type = "malicious_traffic"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5678/webhook/send-alert" -Method Post -Body $body -ContentType "application/json"

Write-Host "Test alert sent! Check your email." -ForegroundColor Green
