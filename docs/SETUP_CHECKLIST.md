# Warden - Setup Checklist Completo

## Riepilogo Architettura

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   RASPBERRY     │         │      SERVER      │         │    DASHBOARD    │
│                 │◄───VPN──┤                  │◄────────┤                 │
│ • Sniffer       │         │ • API (FastAPI)  │         │ • Streamlit     │
│ • Honeypot      │─Packets→│ • AI (Random F.) │         │ • Charts        │
│ • Proxy→T-Pot   │         │ • T-Pot (Docker) │         │ • Alerts        │
│ • Firewall API  │◄─Block──│ • n8n (Email)    │         │ • User Login    │
│ • iptables      │         │ • Database       │         │                 │
└─────────────────┘         └──────────────────┘         └─────────────────┘
     10.8.0.2                     10.8.0.1
```

## ✅ Cosa è già pronto

### 1. Raspberry Pi
- ✅ Packet sniffer con Scapy
- ✅ Honeypot normale (`honeypot.py`)
- ✅ Proxy honeypot (`proxy_honeypot.py`) per forward a T-Pot
- ✅ Firewall Manager con iptables
- ✅ API server porta 8001 per ricevere comandi blocco
- ✅ WireGuard client setup script
- ✅ Dockerfile con iptables e sudo

### 2. Server
- ✅ API FastAPI porta 8000
- ✅ AI anomaly detector (Random Forest)
- ✅ Firewall API (`/api/firewall/block-ip`)
- ✅ Routes per ricevere pacchetti e honeypot events
- ✅ Integrazione n8n webhook
- ✅ T-Pot Lite docker-compose (Cowrie, Dionaea, Honeytrap, ELK)
- ✅ WireGuard server setup script

### 3. Dashboard
- ✅ Streamlit app
- ✅ Login page
- ✅ Home page con statistiche
- ✅ Alert page
- ✅ Charts (traffic, protocols, top IPs)
- ✅ Profile e settings page

### 4. Shared
- ✅ Models comuni (Packet, Alert)
- ✅ Utils (timestamp, logging)

## ❌ Cosa manca da fare

### Task 1: Setup WireGuard VPN ⚠️ (Opzionale ma raccomandato)

**Perché**: Tunnel sicuro per comunicazione Raspberry ↔ Server

**Raspberry (client)**:
```bash
# Sul Raspberry Pi fisico
cd raspberry/wireguard
chmod +x setup_wireguard_client.sh
sudo ./setup_wireguard_client.sh

# Inserisci quando richiesto:
# - Server public key (dal server)
# - Server endpoint (IP pubblico server:51820)
```

**Server (VPN server)**:
```bash
# Sul server Linux
cd server/wireguard
chmod +x setup_wireguard_server.sh
sudo ./setup_wireguard_server.sh

# Condividi la public key generata con il Raspberry
```

**Test connessione**:
```bash
# Dal Raspberry
ping 10.8.0.1

# Dal Server
ping 10.8.0.2
```

**Documentazione**: `docs/WIREGUARD_SETUP.md`

---

### Task 2: Avviare T-Pot Lite Dockerizzato ⚠️ (IMPORTANTE)

**Cosa**: Honeypot collection che riceverà attacchi forwarded dal Raspberry

**Come**:
```powershell
# 1. Assicurati Docker Desktop sia avviato

# 2. Avvia T-Pot lite
cd server\tpot
docker-compose -f docker-compose-lite.yml up -d

# 3. Verifica containers
docker ps

# Dovresti vedere:
# - tpot-cowrie (SSH honeypot)
# - tpot-dionaea (FTP/SMB/MySQL)
# - tpot-honeytrap (HTTP)
# - tpot-elasticsearch
# - tpot-kibana
# - tpot-logstash

# 4. Accedi a Kibana dashboard
# Apri browser: http://localhost:5601
```

**Porte esposte**:
- 2222: Cowrie SSH
- 21: Dionaea FTP
- 445: Dionaea SMB
- 3306: Dionaea MySQL
- 8080: Honeytrap HTTP
- 5601: Kibana dashboard
- 9200: Elasticsearch API

**Storage**: I log saranno salvati nei Docker volumes

---

### Task 3: Configurare n8n per notifiche email ⚠️ (IMPORTANTE)

**Cosa**: Workflow automation per inviare email quando AI rileva traffico malevolo

**Setup**:
```powershell
# 1. Avvia n8n container
docker run -d --name n8n `
  -p 5678:5678 `
  -v n8n_data:/home/node/.n8n `
  --restart unless-stopped `
  n8nio/n8n

# 2. Accedi a n8n
# Browser: http://localhost:5678

# 3. Crea account e login

# 4. Importa workflow da server/n8n/workflows/send_alert_email.json
# File > Import from File > Seleziona send_alert_email.json

# 5. Configura SMTP Email node:
#    - SMTP Host: smtp.gmail.com (o tuo provider)
#    - SMTP Port: 587
#    - Username: tua-email@gmail.com
#    - Password: app password (per Gmail usa App Password, non password normale)
#    - From Email: tua-email@gmail.com
#    - To Email: destinatario@email.com

