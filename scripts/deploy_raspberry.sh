#!/bin/bash

# Warden - Raspberry Pi Deployment Script

echo "=========================================="
echo "Warden Raspberry Pi Deployment"
echo "=========================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (use sudo)"
    exit 1
fi

# Update system
echo "[1/8] Updating system packages..."
apt-get update && apt-get upgrade -y

# Install Python dependencies
echo "[2/8] Installing Python and pip..."
apt-get install -y python3 python3-pip

# Install system dependencies for Scapy
echo "[3/8] Installing system dependencies..."
apt-get install -y tcpdump libpcap-dev

# Install Python packages
echo "[4/8] Installing Python packages..."
cd /opt/warden/raspberry
pip3 install -r requirements.txt

# Install WireGuard
echo "[5/8] Installing WireGuard..."
apt-get install -y wireguard

# Generate WireGuard keys
echo "[6/8] Generating WireGuard keys..."
wg genkey | tee /etc/wireguard/privatekey | wg pubkey > /etc/wireguard/publickey
chmod 600 /etc/wireguard/privatekey

echo "Public Key: $(cat /etc/wireguard/publickey)"
echo "Please add this public key to the server configuration"

# Copy WireGuard configuration
echo "[7/8] Setting up WireGuard configuration..."
cp wireguard/wg-client.conf /etc/wireguard/wg0.conf
echo "Please edit /etc/wireguard/wg0.conf with your private key and server details"

# Create systemd services
echo "[8/8] Creating systemd services..."

# Sniffer service
cat > /etc/systemd/system/warden-sniffer.service << EOF
[Unit]
Description=Warden Network Sniffer
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/warden/raspberry/sniffer
ExecStart=/usr/bin/python3 sniffer.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Honeypot service
cat > /etc/systemd/system/warden-honeypot.service << EOF
[Unit]
Description=Warden Honeypot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/warden/raspberry/honeypot
ExecStart=/usr/bin/python3 honeypot.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload

echo ""
echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit /etc/wireguard/wg0.conf with your configuration"
echo "2. Edit raspberry/config/raspberry_settings.yaml"
echo "3. Start WireGuard: systemctl start wg-quick@wg0"
echo "4. Enable WireGuard on boot: systemctl enable wg-quick@wg0"
echo "5. Start Warden services:"
echo "   systemctl start warden-sniffer"
echo "   systemctl start warden-honeypot"
echo "6. Enable services on boot:"
echo "   systemctl enable warden-sniffer"
echo "   systemctl enable warden-honeypot"
echo ""
