# Test connessione SSH all'honeypot
# Questo simula un attaccante che prova a connettersi

Write-Host "Testing SSH honeypot connection..." -ForegroundColor Cyan

# Test 1: Connessione SSH (verrà catturata da proxy e inoltrata a Cowrie)
Write-Host "`n[1] Attempting SSH connection to honeypot..." -ForegroundColor Yellow

# Usa sshpass se disponibile, altrimenti manuale
# Per Windows, usa plink o ssh
$sshCommand = @"
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null root@localhost -p 2222
"@

Write-Host "Command to run: $sshCommand" -ForegroundColor Gray
Write-Host "`nYou can manually test by running:" -ForegroundColor Green
Write-Host "  ssh root@localhost -p 2222" -ForegroundColor White
Write-Host "`nTry common passwords like: admin, root, password, 123456" -ForegroundColor Gray

Write-Host "`n[2] Checking proxy logs..." -ForegroundColor Yellow
if (Test-Path "data\honeypot_proxy_log.csv") {
    Write-Host "Last 5 SSH connections:" -ForegroundColor Cyan
    Get-Content "data\honeypot_proxy_log.csv" | Select-String "SSH" | Select-Object -Last 5
} else {
    Write-Host "No logs found yet" -ForegroundColor Red
}

Write-Host "`n[3] Checking Cowrie (T-Pot) logs..." -ForegroundColor Yellow
docker logs tpot-cowrie --tail 15 | Select-String -Pattern "login|auth|password|command" -Context 0

Write-Host "`n[4] Next steps:" -ForegroundColor Green
Write-Host "  - SSH connections are forwarded to Cowrie automatically"
Write-Host "  - Check Kibana: http://localhost:5601 > Discover > cowrie-*"
Write-Host "  - View all captured credentials, commands, and sessions"
