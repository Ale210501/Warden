# Script per configurare Kibana con index patterns

Write-Host "=== WARDEN - KIBANA SETUP ===" -ForegroundColor Cyan

$KIBANA_URL = "http://localhost:5601"
$ES_URL = "http://localhost:9200"

# Aspetta Kibana
Write-Host "`nWaiting for Kibana..." -ForegroundColor Yellow
$retries = 0
while ($retries -lt 20) {
    try {
        Invoke-WebRequest -Uri "$KIBANA_URL/api/status" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop | Out-Null
        Write-Host "Kibana is ready!" -ForegroundColor Green
        break
    } catch {
        $retries++
        Write-Host "Waiting... ($retries/20)" -ForegroundColor Gray
        Start-Sleep -Seconds 5
    }
}

if ($retries -eq 20) {
    Write-Host "Kibana not available" -ForegroundColor Red
    exit 1
}

Start-Sleep -Seconds 3

# Verifica indices
Write-Host "`nChecking Elasticsearch indices..." -ForegroundColor Yellow
try {
    $indices = Invoke-RestMethod -Uri "$ES_URL/_cat/indices"
    Write-Host $indices -ForegroundColor Gray
} catch {
    Write-Host "Elasticsearch not reachable" -ForegroundColor Red
}

# Crea index patterns
Write-Host "`nCreating index patterns..." -ForegroundColor Yellow

$patterns = @("cowrie-*", "dionaea-*")

foreach ($pattern in $patterns) {
    Write-Host "Creating: $pattern" -ForegroundColor Cyan
    
    $body = @{
        "data_view" = @{
            "title" = $pattern
            "timeFieldName" = "@timestamp"
        }
    } | ConvertTo-Json -Depth 10
    
    try {
        Invoke-RestMethod -Uri "$KIBANA_URL/api/data_views/data_view" `
            -Method POST `
            -Headers @{"kbn-xsrf"="true"; "Content-Type"="application/json"} `
            -Body $body `
            -ErrorAction Stop | Out-Null
        Write-Host "  Created: $pattern" -ForegroundColor Green
    } catch {
        if ($_.Exception.Response.StatusCode.Value__ -eq 409) {
            Write-Host "  Already exists: $pattern" -ForegroundColor Cyan
        } else {
            Write-Host "  Failed: $pattern" -ForegroundColor Red
        }
    }
}

Write-Host "`nSetup completed!" -ForegroundColor Green
Write-Host "`nOpen Kibana: $KIBANA_URL" -ForegroundColor Cyan
Write-Host "Go to Discover to view honeypot data" -ForegroundColor White
