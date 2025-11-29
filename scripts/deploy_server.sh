#!/bin/bash

# Warden - Server Deployment Script

echo "=========================================="
echo "Warden Server Deployment"
echo "=========================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (use sudo)"
    exit 1
fi

# Update system
echo "[1/10] Updating system packages..."
apt-get update && apt-get upgrade -y

# Install Python and dependencies
echo "[2/10] Installing Python and build tools..."
apt-get install -y python3 python3-pip python3-venv build-essential

# Install WireGuard
echo "[3/10] Installing WireGuard..."
apt-get install -y wireguard

# Generate WireGuard keys
echo "[4/10] Generating WireGuard keys..."
wg genkey | tee /etc/wireguard/privatekey | wg pubkey > /etc/wireguard/publickey
chmod 600 /etc/wireguard/privatekey

echo "Public Key: $(cat /etc/wireguard/publickey)"

# Copy WireGuard configuration
echo "[5/10] Setting up WireGuard configuration..."
cp /opt/warden/server/wireguard/wg-server.conf /etc/wireguard/wg0.conf
echo "Please edit /etc/wireguard/wg0.conf with your private key"

# Enable IP forwarding
echo "[6/10] Enabling IP forwarding..."
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
sysctl -p

# Create Python virtual environment
echo "[7/10] Creating Python virtual environment..."
cd /opt/warden/server
python3 -m venv venv
source venv/bin/activate

# Install Python packages
echo "[8/10] Installing Python packages..."
pip install -r requirements.txt

# Install Docker and Docker Compose (for T-Pot and N8N)
echo "[9/10] Installing Docker..."
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
apt-get install -y docker-compose

# Create systemd service for API
echo "[10/10] Creating systemd service..."

cat > /etc/systemd/system/warden-api.service << EOF
[Unit]
Description=Warden Server API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/warden/server/api
Environment="PATH=/opt/warden/server/venv/bin"
ExecStart=/opt/warden/server/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload

echo ""
echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit /etc/wireguard/wg0.conf with your configuration"
echo "2. Edit server/config/server_settings.yaml"
echo "3. Start WireGuard: systemctl start wg-quick@wg0"
echo "4. Enable WireGuard: systemctl enable wg-quick@wg0"
echo "5. Set up T-Pot (see docs/installation/tpot.md)"
echo "6. Set up N8N (see docs/installation/n8n.md)"
echo "7. Start Warden API: systemctl start warden-api"
echo "8. Enable API on boot: systemctl enable warden-api"
echo ""
