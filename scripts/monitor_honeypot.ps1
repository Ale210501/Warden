# Script per visualizzare attività honeypot in real-time
Write-Host "=== WARDEN HONEYPOT MONITOR ===" -ForegroundColor Cyan

Write-Host "`n[1] Proxy Honeypot Log (ultimi 15):" -ForegroundColor Yellow
if (Test-Path "data\honeypot_proxy_log.csv") {
    Get-Content "data\honeypot_proxy_log.csv" | Select-Object -Last 15
} else {
    Write-Host "  Nessun log ancora" -ForegroundColor Gray
}

Write-Host "`n[2] Cowrie SSH Honeypot (T-Pot):" -ForegroundColor Yellow
docker logs tpot-cowrie 2>&1 | Select-String "login|auth|password|command|session" | Select-Object -Last 10

Write-Host "`n[3] Elasticsearch Status:" -ForegroundColor Yellow
try {
    $esHealth = Invoke-RestMethod -Uri "http://localhost:9200/_cluster/health" -Method GET
    Write-Host "  Status: $($esHealth.status)" -ForegroundColor Green
    Write-Host "  Indices: $($esHealth.number_of_data_nodes) nodi, $($esHealth.active_shards) shards" -ForegroundColor Gray
} catch {
    Write-Host "  Non raggiungibile" -ForegroundColor Red
}

Write-Host "`n[4] Container Status:" -ForegroundColor Yellow
docker ps --filter "name=tpot" --format "  {{.Names}}: {{.Status}}"

Write-Host "`n[5] Kibana Status:" -ForegroundColor Yellow
try {
    $kibana = Invoke-WebRequest -Uri "http://localhost:5601/api/status" -UseBasicParsing -TimeoutSec 2
    Write-Host "  ✓ Kibana è raggiungibile!" -ForegroundColor Green
    Write-Host "  Apri: http://localhost:5601" -ForegroundColor Cyan
} catch {
    Write-Host "  ⏳ Kibana sta ancora caricando..." -ForegroundColor Yellow
    Write-Host "  Attendi 1-2 minuti e riprova" -ForegroundColor Gray
}

Write-Host "`n[TEST] Per testare honeypot SSH:" -ForegroundColor Cyan
Write-Host "  ssh root@localhost -p 2222" -ForegroundColor White
Write-Host "  (prova password: admin, root, password, 123456)" -ForegroundColor Gray
