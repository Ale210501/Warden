#!/bin/bash

# Warden - Start All Components Script

echo "=========================================="
echo "Starting Warden Components"
echo "=========================================="

# Function to check if component is running
check_status() {
    if systemctl is-active --quiet $1; then
        echo "✓ $2 is running"
    else
        echo "✗ $2 is not running"
    fi
}

# Check WireGuard
echo ""
echo "[WireGuard VPN]"
check_status "wg-quick@wg0" "WireGuard"

# Check Server components
echo ""
echo "[Server Components]"
check_status "warden-api" "Warden API"
check_status "docker" "Docker (for T-Pot and N8N)"

# Check Raspberry Pi components (if on Raspberry)
echo ""
echo "[Raspberry Pi Components]"
check_status "warden-sniffer" "Network Sniffer"
check_status "warden-honeypot" "Honeypot"

# Check Dashboard (Windows)
echo ""
echo "[Dashboard]"
echo "To start the dashboard on Windows, run:"
echo "  start_dashboard.bat"
echo ""

echo "=========================================="
echo "Component Status Check Complete"
echo "=========================================="
