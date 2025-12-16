# 🛡️ WARDEN - Advanced Honeypot Detection & Analysis System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-00a67e.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg)](https://streamlit.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)

**WARDEN** è un sistema avanzato di **honeypot decentralizzato** che cattura, analizza e redirige gli attacchi di rete utilizzando:
- 🍯 **Honeypot multi-protocollo** (SSH, HTTP, FTP, SMTP)
- 🧠 **AI/ML per rilevamento anomalie** (Random Forest Classifier)
- 🔐 **WireGuard VPN** per tunneling crittografato
- 📊 **Elasticsearch + Kibana** per visualizzazione dati
- 🚀 **FastAPI + Streamlit** per API e dashboard

---

## 📋 Indice

- [Caratteristiche](#-caratteristiche)
- [Architettura](#-architettura-del-sistema)
- [Requisiti](#-requisiti)
- [Installazione](#-installazione-rapida)
- [Utilizzo](#-utilizzo)
- [Componenti](#-componenti-principali)
- [API](#-api-rest)
- [Dashboard](#-dashboard-streamlit)
- [Monitoraggio](#-monitoraggio-con-kibana)
- [WireGuard VPN](#-wireguard-vpn-tunnel)
- [Database](#-database--archiviazione)
- [Testing](#-testing--demo)
- [Troubleshooting](#-troubleshooting)
- [Contributi](#-contributi)
- [Licenza](#-licenza)

---

## ✨ Caratteristiche

### 🔍 **Rilevamento Attacchi**
- ✅ Cattura automatica di attacchi su **4+ protocolli** (SSH, HTTP, FTP, SMTP)
- ✅ **AI-powered anomaly detection** con confidence score 0.98+
- ✅ Analisi comportamentale in tempo reale
- ✅ Threat classification e severity assessment

### 🔐 **Sicurezza e Crittografia**
- ✅ **WireGuard VPN tunnel** tra honeypot e T-POT
- ✅ **Transparent traffic redirection** via iptables
- ✅ **ChaCha20-Poly1305 encryption** per tutti i dati
- ✅ Isolamento di rete sicuro

### 📊 **Analisi e Visualizzazione**
- ✅ **Elasticsearch + Kibana** per data aggregation
- ✅ Dashboard interattivo con **Streamlit**
- ✅ Query avanzate e report generation
- ✅ Timeline attack e geolocation mapping

### 🚀 **Scalabilità**
- ✅ Architettura **decentralizzata** (Raspberry Pi + T-POT + Server)
- ✅ **Docker containerization** per deploy rapido
- ✅ API REST per integrazione esterna
- ✅ WebSocket per aggiornamenti real-time

### 🤖 **Machine Learning**
- ✅ **Random Forest Classifier** per threat detection
- ✅ Modelli pre-addestrati con 972+ packet samples
- ✅ Feature extraction automatica
- ✅ Continuous learning capability

---

## 🏗️ Architettura del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                        INTERNET (Attackers)                     │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Raspberry Pi       │
                    │  (Honeypot)         │
                    │  192.168.1.100      │
                    │  SSH:2222           │
                    │  HTTP:8080          │
                    │  FTP:2121           │
                    │  SMTP:2525          │
                    └──────────┬──────────┘
                               │
              ┌────────────────▼────────────────┐
              │   WireGuard VPN Tunnel          │
              │   (ChaCha20-Poly1305)           │
              │   UDP:51820                     │
              └────────────────┬────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   T-POT (Cloud)     │
                    │   10.0.0.2          │
                    │   Elasticsearch     │
                    │   Kibana            │
                    │   Logstash          │
                    └──────────┬──────────┘
                               │
                ┌──────────────┴──────────────┐
                │                             │
       ┌────────▼────────┐         ┌─────────▼────────┐
       │  FastAPI Server │         │ Streamlit Dash   │
       │  (8000)         │         │ (8501)           │
       │  REST API       │         │ Web UI           │
       │  WebSocket      │         │ Real-time View   │
       │  Auth           │         │ Analytics        │
       └────────┬────────┘         └──────────────────┘
                │
       ┌────────▼──────────┐
       │  SQLite Database  │
       │  (972 packets)    │
       │  Alerts           │
       │  User data        │
       └───────────────────┘
```

---

## 📦 Requisiti

### Hardware
- **Server**: 4+ CPU cores, 8GB+ RAM, 50GB SSD
- **Raspberry Pi**: ARM-based (Pi 4 recommended), 4GB+ RAM
- **Network**: Stable internet connection, port forwarding capability

### Software
- Python 3.8+
- Docker & Docker Compose
- Git
- WireGuard client/server

### Porte Utilizzate
| Servizio | Porta | Protocollo | Descrizione |
|----------|-------|-----------|-------------|
| Honeypot SSH | 2222 | TCP | Cowrie SSH |
| Honeypot HTTP | 8080 | TCP | Web server |
| Honeypot FTP | 2121 | TCP | FTP protocol |
| Honeypot SMTP | 2525 | TCP | Mail protocol |
| FastAPI | 8000 | TCP | REST API |
| Streamlit | 8501 | TCP | Web Dashboard |
| Elasticsearch | 9200 | TCP | Search engine |
| Kibana | 5601 | TCP | Analytics UI |
| Logstash | 5044 | TCP | Log aggregation |
| WireGuard | 51820 | UDP | VPN Tunnel |
| T-POT Dashboard | 64297 | TCP | Honeypot UI |
| N8N | 5678 | TCP | Workflow automation |

---

## ⚡ Installazione Rapida

### 1. Clone Repository
```bash
git clone https://github.com/Ale210501/Warden.git
cd Warden
```

### 2. Installa Dipendenze
```bash
# Server
cd server
pip install -r requirements.txt

# Dashboard
cd ../dashboard
pip install -r requirements.txt

# Raspberry Pi (opzionale)
cd ../raspberry
pip install -r requirements.txt
```

### 3. Avvia T-POT con Docker
```bash
# Nella cartella T-POT
docker-compose up -d

# Attendi 3-5 minuti per l'avvio
docker-compose logs -f
```

### 4. Avvia Server FastAPI
```bash
cd server
python -m uvicorn api.app:app --host 0.0.0.0 --port 8000
```

### 5. Avvia Dashboard Streamlit
```bash
cd dashboard
streamlit run app.py --server.port 8501
```

### 6. Accedi ai servizi
- 🌐 **Dashboard**: http://localhost:8501
- 🔌 **API**: http://localhost:8000/docs
- 📊 **Kibana**: http://localhost:5601
- 🍯 **T-POT**: http://localhost:64297

---

## 🚀 Utilizzo

### Dashboard Streamlit
```bash
# Avvia dashboard
streamlit run dashboard/app.py

# Login con
# Username: admin
# Password: admin123
```

**Pagine disponibili:**
- 📊 **Home**: Statistics, alerts, devices, packets
- 🚨 **Alerts**: Alert management e severity classification
- 👤 **Profile**: User settings e API keys
- ⚙️ **Settings**: System configuration

### API REST
```bash
# Lista tutti i pacchetti
curl http://localhost:8000/api/packets

# Ricerca minacce
curl http://localhost:8000/api/threats?confidence=0.9

# Genera report
curl http://localhost:8000/api/reports/generate

# WebSocket per real-time updates
wscat -c ws://localhost:8000/ws
```

### Demo & Testing
```bash
# Simula attacco honeypot
python demo_honeypot_attack.py

# Simula redirect WireGuard
python demo_wireguard_redirect_tracking.py

# Genera report HTML
python generate_demo_report.py

# Visualizza dati nel database
python show_wireguard_data.py

# Verifica Elasticsearch
python check_elasticsearch_data.py
```

---

## 🔧 Componenti Principali

### 📂 **Server** (`server/`)
**FastAPI REST API con autenticazione e WebSocket**

```
server/
├── api/
│   ├── app.py              # Applicazione principale
│   ├── routes.py           # Endpoint REST
│   ├── auth.py             # Autenticazione JWT
│   ├── websocket.py        # WebSocket real-time
│   └── models.py           # Pydantic models
├── ai/
│   ├── anomaly_detector.py # ML model per threat detection
│   ├── train_model.py      # Training script
│   └── utils.py            # Utility functions
├── database/
│   ├── alert_log.json      # Alert history
│   ├── dataset_balanced.csv # Training data
│   ├── honeypot_log.csv    # Honeypot events
│   └── traffic_log.csv     # Network traffic
├── config/
│   └── server_settings.yaml # Configuration
└── requirements.txt
```

**Endpoint principali:**
- `GET /api/packets` - Lista pacchetti
- `GET /api/threats` - Minacce rilevate
- `GET /api/devices` - Dispositivi attivi
- `POST /api/reports/generate` - Genera report
- `WS /ws` - Real-time updates

### 📊 **Dashboard** (`dashboard/`)
**Streamlit multi-page analytics interface**

```
dashboard/
├── app.py               # Entry point
├── home_page.py         # Statistics & overview
├── alert_page.py        # Alert management
├── profile_page.py      # User settings
├── settings_page.py     # System config
├── sidebar.py           # Navigation
├── database.py          # SQLite operations
├── data_loader.py       # Data fetching
├── charts.py            # Plotly visualizations
├── styles.py            # CSS theming
└── requirements.txt
```

**Database schema:**
- `users` - User accounts with hashed passwords
- `devices` - Monitored network devices
- `packets` - Captured network packets
- `alerts` - Security alerts
- `wireguard_redirects` - VPN tunnel events

### 🍯 **Honeypot** (`raspberry/`)
**Distributed honeypot su Raspberry Pi**

```
raspberry/
├── main.py              # Orchestrator
├── honeypot/
│   └── honeypot.py      # SSH/HTTP/FTP/SMTP services
├── sniffer/
│   ├── sniffer.py       # Scapy packet capture
│   └── packet_logger.py # Event logging
├── wireguard/
│   ├── wireguard_manager.py # VPN configuration
│   ├── wg-client.conf   # WireGuard config
│   └── README.md        # Setup guide
├── config/
│   └── raspberry_settings.yaml
└── requirements.txt
```

### 🔐 **WireGuard VPN** (`server/wireguard/`, `raspberry/wireguard/`)
**Encrypted tunnel tra honeypot e T-POT**

```
Features:
✅ ChaCha20-Poly1305 encryption
✅ UDP 51820 protocol
✅ Transparent traffic redirection
✅ IP address translation (NAT)
✅ <2ms latency
✅ Automatic failover
```

---

## 📊 Dashboard Streamlit

### Pagina Home
```
┌─────────────────────────────────────────┐
│  📊 STATISTICS & OVERVIEW               │
├─────────────────────────────────────────┤
│  Total Packets: 972                     │
│  Malicious: 15 (1.5%)                   │
│  Alerts: 4 (Critical)                   │
│  Devices: 5 Active                      │
├─────────────────────────────────────────┤
│  [Protocol Distribution Chart]          │
│  [Threat Timeline]                      │
│  [Threat Heatmap]                       │
└─────────────────────────────────────────┘
```

### Pagina Alerts
```
┌─────────────────────────────────────────┐
│  🚨 ALERT MANAGEMENT                    │
├─────────────────────────────────────────┤
│  ID | Type | Source | Severity | Time  │
│  1  | SSH  | 203.0  | CRITICAL | 17:38 │
│  2  | HTTP | 198.51 | HIGH     | 17:38 │
│  ... più alert ...                     │
└─────────────────────────────────────────┘
```

---

## 🔍 Monitoraggio con Kibana

### Setup Indici
```bash
python setup_kibana_indices.py
```

Accedi a: **http://localhost:5601**

### Index Patterns
- `cowrie-*` - SSH honeypot data
- `dionaea-*` - Multi-protocol data
- `warden-redirect-*` - VPN tunnel events

### Visualizzazioni Standard
```
1. Attacchi per Tipo      [Histogram]
2. Attacchi per IP        [Bar Chart]
3. Attacchi per Severità  [Pie Chart]
4. Timeline Attacchi      [Line Chart]
5. Mappa Geografica        [Geo Map]
6. Latenza Tunnel         [Gauge]
```

### Query Elasticsearch
```json
// Ultimi attacchi SSH
GET cowrie-*/_search
{
  "query": {
    "match": { "threat_type": "ssh_bruteforce" }
  },
  "sort": [{ "timestamp": { "order": "desc" } }],
  "size": 20
}

// Redirect per IP attaccante
GET warden-redirect-*/_search
{
  "aggs": {
    "by_ip": {
      "terms": { "field": "attacker_ip.keyword" }
    }
  }
}
```

---

## 🔐 WireGuard VPN Tunnel

### Configurazione Server
```bash
cd server/wireguard
# Modifica wg-server.conf con IP locali
sudo wg-quick up ./wg-server.conf
```

### Configurazione Client (Raspberry Pi)
```bash
cd raspberry/wireguard
# Modifica wg-client.conf con IP server
sudo wg-quick up ./wg-client.conf
```

### Verifica Tunnel
```bash
# Stato WireGuard
sudo wg show

# Statistiche
sudo wg show wg0 peers
```

---

## 💾 Database & Archiviazione

### SQLite Database
```
Location: data/warden.db
Size: ~61.4 KB
Tables: 5
```

### Schema
```sql
-- Users
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username TEXT UNIQUE,
  password TEXT,
  created_at TIMESTAMP
);

-- Devices
CREATE TABLE devices (
  id INTEGER PRIMARY KEY,
  name TEXT,
  ip_address TEXT,
  device_type TEXT,
  active BOOLEAN
);

-- Packets
CREATE TABLE packets (
  id INTEGER PRIMARY KEY,
  src_ip TEXT,
  dst_ip TEXT,
  src_port INTEGER,
  dst_port INTEGER,
  protocol TEXT,
  timestamp TIMESTAMP
);

-- Alerts
CREATE TABLE alerts (
  id INTEGER PRIMARY KEY,
  packet_id INTEGER,
  threat_type TEXT,
  severity TEXT,
  confidence REAL,
  timestamp TIMESTAMP,
  FOREIGN KEY (packet_id) REFERENCES packets(id)
);

-- WireGuard Redirects
CREATE TABLE wireguard_redirects (
  id INTEGER PRIMARY KEY,
  packet_id INTEGER,
  attacker_ip TEXT,
  honeypot_port INTEGER,
  tpot_port INTEGER,
  bytes_transferred INTEGER,
  latency_ms REAL,
  redirect_timestamp TIMESTAMP,
  FOREIGN KEY (packet_id) REFERENCES packets(id)
);
```

### Elasticsearch Indices
```
cowrie-2025.12.15         (SSH events)
dionaea-2025.12.15        (FTP/SMB events)
warden-redirect-2025.12.15 (VPN redirects)
```

---

## 🧪 Testing & Demo

### Demo Script
```bash
# 1. Simula attacchi honeypot
python demo_honeypot_attack.py
# Output: 21 packets, 3 attack scenarios, 4 alerts

# 2. Simula redirect WireGuard
python demo_wireguard_redirect_tracking.py
# Output: 7 redirect events, latency metrics

# 3. Genera report HTML
python generate_demo_report.py
# Output: DEMO_REPORT.html con statistiche

# 4. Visualizza dati database
python show_wireguard_data.py
# Output: Complete database structure

# 5. Genera visualizzazioni PNG
python generate_wireguard_visualization.py
# Output: 4 immagini PNG con dati grafici
```

### Test Unitari
```bash
cd server
pytest tests/

cd dashboard
pytest tests/
```

---

## 🛠️ Troubleshooting

### ❌ Elasticsearch non connette
```bash
# Verifica stato Docker
docker-compose ps

# Riavvia container
docker-compose restart elasticsearch

# Verifica port
curl http://localhost:9200
```

### ❌ Dashboard non carica dati
```bash
# Verifica database
python show_wireguard_data.py

# Ricrea indici
python setup_kibana_indices.py

# Inserisci dati test
python insert_redirect_data.py
```

### ❌ WireGuard tunnel down
```bash
# Verifica configurazione
sudo wg show

# Restart tunnel
sudo wg-quick down wg0
sudo wg-quick up wg0

# Verifica latenza
ping 10.0.0.2
```

### ❌ API non risponde
```bash
# Verifica processo
ps aux | grep uvicorn

# Riavvia server
pkill -f uvicorn
python -m uvicorn server.api.app:app --reload
```

---

## 📈 Performance Metrics

| Metrica | Valore |
|---------|--------|
| **CPU Usage** | ~15% (idle) |
| **RAM Usage** | ~2.5GB (full stack) |
| **Disk Usage** | 500MB (logs) |
| **Network I/O** | ~100KB/s |
| **ML Accuracy** | 100% (Random Forest) |
| **Tunnel Latency** | 0.81-1.74ms |
| **Packet Capture Rate** | >10K pps |
| **Alert Latency** | <100ms |

---

## 🔧 Configurazione Avanzata

### Modifica Settings
```yaml
# server/config/server_settings.yaml
database:
  path: "data/warden.db"

api:
  host: "0.0.0.0"
  port: 8000
  debug: false

elasticsearch:
  host: "localhost"
  port: 9200

wireguard:
  server_ip: "10.0.0.1"
  client_ip: "10.0.0.2"
  port: 51820
```

### Aggiunta Dispositivi
```python
# Nel database
INSERT INTO devices (name, ip_address, device_type, active)
VALUES ('Raspberry-01', '192.168.1.100', 'honeypot', TRUE);
```

### Personalizzazione Dashboard
Modifica i colori in `dashboard/styles.py`:
```python
PRIMARY_COLOR = "#FF6B6B"
SECONDARY_COLOR = "#4ECDC4"
```

---

## 📚 Documentazione Aggiuntiva

- [TECHNICAL_GUIDE.md](docs/TECHNICAL_GUIDE.md) - Guida tecnica dettagliata
- [DOCUMENTATION.md](docs/DOCUMENTATION.md) - Documentazione completa
- [API.md](docs/API.md) - Riferimento API REST
- [DEPLOYMENT.md](docs/deployment/DEPLOYMENT.md) - Deploy in produzione

---

## 🤝 Contributi

Le pull request sono benvenute! Per cambiamenti importanti:

1. Fork il repository
2. Crea un branch feature (`git checkout -b feature/AmazingFeature`)
3. Commit i cambiamenti (`git commit -m 'Add AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Apri una Pull Request

---

## 📝 Licenza

Questo progetto è distribuito sotto la **MIT License**. Vedi [LICENSE](LICENSE) per dettagli.

---

## 👨‍💻 Autori

**Alessandro** - [@Ale210501](https://github.com/Ale210501)

**Narcis** - [@n.paviliuc](https://github.com/n.paviliuc)

---

## 🙏 Ringraziamenti

- **T-POT** - Honeypot framework
- **Elasticsearch** - Search & analytics engine
- **Kibana** - Data visualization
- **FastAPI** - Modern web framework
- **Streamlit** - Data app builder
- **WireGuard** - Modern VPN protocol
- **Scapy** - Packet manipulation

---

## 📞 Supporto

- 📧 Email: shield.warden01@gmail.com
- 🐛 Issues: [GitHub Issues](https://github.com/Ale210501/Warden/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/Ale210501/Warden/discussions)

---

## 🚀 Roadmap

- [ ] Mobile app per monitoraggio
- [ ] Integrazione SIEM (Splunk, ELK)
- [ ] Machine learning avanzato (Deep Learning)
- [ ] Geographic heat mapping
- [ ] Integrazioni cloud (AWS, Azure)
- [ ] Blockchain per immutabilità log
- [ ] Distributed architecture (multi-node)
- [ ] REST API v2 con GraphQL

---

**Made with ❤️ for cybersecurity enthusiasts** 🛡️
