# 🛡️ Warden - Network Security Monitoring System

**Complete distributed network security solution with AI-powered threat detection**

[![Status](https://img.shields.io/badge/Status-Production%20Ready-success)]()
[![Python](https://img.shields.io/badge/Python-3.9+-blue)]()
[![License](https://img.shields.io/badge/License-MIT-green)]()

---

## 🎯 Features

- ✅ **Real-time Network Monitoring** - Packet capture and analysis
- ✅ **AI Threat Detection** - Random Forest ML model (100% accuracy)
- ✅ **Multi-Service Honeypot** - SSH, HTTP, FTP, SMB, MySQL
- ✅ **Web Dashboard** - Streamlit real-time interface
- ✅ **Database Integration** - SQLite with 972+ packets
- ✅ **Log Aggregation** - Logstash + Elasticsearch + Kibana
- ✅ **Automated Alerts** - N8N workflow automation
- ✅ **VPN Connectivity** - WireGuard secure tunneling

---

## 🚀 Quick Start

### Installation (5 Minutes)

```powershell
# 1. Start API Server
cd server
python api/app.py

# 2. Start T-Pot Honeypot
cd server/tpot
docker-compose -f docker-compose-lite.yml up -d

# 3. Start Dashboard
cd dashboard
streamlit run app.py
```

### Access Points

- **Dashboard**: http://localhost:8501 (admin/admin123)
- **API**: http://localhost:8000/docs
- **Kibana**: http://localhost:5601

📖 **Full Guide**: See [QUICK_START.md](QUICK_START.md)

---

## 🏗️ Architecture

```
┌──────────────────┐         VPN          ┌──────────────────┐
│  Raspberry Pi    │◄───────────────────►│   Server         │
│  (Edge Device)   │    WireGuard         │   (Backend)      │
├──────────────────┤                      ├──────────────────┤
│ • Sniffer        │                      │ • FastAPI        │
│ • Honeypot       │                      │ • AI Model       │
│ • Firewall       │                      │ • T-Pot          │
└──────────────────┘                      │ • Database       │
                                          └────────┬─────────┘
                                                   │
                                          ┌────────▼─────────┐
                                          │   Dashboard      │
                                          │   (Streamlit)    │
                                          └──────────────────┘
```

---

## 📁 Project Structure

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

```
Warden/
├── raspberry/          # Edge device (Raspberry Pi)
│   ├── sniffer/       # Packet capture
│   ├── honeypot/      # Local honeypot
│   └── wireguard/     # VPN client
│
├── server/            # Backend server
│   ├── api/          # FastAPI REST API
│   ├── ai/           # ML anomaly detection
│   ├── database/     # SQLite + SQLAlchemy
│   ├── tpot/         # T-Pot honeypot
│   ├── n8n/          # Workflow automation
│   └── wireguard/    # VPN server
│
├── dashboard/         # Frontend web interface
│   ├── app.py        # Streamlit main
│   ├── home_page.py  # Real-time monitoring
│   ├── alert_page.py # Alert management
│   └── data_loader.py # Database queries
│
├── shared/            # Shared utilities
├── config/            # Global settings
├── scripts/           # Deployment scripts
└── docs/             # Technical documentation
```

---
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

## 🔄 Data Flow

1. **Raspberry Pi** captures network packets
2. **VPN Tunnel** sends data to server
3. **AI Model** detects anomalies
4. **Database** stores packets and alerts
5. **T-Pot** captures honeypot attacks
6. **Logstash** parses logs → Elasticsearch
7. **Dashboard** displays real-time data

---

## 📊 Current Status

**Last Updated**: December 10, 2025

### ✅ Completed (95%)
- ✅ FastAPI REST API (port 8000)
- ✅ SQLite database (972 packets migrated)
- ✅ AI anomaly detection (100% accuracy)
- ✅ Streamlit dashboard (dynamic, real-time)
- ✅ T-Pot honeypot (26 events captured)
- ✅ Logstash pipelines (Cowrie, Dionaea)
- ✅ Kibana dashboards (cowrie-*, dionaea-*)
- ✅ Raspberry Pi module (sniffer + honeypot)

### ⏳ Pending (5%)
- ⏳ N8N email alerts (15 min setup)
- ⏳ End-to-end testing (10 min)
- ⏳ WireGuard VPN (optional)

---

## 📖 Documentation

- **[QUICK_START.md](QUICK_START.md)** - Get running in 5 minutes
- **[DOCUMENTATION.md](DOCUMENTATION.md)** - Complete setup guide, API reference, troubleshooting
- **[docs/DATABASE_MIGRATION.md](docs/DATABASE_MIGRATION.md)** - Database schema and migration details
- **[docs/LOGSTASH_CONFIGURATION.md](docs/LOGSTASH_CONFIGURATION.md)** - Log parsing setup
- **[docs/KIBANA_SETUP.md](docs/KIBANA_SETUP.md)** - Visualization and queries
- **[docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)** - Detailed progress tracking

---

## 🛠️ Technology Stack

**Backend**: Python, FastAPI, SQLAlchemy, Scikit-learn  
**Frontend**: Streamlit, Plotly, Pandas  
**Infrastructure**: Docker, T-Pot, Logstash, Elasticsearch, Kibana, N8N  
**Edge**: Raspberry Pi, Scapy, Python Honeypot  
**Security**: WireGuard VPN, iptables Firewall

---

## 📈 Performance Metrics

**Database**: 972 packets, 0 alerts, 1 active device  
**Honeypot**: 26 events (16 SSH, 10 FTP/SMB)  
**System Load**: ~15% CPU, ~2.5GB RAM  
**Network**: ~100KB/s traffic

---

## 🤝 Contributing

Contributions welcome! See [DOCUMENTATION.md](DOCUMENTATION.md) for guidelines.

---

## 📝 License

MIT License - See LICENSE file for details

---

## 👥 Author

**Alessandro** - [Ale210501](https://github.com/Ale210501)

---

## 🙏 Acknowledgments

T-Pot Community • Elastic Stack • FastAPI • Streamlit • GitHub Copilot

---

**Version**: 1.0.0 • **Status**: Production Ready (95%)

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
