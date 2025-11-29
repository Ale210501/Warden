# Server - Backend & AI

## 📋 Componenti

### 🤖 AI
Modello di Machine Learning per rilevamento anomalie

### 🔌 API
REST API e WebSocket per comunicazione con dashboard e raspberry

### 💾 Database
Gestione dati, alert, configurazioni

### 📨 N8N
Automazione workflow e invio notifiche

### 🍯 T-Pot
Honeypot avanzato per analisi attacchi

### 🔒 WireGuard
VPN server per comunicazione sicura

## 🚀 Installazione

```bash
# Installa dipendenze
pip install -r requirements.txt

# Configura database
cd database/
python migrations/init_db.py

# Avvia API
cd api/
python app.py
```

## ⚙️ Configurazione

Modifica `config/server_settings.yaml` per personalizzare le impostazioni del server.

## 🐳 Docker (Opzionale)

```bash
docker-compose up -d
```

## 📡 API Endpoints

- `POST /api/packets` - Ricevi pacchetti dal Raspberry
- `GET /api/alerts` - Lista alert
- `WS /api/stream` - Stream real-time per dashboard
