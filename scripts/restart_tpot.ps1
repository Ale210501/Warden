# Script per riavviare T-Pot con configurazione Logstash aggiornata

Write-Host "=== WARDEN - RESTART T-POT WITH LOGSTASH ===" -ForegroundColor Cyan
Write-Host ""

Set-Location "C:\Users\ale20\OneDrive\Desktop\Warden\server\tpot"

Write-Host "[1] Stopping T-Pot containers..." -ForegroundColor Yellow
docker-compose -f docker-compose-lite.yml down

Write-Host ""
Write-Host "[2] Starting T-Pot with new Logstash configuration..." -ForegroundColor Yellow
docker-compose -f docker-compose-lite.yml up -d

Write-Host ""
Write-Host "[3] Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "[4] Checking container status..." -ForegroundColor Yellow
docker ps --filter "name=tpot" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

Write-Host ""
Write-Host "[5] Checking Logstash logs..." -ForegroundColor Yellow
Write-Host "Last 20 lines:" -ForegroundColor Gray
docker logs tpot-logstash --tail 20

Write-Host ""
Write-Host "[6] Checking Logstash pipeline configuration..." -ForegroundColor Yellow
docker exec tpot-logstash ls -lh /usr/share/logstash/pipeline/

Write-Host ""
Write-Host "T-Pot restarted with Logstash configuration!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Wait 2-3 minutes for Logstash to fully start" -ForegroundColor White
Write-Host "  2. Generate test traffic: ssh -p 2222 root@localhost" -ForegroundColor White
Write-Host "  3. Run: .\scripts\setup_kibana.ps1" -ForegroundColor White
Write-Host "  4. Open Kibana: http://localhost:5601" -ForegroundColor White
Write-Host ""
