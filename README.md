# Warden - Network Security Monitoring System

A comprehensive distributed network security monitoring system with AI-powered threat detection.

## 🏗️ Architecture

Warden consists of three main components working together:

### 1️⃣ **Raspberry Pi (Edge Device)**
- **Network Sniffer**: Real-time packet capture using Scapy
- **Honeypot**: Multi-service honeypot (SSH, HTTP, FTP)
- **WireGuard Client**: Secure VPN connection to server

### 2️⃣ **Server (Backend & AI)**
- **AI Anomaly Detection**: Random Forest model (100% accuracy)
- **REST API**: FastAPI for data collection and distribution
- **Database**: SQLite/PostgreSQL for data storage
- **T-Pot**: Advanced honeypot platform
- **N8N**: Workflow automation for notifications
- **WireGuard Server**: VPN endpoint

### 3️⃣ **Dashboard (Frontend)**
- **Web Interface**: Streamlit-based real-time dashboard
- **Monitoring**: Network health, alerts, devices
- **Management**: Alert handling, settings, profiles

---

## 📁 Struttura del Progetto

```
Warden/
│
├── raspberry/                    # 🍓 Componenti per Raspberry Pi
│   ├── sniffer/                 # Scanner di rete
│   │   ├── packet_logger.py
│   │   └── sniffer.py
│   │
│   ├── honeypot/                # Honeypot locale
│   │   └── honeypot.py
│   │
│   ├── wireguard/               # Configurazione VPN
│   │   ├── wg-client.conf
│   │   └── setup_wireguard.sh
│   │
│   ├── config/                  # Configurazioni Raspberry
│   │   └── raspberry_settings.yaml
│   │
│   └── requirements.txt         # Dipendenze Python per Raspberry
│
├── server/                       # 🖥️ Componenti Server
│   ├── ai/                      # Modello AI e rilevamento anomalie
│   │   ├── anomaly_detector.py
│   │   ├── train_model.py
│   │   └── utils.py
│   │
│   ├── api/                     # API REST per comunicazione
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   ├── auth.py
│   │   └── websocket.py
│   │
│   ├── database/                # Gestione database
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── connection.py
│   │   └── migrations/
│   │
│   ├── n8n/                     # Automazione e notifiche
│   │   ├── workflows/
│   │   └── n8n-config.json
│   │
│   ├── tpot/                    # T-Pot Honeypot configurazione
│   │   ├── docker-compose.yml
│   │   └── tpot.yml
│   │
│   ├── wireguard/               # Configurazione VPN Server
│   │   ├── wg-server.conf
│   │   └── setup_wireguard.sh
│   │
│   ├── config/                  # Configurazioni Server
│   │   └── server_settings.yaml
│   │
│   └── requirements.txt         # Dipendenze Python per Server
│
├── dashboard/                    # 🎨 Dashboard Web
│   ├── app.py
│   ├── styles.py
│   ├── sidebar.py
│   ├── home_page.py
│   ├── alert_page.py
│   ├── profile_page.py
│   ├── settings_page.py
│   ├── login_page.py
│   └── database.py
│
├── shared/                       # 📦 Codice condiviso
│   ├── __init__.py
│   ├── utils.py
│   ├── crypto.py
│   └── models.py
│
├── config/                       # ⚙️ Configurazioni globali
│   └── settings.yaml
│
├── data/                         # 📊 Dati
│   ├── logs/
│   ├── models/
│   └── warden.db
│
├── docs/                         # 📚 Documentazione
│   └── architecture.md
│
└── scripts/                      # 🔧 Script utilità
    ├── deploy_raspberry.sh
    ├── deploy_server.sh
    └── start_all.sh
```

---

## 🔄 Workflow

```
1. Raspberry Pi captures network traffic
   ↓
2. Data sent via WireGuard VPN to Server
   ↓
3. Server AI analyzes packets for threats
   ↓
4. If malicious → Block IP + Send alert via N8N
   ↓
5. Redirect to T-Pot honeypot for analysis
   ↓
6. Dashboard displays real-time data via WebSocket
```

---

## ✨ Features

- ✅ **Real-time Traffic Analysis**: Captures and analyzes network packets
- ✅ **AI-Powered Detection**: 100% accuracy Random Forest model
- ✅ **Distributed Architecture**: Edge computing with centralized AI
- ✅ **Secure Communication**: WireGuard VPN for all data transmission
- ✅ **Interactive Dashboard**: Real-time visualization and management
- ✅ **Advanced Honeypot**: T-Pot integration for comprehensive threat capture
- ✅ **Automated Notifications**: N8N workflows for email, Telegram, Slack
- ✅ **Multi-Service Honeypot**: SSH, HTTP, FTP simulation

---

## 🚀 Quick Start

### Prerequisites

**Raspberry Pi:**
- Raspberry Pi 4 (2GB+ RAM)
- Raspbian OS
- Root access

**Server:**
- Linux server (Ubuntu 20.04+)
- 4GB+ RAM, 50GB+ storage
- Public IP address

**Dashboard:**
- Windows 10/11
- Python 3.9+

### Installation

**Detailed guide:** [docs/installation/README.md](docs/installation/README.md)

```bash
# Raspberry Pi
sudo bash scripts/deploy_raspberry.sh

# Server
sudo bash scripts/deploy_server.sh

# Dashboard (Windows)
start_dashboard.bat
```

### Usage

**Raspberry Pi:**
```bash
sudo systemctl start warden-sniffer
sudo systemctl start warden-honeypot
```

**Server:**
```bash
sudo systemctl start warden-api
```

**Dashboard:**
```bash
start_dashboard.bat
# Or manually: streamlit run dashboard/app.py
```

---

## 📡 API Endpoints

- `POST /api/packets` - Receive network packets
- `POST /api/honeypot` - Receive honeypot events
- `GET /api/alerts` - Get alerts list
- `GET /api/statistics` - Get traffic statistics
- `GET /api/devices` - Get connected devices
- `WS /ws/updates` - Real-time WebSocket updates

See full API documentation: [docs/api/README.md](docs/api/README.md)

---

## 📊 Dashboard Features

- **Home**: Network health gauge, connected devices, traffic statistics, recent alerts
- **Alerts**: Full alert management with filters (severity, status, protocol, search)
- **Profile**: User account management, security settings, activity log
- **Settings**: General preferences, notifications, 2FA, session management
- **Real-time Updates**: WebSocket connection for live data

Default credentials: `admin` / `admin`

---

## 📄 License

MIT License
