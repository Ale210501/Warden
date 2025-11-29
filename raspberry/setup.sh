#!/bin/bash
# Setup script for Warden Raspberry Pi Agent

set -e  # Exit on error

echo "=========================================="
echo "Warden Raspberry Pi - Setup Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "Please do not run as root. Run as regular user with sudo privileges."
   exit 1
fi

# Update system
echo "[1/6] Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install dependencies
echo "[2/6] Installing system dependencies..."
sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    tcpdump \
    wireguard \
    wireguard-tools \
    iptables

# Enable IP forwarding
echo "[3/6] Enabling IP forwarding..."
sudo sysctl -w net.ipv4.ip_forward=1

# Make it persistent
if ! grep -q "net.ipv4.ip_forward=1" /etc/sysctl.conf; then
    echo "net.ipv4.ip_forward=1" | sudo tee -a /etc/sysctl.conf
fi

# Create Python virtual environment
echo "[4/6] Setting up Python virtual environment..."
python3 -m venv ~/warden-env
source ~/warden-env/bin/activate

# Install Python dependencies
echo "[5/6] Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Setup WireGuard configuration
echo "[6/6] Setting up WireGuard configuration..."

# Check if WireGuard config exists
if [ ! -f "wireguard/wg-client.conf" ]; then
    echo ""
    echo "=========================================="
    echo "WireGuard Configuration Setup"
    echo "=========================================="
    echo ""
    
    # Generate keys
    echo "Generating WireGuard keys..."
    mkdir -p wireguard/keys
    cd wireguard/keys
    
    wg genkey | tee raspberry_private.key | wg pubkey > raspberry_public.key
    chmod 600 raspberry_private.key
    
    PRIVATE_KEY=$(cat raspberry_private.key)
    PUBLIC_KEY=$(cat raspberry_public.key)
    
    cd ../..
    
    echo ""
    echo "✓ Keys generated!"
    echo ""
    echo "Your Raspberry Pi PUBLIC KEY (share this with server admin):"
    echo "─────────────────────────────────────────────────────────────"
    echo "$PUBLIC_KEY"
    echo "─────────────────────────────────────────────────────────────"
    echo ""
    
    # Create config from template
    cp wireguard/wg-client.conf.template wireguard/wg-client.conf
    
    # Update private key in config
    sed -i "s/YOUR_RASPBERRY_PRIVATE_KEY_HERE/$PRIVATE_KEY/" wireguard/wg-client.conf
    
    echo "Please edit wireguard/wg-client.conf and add:"
    echo "  1. Server's public key (PublicKey)"
    echo "  2. Server's endpoint IP:Port (Endpoint)"
    echo ""
    echo "Then run: python3 main.py"
else
    echo "WireGuard configuration already exists"
fi

# Create systemd service (optional)
echo ""
read -p "Do you want to install Warden as a system service (auto-start on boot)? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating systemd service..."
    
    WARDEN_DIR=$(pwd)
    VENV_PYTHON="$HOME/warden-env/bin/python3"
    
    sudo tee /etc/systemd/system/warden-raspberry.service > /dev/null <<EOF
[Unit]
Description=Warden Raspberry Pi Agent
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$WARDEN_DIR
ExecStart=$VENV_PYTHON main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    sudo systemctl daemon-reload
    sudo systemctl enable warden-raspberry.service
    
    echo "✓ Service installed and enabled"
    echo "  Start:   sudo systemctl start warden-raspberry"
    echo "  Stop:    sudo systemctl stop warden-raspberry"
    echo "  Status:  sudo systemctl status warden-raspberry"
    echo "  Logs:    sudo journalctl -u warden-raspberry -f"
fi

# Create log directory
echo ""
echo "Creating log directory..."
sudo mkdir -p /var/log/warden
sudo chown $USER:$USER /var/log/warden

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Edit config/raspberry_settings.yaml with your server details"
echo "  2. Edit wireguard/wg-client.conf with server's public key and endpoint"
echo "  3. Test WireGuard: python3 wireguard/wireguard_manager.py start"
echo "  4. Start Warden: python3 main.py"
echo ""
echo "For manual testing:"
echo "  source ~/warden-env/bin/activate"
echo "  python3 main.py"
echo ""