# 6. Attiva workflow (toggle in alto a destra)
```

**Test webhook**:
```powershell
# Invia test alert
curl -X POST http://localhost:5678/webhook/send-alert `
  -H "Content-Type: application/json" `
  -d '{
    "source_ip": "192.168.1.100",
    "description": "Test alert - Port scanning detected",
    "timestamp": "2025-12-02T15:30:00",
    "severity": "high"
  }'

# Controlla se ricevi email
```

**Gmail App Password**:
1. Vai su https://myaccount.google.com/security
2. Attiva 2-Step Verification
3. Vai su App Passwords
4. Genera password per "Mail"
5. Usa quella password in n8n

---

### Task 4: Deploy e avvio servizi

#### Raspberry Pi (su hardware fisico)

```bash
# 1. Configura permessi sudo per iptables
sudo visudo
# Aggiungi: pi ALL=(ALL) NOPASSWD: /sbin/iptables

# 2. Installa dipendenze
cd ~/Warden/raspberry
pip install -r requirements.txt

# 3. Configura settings
nano config/raspberry_settings.yaml
# Modifica:
#   server.api_url: "http://10.8.0.1:8000"  (se WireGuard) o IP server

# 4. Avvia Raspberry agent
python main.py

# Oppure con Docker (se preferisci):
cd ~/Warden
docker-compose up -d raspberry
```

#### Server (Linux/Windows Docker)

```powershell
# 1. Avvia Server API
cd server
uvicorn api.app:app --host 0.0.0.0 --port 8000

# Oppure in background:
Start-Process python -ArgumentList "-m", "uvicorn", "server.api.app:app", "--host", "0.0.0.0", "--port", "8000" -NoNewWindow

# 2. Verifica API
curl http://localhost:8000/health

# 3. Train AI model (se non già fatto)
cd server/ai
python train_model.py

# 4. Avvia T-Pot (già fatto in Task 2)
cd server/tpot
docker-compose -f docker-compose-lite.yml up -d

# 5. Avvia n8n (già fatto in Task 3)
docker start n8n
```

#### Dashboard (Windows/Linux)

```powershell
# 1. Installa dipendenze
cd dashboard
pip install -r ../requirements.txt

# 2. Avvia Streamlit
streamlit run app.py

# 3. Accedi
# Browser: http://localhost:8501
# Login: admin / admin123 (cambia dopo primo accesso!)
```

---

### Task 5: Testing end-to-end 🧪

#### Test 1: Packet capture e AI detection

```powershell
# Sul Raspberry, genera traffico di test
# (da un altro computer nella stessa rete)

# Port scan simulation
nmap -sS 192.168.1.X  # IP del Raspberry

# Verifica nei log server
# Dovresti vedere:
# - Packet ricevuto
# - AI analysis
# - Alert generato (se rilevato come malevolo)
# - Email inviata via n8n
# - IP bloccato sul Raspberry
```

#### Test 2: Honeypot forwarding a T-Pot

```bash
# Da un computer esterno, connettiti all'honeypot Raspberry
ssh -p 2222 root@192.168.1.X  # IP Raspberry

# Cosa dovrebbe succedere:
# 1. proxy_honeypot cattura connessione
# 2. Forward a T-Pot via VPN (10.8.0.1:2222)
# 3. Cowrie (T-Pot) risponde con fake SSH
# 4. Interazione loggata su Kibana

# Verifica logs:
# Raspberry: cat /app/logs/honeypot_proxy_log.csv
# T-Pot: http://localhost:5601 > Discover > cowrie-*
```

#### Test 3: Blocco IP con iptables

```powershell
# Dal server, invia comando blocco manuale
curl -X POST http://10.8.0.2:8001/api/firewall/block `
  -H "Content-Type: application/json" `
  -d '{"ip": "192.168.1.50", "reason": "Manual test block", "duration": 300}'

# Sul Raspberry, verifica iptables
docker exec raspberry-warden iptables -L INPUT -v -n | grep 192.168.1.50

# Dovrebbe mostrare:
# DROP       all  --  192.168.1.50         0.0.0.0/0

# Prova a pingare dal 192.168.1.50 → Raspberry
# Ping dovrebbe fallire (blocked)

# Dopo 5 minuti (300 sec) il blocco scade automaticamente
```

#### Test 4: Email notification

```powershell
# Invia pacchetto malevolo simulato
curl -X POST http://localhost:8000/api/packets `
  -H "Content-Type: application/json" `
  -d '{
    "source_ip": "192.168.1.99",
    "dest_ip": "10.0.0.1",
    "protocol": "TCP",
    "dest_port": 22,
    "flags": "SYN",
    "packet_size": 60,
    "payload": "malicious_payload_here"
  }'

# Verifica:
# 1. Log server: "Malicious traffic detected"
# 2. Webhook call a n8n: "Alert inviato a n8n"
# 3. Email ricevuta con dettagli alert
```

---

## 📊 Monitoring e Troubleshooting

### Log Files

**Raspberry**:
```bash
tail -f /app/logs/raspberry.log
tail -f /app/logs/honeypot_proxy_log.csv
cat /data/blocked_ips.json
```

