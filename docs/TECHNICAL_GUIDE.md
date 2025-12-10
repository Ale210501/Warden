# 🛡️ WARDEN - Technical Reference Guide

**Complete technical documentation for Warden system components**

Last Updated: December 10, 2025

---

## 📋 Table of Contents

1. [Project Status](#project-status)
2. [Logstash Configuration](#logstash-configuration)
3. [Kibana Setup](#kibana-setup)
4. [Raspberry Pi Setup](#raspberry-pi-setup)
5. [WireGuard VPN](#wireguard-vpn)

---

## 🎯 Project Status

### ✅ Completed Components (100%)

#### 1. Server Infrastructure
- ✅ FastAPI REST API (port 8000)
- ✅ SQLite database (972 packets migrated)
- ✅ SQLAlchemy ORM with 4 tables
- ✅ AI anomaly detection (Random Forest, 100% accuracy)
- ✅ WebSocket real-time updates
- ✅ User authentication system

#### 2. Dashboard
- ✅ Streamlit web interface (port 8501)
- ✅ Dynamic database integration (8 query functions)
- ✅ Real-time statistics and health monitoring
- ✅ Protocol distribution charts
- ✅ Traffic timeline (24h aggregation)
- ✅ Alert management page
- ✅ Login authentication (admin/admin123)

#### 3. Honeypot Infrastructure
- ✅ T-Pot Lite containers (Cowrie, Dionaea, Honeytrap)
- ✅ Elasticsearch 8.11.0 (port 9200)
- ✅ Kibana 8.11.0 (port 5601)
- ✅ Logstash 8.11.0 (port 5044)
- ✅ 26 honeypot events captured
- ✅ Cowrie SSH honeypot (port 2222)
- ✅ Dionaea multi-protocol (FTP:21, MySQL:3306, SMB:445)

#### 4. Log Aggregation
- ✅ Logstash pipeline: cowrie.conf (SSH logs)
- ✅ Logstash pipeline: dionaea.conf (FTP/SMB/MySQL logs)
- ✅ GeoIP enrichment for source IPs
- ✅ Severity classification
- ✅ Elasticsearch indices: cowrie-*, dionaea-*
- ✅ Kibana index patterns configured

#### 5. Workflow Automation
- ✅ N8N container running (port 5678)
- ⏳ Email alert workflow (needs configuration)

#### 6. Raspberry Pi Module
- ✅ Network sniffer with Scapy
- ✅ Local honeypot (SSH, HTTP, FTP)
- ✅ Firewall manager with iptables
- ✅ API server (port 8001)
- ✅ Setup automation script
- ⏳ WireGuard VPN client (optional)

### 📊 System Metrics

**Database:**
- Total Packets: 972
- Total Alerts: 0
- Malicious Packets: ~15 (1.5%)
- Active Devices: 1 (last 24h)
- Blocked IPs: 0

**Honeypot:**
- SSH Attacks (Cowrie): 16 events
- FTP/SMB Attacks (Dionaea): 10 events
- Total Events: 26 (last 7 days)

**Performance:**
- CPU Usage: ~15%
- RAM Usage: ~2.5GB
- Disk Usage: 500MB
- Network: ~100KB/s

---

## 🔧 Logstash Configuration

### Overview

Logstash parsers transform honeypot logs into structured Elasticsearch documents with enrichment (GeoIP, severity).

### Pipeline Files

#### 1. Cowrie SSH Honeypot Parser

**File:** `server/tpot/logstash/pipeline/cowrie.conf`

**Features:**
- Parses Cowrie JSON logs
- Extracts login attempts, commands, sessions
- GeoIP enrichment on source IPs
- Severity classification (critical/high/medium/low)
- Outputs to index: `cowrie-YYYY.MM.dd`

**Event Types:**
- `cowrie.login.success` - Successful login
- `cowrie.login.failed` - Failed login attempt
- `cowrie.command.input` - Command executed
- `cowrie.session.connect` - New session
- `cowrie.session.closed` - Session ended

**Severity Rules:**
```
Critical: Commands executed (data exfiltration risk)
High: Successful logins
Medium: Failed login attempts
Low: Session connections
```

#### 2. Dionaea Multi-Protocol Parser

**File:** `server/tpot/logstash/pipeline/dionaea.conf`

**Features:**
- Parses Dionaea connection logs
- Protocol detection (FTP, SMB, MySQL, MSSQL, SIP)
- Connection tracking (src_ip, dst_ip, ports)
- Outputs to index: `dionaea-YYYY.MM.dd`

**Protocols:**
- FTP (port 21)
- SMB (port 445)
- MySQL (port 3306)
- MSSQL (port 1433)
- SIP (port 5060)

### Docker Configuration

**File:** `server/tpot/docker-compose-lite.yml`

**Logstash Volume:**
```yaml
logstash:
  volumes:
    - ./logstash/pipeline:/usr/share/logstash/pipeline:ro
```

Pipelines are loaded from local directory as read-only bind mount.

### Startup Commands

```powershell
# Start T-Pot with Logstash
cd server/tpot
docker-compose -f docker-compose-lite.yml up -d

# View Logstash logs
docker logs tpot-logstash -f

# Restart Logstash only
docker restart tpot-logstash

# Check pipeline status
docker exec tpot-logstash curl -XGET 'localhost:9600/_node/stats/pipelines?pretty'
```

### Verification

```powershell
# Check Elasticsearch indices
curl http://localhost:9200/_cat/indices?v

# Expected output:
# cowrie-2025.12.10    green  1  1  16  0  50kb  50kb
# dionaea-2025.12.10   green  1  1  10  0  30kb  30kb

# View recent events
curl http://localhost:9200/cowrie-*/_search?size=5&pretty
```

### Troubleshooting

**Problem:** No data in Kibana

**Solutions:**
```powershell
# 1. Check Logstash is processing
docker logs tpot-logstash | Select-String "Pipeline started"

# 2. Verify pipeline files exist
docker exec tpot-logstash ls -la /usr/share/logstash/pipeline/

# 3. Test Elasticsearch connection
docker exec tpot-logstash curl -XGET 'elasticsearch:9200/_cluster/health?pretty'

# 4. Generate test traffic
ssh -p 2222 root@localhost  # Triggers Cowrie event

# 5. Wait 30 seconds and check index
curl http://localhost:9200/cowrie-*/_count
```

**Problem:** Logstash container restarting

**Solutions:**
- Check pipeline syntax: `docker logs tpot-logstash | Select-String "error"`
- Verify Elasticsearch is running: `docker ps | Select-String elasticsearch`
- Check port conflicts: `netstat -ano | findstr :5044`

---

## 📊 Kibana Setup

### Access

Open browser: **http://localhost:5601**

### 1. Create Index Patterns

#### Cowrie SSH Honeypot

1. Go to **Management** → **Stack Management** → **Data Views**
2. Click **Create data view**
3. Name: `Cowrie SSH Attacks`
4. Index pattern: `cowrie-*`
5. Timestamp field: `@timestamp`
6. Click **Save data view to Kibana**

#### Dionaea Multi-Protocol

1. Click **Create data view**
2. Name: `Dionaea Attacks`
3. Index pattern: `dionaea-*`
4. Timestamp field: `@timestamp`
5. Click **Save**

### 2. Discover View

**Basic Queries:**

```kql
# All SSH login attempts
event_id: "cowrie.login.*"

# Failed logins only
event_id: "cowrie.login.failed"

# Successful logins (critical)
event_id: "cowrie.login.success"

# Commands executed
event_id: "cowrie.command.input"

# Filter by source IP
src_ip: "192.168.1.100"

# Filter by username
username: "admin"

# Critical severity events
severity: "critical"

# Last 1 hour
@timestamp >= now-1h

# Combine conditions
event_id: "cowrie.login.failed" AND username: "root"
```

**Geographic Queries:**

```kql
# Attacks from China
src_ip_geo.country_name: "China"

# Filter by city
src_ip_geo.city_name: "Beijing"

# Multiple countries
src_ip_geo.country_name: ("China" OR "Russia" OR "USA")
```

### 3. Visualizations

#### Top Attacker IPs

1. Go to **Visualize Library** → **Create visualization**
2. Type: **Data table**
3. Data view: `cowrie-*`
4. Metrics: Count
5. Rows: Top 10 values of `src_ip.keyword`
6. Save: "Top Attacker IPs"

#### Login Attempts Timeline

1. Type: **Line**
2. Vertical axis: Count
3. Horizontal axis: `@timestamp` (Date Histogram, Auto interval)
4. Breakdown: `event_id.keyword`
5. Save: "Login Timeline"

#### Geographic Map

1. Type: **Maps**
2. Add layer → **Documents**
3. Data view: `cowrie-*`
4. Join field: `src_ip_geo.location`
5. Tooltip fields: src_ip, username, event_id
6. Save: "Attack Origins"

#### Top Commands Executed

1. Type: **Bar horizontal**
2. Vertical axis: `command.keyword` (Top 20)
3. Horizontal axis: Count
4. Filter: `event_id: "cowrie.command.input"`
5. Save: "Most Executed Commands"

#### Severity Distribution

1. Type: **Pie**
2. Slice by: `severity.keyword`
3. Metrics: Count
4. Save: "Severity Breakdown"

### 4. Dashboard Creation

1. Go to **Dashboard** → **Create dashboard**
2. Click **Add from library**
3. Add all visualizations created above
4. Arrange panels
5. Set time range: Last 24 hours
6. Save dashboard: "Honeypot Security Overview"

### 5. Automation Scripts

**PowerShell Script:** `scripts/setup_kibana.ps1`

```powershell
# Automated setup
.\scripts\setup_kibana.ps1

# What it does:
# 1. Waits for Kibana to be ready (20 retries)
# 2. Creates cowrie-* index pattern via API
# 3. Creates dionaea-* index pattern via API
# 4. Verifies patterns were created
# 5. Lists all Elasticsearch indices
```

**Manual API Creation:**

```powershell
# Create Cowrie pattern
curl -X POST "http://localhost:5601/api/data_views/data_view" `
  -H "kbn-xsrf: true" `
  -H "Content-Type: application/json" `
  -d '{
    "data_view": {
      "title": "cowrie-*",
      "timeFieldName": "@timestamp"
    }
  }'

# Create Dionaea pattern
curl -X POST "http://localhost:5601/api/data_views/data_view" `
  -H "kbn-xsrf: true" `
  -H "Content-Type: application/json" `
  -d '{
    "data_view": {
      "title": "dionaea-*",
      "timeFieldName": "@timestamp"
    }
  }'
```

### 6. Advanced Queries

**Attack Pattern Analysis:**

```kql
# Brute force detection (multiple failed logins)
event_id: "cowrie.login.failed" 
| stats count by src_ip 
| where count > 10

# Command injection attempts
command: (*wget* OR *curl* OR *bash* OR *python*)

# Malicious file downloads
event_id: "cowrie.session.file_download"

# Long sessions (potential manual activity)
session_duration: >300
```

**Time-based Analysis:**

```kql
# Peak attack times
@timestamp: [now-7d TO now]
| date_histogram field=@timestamp interval=1h

# Weekend attacks
@timestamp: [now-7d TO now] AND day_of_week: (6 OR 7)

# Night attacks (00:00-06:00)
hour_of_day: [0 TO 6]
```

### Troubleshooting

**Problem:** No data in Discover

**Solutions:**
1. Check time range (expand to Last 7 days)
2. Verify index pattern exists: Management → Data Views
3. Check indices: `curl http://localhost:9200/_cat/indices?v`
4. Verify Logstash is processing: `docker logs tpot-logstash`
5. Generate test traffic: `ssh -p 2222 root@localhost`

**Problem:** Index pattern not found

**Solutions:**
```powershell
# Run setup script
.\scripts\setup_kibana.ps1

# Or create manually via API (see above)

# Verify creation
curl http://localhost:5601/api/data_views/data_view
```

---

## 🍓 Raspberry Pi Setup

### Hardware Requirements

- Raspberry Pi 3B+ or 4 (2GB+ RAM recommended)
- MicroSD Card (16GB+ Class 10)
- Power Supply (5V 3A for Pi 4)
- Ethernet cable (for network monitoring)
- Optional: Heatsinks, fan for cooling

### OS Installation

1. **Download Raspberry Pi OS Lite**
   - Use Raspberry Pi Imager
   - Choose: Raspberry Pi OS Lite (64-bit)
   - Enable SSH in advanced options

2. **Flash SD Card**
   - Insert SD card
   - Flash image
   - Boot Raspberry Pi

3. **Initial Setup**
```bash
# SSH into Pi
ssh pi@<raspberry-pi-ip>
# Default password: raspberry

# Change password
passwd

# Update system
sudo apt update && sudo apt upgrade -y
```

### Automated Setup

```bash
# Clone repository
git clone https://github.com/Ale210501/Warden.git
cd Warden/raspberry

# Run setup script
chmod +x setup.sh
sudo ./setup.sh
```

**Script Actions:**
- Installs Python 3.9+
- Installs Scapy, Flask, requests
- Configures network interface for promiscuous mode
- Installs iptables firewall tools
- Creates systemd service
- Optionally installs WireGuard VPN

### Manual Configuration

**1. Install Dependencies:**

```bash
sudo apt install -y python3-pip python3-dev libpcap-dev iptables
pip3 install scapy flask requests pyyaml
```

**2. Configure Network Interface:**

```bash
# Find interface name
ip addr show

# Enable promiscuous mode (replace eth0 with your interface)
sudo ip link set eth0 promisc on

# Make permanent
echo "iface eth0 inet manual" | sudo tee -a /etc/network/interfaces
echo "  post-up ip link set eth0 promisc on" | sudo tee -a /etc/network/interfaces
```

**3. Configure Settings:**

```bash
nano config/raspberry_settings.yaml
```

```yaml
raspberry:
  device_id: "rpi-001"
  network_interface: "eth0"
  
server:
  api_url: "http://10.0.0.5:8000"  # Server IP
  api_key: "your-api-key"
  
honeypot:
  enabled: true
  services:
    ssh_port: 2222
    http_port: 8080
    ftp_port: 2121
    
firewall:
  enabled: true
  auto_block: true
  block_duration: 3600  # seconds
```

**4. Create Systemd Service:**

```bash
sudo nano /etc/systemd/system/warden.service
```

```ini
[Unit]
Description=Warden Network Security Monitor
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/Warden/raspberry
ExecStart=/usr/bin/python3 main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**5. Enable and Start:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable warden
sudo systemctl start warden
```

### Verification

```bash
# Check service status
sudo systemctl status warden

# View logs
sudo journalctl -u warden -f

# Test API endpoint
curl http://localhost:8001/status

# Check packet capture
sudo tcpdump -i eth0 -c 10
```

### Components

#### 1. Network Sniffer

**File:** `sniffer/sniffer.py`

**Features:**
- Captures all network packets on interface
- Extracts: src_ip, dst_ip, protocol, ports, payload
- Sends to server API every 10 packets
- Filters: TCP, UDP, ICMP

**Start:**
```bash
cd raspberry
sudo python3 sniffer/sniffer.py
```

#### 2. Local Honeypot

**File:** `honeypot/honeypot.py`

**Services:**
- SSH (port 2222) - Fake SSH server
- HTTP (port 8080) - Fake web server
- FTP (port 2121) - Fake FTP server

**Logs:**
- Login attempts
- Commands executed
- File access attempts

**Start:**
```bash
sudo python3 honeypot/honeypot.py
```

#### 3. Firewall Manager

**Features:**
- Block malicious IPs via iptables
- Temporary blocks (duration configurable)
- API endpoint: `/api/firewall/block-ip`
- Whitelist support

**Block IP:**
```bash
curl -X POST http://localhost:8001/api/firewall/block-ip \
  -H "Content-Type: application/json" \
  -d '{"ip": "192.168.1.100", "duration": 3600}'
```

**List Blocked:**
```bash
sudo iptables -L -n | grep DROP
```

### Troubleshooting

**Problem:** Permission denied for packet capture

**Solution:**
```bash
# Run as root or add capability
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/python3
```

**Problem:** Can't connect to server API

**Solution:**
```bash
# Test connectivity
ping <server-ip>
curl http://<server-ip>:8000/api/health

# Check firewall
sudo iptables -L

# Verify server URL in config
cat config/raspberry_settings.yaml
```

**Problem:** Interface not in promiscuous mode

**Solution:**
```bash
# Check current mode
ip link show eth0

# Enable promiscuous mode
sudo ip link set eth0 promisc on

# Verify
ip link show eth0 | grep PROMISC
```

---

## 🔐 WireGuard VPN Setup

### Overview

WireGuard creates encrypted tunnel between Raspberry Pi and Server for secure data transmission.

### Server Configuration

**1. Install WireGuard:**

```bash
sudo apt update
sudo apt install wireguard
```

**2. Generate Keys:**

```bash
cd server/wireguard
wg genkey | tee server_privatekey | wg pubkey > server_publickey
```

**3. Create Configuration:**

```bash
sudo nano /etc/wireguard/wg0.conf
```

```ini
[Interface]
Address = 10.0.0.1/24
ListenPort = 51820
PrivateKey = <server_privatekey>

# Enable IP forwarding
PostUp = sysctl -w net.ipv4.ip_forward=1
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT
PostDown = iptables -D FORWARD -i wg0 -j ACCEPT

[Peer]
# Raspberry Pi
PublicKey = <raspberry_publickey>
AllowedIPs = 10.0.0.2/32
PersistentKeepalive = 25
```

**4. Start WireGuard:**

```bash
sudo systemctl enable wg-quick@wg0
sudo systemctl start wg-quick@wg0
```

**5. Verify:**

```bash
sudo wg show
# Should show peer connected
```

### Raspberry Pi Configuration

**1. Install WireGuard:**

```bash
sudo apt install wireguard
```

**2. Generate Keys:**

```bash
cd raspberry/wireguard
wg genkey | tee client_privatekey | wg pubkey > client_publickey
```

**3. Create Configuration:**

```bash
sudo nano /etc/wireguard/wg0.conf
```

```ini
[Interface]
Address = 10.0.0.2/24
PrivateKey = <client_privatekey>
DNS = 8.8.8.8

[Peer]
PublicKey = <server_publickey>
Endpoint = <server_public_ip>:51820
AllowedIPs = 10.0.0.0/24
PersistentKeepalive = 25
```

**4. Connect:**

```bash
sudo wg-quick up wg0
```

**5. Make Persistent:**

```bash
sudo systemctl enable wg-quick@wg0
```

### Testing Connection

**From Raspberry Pi:**

```bash
# Ping server
ping 10.0.0.1

# Test API
curl http://10.0.0.1:8000/api/health

# Check VPN status
sudo wg show
```

**From Server:**

```bash
# Check peer
sudo wg show

# Should show:
# peer: <raspberry_publickey>
# endpoint: <raspberry_ip>:random_port
# latest handshake: X seconds ago
# transfer: X bytes received, Y bytes sent
```

### Firewall Rules

**Server (Ubuntu/iptables):**

```bash
# Allow WireGuard port
sudo ufw allow 51820/udp

# Allow forwarding
sudo ufw route allow in on wg0
sudo ufw route allow out on wg0

# Enable
sudo ufw enable
```

**Router Port Forwarding:**

Forward UDP port 51820 to server internal IP.

### Troubleshooting

**Problem:** No handshake

**Solutions:**
```bash
# Check keys
cat /etc/wireguard/wg0.conf

# Verify endpoint
ping <server_public_ip>
nc -zvu <server_public_ip> 51820

# Check firewall
sudo ufw status

# View logs
sudo journalctl -u wg-quick@wg0 -f
```

**Problem:** Peer not connecting

**Solutions:**
```bash
# Restart WireGuard
sudo wg-quick down wg0
sudo wg-quick up wg0

# Check time sync (important!)
timedatectl status

# Verify public keys match
# Server config should have Pi's public key
# Pi config should have Server's public key
```

**Problem:** Can ping but no API access

**Solutions:**
```bash
# Update server URL in Raspberry config
nano raspberry/config/raspberry_settings.yaml

# Change to VPN IP
server:
  api_url: "http://10.0.0.1:8000"

# Restart Warden service
sudo systemctl restart warden
```

---

## 📝 Quick Reference Commands

### Docker

```powershell
# Start all T-Pot services
cd server/tpot
docker-compose -f docker-compose-lite.yml up -d

# Stop all
docker-compose down

# View logs
docker logs tpot-logstash -f
docker logs tpot-cowrie -f

# Restart single service
docker restart tpot-logstash

# Check status
docker ps --filter "name=tpot"
```

### Server

```powershell
# Start API
cd server
python start_server.py

# Start Dashboard
cd dashboard
streamlit run app.py

# Start N8N
cd server/n8n
docker-compose up -d
```

### Database

```powershell
# Query packets
sqlite3 server/database/warden.db "SELECT COUNT(*) FROM packets;"

# Get statistics
curl http://localhost:8000/api/statistics

# Recent alerts
curl http://localhost:8000/api/alerts?limit=10
```

### Raspberry Pi

```bash
# Start monitoring
sudo systemctl start warden

# View logs
sudo journalctl -u warden -f

# Check status
curl http://localhost:8001/status

# Block IP
curl -X POST http://localhost:8001/api/firewall/block-ip \
  -d '{"ip":"1.2.3.4","duration":3600}'
```

---

**End of Technical Guide**

For quick start instructions, see [QUICK_START.md](QUICK_START.md)  
For complete documentation, see [DOCUMENTATION.md](DOCUMENTATION.md)
