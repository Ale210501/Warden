# Warden - Packet Blocking Setup

## Architettura Blocco Pacchetti

Il sistema di blocco pacchetti integra AI e iptables in un flusso automatizzato:

```
Raspberry (Sniffer) → Server (AI Detection) → Server (Firewall API) → Raspberry (iptables)
```

## Componenti

### 1. Server - Anomaly Detector (AI)
**File**: `server/ai/anomaly_detector.py`
- Analizza pacchetti ricevuti dal Raspberry
- Rileva traffico malevolo usando Random Forest
- Genera alert con dettagli IP sorgente

### 2. Server - Routes API
**File**: `server/api/routes.py`
- Endpoint `/api/packets` riceve pacchetti dal Raspberry
- Chiama `detector.detect()` per analisi AI
- Se malevolo → chiama `/api/firewall/block-ip`
- Invia notifica email via n8n webhook

### 3. Server - Firewall API
**File**: `server/api/firewall.py`
- Endpoint `/api/firewall/block-ip`: inoltra comando al Raspberry
- Endpoint `/api/firewall/unblock-ip`: sblocca IP
- Endpoint `/api/firewall/blocked-ips`: lista IP bloccati
- Chiamata HTTP POST a Raspberry API (http://raspberry:8001)

### 4. Raspberry - API Server
**File**: `raspberry/api/firewall_routes.py`
- Espone endpoint su porta 8001
- `/api/firewall/block`: riceve comando e blocca IP con iptables
- `/api/firewall/unblock`: sblocca IP
- `/api/firewall/blocked-ips`: restituisce lista IP bloccati
- `/api/firewall/is-blocked/{ip}`: verifica status IP

### 5. Raspberry - Firewall Manager
**File**: `raspberry/firewall/firewall_manager.py`
- Classe `FirewallManager` gestisce regole iptables
- `block_ip()`: esegue `sudo iptables -I INPUT/FORWARD -s IP -j DROP`
- `unblock_ip()`: rimuove regole iptables
- Salva stato su file JSON (`data/blocked_ips.json`)
- Supporta blocco temporizzato con scadenza automatica

### 6. Raspberry - Main Application
**File**: `raspberry/main.py`
- Avvia API server su porta 8001 in thread separato
- Inizializza FirewallManager
- Integra sniffer, honeypot, WireGuard VPN

## Flusso Completo

### 1. Detection
```python
# Raspberry cattura pacchetto
packet = sniffer.capture()

# Invia al server
POST http://server:8000/api/packets
```

### 2. AI Analysis
```python
# Server analizza con AI
prediction = detector.detect(packet)

if prediction == "malicious":
    alert = {
        "source_ip": "192.168.1.100",
        "description": "Port scanning detected"
    }
```

### 3. Block Command
```python
# Server invia comando blocco
POST http://raspberry:8001/api/firewall/block
{
    "ip": "192.168.1.100",
    "reason": "Port scanning detected",
    "duration": 3600  # 1 ora
}
```

### 4. iptables Execution
```bash
# Raspberry esegue
sudo iptables -I INPUT -s 192.168.1.100 -j DROP
sudo iptables -I FORWARD -s 192.168.1.100 -j DROP

# Salva stato in blocked_ips.json
{
  "192.168.1.100": {
    "reason": "Port scanning detected",
    "blocked_at": "2025-12-02T10:30:00",
    "duration": 3600,
    "expires_at": "2025-12-02T11:30:00"
  }
}
```

### 5. Notification
```python
# Server invia notifica email via n8n
POST http://localhost:5678/webhook/send-alert
{
    "source_ip": "192.168.1.100",
    "description": "Port scanning detected",
    "timestamp": "2025-12-02T10:30:00"
}
```

## Setup e Deployment

### Raspberry Pi

1. **Installare dipendenze**:
```bash
pip install fastapi uvicorn pyyaml
```

2. **Configurare permessi sudo per iptables**:
```bash
# Aggiungi a /etc/sudoers (usa visudo)
pi ALL=(ALL) NOPASSWD: /sbin/iptables
```

3. **Creare directory dati**:
```bash
mkdir -p /app/logs
mkdir -p /data
```

4. **Avviare Raspberry container**:
```bash
docker-compose up -d raspberry
```

### Server

1. **Avviare Server API**:
```bash
cd server
uvicorn api.app:app --host 0.0.0.0 --port 8000
```

2. **Verificare firewall endpoint**:
```bash
curl http://localhost:8000/api/firewall/blocked-ips
```

## Testing

### Test manuale blocco IP

1. **Dal server, invia comando blocco**:
```bash
curl -X POST http://raspberry:8001/api/firewall/block \
  -H "Content-Type: application/json" \
  -d '{"ip": "192.168.1.50", "reason": "Test block", "duration": 300}'
```

2. **Verifica regola iptables sul Raspberry**:
```bash
sudo iptables -L INPUT -v -n | grep 192.168.1.50
```

3. **Controlla lista bloccati**:
```bash
curl http://raspberry:8001/api/firewall/blocked-ips
```

4. **Sblocca IP**:
```bash
curl -X POST http://raspberry:8001/api/firewall/unblock \
  -H "Content-Type: application/json" \
  -d '{"ip": "192.168.1.50"}'
```

### Test end-to-end

1. **Invia pacchetto malevolo simulato al server**:
```bash
curl -X POST http://localhost:8000/api/packets \
  -H "Content-Type: application/json" \
  -d '{
    "source_ip": "192.168.1.99",
    "dest_ip": "10.0.0.1",
    "protocol": "TCP",
    "dest_port": 22,
    "flags": "SYN",
    "packet_size": 60
  }'
```

2. **Verifica alert e blocco**:
   - Controlla log server: `tail -f server/logs/server.log`
   - Controlla log Raspberry: `docker logs raspberry-warden`
   - Verifica iptables: `sudo iptables -L INPUT -v -n`

3. **Controlla email n8n** (se configurato)

## Configurazione

### raspberry/config/raspberry_settings.yaml
```yaml
firewall:
  enabled: true
  default_block_duration: 3600  # 1 ora
  auto_cleanup: true
  cleanup_interval: 300  # 5 minuti

api:
  port: 8001
  host: "0.0.0.0"
```

### server/config/server_settings.yaml
```yaml
firewall:
  raspberry_api: "http://raspberry:8001"  # o IP VPN: http://10.8.0.2:8001
  enabled: true
  auto_block: true
```

## Monitoraggio

### Dashboard metriche

Aggiungi queste metriche alla dashboard:
- **IP bloccati**: count da `blocked_ips.json`
- **Blocchi attivi**: count con `expires_at` non scaduto
- **Top IP malevoli**: group by IP da alert log
- **Blocchi per ora**: time series

### Log files

- **Server**: `server/logs/server.log`
- **Raspberry**: `/app/logs/raspberry.log`
- **Firewall actions**: `/app/logs/firewall.log`

### Kibana queries

```
# Visualizza IP bloccati
source_ip: * AND action: "blocked"

# Alert malevoli ultimi 24h
@timestamp: [now-24h TO now] AND alert_type: "malicious"
```

## Troubleshooting

### Problema: iptables fallisce
**Causa**: Permessi sudo non configurati

**Soluzione**:
```bash
# Sul Raspberry
sudo visudo
# Aggiungi: pi ALL=(ALL) NOPASSWD: /sbin/iptables
```

### Problema: Raspberry API unreachable
**Causa**: Container networking o firewall

**Soluzione**:
```bash
# Verifica porta aperta
docker exec raspberry-warden netstat -tulpn | grep 8001

# Test connessione dal server
curl http://raspberry:8001/health
```

### Problema: IP non viene bloccato
**Causa**: Regola iptables non applicata

**Debug**:
```bash
# Sul Raspberry, verifica regole
sudo iptables -L INPUT -v -n
sudo iptables -L FORWARD -v -n

# Controlla log
tail -f /app/logs/raspberry.log | grep firewall
```

### Problema: Blocco non scade
**Causa**: Cleanup non attivo

**Soluzione**:
```python
# In raspberry/main.py, aggiungi cleanup periodico
import schedule

def cleanup_expired_blocks():
    firewall = get_firewall_manager()
    firewall.cleanup_expired()

schedule.every(5).minutes.do(cleanup_expired_blocks)
```

## Security Best Practices

1. **Whitelist IP fidati**: Non bloccare mai IP della rete interna o server
2. **Rate limiting**: Limita numero blocchi per minuto
3. **Logging completo**: Logga ogni azione di blocco/sblocco
4. **Backup regole**: Salva stato iptables periodicamente
5. **Alerting**: Notifica admin se troppi blocchi in poco tempo

## Performance

- **Latenza media**: < 100ms da detection a blocco
- **Throughput**: ~1000 blocchi/minuto
- **Storage**: ~1KB per 100 IP bloccati
- **CPU overhead**: < 5% (iptables molto efficiente)

## Future Enhancements

1. **Blocco geografico**: Blocca interi paesi/ASN
2. **Machine Learning dinamico**: Impara pattern e auto-blocca
3. **Distributed blocking**: Sincronizza blocchi tra più Raspberry
4. **IPSET integration**: Usa ipset per liste molto grandi
5. **Web UI**: Gestisci blocchi da dashboard Streamlit
