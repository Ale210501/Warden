# 🚀 WARDEN - Quick Start Guide

**Get Warden running in 5 minutes**

---

## ⚡ Quick Setup

### 1. Start Server (2 minutes)

```powershell
# Terminal 1 - API Server
cd server
pip install -r requirements.txt
python api/app.py

# Terminal 2 - T-Pot Honeypot
cd server/tpot
docker-compose -f docker-compose-lite.yml up -d

# Terminal 3 - Dashboard
cd dashboard
streamlit run app.py
```

### 2. Access Dashboard

Open browser: **http://localhost:8501**

**Login:**
- Username: `admin`
- Password: `admin123`

### 3. Verify Setup

✅ **Dashboard**: Real-time statistics visible (972 packets)  
✅ **Kibana**: http://localhost:5601 (26 honeypot events)  
✅ **API**: http://localhost:8000/docs (Swagger UI)

---

## 🎯 Next Steps

### Configure Email Alerts (15 min)

1. Start N8N:
```bash
cd server/n8n
docker-compose up -d
```

2. Open **http://localhost:5678**
3. Create workflow: Webhook → Gmail
4. Add webhook URL to `server/api/routes.py`

### Deploy Raspberry Pi (Optional)

```bash
# On Raspberry Pi
cd raspberry
chmod +x setup.sh
./setup.sh
python main.py
```

---

## 📊 Current Status

- ✅ **Database**: 972 packets migrated
- ✅ **Honeypot**: 26 events captured (SSH, FTP, SMB)
- ✅ **Dashboard**: Dynamic real-time monitoring
- ✅ **Logstash**: Parsing logs to Elasticsearch
- ⏳ **N8N**: Email alerts (needs configuration)

---

## 🔧 Troubleshooting

**Dashboard not loading?**
```bash
# Restart Streamlit
cd dashboard
streamlit run app.py
```

**T-Pot containers not starting?**
```powershell
# Check Docker
docker ps -a

# Port 445 conflict (Windows)
# Comment out port 445 in docker-compose-lite.yml
```

**No data in Kibana?**
```powershell
# Restart Logstash
docker restart tpot-logstash-1

# Run setup script
.\scripts\setup_kibana.ps1
```

---

## 📖 Full Documentation

See **DOCUMENTATION.md** for complete setup guide, API reference, and troubleshooting.

---

**Version**: 1.0.0  
**Last Updated**: December 10, 2025