**Server**:
```bash
tail -f server/logs/server.log
tail -f server/database/traffic_log.csv
tail -f server/database/alert_log.json
```

**Dashboard**:
```bash
# Streamlit mostra logs real-time nella UI
```

### Kibana Queries

Accedi a http://localhost:5601

**Setup index patterns**:
1. Management > Stack Management > Index Patterns
2. Create `cowrie-*` pattern
3. Create `dionaea-*` pattern
4. Timestamp field: `@timestamp`

**Query examples**:
```
# Tutti gli eventi SSH honeypot
index: cowrie-* AND eventid: cowrie.session.connect

# Login attempts falliti
index: cowrie-* AND eventid: cowrie.login.failed

# FTP connections
index: dionaea-* AND connection.protocol: ftp

# Ultimi 1000 eventi
@timestamp: [now-1h TO now]
```

### Health Checks

```powershell
# Server API
curl http://localhost:8000/health

# Raspberry API  
curl http://10.8.0.2:8001/api/firewall/blocked-ips

# Elasticsearch
curl http://localhost:9200/_cluster/health

# Kibana
curl http://localhost:5601/api/status

# n8n
curl http://localhost:5678/healthz
```

---

## 🚨 Problemi comuni

### Docker Desktop non avviato
**Errore**: "open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified"

**Soluzione**: Avvia Docker Desktop da Start Menu

### WireGuard non connette
**Errore**: ping 10.8.0.1 fallisce

**Debug**:
```bash
# Sul Raspberry
sudo wg show wg0

# Sul Server
sudo wg show wg0

# Verifica:
# - Interface up?
# - Handshake recente?
# - Endpoint corretto?
```

### Firewall blocco non funziona
**Errore**: IP non viene bloccato

**Debug**:
```bash
# Verifica permessi sudo
sudo iptables -L INPUT -v -n

# Controlla log
docker logs raspberry-warden | grep firewall

# Test manuale
docker exec raspberry-warden sudo iptables -I INPUT -s 192.168.1.50 -j DROP
```

### n8n non invia email
**Errore**: "Authentication failed"

**Soluzione Gmail**:
1. Usa App Password, non password normale
2. Abilita 2-Step Verification
3. Verifica SMTP settings: smtp.gmail.com:587, STARTTLS

### Kibana non mostra dati
**Errore**: No results found

**Soluzione**:
1. Verifica Logstash sta processando log
2. Controlla volumes: `docker volume ls`
3. Verifica Elasticsearch: `curl localhost:9200/_cat/indices`
4. Ricrea index patterns in Kibana

---

## 🎯 Quick Start (Ordine consigliato)

1. **Avvia Docker Desktop**
2. **Avvia T-Pot**: `cd server\tpot; docker-compose -f docker-compose-lite.yml up -d`
3. **Avvia n8n**: `docker run -d -p 5678:5678 --name n8n n8nio/n8n`
4. **Configura n8n**: Browser http://localhost:5678, importa workflow, configura SMTP
5. **Avvia Server API**: `cd server; uvicorn api.app:app --host 0.0.0.0 --port 8000`
6. **Avvia Dashboard**: `cd dashboard; streamlit run app.py`
7. **Setup Raspberry** (su hardware): `python raspberry/main.py`
8. **Setup WireGuard** (opzionale): Segui scripts in `raspberry/wireguard` e `server/wireguard`
9. **Test**: Esegui test dal Task 5
10. **Monitor**: Apri Kibana http://localhost:5601

---

## 📚 Documentazione

- `docs/WIREGUARD_SETUP.md` - Setup VPN completo
- `docs/PACKET_BLOCKING_SETUP.md` - Sistema blocco IP con iptables
- `server/n8n/workflows/send_alert_email.json` - Workflow n8n
- `server/tpot/docker-compose-lite.yml` - T-Pot configuration
- `README.md` - Panoramica progetto

---

## 🔐 Security Notes

1. **Cambia credenziali default dashboard**: admin/admin123
2. **Usa HTTPS in produzione** (non HTTP)
3. **Firewall server**: Apri solo porte necessarie (8000, 5601, 51820)
4. **WireGuard keys**: NON committare su Git (aggiungi a .gitignore)
5. **n8n password**: Usa password forte
6. **Raspberry sudo**: Limita iptables solo, non accesso root completo

---

## ✨ Sistema Completo

Quando tutto è avviato, hai:

1. **Raspberry** che monitora la rete e cattura attacchi
2. **AI** che analizza in real-time e blocca IP malevoli
3. **T-Pot** che riceve attacchi forwarded e li logga
4. **Kibana** dove visualizzi tutti gli eventi honeypot
5. **n8n** che invia email per ogni alert
6. **Dashboard** Streamlit per gestire tutto da UI
7. **WireGuard VPN** per comunicazione sicura Raspberry-Server

**Flusso completo**:
```
Attacker → Raspberry (scan) → Server AI → Blocco iptables → Email alert
Attacker → Raspberry (honeypot) → Forward via VPN → T-Pot → Kibana log
```

🎉 **Il tuo sistema di network security monitoring è completo!**
