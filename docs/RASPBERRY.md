# Warden Raspberry Pi Agent

This is the Raspberry Pi component of the Warden network security system. It performs network scanning and runs honeypot services, sending all data securely to the server via WireGuard VPN.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│         Raspberry Pi (Home Network)         │
│                                             │
│  ┌─────────────┐      ┌──────────────┐    │
│  │   Sniffer   │      │   Honeypot   │    │
│  │  (Scapy)    │      │ SSH/HTTP/FTP │    │
│  └──────┬──────┘      └──────┬───────┘    │
│         │                    │             │
│         └─────────┬──────────┘             │
│                   ↓                        │
│         ┌──────────────────┐               │
│         │   WireGuard VPN  │               │
│         │   (10.8.0.2)     │               │
│         └─────────┬────────┘               │
└───────────────────┼─────────────────────────┘
                    │ Encrypted Tunnel
                    ↓
        ┌───────────────────────────┐
        │         Server            │
        │       (10.8.0.1)          │
        │                           │
        │  ┌────────┐  ┌─────────┐ │
        │  │   AI   │  │  T-Pot  │ │
        │  │ Model  │  │Honeypot │ │
        │  └────────┘  └─────────┘ │
        │                           │
        │  ┌────────┐  ┌─────────┐ │
        │  │   DB   │  │   n8n   │ │
        │  └────────┘  └─────────┘ │
        └───────────────────────────┘
```

## 📋 Features

- **Network Traffic Monitoring**: Captures and analyzes network packets using Scapy
- **Multi-Service Honeypot**: Simulates SSH, HTTP, and FTP services to capture attacks
- **Secure Communication**: All data sent through WireGuard VPN tunnel
- **Automatic Reconnection**: Monitors VPN connection and reconnects if dropped
- **Lightweight**: Optimized for Raspberry Pi hardware

## 💻 Hardware Requirements

- Raspberry Pi 3B+ or newer (4GB RAM recommended)
- MicroSD card (16GB minimum)
- Ethernet connection to home router
- Stable internet connection

## 🚀 Installation

### Quick Setup (Recommended)

```bash
cd raspberry
chmod +x setup.sh
./setup.sh
```

### Manual Setup

1. **Update System**:
   ```bash
   sudo apt-get update
   sudo apt-get upgrade -y
   ```

2. **Install Dependencies**:
   ```bash
   sudo apt-get install -y python3 python3-pip wireguard wireguard-tools tcpdump
   ```

3. **Install Python Packages**:
   ```bash
   pip3 install -r requirements.txt
   ```

4. **Configure WireGuard**:
   - See [wireguard/README.md](wireguard/README.md) for detailed instructions

5. **Configure Settings**:
   - Edit `config/raspberry_settings.yaml`

## ⚙️ Configuration

Edit `config/raspberry_settings.yaml`:

```yaml
# Network Interface
network:
  interface: "eth0"

# Server Connection (via WireGuard)
server:
  wireguard_endpoint: "YOUR_SERVER_IP:51820"
  vpn_server_ip: "10.8.0.1"
  api_url: "http://10.8.0.1:8000/api"

# Honeypot Services
honeypot:
  enabled: true
  services:
    ssh:
      enabled: true
      port: 2222
```

## 🎯 Usage

### Start Everything

```bash
python3 main.py
```

### Individual Components

```bash
# WireGuard only
python3 wireguard/wireguard_manager.py start

# Sniffer only
python3 sniffer/sniffer.py

# Honeypot only
python3 honeypot/honeypot.py
```

## 🧪 Testing

```bash
# Test WireGuard
python3 wireguard/wireguard_manager.py status
ping 10.8.0.1

# Test honeypot (from another machine)
ssh -p 2222 pi@<raspberry-ip>
curl http://<raspberry-ip>:8080
```

## 📊 How It Works

### 1. Network Scanning
- Captures packets using Scapy
- Extracts metadata (IPs, ports, protocols)
- Sends to server for AI analysis

### 2. Honeypot
- Simulates vulnerable services (SSH, HTTP, FTP)
- Logs attacker interactions
- Forwards to T-Pot on server

### 3. VPN Connection
- Encrypted tunnel via WireGuard
- Auto-reconnect on connection loss
- Low overhead for Raspberry Pi

## 📁 Project Structure

```
raspberry/
├── main.py                    # Main entry point
├── setup.sh                   # Setup script
├── requirements.txt           # Python dependencies
│
├── config/
│   └── raspberry_settings.yaml
│
├── sniffer/
│   ├── sniffer.py            # Packet capture
│   └── packet_logger.py      # Logging
│
├── honeypot/
│   └── honeypot.py           # Multi-service honeypot
│
└── wireguard/
    ├── wireguard_manager.py   # VPN management
    ├── wg-client.conf.template
    └── README.md
```

## 🔧 Troubleshooting

See detailed troubleshooting in [wireguard/README.md](wireguard/README.md)

Quick checks:
```bash
# Check WireGuard
sudo wg show

# Check logs
sudo journalctl -u warden-raspberry -f

# Test connectivity
ping 10.8.0.1
```

## 📝 Logs

- Application: `/var/log/warden/raspberry.log`
- Traffic: `data/traffic_log.csv`
- Honeypot: `data/honeypot_log.csv`

## 🔒 Security

- Place on separate VLAN if possible
- Keep system updated
- Monitor logs regularly
- Rotate keys periodically
