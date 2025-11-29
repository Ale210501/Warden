# WireGuard Configuration for Raspberry Pi

This directory contains WireGuard VPN configuration and management scripts for the Raspberry Pi client.

## Setup Instructions

### 1. Install WireGuard (Automated)

Run the setup script:
```bash
python3 wireguard_manager.py setup
```

Or manually:
```bash
sudo apt-get update
sudo apt-get install -y wireguard wireguard-tools
```

### 2. Generate Keys

On the Raspberry Pi:
```bash
# Generate private and public keys
wg genkey | tee raspberry_private.key | wg pubkey > raspberry_public.key

# Set proper permissions
chmod 600 raspberry_private.key
```

**Important:** Share the `raspberry_public.key` content with your server administrator.

### 3. Configure WireGuard

Copy the template and edit it:
```bash
cp wg-client.conf.template wg-client.conf
nano wg-client.conf
```

Fill in:
- `PrivateKey`: Content of `raspberry_private.key`
- `PublicKey`: Public key from the server (provided by server admin)
- `Endpoint`: Your server's public IP and port (e.g., `203.0.113.1:51820`)

### 4. Start WireGuard

Using the Python manager:
```bash
python3 wireguard_manager.py start
```

Or manually:
```bash
sudo cp wg-client.conf /etc/wireguard/wg0.conf
sudo chmod 600 /etc/wireguard/wg0.conf
sudo wg-quick up wg0
```

### 5. Enable Auto-Start on Boot

```bash
sudo systemctl enable wg-quick@wg0
sudo systemctl start wg-quick@wg0
```

## Usage

### Python Manager

```bash
# Start VPN
python3 wireguard_manager.py start

# Stop VPN
python3 wireguard_manager.py stop

# Restart VPN
python3 wireguard_manager.py restart

# Check status
python3 wireguard_manager.py status
```

### Manual Commands

```bash
# Start
sudo wg-quick up wg0

# Stop
sudo wg-quick down wg0

# Check status
sudo wg show wg0
```

## Testing Connection

Test if the tunnel is working:
```bash
# Ping the server through VPN
ping 10.8.0.1

# Check if you can reach server API
curl http://10.8.0.1:8000/api/health
```

## Troubleshooting

### Connection Issues

1. Check if WireGuard is running:
   ```bash
   sudo wg show
   ```

2. Verify firewall rules on server:
   ```bash
   # Server should allow UDP port 51820
   sudo ufw status
   ```

3. Check logs:
   ```bash
   sudo journalctl -u wg-quick@wg0 -f
   ```

### Key Issues

If keys don't work:
```bash
# Regenerate keys
wg genkey | tee new_private.key | wg pubkey > new_public.key

# Update config and restart
sudo wg-quick down wg0
# Edit /etc/wireguard/wg0.conf with new private key
sudo wg-quick up wg0
```

### Network Issues

Check routing:
```bash
ip route show
```

Test without VPN:
```bash
sudo wg-quick down wg0
# Test connection
sudo wg-quick up wg0
```

## Integration with Honeypot

The honeypot will automatically use the WireGuard tunnel to send data to the server. Make sure:

1. WireGuard is running before starting the honeypot
2. Update `raspberry_settings.yaml` with the VPN server IP (10.8.0.1)
3. The server's API is accessible through the VPN

## Security Notes

- **Never commit** `wg-client.conf` or private keys to git
- Keep private keys with `600` permissions (readable only by owner)
- Use strong, randomly generated keys
- Regularly rotate keys for better security
- Monitor connection logs for suspicious activity

## Network Architecture

```
Raspberry Pi (192.168.1.x)
    ↓ WireGuard VPN (10.8.0.2)
    ↓
Server (10.8.0.1)
    ↓
    ├─ AI Model
    ├─ Database
    └─ T-Pot Honeypot
```

## Configuration Reference

### Interface Section
- `PrivateKey`: Raspberry's private WireGuard key
- `Address`: Raspberry's IP in the VPN network
- `DNS`: DNS servers to use through VPN

### Peer Section  
- `PublicKey`: Server's public WireGuard key
- `Endpoint`: Server's public IP:Port
- `AllowedIPs`: Which traffic goes through VPN
- `PersistentKeepalive`: Keep connection alive (important for NAT)
