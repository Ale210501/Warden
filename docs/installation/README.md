# Warden Installation Guide

## Architecture Overview

Warden consists of three main components:

1. **Raspberry Pi** (Edge Device)
   - Network traffic sniffer
   - Honeypot services
   - WireGuard VPN client

2. **Server** (Backend/AI)
   - AI anomaly detection
   - REST API
   - Database
   - T-Pot honeypot
   - N8N workflow automation
   - WireGuard VPN server

3. **Dashboard** (Frontend)
   - Web interface (Streamlit)
   - Real-time monitoring
   - Alert management

## Prerequisites

### Raspberry Pi
- Raspberry Pi 4 (2GB+ RAM recommended)
- Raspbian OS (latest)
- Root access
- Network connectivity

### Server
- Linux server (Ubuntu 20.04+ recommended)
- 4GB+ RAM
- 50GB+ storage
- Public IP address
- Root access

### Dashboard
- Windows 10/11
- Python 3.9+
- Modern web browser

## Installation Steps

### 1. Raspberry Pi Setup

```bash
# Clone repository
cd /opt
git clone https://github.com/your-repo/warden.git
cd warden

# Run deployment script
sudo bash scripts/deploy_raspberry.sh

# Configure settings
nano raspberry/config/raspberry_settings.yaml

# Edit WireGuard configuration
nano /etc/wireguard/wg0.conf
# Add your private key and server endpoint

# Start services
sudo systemctl start wg-quick@wg0
sudo systemctl start warden-sniffer
sudo systemctl start warden-honeypot

# Enable on boot
sudo systemctl enable wg-quick@wg0
sudo systemctl enable warden-sniffer
sudo systemctl enable warden-honeypot
```

### 2. Server Setup

```bash
# Clone repository
cd /opt
git clone https://github.com/your-repo/warden.git
cd warden

# Run deployment script
sudo bash scripts/deploy_server.sh

# Configure settings
nano server/config/server_settings.yaml

# Edit WireGuard configuration
nano /etc/wireguard/wg0.conf
# Add your private key and Raspberry Pi public key

# Start WireGuard
sudo systemctl start wg-quick@wg0
sudo systemctl enable wg-quick@wg0

# Start API
sudo systemctl start warden-api
sudo systemctl enable warden-api

# Set up T-Pot (see tpot.md)
# Set up N8N (see n8n.md)
```

### 3. Dashboard Setup (Windows)

```powershell
# Clone repository
cd C:\
git clone https://github.com/your-repo/warden.git
cd warden

# Install Python dependencies
pip install -r dashboard/requirements.txt

# Run dashboard
start_dashboard.bat
```

## Configuration

### Raspberry Pi Settings

Edit `raspberry/config/raspberry_settings.yaml`:

```yaml
network:
  interface: "eth0"
  
server:
  wireguard_endpoint: "YOUR_SERVER_IP:51820"
  api_url: "http://10.0.0.1:8000"
  
sniffer:
  capture_interval: 60
  
honeypot:
  ssh_port: 2222
  http_port: 8080
  ftp_port: 2121
```

### Server Settings

Edit `server/config/server_settings.yaml`:

```yaml
api:
  host: "0.0.0.0"
  port: 8000
  
security:
  jwt_secret: "CHANGE_THIS_SECRET_KEY"
  
wireguard:
  server_ip: "10.0.0.1/24"
  port: 51820
```

### WireGuard Setup

**On Server** (`/etc/wireguard/wg0.conf`):
```ini
[Interface]
Address = 10.0.0.1/24
ListenPort = 51820
PrivateKey = <SERVER_PRIVATE_KEY>

[Peer]
PublicKey = <RASPBERRY_PUBLIC_KEY>
AllowedIPs = 10.0.0.2/32
```

**On Raspberry Pi** (`/etc/wireguard/wg0.conf`):
```ini
[Interface]
Address = 10.0.0.2/24
PrivateKey = <RASPBERRY_PRIVATE_KEY>

[Peer]
PublicKey = <SERVER_PUBLIC_KEY>
Endpoint = <SERVER_PUBLIC_IP>:51820
AllowedIPs = 10.0.0.0/24
PersistentKeepalive = 25
```

## Verification

Check component status:

```bash
# On Server or Raspberry Pi
bash scripts/check_status.sh
```

## Troubleshooting

### WireGuard Not Connecting

```bash
# Check WireGuard status
sudo wg show

# Check firewall
sudo ufw allow 51820/udp

# Verify keys are correct
```

### API Not Accessible

```bash
# Check API status
sudo systemctl status warden-api

# Check logs
sudo journalctl -u warden-api -f
```

### Sniffer Not Capturing

```bash
# Check permissions
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/python3

# Check interface
ip link show
```

## Next Steps

- Configure [T-Pot Honeypot](tpot.md)
- Set up [N8N Workflows](n8n.md)
- Configure [Dashboard](../dashboard.md)
